"""Générer le parcours depuis les fiches Donnees/Vues.json et les JPEG.

    python3 Bureau/visite.py Livre
    python3 Bureau/visite.py Livre https://.../V59/

La première commande produit index.html avec des liens relatifs vers les tirages.
La seconde conserve index.html et produit Regarder-V59.html avec des liens distants.
Les deux fichiers contiennent les aperçus et fonctionnent hors connexion.
"""
import argparse
import base64
import io
import json
import math
from pathlib import Path
import re
from urllib.parse import urlsplit

from PIL import Image, ImageOps

HERE = Path(__file__).resolve().parent
ROOMS = ("Village", "La Mère Poulard", "Logis Tiphaine", "Église Saint-Pierre")
BASE_MAP = HERE.parents[1] / "mont-saint-michel-3d/Traverse/scripts/parcours.json"
STREETS = HERE.parent / "Atelier/voies-axes.json"
ROOFS = HERE.parent / "Controle/pans.json"


def read(path):
    return json.loads(path.read_text(encoding="utf-8-sig"))


def encode(img, width, quality):
    if img.width > width:
        img = img.resize((width, round(img.height * width / img.width)), Image.Resampling.LANCZOS)
    buf = io.BytesIO()
    img.save(buf, "JPEG", quality=quality, optimize=True)
    return "data:image/jpeg;base64," + base64.b64encode(buf.getvalue()).decode("ascii")


def local(root, name):
    path = Path(name)
    if path.is_absolute() or ".." in path.parts or "\\" in name:
        raise ValueError(f"Chemin non relatif {name}")
    return root / path


def coordinates(q, key):
    vals = [float(x) for x in q.get(key, [])]
    if len(vals) != 3 or any(not math.isfinite(x) for x in vals):
        raise ValueError(f"Coordonnée incorrecte {key} / {q['id']}")
    return vals


def make_views(root, quality):
    rows, used, refs = [], set(), {}
    for t in read(root / "Donnees/Vues.json"):
        ident = t["id"]
        if ident in used or not re.fullmatch(r"[A-Za-z0-9_-]+", ident):
            raise ValueError(f"Identifiant non valide ou dupliqué {ident}")
        used.add(ident)
        row = {k:t[k] for k in ("id", "titre", "lieu", "legende", "mm")}
        row["ev"] = t.get("ev", 0)
        if row["lieu"] not in ROOMS:
            raise ValueError(f"Lieu inconnu {row['lieu']}")
        for key in ["eye", "look"]:
            row[key] = coordinates(t,key)
        if row["lieu"]!="Village" and t.get("seuil"):row["seuil"]=coordinates(t,"seuil")
        with Image.open(root / "Photos" / (ident+".jpg")) as photo:
            img = ImageOps.exif_transpose(photo).convert("RGB")
            row.update(w=img.width,h=img.height,preview=encode(img,1440,quality),thumb=encode(img,232,80))
        row["temoins"] = []
        for ref in t.get("temoins",[]) or []:
            r = {k:ref.get(k) or "" for k in ("src","titre","auteur","licence","url","licence_url")}
            for link in ("url", "licence_url"):
                parsed = urlsplit(r[link])
                if parsed.scheme.lower() not in ("https", "http") or not parsed.netloc:
                    r[link] = ""
            if r["src"] not in refs:
                with Image.open(local(root,r["src"])) as photo:
                    refs[r["src"]]=encode(ImageOps.exif_transpose(photo).convert("RGB"),1100,92)
            row["temoins"].append(r)
        rows.append(row)
    if not rows:
        raise ValueError("Aucune vue")
    return rows, refs


def svg_background():
    # Repère XY de la scène. Y positif vers le nord devient négatif en SVG.
    def chemin(points):
        return 'M'+' '.join(f"{x:.2f},{-y:.2f}" for x,y,*_ in points)
    def voisin(points):
        return any(-9<x<186 and -139<y<85 for x,y,*_ in points)

    rues, degres, axe, pans = [],[],[],[]
    if STREETS.is_file() or BASE_MAP.is_file():
        voies=read(STREETS)['voies'] if STREETS.is_file() else read(BASE_MAP)['routes']
        for it in voies:
            pts=it['xyz']
            if not it['id'].startswith('w') or not voisin(pts): continue
            tags=it.get('tags',{})
            name=it.get('nom',tags.get('name'))
            highway=it.get('type',tags.get('highway'))
            cat=axe if name=='Grande Rue' else degres if highway=='steps' else rues
            cat.append(chemin(pts))
    if ROOFS.is_file():
        for it in read(ROOFS).values():
            if it['type'] not in ('maison','annexe'):continue
            for f in it['faces']:
                if f[3]>.05 and f[2]>.4 and voisin(f[4]):
                    pans.append(chemin(f[4])+'Z')
    return ''.join('<path class="'+cls+'" d="'+''.join(paths)+'"/>' for paths,cls in [
        (pans,'bat'),(rues,'rues'),(degres,'steps'),(axe,'artere') ] if paths)


def generer(root, prefix="", quality=89):
    if prefix:
        if urlsplit(prefix).scheme!="https" or not urlsplit(prefix).netloc:
            raise ValueError("Une adresse HTTPS est requise pour les fichiers en ligne")
        prefix=prefix.rstrip("/")+"/"
    vues, refs=make_views(root,quality)
    config=dict(views=vues,refs=refs,prefix=prefix,lieux=ROOMS,pdf=bool(prefix or (root/'Carnet.pdf').is_file()))
    data=json.dumps(config,separators=(',',':'),ensure_ascii=False,allow_nan=False).replace('<',r'\u003c')
    html=(HERE/'visite.html').read_text(encoding='utf-8')
    html=html.replace('<!--PLAN-->',svg_background()).replace('/*DONNEES*/',data)
    dest=root/('Regarder-V59.html' if prefix else 'index.html')
    dest.write_text(html,encoding='utf-8')
    print(f"{dest} · {len(vues)} vues · {len(refs)} références · {dest.stat().st_size:,} octets")
    return dest


if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('dossier',type=Path)
    p.add_argument('prefixe',nargs='?',default='')
    p.add_argument('--qualite',type=int,default=89)
    args=p.parse_args()
    generer(args.dossier,args.prefixe,args.qualite)

