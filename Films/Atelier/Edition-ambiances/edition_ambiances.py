"""Reconstruire Vol sacré (ambiances) depuis le dossier Films du projet et ses 15 rushes.

Usage : python3 edition_ambiances.py DOSSIER_FILMS DOSSIER_DE_SORTIE
Les PNG et le graphe d’origine permettent l’exécution sur Linux avec FFmpeg.
Pour régénérer le carton final sous macOS : python3 edition_ambiances.py --carton
"""
import argparse
import hashlib
import json
import shlex
import subprocess
from pathlib import Path
from tempfile import TemporaryDirectory

HERE = Path(__file__).resolve().parent
ENDING = "Vol-sacre-ambiances-fin.png"
TITLE = "Vol-sacre-titre.png"
GRAPH = "Vol-sacre.ffgraph"
NAME = "Vol-sacre-ambiances"
GAIN_DB = 8.9


def end_card(size=(1920, 1080)):
    from PIL import Image, ImageChops, ImageDraw, ImageFilter, ImageFont

    width, height = size
    def smooth(x):
        t = min(1, max(0, x))
        return t * t * (3 - 2*t)

    def ramp(length, values):
        row = Image.new("L", length)
        row.putdata(values)
        return row.resize(size)

    shade = Image.new("RGBA", size, (12, 16, 15, 0))
    vertical = ramp((1, height), [round(170*smooth((y/height-.62)/.34)) for y in range(height)])
    horizontal = ramp((width, 1), [round(255*(1-.88*smooth((x/width-.42)/.53))) for x in range(width)])
    shade.putalpha(ImageChops.multiply(vertical, horizontal))
    words = Image.new("RGBA", size)
    draw = ImageDraw.Draw(words)
    font_roots = [Path("/System/Library/Fonts/Supplemental"), Path("/System/Library/Fonts")]
    def line(text, y, fontname, points, index, fill):
        font = next(folder/fontname for folder in font_roots if (folder/fontname).is_file())
        face = ImageFont.truetype(str(font), max(8, round(points*height/1080)), index=index)
        draw.text((width*.065, height*y), text, font=face, fill=fill, anchor="ls")

    line("Dans le souffle du Mont", .828, "Baskerville.ttc", 49, 0, "#fbf7eb")
    line("Vent, passages d’air et cloche de la nef synthétisés pour le film.",
         .873, "Avenir Next.ttc", 22, 5, "#fbf7eb")
    line("Drones-Center  ·  © IGN  ·  © les contributeurs d’OpenStreetMap  ·  Poly Haven",
         .914, "Avenir Next.ttc", 19, 5, "#ede8d9")
    shadow = Image.new("RGBA",size,(9,12,10,0))
    shadow.putalpha(words.getchannel("A").filter(ImageFilter.GaussianBlur(height*.0019)).point(lambda p: round(p*.73)))
    shade.alpha_composite(shadow, dest=(0, round(.0018*height)))
    shade.alpha_composite(words)
    return shade


def check_rushes(base, playlist):
    items = [shlex.split(line)[1] for line in playlist.read_text().splitlines() if line.startswith("file ")]
    if len(items) != 15 or len(set(items)) != 15:
        raise ValueError("La liste attend 15 fichiers distincts.")
    frames = 0
    for entry in items:
        path = playlist.parent/entry
        record = json.loads((base/"Atelier"/"lots"/(path.stem+".json")).read_text())
        expected = record["files"][path.name]
        digest = hashlib.sha256()
        with path.open("rb") as stream:
            for part in iter(lambda: stream.read(4*1024*1024), b""):
                digest.update(part)
        if path.stat().st_size != expected["octets"] or digest.hexdigest() != expected["sha256"]:
            raise ValueError("Le fichier diffère du rush validé : " + path.name)
        frames += record["last"]-record["first"]+1
    if frames != 1440:
        raise ValueError(str(frames))


def run(*args):
    subprocess.run(["ffmpeg", "-nostdin", "-hide_banner", "-loglevel", "error", "-y", *map(str, args)], check=True)


def edit(base, destination):
    destination.mkdir(exist_ok=True, parents=True)
    playlist = base/"Montage"/"Vol-sacre.ffconcat"
    check_rushes(base, playlist)
    graph = (HERE/GRAPH).read_text().replace("overlay=format=auto", "overlay=format=yuv422p10").replace("format=yuv420p[v]", "format=yuv422p10le[v]")
    names = [NAME+".wav", NAME+"-Master.mov", NAME+".mp4"]
    if any((destination/name).exists() for name in names):
        raise FileExistsError("Une édition existe déjà dans le dossier de sortie.")
    with TemporaryDirectory(dir=destination, prefix=".edition-") as tmp:
        wav, master, mp4 = [Path(tmp)/name for name in names]
        run("-i", base/"Audio"/"Pistes"/"Passages-du-vol.wav", "-map", "0:a:0", "-map_metadata", "-1",
            "-af", f"volume={GAIN_DB}dB", "-ar", 48000, "-c:a", "pcm_s24le", wav)
        color = ["-color_primaries", "bt709", "-color_trc", "bt709", "-colorspace", "bt709"]
        metadata = ["-map_metadata", "-1", "-metadata", "title=Vol sacré — ambiances"]
        run("-threads", 4, "-f", "concat", "-safe", 0, "-i", playlist,
            "-loop", 1, "-framerate", 24, "-i", HERE/TITLE,
            "-loop", 1, "-framerate", 24, "-i", HERE/ENDING, "-i", wav,
            "-filter_complex_threads", 4, "-filter_complex", graph,
            "-map", "[v]", "-map", "3:a:0", "-t", 60, "-c:v", "prores_ks", "-profile:v", 3,
            "-threads", 6, "-pix_fmt", "yuv422p10le", *color, "-c:a", "pcm_s24le", *metadata, master)
        run("-threads", 4, "-i", master, "-map", "0:v:0", "-map", "0:a:0", "-c:v", "libx264",
            "-profile:v", "high", "-level", "4.1", "-crf", 16, "-preset", "medium", "-threads", 6,
            "-pix_fmt", "yuv420p", *color, "-c:a", "aac", "-b:a", "320k",
            "-movflags", "+faststart", *metadata, mp4)
        for name in names:
            (Path(tmp)/name).rename(destination/name)


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("films", nargs="?", type=Path)
    p.add_argument("sortie", nargs="?", type=Path)
    p.add_argument("--carton", action="store_true")
    args = p.parse_args()
    if args.carton:
        end_card().save(HERE/ENDING)
    elif args.films and args.sortie:
        edit(args.films.resolve(), args.sortie.resolve())
    else:
        p.error("Choisir --carton ou fournir les deux répertoires.")
