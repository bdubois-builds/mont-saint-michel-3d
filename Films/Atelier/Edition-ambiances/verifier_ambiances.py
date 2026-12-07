"""Comparer les exports de Vol sacré aux rushes et à leur seule piste de bruitages.

Usage : python3 verifier_ambiances.py DOSSIER_FILMS DISTRIBUTION rapport.json
Dépendances : Python 3, NumPy, FFmpeg et ffprobe.
"""
import argparse
from fractions import Fraction
from hashlib import sha256
import json
from pathlib import Path
import shlex
import subprocess

import numpy as np

from edition_ambiances import GAIN_DB, NAME


def output(command):
    return subprocess.check_output(list(map(str, command)))


def probe(path, *args):
    return json.loads(output(["ffprobe", "-v", "error", *args, "-of", "json", path]))


def digest_media(path, *args):
    raw = output(["ffmpeg", "-v", "error", "-xerror", "-i", path, "-map", "0:a:0", *args, "-"])
    return sha256(raw).hexdigest(), len(raw)


def file_sha(path):
    digest = sha256()
    with path.open("rb") as stream:
        for block in iter(lambda: stream.read(8*1024*1024), b""):
            digest.update(block)
    return digest.hexdigest()


def selected_pixels(path, indexes):
    select = "+".join("eq(n\\,%d)" % idx for idx in indexes)
    raw = output(["ffmpeg", "-v", "error", "-xerror", "-threads", 4, "-i", path, "-map", "0:v:0",
                  "-filter_threads", 2, "-vf", "select="+select+",scale=128:72:flags=area,format=rgb24",
                  "-fps_mode", "passthrough", "-threads", 1, "-f", "rawvideo", "-"])
    return np.frombuffer(raw, dtype=np.uint8).reshape(len(indexes),72,128,3)[:,:39].astype(np.int16)


def check(result, condition):
    if not condition:
        raise ValueError("Échec du contrôle : " + result)


def verify(films, dest):
    wav, master, mp4 = [dest/(NAME+suffix) for suffix in [".wav", "-Master.mov", ".mp4"]]
    stem = films/"Audio"/"Pistes"/"Passages-du-vol.wav"
    pcm = ["-c:a", "pcm_s24le", "-f", "s24le"]
    ref = digest_media(stem, "-af", f"volume={GAIN_DB}dB", *pcm)
    check("Échantillons PCM identiques depuis le seul stem d’ambiances",
          ref[1]==2880000*6 and ref==digest_media(wav,*pcm)==digest_media(master,*pcm))
    coded = digest_media(wav, "-c:a", "aac", "-b:a", "320k", "-f", "adts")
    check("AAC exclusivement issu du WAV d’ambiances", coded==digest_media(mp4,"-c:a","copy","-f","adts"))
    counts = []
    source_samples = []
    indices = []
    playlist = films/"Montage"/"Vol-sacre.ffconcat"
    paths = [playlist.parent/shlex.split(line)[1] for line in playlist.read_text().splitlines() if line.startswith("file ")]
    for path in paths:
        meta = probe(path, "-show_streams")["streams"]
        check("Rush exclusivement vidéo", len(meta)==1 and meta[0]["codec_type"]=="video")
        length = int(meta[0]["nb_frames"])
        local = sorted(set([0,1,(length-1)//2,length-2,length-1]))
        source_samples.extend(selected_pixels(path,local))
        indices.extend(sum(counts)+n for n in local)
        counts.append(length)
    check("Durée et nombre des lots", len(counts)==15 and sum(counts)==1440)
    references = np.asarray(source_samples)
    reports = {}
    for path, codec, pix, acodec in [(master, "prores", "yuv422p10le", "pcm_s24le"),(mp4, "h264", "yuv420p", "aac")]:
        streams = probe(path, "-count_frames", "-show_streams")["streams"]
        check("Deux flux", len(streams)==2)
        v, a = streams
        check("Format vidéo", (v["codec_name"],v["pix_fmt"],v["width"],v["height"])==(codec,pix,1920,1080))
        check("Profil vidéo", v["profile"]==("HQ" if codec=="prores" else "High"))
        check("Cadence et Rec.709", Fraction(v["avg_frame_rate"])==24 and all(v[k]=="bt709" for k in ["color_space","color_primaries","color_transfer"]))
        check("Audio 48 kHz stéréo", a["codec_name"]==acodec and a["channels"]==2 and a["sample_rate"]=="48000")
        check("Images entièrement décodées", int(v["nb_read_frames"])==1440)
        check("Départ et fin synchrones", all(float(s["start_time"])==0 and float(s["duration"])==60 for s in streams))
        vp = probe(path,"-select_streams","v:0","-show_packets","-show_entries","packet=pts")["packets"]
        vclock = sorted(int(p["pts"])*Fraction(v["time_base"]) for p in vp)
        check("Horloge image", vclock==[Fraction(i,24) for i in range(1440)])
        ap = probe(path,"-select_streams","a:0","-show_packets","-show_entries","packet=pts,duration")["packets"]
        cursor=int(ap[0]["pts"])
        for packet in ap:
            check("Continuité échantillons", int(packet["pts"])==cursor)
            cursor+=int(packet["duration"])
        check("Instant du dernier échantillon", cursor*Fraction(a["time_base"])==60)
        data=selected_pixels(path,indices)
        errors=np.abs(data-references).mean(axis=(1,2,3))
        check("Conformité aux 15 rushes", float(errors.max())<2)
        reports[path.name]={"sha256":file_sha(path),"octets":path.stat().st_size,"images_decodees":1440,
                            "profil":v["profile"],"couleur":"Rec.709","codec_audio":acodec,"duree_s":60,
                            "images_comparees_aux_lots":len(indices),"ecart_moyen_RVB_max_sur_255":round(float(errors.max()),4)}
    log = subprocess.run(["ffmpeg","-hide_banner","-nostats","-i",str(wav),"-af","loudnorm=print_format=json","-f","null","-"],capture_output=True,check=True).stderr.decode()
    measure = json.loads(log[log.index('{'):log.index('}')+1])
    return {"film":"Vol sacré — ambiances","rushes":len(counts),"plans":7,"cadence":24,"dimensions":[1920,1080],
            "raccords_s":[14,20,29,37,44,53],"audio":{"source":stem.name,"source_sha256":file_sha(stem),
            "gain_dB":GAIN_DB,"LUFS_I":float(measure["input_i"]),"dBTP":float(measure["input_tp"]),"echantillons_stereo":2880000,
            "WAV_sha256":file_sha(wav),"PCM_identique_source_WAV_ProRes_sha256":ref[0],"AAC_identique_encodage_du_WAV_sha256":coded[0]},
            "exports":reports}


if __name__=="__main__":
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("films",type=Path)
    p.add_argument("distribution",type=Path)
    p.add_argument("rapport",type=Path)
    a=p.parse_args()
    a.rapport.write_text(json.dumps(verify(a.films,a.distribution),ensure_ascii=False,indent=2)+"\n")
