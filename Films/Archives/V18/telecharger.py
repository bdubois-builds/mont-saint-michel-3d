"""Télécharge le film V18 original, avec contrôle de l’intégrité. Python 3.9+."""
import hashlib
import json
import tempfile
import time
import urllib.request
from pathlib import Path

BASE = "https://raw.githubusercontent.com/bdubois-builds/mont-saint-michel-3d/db01986112d25a326f77ef3277db589083858b2d/Films/Archives/V18/"
NOM = "Entre-la-pierre-et-la-lumiere-V18.mp4"
SHA256 = "46ff695bbd69acd333de9bf11475ce9d52402f8d9db08f83accd78812ad3ed5c"
TAILLE = 154220141
INDEX = "7bc0aa9e2ebe2843aa96ab612302a0ad1d47be4d500cce7b1941ed77ab6001ba"

def lire(nom, empreinte, taille):
    for essai in range(3):
        try:
            with urllib.request.urlopen(BASE + nom, timeout=90) as source:
                contenu = source.read(taille + 1)
            if hashlib.sha256(contenu).hexdigest() != empreinte:
                raise ValueError("Empreinte incorrecte pour " + nom)
            return contenu
        except (OSError, ValueError):
            if essai == 2:
                raise
            time.sleep(2 ** essai)

def main():
    cible = Path(NOM)
    if cible.exists():
        raise SystemExit(f"Le fichier {NOM} existe déjà. Le téléchargement est annulé.")
    blocs = json.loads(lire("index.json", INDEX, 64000))["blocks"]
    somme = hashlib.sha256()
    with tempfile.TemporaryDirectory(dir=".") as dossier:
        tmp = Path(dossier) / NOM
        with tmp.open("wb") as sortie:
            for i, bloc in enumerate(blocs, 1):
                contenu = lire(bloc["name"], bloc["sha256"], bloc["bytes"])
                somme.update(contenu)
                sortie.write(contenu)
                print(f"Bloc {i}/{len(blocs)} vérifié", flush=True)
        if tmp.stat().st_size != TAILLE or somme.hexdigest() != SHA256:
            raise ValueError("La copie obtenue est incomplète ou altérée.")
        if cible.exists():
            raise FileExistsError(cible)
        tmp.rename(cible)
    print(f"{NOM} vérifié et enregistré dans {cible.resolve().parent}")

if __name__ == "__main__":
    main()
