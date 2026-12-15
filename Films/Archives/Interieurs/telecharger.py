"""Télécharge et vérifie le master V20 ou le montage long V21. Python 3.9+."""
import argparse
import hashlib
import json
import os
import tempfile
import time
import urllib.request
from http.client import HTTPException
from pathlib import Path

BASE = "https://raw.githubusercontent.com/bdubois-builds/mont-saint-michel-3d/2871ebfd33aca0e43b5d98c92825ce6aa20ea2f4/Films/Archives/Interieurs/"
INDEX = "e4281bc401770f623899375390b2d35e97e3ab82e311b89fbc00eb8787e6fd5e"
ARCHIVE = Path(__file__).resolve().parent
CHOIX = ("v20", "v21")


def lire(nom, empreinte, taille=None):
    local = ARCHIVE / nom
    limite = taille if taille is not None else 1_048_576
    for essai in range(3):
        try:
            with (local.open("rb") if local.is_file() else
                  urllib.request.urlopen(BASE + nom, timeout=90)) as source:
                contenu = source.read(limite + 1)
            if taille is not None and len(contenu) != taille:
                raise ValueError(f"Taille incorrecte pour {nom}.")
            if hashlib.sha256(contenu).hexdigest() != empreinte:
                raise ValueError(f"Empreinte SHA-256 incorrecte pour {nom}.")
            return contenu
        except (OSError, HTTPException, ValueError):
            if local.is_file() or essai == 2:
                raise
            time.sleep(2 ** essai)


def recuperer(fiche, dossier_sortie):
    cible = Path(fiche["path"] if dossier_sortie else fiche["name"])
    if ".." in cible.parts or cible.is_absolute() or cible.is_symlink() or cible.parent.is_symlink():
        raise ValueError(f"Destination {cible} interdite.")
    cible.parent.mkdir(exist_ok=True)
    somme = hashlib.sha256()
    if cible.exists():
        if cible.is_file() and cible.stat().st_size == fiche["bytes"]:
            with cible.open("rb") as source:
                for morceau in iter(lambda: source.read(1_048_576), b""):
                    somme.update(morceau)
            if somme.hexdigest() == fiche["sha256"]:
                print(f"{cible} déjà présent et vérifié.")
                return
        raise FileExistsError(f"{cible} existe déjà et diffère de l’original. Fichier conservé.")

    blocs = fiche["blocks"]
    with tempfile.TemporaryDirectory(dir=cible.parent) as dossier:
        temporaire = Path(dossier) / "copie.part"
        with temporaire.open("wb") as sortie:
            for i, bloc in enumerate(blocs, 1):
                contenu = lire(bloc["name"], bloc["sha256"], bloc["bytes"])
                somme.update(contenu)
                sortie.write(contenu)
                print(f"{cible} · bloc {i}/{len(blocs)} vérifié", flush=True)
        if temporaire.stat().st_size != fiche["bytes"] or somme.hexdigest() != fiche["sha256"]:
            raise ValueError(f"Copie de {cible} incomplète ou altérée.")
        # Création atomique sans écraser un fichier apparu en cours de téléchargement.
        os.link(temporaire, cible)
    print(f"Fichier vérifié et enregistré dans {cible.resolve()}")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("choix", nargs="?", choices=CHOIX + ("tout",), default="v21",
                        help="v20 pour le master, v21 pour le montage long (par défaut), tout pour les deux")
    parser.add_argument("--classer", action="store_true",
                        help="créer les vidéos dans Nuances et Rayons du dossier courant")
    args = parser.parse_args()
    choix = args.choix
    index = json.loads(lire("index.json", INDEX))
    if index["version"] != 1:
        raise ValueError("Version de l’index non prise en charge.")
    for cle in CHOIX if choix == "tout" else (choix,):
        recuperer(index["files"][cle], args.classer)


if __name__ == "__main__":
    try:
        main()
    except (OSError, HTTPException, ValueError, KeyError) as erreur:
        raise SystemExit(f"Échec de la récupération ({erreur})") from None
