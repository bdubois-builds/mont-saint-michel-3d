"""Contrôle autonome d’un master MP4 du Mont-Saint-Michel.

Exemple : python3 controler_films.py lent Film.mp4 Controle --size 1920x1080
Dépendances : ffmpeg, ffprobe, Python 3.9+, NumPy, Pillow.
"""
import argparse
from dataclasses import dataclass
from fractions import Fraction
import hashlib
import json
import math
from pathlib import Path
import subprocess
import tempfile

import numpy as np
from PIL import Image, ImageDraw, ImageFont

FILMS = {
    "lent": {
        "cuts": (0, 10, 23, 36, 50, 65, 84),
        "names": ("Baie", "Grande Rue", "Grand Degré", "Seuil", "Chœur", "Crypte"),
        "lufs": -22.0,
        "end_title": 4.0,
        "hold_at_end": 4.0,
        "title": "Sous le chœur",
    },
    "drone": {
        "cuts": (0, 14, 20, 29, 37, 44, 53, 60),
        "names": ("Orbite", "Plongée", "Grande Rue", "Maison I", "Maison II", "Nef", "Élévation"),
        "lufs": -21.0,
        "end_title": 5.25,
        "hold_at_end": 0.,
        "title": "Vol sacré — ambiances",
    },
}


def command(args):
    proc = subprocess.run(args, capture_output=True)
    if proc.returncode:
        raise RuntimeError(proc.stderr.decode(errors="replace")[-1200:] or "Échec du processus.")
    return proc


def probe(path, *options):
    args = ["ffprobe", "-v", "error", *options, "-of", "json", str(path)]
    return json.loads(command(args).stdout)


def time_label(t):
    return f"{int(t // 60):02d}:{t % 60:06.3f}"


def sha256_file(path):
    h = hashlib.sha256()
    with path.open("rb") as stream:
        for content in iter(lambda: stream.read(1024 * 1024), b""):
            h.update(content)
    return h.hexdigest()


def clock_stats(packets, rate):
    pts = sorted(float(p["pts_time"]) for p in packets if "pts_time" in p)
    if len(pts) < 2:
        return {"paquets": len(packets), "avec_PTS": len(pts), "ecarts_de_cadence": len(packets)}
    delta = np.diff(pts)
    return {
        "paquets": len(packets), "avec_PTS": len(pts),
        "debut_s": round(pts[0], 6), "dernier_s": round(pts[-1], 6),
        "intervalle_min_s": round(float(min(delta)), 6), "intervalle_max_s": round(float(max(delta)), 6),
        "ecarts_de_cadence": int(np.count_nonzero(abs(delta - 1 / rate) > max(2e-5, .012/rate))),
    }


def audio_stats(path):
    # This functional pass decodes the complete selected audio stream.
    proc = command(["ffmpeg", "-nostdin", "-hide_banner", "-nostats", "-xerror", "-err_detect", "explode", "-i", str(path),
                    "-map", "0:a:0", "-af", "loudnorm=print_format=json", "-f", "null", "-"])
    log = proc.stderr.decode(errors="replace")
    obj = json.loads(log[log.rfind("{"):log.rfind("}")+1])
    return {k: float(obj[key]) for k,key in (("LUFS","input_i"),("dBTP","input_tp"),("LU","input_lra"))}


@dataclass
class Sample:
    content_diff: float
    light_jump: float
    histogram_diff: float
    black: bool


def shot_number(idx, config, rate):
    cuts = config["cuts"]
    return min(int(np.searchsorted(cuts[1:], idx/rate, side="right")), len(cuts)-2)


def sample_positions(cfg, rate):
    chosen = {}
    for i,(a,b) in enumerate(zip(cfg["cuts"],cfg["cuts"][1:])):
        for fraction in (.12,.50,.87):
            pos = round((a+(b-a)*fraction)*rate)
            chosen[pos] = (i, cfg["names"][i])
    end = cfg["cuts"][-1]
    chosen[round((end-1.4)*rate)] = (len(cfg["names"])-1, "Carton final")
    chosen[1] = (0, "Ouverture")
    return dict(sorted(chosen.items()))


def read_visual_data(path, cfg, rate, w, h):
    out_width = 384
    out_height = max(2,2*round((out_width*h/w)/2))
    frame_len = out_width*out_height*3
    chosen = sample_positions(cfg, rate)
    stills, stats, static_ranges = {}, [], []
    prev_rgb = prev_luma = prev_hist = anchor = None
    static_start, idx = None, 0
    # Compare RGB as well as luminance to catch a colour-only jump. Downscaling integrates fine noise.
    args = ["ffmpeg","-nostdin","-hide_banner","-v","error","-xerror","-err_detect","explode",
            "-i",str(path),"-map","0:v:0","-an","-sn","-dn","-vf",
            f"scale={out_width}:{out_height}:flags=area,format=rgb24","-fps_mode","passthrough",
            "-f","rawvideo","-threads","1","pipe:1"]
    with tempfile.TemporaryFile() as errors, subprocess.Popen(args, stdout=subprocess.PIPE, stderr=errors) as proc:
        try:
            while True:
                raw = proc.stdout.read(frame_len)
                if not raw:
                    break
                if len(raw) != frame_len:
                    raise ValueError(f"Trame RGB incomplète à {idx}.")
                rgb = np.frombuffer(raw, dtype=np.uint8).reshape(out_height,out_width,3)
                if idx in chosen:
                    stills[idx] = Image.fromarray(rgb.copy())
                sample = rgb[::2,::2,:].astype(np.int16)
                # Compute luminance in int32 to preserve white levels.
                wide=sample.astype(np.int32)
                gray=((wide[:,:,0]*54 + wide[:,:,1]*183 + wide[:,:,2]*19)>>8).astype(np.uint8)
                hist = np.bincount((gray.ravel()>>3),minlength=32)/gray.size
                light = float(gray.mean())
                black = light<5.5 and np.count_nonzero(gray>14)<.005*gray.size
                diff = float(np.mean(np.abs(sample-prev_rgb))) if prev_rgb is not None else 0.
                jump = abs(light-prev_luma) if prev_luma is not None else 0.
                hist_delta = float(np.sum(abs(hist-prev_hist))*.5) if prev_hist is not None else 0.
                stats.append(Sample(diff,jump,hist_delta,black))
                # Require stability both against the last frame and an anchor, so that a slow pan does not accumulate.
                if prev_rgb is not None and diff <= .24:
                    if static_start is None:
                        static_start = idx-1
                        anchor = prev_rgb
                    if float(np.mean(np.abs(sample-anchor))) > .56:
                        static_ranges.append((static_start,idx))
                        static_start, anchor = idx-1, prev_rgb
                elif static_start is not None:
                    static_ranges.append((static_start,idx))
                    static_start,anchor = None,None
                prev_rgb,prev_luma,prev_hist = sample,light,hist
                idx += 1
        except BaseException:
            proc.kill()
            raise
        finally:
            proc.stdout.close()
        if proc.wait() != 0:
            errors.seek(0); raise RuntimeError(f"Décodage vidéo interrompu à la trame {idx}. "+errors.read().decode(errors="replace")[-1000:])
    if static_start is not None:
        static_ranges.append((static_start,idx))
    return stats,stills,chosen,static_ranges


def true_runs(mask):
    first=None
    for idx, flag in enumerate([*mask,False]):
        if flag and first is None:first=idx
        if not flag and first is not None:
            yield first,idx
            first=None


def inspect_movement(stats,static_ranges,cfg,rate,black_tail):
    count=len(stats)
    expected={round(c*rate) for c in cfg["cuts"][1:-1]}
    cut_rows=[]
    jumps=[]
    color=np.asarray([r.content_diff for r in stats])
    for idx in sorted(expected):
        s=stats[idx] if idx<count else None
        cut_rows.append({"temps":idx/rate,"delta_RVB":round(s.content_diff,2) if s else None})
    for i in range(1,count):
        if i in expected:continue
        s=stats[i]
        if s.content_diff<22 and s.light_jump<16:continue
        # Compare with the typical speed of the preceding/following second inside this same shot.
        shot=shot_number(i,cfg,rate)
        a=max(1,round(cfg["cuts"][shot]*rate)+1,i-round(rate*.65))
        b=min(count,round(cfg["cuts"][shot+1]*rate),i+round(rate*.65)+1)
        neighbors=np.r_[color[a:i],color[i+1:b]]
        local=float(np.median(neighbors)) if len(neighbors) else 0.
        anomalous=(s.content_diff>max(22.,3.8*local) and (s.histogram_diff>.125 or s.content_diff>43)) or (s.light_jump>max(16.,3.0*local) and s.histogram_diff>.18)
        if anomalous:
            jumps.append({"image":i, "temps":round(i/rate,4),"delta_RVB":round(s.content_diff,2),
                          "saut_lumiere":round(s.light_jump,2),"distance_histogramme":round(s.histogram_diff,3),
                          "plan":cfg["names"][shot]})
    black=[]
    duration=cfg["cuts"][-1]
    for start,end in true_runs([s.black for s in stats]):
        black.append({"debut":start/rate,"fin":end/rate,"images":end-start,"prevu":black_tail>0 and start/rate>=duration-black_tail-0.5/rate})
    still=[]
    for start,end in static_ranges:
        if end-start<round(.9*rate):continue
        # The documentary explicitly holds its final card. The drone camera continues to climb behind its overlay.
        expected_hold=cfg["hold_at_end"]>0 and start/rate>=duration-cfg["hold_at_end"]-2/rate
        if not expected_hold:
            # In predictive coding a fixed input can settle over its first few frames.
            # Extend an established freeze only through a short stretch of very weak inter-frame variation.
            initial=start
            while start>0 and start not in expected and initial-start<round(.35*rate) and stats[start].content_diff<=.85:
                start-=1
        still.append({"debut":start/rate,"fin":end/rate,"images":end-start,"prevu":expected_hold,
                      "dans_carton_final":start/rate >= duration-cfg["end_title"]-1/rate})
    duplicated=[]
    for k,(a,b) in enumerate(zip(cfg["cuts"],cfg["cuts"][1:])):
        if k==len(cfg["names"])-1:
            b-=cfg["hold_at_end"]
        first=max(1,round(a*rate)+1)
        segment=color[first:min(len(color),round(b*rate))]
        almost=int(np.count_nonzero(segment<=.045))
        duplicated.append({"plan":cfg["names"][k],"quasi_identiques":almost,"comparaisons":len(segment),
                           "fraction":round(almost/max(1,len(segment)),4)})
    return {"coupes_prevues":cut_rows,"sauts_internes":jumps,"plages_noires":black,"plages_fixes":still,
            "repetitions_par_plan":duplicated}


def font(size):
    paths=("/System/Library/Fonts/Supplemental/Arial.ttf","/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf")
    for f in paths:
        if Path(f).is_file():return ImageFont.truetype(f,size)
    return ImageFont.load_default()


def contact_sheet(out,cfg,rate,stills,chosen):
    if not stills:return
    image_w,image_h=next(iter(stills.values())).size
    margin,gap,caption=18,12,35
    top=72
    # Each shot occupies one row. An opening frame and the completed end title get the final row.
    rows=[[] for _ in range(len(cfg["names"])+1)]
    for idx,im in sorted(stills.items()):
        shot,name=chosen[idx]
        row=len(cfg["names"]) if name in ("Ouverture","Carton final") else shot
        rows[row].append((idx,im,name))
    canvas=Image.new("RGB",(2*margin+image_w*3+gap*2,top+len(rows)*(image_h+caption+gap)+margin),(20,26,25))
    draw=ImageDraw.Draw(canvas);f24=font(25);f17=font(16)
    draw.text((margin,10),cfg["title"],font=f24,fill="#f4ebd8")
    draw.text((margin,43),"Vues du MP4 décodé · début, milieu et fin de chaque plan",font=f17,fill="#bfc7bf")
    for row,items in enumerate(rows):
        for col,(idx,im,name) in enumerate(items):
            x=margin+col*(image_w+gap);y=top+row*(image_h+caption+gap)
            canvas.paste(im,(x,y));draw.text((x+2,y+image_h+5),f"{time_label(idx/rate)}   {name}",font=f17,fill="#efdfc1")
    canvas.save(out,quality=90,optimize=True)


def report_text(data):
    fail,review=data["erreurs"],data["a_examiner"]
    lines=[f'# Contrôle du film « {data["titre"]} »',"",
           f'Fichier examiné : {data["fichier"]}.',
           f'Empreinte SHA-256 : {data["sha256"]}.',"",
           ("**Échec du contrôle.**" if fail else "**Spécifications techniques conformes.**"),
           f'{len(review)} signalement(s) visuel(s) à examiner.' if review else "Les tests de continuité visuelle passent aux seuils retenus.",""]
    if fail:lines.extend(["## Écarts techniques","",*["- "+s for s in fail],""])
    if review:lines.extend(["## À examiner à l’image","",*["- "+s for s in review],""])
    return lines


def process(args):
    cfg=FILMS[args.film];rate=args.fps;target=cfg["cuts"][-1]
    info=probe(args.mp4,"-show_streams","-show_format")
    vs=[s for s in info["streams"] if s["codec_type"]=="video" and not s.get("disposition",{}).get("attached_pic")]
    aus=[s for s in info["streams"] if s["codec_type"]=="audio"]
    if len(vs)!=1 or len(aus)!=1:raise ValueError(f"{len(vs)} flux vidéo, {len(aus)} audio. Un flux de chaque type attendu.")
    v,a=vs[0],aus[0];w,h=v["width"],v["height"]
    fail=[];review=[]
    def check(ok,message):
        if not ok:fail.append(message)
    expected_size=args.size.split("x")
    if len(expected_size)!=2:raise ValueError("--size attend un format largeurxhauteur.")
    check((w,h)==tuple(map(int,expected_size)),f"Définition {w} × {h}, attendu {args.size}.")
    check(abs(float(Fraction(v["avg_frame_rate"]))-rate)<.0001,f"Cadence moyenne annoncée de {v['avg_frame_rate']}.")
    check(v["codec_name"] in ("h264","hevc","av1"),"Codec de diffusion MP4 inattendu.")
    check(a["codec_name"]=="aac" and a.get("channels")==2 and int(a["sample_rate"])==48000,"Audio AAC stéréo 48 kHz attendu.")
    streams={"duree_lecteur_s":float(info["format"]["duration"]),"duree_video_s":float(v["duration"]),
             "duree_audio_s":float(a["duration"]),"video":v["codec_name"],"pixels":v["pix_fmt"],
             "definition":[w,h],"cadence":v["avg_frame_rate"],"couleur":[v.get(k,"non renseigné") for k in ("color_space","color_transfer","color_primaries")],
             "audio":a["codec_name"],"canaux":a["channels"],"frequence_Hz":int(a["sample_rate"])}
    for key in ("duree_lecteur_s","duree_video_s","duree_audio_s"):
        check(abs(streams[key]-target)<=1/rate+.003,f"Durée incompatible pour {key} : {streams[key]} s.")
    clocks=clock_stats(probe(args.mp4,"-select_streams","v:0","-show_packets","-show_entries","packet=pts_time")["packets"],rate)
    check(clocks["ecarts_de_cadence"]==0 and clocks["avec_PTS"]==clocks["paquets"],"Présence d’un écart temporel entre images.")
    check(abs(clocks.get("debut_s",1))<=.002,"La première image ne débute pas à zéro.")
    check(abs(float(a.get("start_time",0))-clocks.get("debut_s",0))<.03,"Décalage entre le départ de la vidéo et de l’audio.")
    stats,stills,chosen,freezes=read_visual_data(args.mp4,cfg,rate,w,h)
    total=len(stats);expected=round(target*rate)
    check(total==expected and clocks["paquets"]==expected, f"{total} images décodées, {clocks['paquets']} paquets, {expected} attendus.")
    sound=audio_stats(args.mp4)
    check(abs(sound["LUFS"]-cfg["lufs"])<=1.5,f"Niveau intégré {sound['LUFS']} LUFS.")
    check(math.isfinite(sound["dBTP"]) and sound["dBTP"]<=-.6,f"Crête vraie {sound['dBTP']} dBTP.")
    visual=inspect_movement(stats,freezes,cfg,rate,args.black_tail)
    for group,label in (("plages_noires","Noir"),("plages_fixes","Maintien d’image")):
        for r in visual[group]:
            if not r["prevu"]:review.append(f"{label} de {time_label(r['debut'])} à {time_label(r['fin'])}, {r['images']} images.")
    for r in visual["sauts_internes"]:
        review.append(f"Saut dans le plan « {r['plan']} » à {time_label(r['temps'])} (image {r['image']}, différence RVB moyenne {r['delta_RVB']}/255).")
    for r in visual["repetitions_par_plan"]:
        if r["quasi_identiques"]>=8 and r["fraction"]>=.22:
            review.append(f"Le plan « {r['plan']} » contient {100*r['fraction']:.1f} % d’images consécutives quasi identiques. Examiner sa fluidité.")
    stem="controle-"+args.film
    args.output.mkdir(exist_ok=True,parents=True)
    sheet=args.output/("planche-"+args.film+".jpg")
    contact_sheet(sheet,cfg,rate,stills,chosen)
    result={"titre":cfg["title"],"fichier":args.mp4.name,"sha256":sha256_file(args.mp4),"erreurs":fail,"a_examiner":review,
            "flux":streams,"images_decodees":total,"horloge":clocks,"son":sound,"continuite":visual}
    (args.output/(stem+".json")).write_text(json.dumps(result,ensure_ascii=False,indent=2)+"\n")
    lines=report_text(result)
    lines+=["## Lecture du fichier","",f"- {w} × {h}, {v['codec_name']}, {v['pix_fmt']}, {v['avg_frame_rate']} images/s.",
            f"- {total} images décodées. Durées de l’image et du son : {streams['duree_video_s']:.3f} s et {streams['duree_audio_s']:.3f} s.",
            f"- {clocks['ecarts_de_cadence']} intervalle(s) de présentation irrégulier(s).",
            f"- {a['codec_name']}, {a['channels']} canaux, {a['sample_rate']} Hz. Niveau intégré {sound['LUFS']:.2f} LUFS, crête vraie {sound['dBTP']:.2f} dBTP, plage dynamique {sound['LU']:.2f} LU.","",
            "## Montage et image","",f"[Ouvrir la planche extraite du film]({sheet.name})","",
            "| Coupe prévue | Écart RVB moyen entre les deux images (/255) |","|---|---:|"]
    lines.extend(f"| {time_label(r['temps'])} | {r['delta_RVB']} |" for r in visual["coupes_prevues"])
    notes=[f"Maintien prévu de {time_label(r['debut'])} à {time_label(r['fin'])}." for r in visual["plages_fixes"] if r["prevu"]]
    lines.extend(["",*notes,"",f"Carton final à partir de {time_label(target-cfg['end_title'])}. Le dernier cadre fixe de quatre secondes est prévu dans Sous le chœur. La montée de la caméra continue derrière le carton de Vol sacré.",
                  "","Chaque image a été décodée pour le contrôle des noirs, des maintiens d’au moins 0,9 seconde et des sauts de couleur, de lumière et de mouvement à l’intérieur des plans. Les écarts sont mesurés sur des images réduites. Les changements de cadrage rapides repérés dans Vol sacré sont à examiner avec les images de la trajectoire. Ce test complète le visionnage et l’examen des détails à pleine résolution."])
    (args.output/(stem+".md")).write_text("\n".join(lines)+"\n")
    print(f"{cfg['title']} | {w} × {h} | {total} images | {sound['LUFS']} LUFS | {sound['dBTP']} dBTP | {len(fail)} erreur(s), {len(review)} signalement(s) | {sheet}")
    return 1 if fail else 2 if review else 0


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("film",choices=FILMS)
    parser.add_argument("mp4",type=Path)
    parser.add_argument("output",type=Path)
    parser.add_argument("--size",default="1920x1080",help="Définition attendue du master.")
    parser.add_argument("--fps",type=float,default=24,help="Cadence de lecture attendue.")
    parser.add_argument("--black-tail",type=float,default=0,help="Durée expressément prévue de noir intégral après les crédits.")
    args=parser.parse_args()
    if args.fps<=0 or not 0<=args.black_tail<=5:parser.error("Cadence ou durée de noir annoncée hors plage.")
    try:
        return process(args)
    except (ValueError,OSError,KeyError,RuntimeError,subprocess.SubprocessError) as exc:
        args.output.mkdir(exist_ok=True,parents=True)
        (args.output/("controle-"+args.film+".md")).write_text(f"# Contrôle interrompu\n\n{args.mp4.name}\n\n{exc}\n")
        print("Contrôle interrompu :",exc)
        return 1

if __name__=="__main__":
    raise SystemExit(main())
