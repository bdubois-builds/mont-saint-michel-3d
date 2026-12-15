"""Récupère et vérifie la V19 dans le dossier courant. Python 3.9+."""
import argparse
import hashlib
import json
import os
import tempfile
import time
import urllib.request
from http.client import HTTPException
from pathlib import Path

BASE = "https://raw.githubusercontent.com/bdubois-builds/mont-saint-michel-3d/7d55d8c22bc8cc980a6bec407fbfaf43dfd2b8f6/Films/Archives/V19/"
INDEX = "3f7fffb4acc366a92ab26fdaa02637c2034df3ce815ba3bc2ba693aed16caf46"
ARCHIVE = Path(__file__).resolve().parent
CHOIX = ("film", "master", "modele")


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


def recuperer(fiche):
    cible = Path(fiche["name"])
    if len(cible.parts) != 1 or cible.is_absolute() or cible.is_symlink():
        raise ValueError(f"Destination non autorisée : {cible}")
    somme = hashlib.sha256()
    if cible.exists():
        if cible.is_file() and cible.stat().st_size == fiche["bytes"]:
            with cible.open("rb") as source:
                for morceau in iter(lambda: source.read(1_048_576), b""):
                    somme.update(morceau)
            if somme.hexdigest() == fiche["sha256"]:
                print(f"{cible} déjà présent et vérifié.")
                return
        raise FileExistsError(f"{cible} existe déjà et diffère de la V19. Fichier conservé.")

    blocs = fiche["blocks"]
    with tempfile.TemporaryDirectory(dir=".") as dossier:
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
    parser.add_argument("choix", nargs="?", choices=CHOIX + ("tout",), default="film",
                        help="film de visionnage (par défaut), master, modèle Blender ou tout")
    choix = parser.parse_args().choix
    index = json.loads(lire("index.json", INDEX))
    if index["version"] != 1:
        raise ValueError("Version de l’index non prise en charge.")
    for fiche in index["files"]:
        if choix in ("tout", fiche["id"]):
            debut = fiche["first_block"]
            fiche["blocks"] = index["blocks"][debut:debut + fiche["block_count"]]
            recuperer(fiche)


if __name__ == "__main__":
    try:
        main()
    except (OSError, HTTPException, ValueError, KeyError) as erreur:
        raise SystemExit(f"Échec de la récupération : {erreur}") from None
