"""Contrôle du montage et du PCM des masters ProRes du Mont-Saint-Michel.

Exemple : python3 controler_prores.py ./Films --wait
Si --wait est actif, le programme attend les noms définitifs créés par le montage atomique.
"""
import argparse
from collections import defaultdict
from fractions import Fraction
import hashlib
import json
import math
from pathlib import Path
import subprocess
import tempfile
import time

import numpy as np

FPS = 24
RATE = 48000
FILMS = {
    "lent": ("Sous-le-choeur", (10,13,13,14,15,19)),
    "drone": ("Vol-sacre-ambiances", (14,6,9,8,7,9,7)),
}
CUES = (
    ("0:00", "Orbite complète autour du Mont", "Le vent de baie apparaît progressivement."),
    ("0:14", "Plongée vers le bourg", "Premier passage de vent centré à 14,40 s, puis impulsion vers 19,89 s."),
    ("0:20", "Grande Rue", "Souffles de proximité aux instants 22,70, 25,10 et 27,30 s."),
    ("0:29", "Entrée dans l’auberge", "Passage à 29,12 s et entrée dans l’ambiance intérieure."),
    ("0:37", "Fournil puis sortie dans la rue", "Passages à 36,90 s et 39,90 s autour de la sortie."),
    ("0:44", "Approche du portail puis traversée de la nef", "Un souffle précède la coupe. La cloche résonne à 44,02 s. Les battants sont franchis vers 47,67 s."),
    ("0:53", "Élévation dans le chœur", "Dernier passage d’air vers 53,30 s, puis extinction."),
)


def run(argv):
    proc = subprocess.run([str(a) for a in argv],capture_output=True)
    if proc.returncode:
        msg=proc.stderr.decode(errors="replace")[-1050:]
        raise RuntimeError(f"{argv[0]} a interrompu la lecture. {msg}")
    return proc.stdout


def probe(path,*opts):
    return json.loads(run(["ffprobe","-v","error",*opts,"-of","json",path]))


def streamed_digest(args):
    digest=hashlib.sha256()
    count=0
    with tempfile.TemporaryFile() as errors, subprocess.Popen(args,stdout=subprocess.PIPE,stderr=errors) as proc:
        for block in iter(lambda:proc.stdout.read(1024*1024),b""):
            digest.update(block);count+=len(block)
        if proc.wait()!=0:
            errors.seek(0)
            raise RuntimeError(errors.read().decode(errors="replace")[-750:])
    return digest.hexdigest(),count


def pcm_digest(path):
    return streamed_digest(["ffmpeg","-v","error","-nostdin","-xerror","-err_detect","explode","-i",str(path),
                            "-map","0:a:0","-c:a","pcm_s24le","-f","s24le","-"])


def read_records(base,film,durations,expected_size):
    records=[]
    for p in (base/"Atelier/lots").glob(f"{film}-*.json"):
        if not p.name.startswith("."):
            records.append(json.loads(p.read_text()))
    clips=[]
    first_frame=0
    for shot,length in enumerate(durations,1):
        pos=1
        for rec in sorted((r for r in records if r["shot"]==shot),key=lambda r:r["first"]):
            if rec["first"]!=pos:
                raise ValueError(f"Trou dans les lots du plan {shot} à l’image {pos}.")
            path=base/"Plans"/(rec["stem"]+".mov")
            if not path.is_file() or path.stat().st_size!=rec["files"][path.name]["octets"]:
                raise ValueError(f"Lot absent ou incomplet : {path.name}")
            if (rec["width"],rec["height"])!=expected_size:
                raise ValueError(f"Définition inattendue du lot {rec['stem']}.")
            n=rec["last"]-rec["first"]+1
            clips.append((first_frame,first_frame+n,path,shot))
            first_frame+=n; pos=rec["last"]+1
        if pos!=FPS*length+1:
            raise ValueError(f"Le plan {shot} réunit {pos-1} images, {FPS*length} attendues.")
    return clips


def sample_ids(clips):
    # The last and first true source images straddle every shot cut AND internal batch boundary.
    source=defaultdict(list)
    for first,end,filename,shot in clips:
        for i in sorted({first, min(end-1,first+1), (first+end-1)//2, max(first,end-2),end-1}):
            source[filename].append((i-first,i,shot))
    return source


def scaled_args(path):
    # Titles and the feathered background begin below 59% height in the delivered composition.
    return ["ffmpeg","-hide_banner","-v","error","-nostdin","-xerror","-err_detect","explode","-threads","3","-i",str(path),
            "-map","0:v:0","-an","-sn","-dn","-filter_threads","2"]


def scan_master(path,keep):
    cells={}; idx=0
    frame_size=128*72*3
    args=scaled_args(path)+["-vf","scale=128:72:flags=area,format=rgb24","-fps_mode","passthrough","-threads","1","-f","rawvideo","-"]
    with tempfile.TemporaryFile()as errors, subprocess.Popen(args,stdout=subprocess.PIPE,stderr=errors)as proc:
        while True:
            raw=proc.stdout.read(frame_size)
            if not raw:break
            if len(raw)!=frame_size:
                raise ValueError("Dernière image incomplète dans le master.")
            if idx in keep:
                cells[idx]=np.frombuffer(raw,dtype=np.uint8).reshape(72,128,3)[:39].astype(np.int16)
            idx+=1
        if proc.wait()!=0:
            errors.seek(0)
            raise ValueError("Décodage ProRes interrompu : "+errors.read().decode(errors="replace")[-750:])
    return cells,idx


def compare_sources(source,master):
    rows=[]
    for path,indices in source.items():
        select="+".join(f"eq(n\\,{n})" for n,_,_ in indices)
        args=scaled_args(path)+["-vf",f"select={select},scale=128:72:flags=area,format=rgb24","-fps_mode","passthrough","-threads","1","-f","rawvideo","-"]
        result=run(args)
        frame_size=128*72*3
        if len(result)!=len(indices)*frame_size:
            raise ValueError(f"{len(indices)} images du lot {path.name} attendues, {len(result)//frame_size} décodées.")
        srcs=np.frombuffer(result,dtype=np.uint8).reshape(-1,72,128,3)[:,:39].astype(np.int16)
        for expected,(local,n,shot) in zip(srcs,indices):
            if n not in master:raise ValueError(f"Image {n} absente du montage.")
            diff=np.abs(expected-master[n])
            rows.append({"image":n,"temps_s":round(n/FPS,4),"plan":shot,"lot":path.name,"source_image":local,
                         "ecart_moyen_RVB":round(float(np.mean(diff)),4),"ecart_P99_RVB":int(np.percentile(diff,99))})
    return rows


def validate(base,film,out,size,masters=None):
    name,durations=FILMS[film];secs=sum(durations)
    path=(masters or base)/(name+"-Master.mov")
    config=probe(path,"-show_format","-show_streams")
    video=[s for s in config["streams"] if s["codec_type"]=="video" and not s.get("disposition",{}).get("attached_pic")]
    audio=[s for s in config["streams"] if s["codec_type"]=="audio"]
    if len(video)!=1 or len(audio)!=1:raise ValueError("Flux vidéo/audio manquant ou en double.")
    v,a=video[0],audio[0]
    checks={}
    checks["codec_prores_hq_10_bits_422"] = v["codec_name"]=="prores" and v["profile"]=="HQ" and v["pix_fmt"]=="yuv422p10le"
    checks["video_Rec709"] = all(v.get(k)=="bt709" for k in ("color_primaries","color_transfer","color_space"))
    checks["taille_et_cadence"] = (v["width"],v["height"])==size and Fraction(v["avg_frame_rate"])==FPS
    checks["pcm_stereo_48k_24bits"] = a["codec_name"]=="pcm_s24le" and a["channels"]==2 and a["sample_rate"]=="48000"
    checks["debut_flux_alignés"] = all(abs(float(s.get("start_time",1)))<.0001 for s in (v,a))
    checks["durees_concordent"] = all(abs(float(s["duration"])-secs)<.0001 for s in (v,a))
    clips=read_records(base,film,durations,size)
    source=sample_ids(clips)
    indices={i for batch in source.values()for _,i,_ in batch}
    master,total=scan_master(path,indices)
    checks["toutes_images_decodees"] = total==int(v["nb_frames"])==secs*FPS
    clocks=probe(path,"-select_streams","v:0","-show_packets","-show_entries","packet=pts_time,duration_time")["packets"]
    time_stamps=sorted(float(p["pts_time"]) for p in clocks)
    pts_error=max((abs(t-i/FPS) for i,t in enumerate(time_stamps)),default=1.)
    checks["PTS_image_24_ips"] = len(time_stamps)==total and pts_error<.00002
    reference=base/"Audio"/(name+".wav")
    if film=="drone" and not reference.exists():
        reference=path.parent/(name+".wav")
    pcm,length=pcm_digest(path);ref_pcm,ref_length=pcm_digest(reference)
    checks["PCM_identique_du_premier_au_dernier_echantillon"] = pcm==ref_pcm and length==ref_length==secs*RATE*2*3
    # Packet continuity verifies container timing. The PCM match verifies content and a potential sample slip.
    sound_packets=probe(path,"-select_streams","a:0","-show_packets","-show_entries","packet=pts,duration")["packets"]
    cursor=0; audio_errors=0
    for packet in sound_packets:
        if int(packet["pts"])!=cursor:audio_errors+=1
        cursor=int(packet["pts"])+int(packet["duration"])
    checks["PTS_audio_continu"] = audio_errors==0 and Fraction(a["time_base"])*cursor==secs
    rows=compare_sources(source,master)
    max_delta=max(r["ecart_moyen_RVB"] for r in rows)
    max_p99=max(r["ecart_P99_RVB"] for r in rows)
    checks["raccords_et_images_sources"] = max_delta<2.00 and max_p99<=10
    levels=subprocess.run(["ffmpeg","-hide_banner","-nostats","-i",str(reference),"-af","loudnorm=print_format=json","-f","null","-"],
                          capture_output=True,text=True,check=True).stderr
    meter=json.loads(levels[levels.index("{"):levels.index("}")+1])
    metadata={"integrated_LUFS":float(meter["input_i"]),"true_peak_dBTP":float(meter["input_tp"])}
    result={"film":name,"fichier":path.name,"duree_s":secs,"images_decodees":total,"definition":list(size),
            "checks":checks,"video":{"codec":v["codec_name"],"profil":v["profile"],"pixels":v["pix_fmt"],
            "max_ecart_PTS_s":round(pts_error,9)},
            "audio":{"codec":a["codec_name"],"hash_pcm_du_master":pcm,"hash_pcm_du_WAV":ref_pcm,
                     "echantillons_stereo":length//6,"nb_paquets_hors_cadence":audio_errors,
                     "LUFS_du_PCM_verifie":metadata.get("integrated_LUFS"),"dBTP_du_PCM_verifie":metadata.get("true_peak_dBTP")},
            "comparaisons_images":rows}
    filename=out/(name+"-ProRes.json");draft=out/("."+name+"-ProRes.tmp")
    draft.write_text(json.dumps(result,indent=2,ensure_ascii=False)+"\n");draft.replace(filename)
    failures=[k for k,v in checks.items() if not v]
    lines=[f"# Contrôle du master ProRes · {name}","",
           "Tous les contrôles du master sont conformes." if not failures else "Écarts à examiner : "+", ".join(failures)+".","",
           f"- {v['width']} × {v['height']}, {v['codec_name']} {v['profile']}, {v['pix_fmt']}, {v['avg_frame_rate']} images/s.",
           f"- {total} images décodées sur {secs} s. Écart maximal entre horodatage et position théorique : {pts_error:.7f} s.",
           f"- {length//6} échantillons stéréo décodés. Le contrôle compare le flux PCM 24 bits à chaque échantillon du WAV de mixage et vérifie les horodatages de chaque paquet.",
           f"- SHA-256 du flux audio décodé : {pcm}. SHA-256 du PCM du mixage : {ref_pcm}.",
           f"- Niveau du PCM de référence : {metadata.get('integrated_LUFS','—')} LUFS, crête {metadata.get('true_peak_dBTP','—')} dBTP.",
           f"- {len(clips)} lots, {len(rows)} images de référence comparées au master. Les contrôles incluent les deux côtés de chaque coupe, les raccords de lots et leurs milieux.",
           f"- Écart moyen RVB maximal entre master et source ProRes : {max_delta:.4f}/255. Plus grand 99e centile : {max_p99}/255.",
           "", "Les comparaisons photographiques portent sur les 54 % supérieurs du cadre, au-dessus des titres composés. Voir les comparaisons horodatées et les résultats individuels dans le fichier JSON.",""]
    if film=="drone":
        lines.extend(["## Montage du vol et repères sonores","","| Instant | Caméra | Son |","|---|---|---|"])
        lines.extend(f"| {t} | {shot} | {snd} |"for t,shot,snd in CUES)
    (out/(name+"-ProRes.md")).write_text("\n".join(lines)+"\n")
    if failures:raise ValueError(name+": écart technique "+", ".join(failures))
    print(name,"OK",total,"images,",len(rows),"comparaisons d’images,",length//6,"échantillons stéréo identiques,",max_delta,"RVB moyen maximal",flush=True)


def main():
    ap=argparse.ArgumentParser(description=__doc__);ap.add_argument("base",type=Path)
    ap.add_argument("--film",choices=["lent","drone","les-deux"],default="les-deux")
    ap.add_argument("--masters",type=Path,help="Répertoire des fichiers montés, par défaut le dossier Films.")
    ap.add_argument("--wait",action="store_true")
    ap.add_argument("--sortie",type=Path,help="Par défaut, sous-dossier Controle de la livraison.")
    ap.add_argument("--size",default="1920x1080");args=ap.parse_args()
    size=tuple(map(int,args.size.split("x")));out=args.sortie or args.base/"Controle";out.mkdir(exist_ok=True,parents=True)
    films=list(FILMS) if args.film=="les-deux" else [args.film]
    seen={}
    while films:
        for f in list(films):
            path=(args.masters or args.base)/(FILMS[f][0]+"-Master.mov")
            if not path.is_file():
                if args.wait:continue
                raise FileNotFoundError(path)
            st=path.stat()
            # monter.py moves a finished encode to this final name. Verify stability across an independent poll as well.
            signature=(st.st_size,st.st_mtime_ns)
            if args.wait and signature!=seen.get(f):
                seen[f]=signature
                continue
            print(f"Lecture du master {f} ({signature[0]} octets)",flush=True)
            validate(args.base,f,out,size,args.masters);films.remove(f)
        if films:time.sleep(8)

if __name__=="__main__":
    main()
