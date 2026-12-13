"""Générer le catalogue français et une table de montage après restauration.

python3 generer.py index.json .
python3 generer.py index.json Dossier --films Files
"""
import argparse
import csv
import json
import re
from collections import Counter
from pathlib import Path
from urllib.parse import quote


FPS = 24
ORDRE = {
    "Montages": "Montages",
    "Sequences": "Séquences",
    "Masters": "Masters",
    "Plans": "Plans sonorisés",
    "Rushes": "Rushes muets",
    "Variantes": "Variantes",
}
TRIPTYQUE = {
    "Sous-les-ogives.mp4": ("Sous les ogives", "Salle des Chevaliers"),
    "Le-Large.mp4": ("Le large", "Cloître et baie"),
    "La-Veille.mp4": ("La veille", "La Merveille de nuit"),
}
TITRES = {
    "P03": "La goutte", "P04": "La jointure", "P05": "Les assises",
    "P06": "Les Fanils", "P07": "Le souffle", "P08": "La flèche",
    "P09": "Le pavement", "P10": "L’élévation", "P11": "Le Mont suspendu",
    "P12": "Faire entrer le jour", "P13": "La cloche",
}
CODECS = {"h264": "H.264", "hevc": "HEVC", "prores": "ProRes", "av1": "AV1"}


def tc(images):
    heures, reste = divmod(images, FPS * 3600)
    minutes, reste = divmod(reste, FPS * 60)
    secondes, frames = divmod(reste, FPS)
    return f"{heures:02d}:{minutes:02d}:{secondes:02d}:{frames:02d}"


def identifiant(v):
    # Stable si une édition supplémentaire est ajoutée au catalogue.
    return "MSM-" + v["sha256"][:12].upper()


def media(v):
    return v["group"] + "/" + v["name"]


def categorie(v):
    return v["group"].split("/")[0]


def edition(v):
    return v["group"].split("/")[-1]


def plan(v):
    m = re.search(r"\bP\d{2}\b", v["name"])
    return m.group(0) if m else ""


def titre(v):
    nom = v["name"]
    if nom in TRIPTYQUE:
        return TRIPTYQUE[nom][0]
    if plan(v) in TITRES:
        return TITRES[plan(v)]
    for motif, valeur in [
        ("Entre-la-pierre", "Entre la pierre et la lumière"),
        ("La-Veille", "La veille"), ("Sous-les-ogives", "Sous les ogives"),
        ("Le-Large", "Le large"), ("Les-Nervures", "Les nervures"),
        ("Elevation", "L’élévation"), ("Le-Silence", "Le silence"),
        ("Revelation", "La révélation"), ("La-Matiere", "La matière"),
    ]:
        if motif in nom:
            return valeur
    return Path(nom).stem.replace("-", " ")


def codec(v):
    return CODECS.get(v["codec"].lower(), v["codec"])


def decimal(n, decimales=3):
    return f"{n:.{decimales}f}".rstrip("0").rstrip(".").replace(".", ",")


def entier(n):
    return f"{n:,}".replace(",", " ")


def selection(catalogue):
    if catalogue.get("version") != 1:
        raise ValueError("Format d’index inconnu")
    noms, ids = {}, set()
    for v in catalogue["files"]:
        nom = v["name"]
        if not re.fullmatch(r"[a-zA-Z0-9][A-Za-z0-9_.-]*\.(?:mp4|mov)", nom, re.I):
            raise ValueError("Nom de fichier invalide")
        if not re.fullmatch(r"[A-Za-z0-9_-]+/V[0-9]+", v["group"]):
            raise ValueError(f"Groupe invalide pour {nom}")
        if not re.fullmatch(r"[0-9a-f]{64}", v["sha256"]):
            raise ValueError(f"Empreinte invalide pour {nom}")
        if v["fps"] != FPS or not isinstance(v["frames"], int) or v["frames"] < 1:
            raise ValueError(f"Montage à 24 images par seconde attendu pour {nom}")
        if nom in noms or identifiant(v) in ids:
            raise ValueError(f"Doublon dans le catalogue pour {nom}")
        noms[nom] = v
        ids.add(identifiant(v))
    absents = set(TRIPTYQUE) - set(noms)
    if absents:
        raise ValueError("Médias absents du triptyque : " + ", ".join(sorted(absents)))
    clips = [noms[nom] for nom in TRIPTYQUE]
    if not all(v["audio"] for v in clips):
        raise ValueError("Un des trois médias est dépourvu de son")
    if len({(v["width"], v["height"]) for v in clips}) != 1:
        raise ValueError("Les trois clips doivent partager la même définition")
    types = list(ORDRE) + sorted({categorie(v) for v in noms.values()} - set(ORDRE))
    videos = sorted(noms.values(), key=lambda v: (types.index(categorie(v)),
                    -int(edition(v)[1:]), v["name"].casefold()))
    return videos, clips


def raccords(clips):
    pos = 0
    for v in clips:
        yield v, pos, pos + v["frames"]
        pos += v["frames"]


def catalogue_csv(sortie, videos, clips, dossier):
    reperes = {v["name"]: (tc(a), tc(b)) for v, a, b in raccords(clips)}
    with sortie.open("w", encoding="utf-8-sig", newline="") as f:
        w = csv.writer(f, delimiter=";", lineterminator="\r\n")
        w.writerow(["ID média", "Type", "Édition", "Plan", "Titre", "Fichier", "Chemin relatif",
                    "Durée TC", "Durée (s)", "Images", "Cadence (i/s)", "Largeur (px)",
                    "Hauteur (px)", "Conteneur", "Codec vidéo", "Piste son",
                    "Entrée source", "Sortie source exclue", "Dernière image source",
                    "Entrée triptyque", "Sortie triptyque exclue", "Octets", "Mo", "SHA-256"])
        for v in videos:
            nom, n, taille = v["name"], v["frames"], v["bytes"]
            cat = categorie(v)
            w.writerow([identifiant(v), ORDRE.get(cat, cat), edition(v), plan(v),
                        titre(v), nom, dossier + "/" + media(v), tc(n), decimal(n/FPS, 6),
                        n, FPS, v["width"], v["height"], nom.split(".")[-1].upper(),
                        codec(v), "Oui" if v["audio"] else "Non",
                        tc(0), tc(n), tc(n-1), *reperes.get(nom, ("", "")),
                        taille, decimal(taille/1_000_000), v["sha256"]])


def catalogue_md(sortie, videos, clips, dossier):
    def lien(v):
        return f"[{v['name']}]({quote(dossier + '/' + media(v))})"
    lignes = [
        "# Mont-Saint-Michel · Entre la pierre et la lumière", "",
        f"**{len(videos)} vidéos** · {FPS} images par seconde · "
        f"{decimal(sum(v['bytes'] for v in videos)/1_000_000_000)} Go une fois restaurées", "",
        "## Aperçu du montage", "",
        f"[Ouvrir Triptyque.otio]({quote(dossier)}/Triptyque.otio) · "
        f"[Catalogue pour Excel](Catalogue.csv)", "",
        "La caméra quitte la salle des Chevaliers, traverse le cloître et retrouve la Merveille de nuit. "
        "Les trois plans se suivent en coupe franche, avec leur son d’origine.", "",
        "| Ordre | Lieu | Vidéo | Entrée | Sortie exclue | Durée |",
        "|---:|---|---|---|---|---|",
    ]
    for i, (v, a, b) in enumerate(raccords(clips), 1):
        lignes.append(f"| {i} | {TRIPTYQUE[v['name']][1]} | {lien(v)} | "
                      f"`{tc(a)}` | `{tc(b)}` | `{tc(b-a)}` |")
    lignes += ["", f"**Durée totale de la séquence** · `{tc(sum(v['frames'] for v in clips))}` · "
               f"{clips[0]['width']} × {clips[0]['height']} px", "",
               "Les timecodes suivent le format heures, minutes, secondes, images. "
               "La première image porte le numéro zéro. La sortie est le premier instant après le plan.", "",
               "Les liens sont relatifs aux fichiers restaurés. "
               "Conserver le dossier des vidéos à côté du catalogue. "
               "Le CSV indique les entrées et sorties, les chemins et les empreintes complètes.", ""]
    for cat, total in Counter(categorie(v) for v in videos).items():
        lignes += [f"## {ORDRE.get(cat, cat)} · {total}", "",
                   "| Édition | Plan | Fichier | Durée | Images | Définition | Codec | Son | Mo | ID média |",
                   "|---|---|---|---|---:|---|---|---|---:|---|"]
        for v in videos:
            if categorie(v) == cat:
                lignes.append(f"| {edition(v)} | {plan(v) or '—'} | {lien(v)} | `{tc(v['frames'])}` | "
                              f"{entier(v['frames'])} | {v['width']} × {v['height']} | {codec(v)} | "
                              f"{'Oui' if v['audio'] else 'Non'} | {decimal(v['bytes']/1_000_000, 2)} | "
                              f"`{identifiant(v)}` |")
        lignes.append("")
    lignes += ["## Empreintes de contrôle", "",
               "Comparer le SHA-256 de chaque fichier restauré à la ligne portant son identifiant.", "",
               "| ID média | SHA-256 |", "|---|---|"]
    lignes.extend(f"| `{identifiant(v)}` | `{v['sha256']}` |" for v in videos)
    sortie.write_text("\n".join(lignes)+"\n", encoding="utf-8")


def temps(n):
    return dict(OTIO_SCHEMA="RationalTime.1", value=float(n), rate=float(FPS))


def plage(n):
    return dict(OTIO_SCHEMA="TimeRange.1", start_time=temps(0), duration=temps(n))


def element(type_, nom, **champs):
    return {"OTIO_SCHEMA": type_, "name": nom, "metadata": {}, "effects": [],
            "markers": [], "source_range": None, "enabled": True, **champs}


def clip(v):
    # Chaque paire image/son partage la source, la durée, le point d'entrée et l'ID.
    ref = dict(OTIO_SCHEMA="ExternalReference.1", name=v["name"], metadata={},
               target_url=media(v), available_range=plage(v["frames"]),
               available_image_bounds=None)
    return element("Clip.2", titre(v), source_range=plage(v["frames"]),
                   metadata={"mont_saint_michel": {"media_id": identifiant(v), "sha256": v["sha256"]}},
                   media_references={"DEFAULT_MEDIA": ref}, active_media_reference_key="DEFAULT_MEDIA")


def timeline(clips):
    pistes = [element("Track.1", nom, kind=type_, children=[clip(v) for v in clips])
              for nom, type_ in [("V1 · Image", "Video"), ("A1 · Son original", "Audio")]]
    return dict(OTIO_SCHEMA="Timeline.1", name="Entre la pierre et la lumière · Triptyque",
                metadata={"mont_saint_michel": {"width": clips[0]["width"], "height": clips[0]["height"]}},
                global_start_time=temps(0), tracks=element("Stack.1", "Pistes", children=pistes))


def generer(index, sortie, dossier="Films"):
    if not re.fullmatch(r"[A-Za-z0-9][A-Za-z0-9_-]*", dossier):
        raise ValueError("Le nom du dossier des vidéos doit être relatif et simple")
    videos, clips = selection(json.loads(Path(index).read_text(encoding="utf-8-sig")))
    base = Path(sortie)
    (base/dossier).mkdir(parents=True, exist_ok=True)
    catalogue_csv(base/"Catalogue.csv", videos, clips, dossier)
    catalogue_md(base/"Catalogue.md", videos, clips, dossier)
    (base/dossier/"Triptyque.otio").write_text(
        json.dumps(timeline(clips), ensure_ascii=False, indent=2)+"\n", encoding="utf-8")
    print(f"{len(videos)} vidéos. Triptyque de {sum(v['frames'] for v in clips)} images à {FPS} i/s.")


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("index", type=Path)
    p.add_argument("sortie", type=Path, nargs="?", default=Path("."))
    p.add_argument("--films", default="Films", help="Nom du dossier de restauration")
    args = p.parse_args()
    generer(args.index, args.sortie, args.films)
