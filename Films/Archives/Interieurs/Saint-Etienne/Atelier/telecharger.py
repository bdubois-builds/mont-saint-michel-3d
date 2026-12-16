"""Restaurer le master Blender dans le dossier courant. Python 3.9 ou supérieur."""
import argparse
import hashlib
import json
import os
import tempfile
import time
from bisect import bisect_right
from concurrent.futures import ThreadPoolExecutor
from http.client import HTTPException
from pathlib import Path
from urllib.request import urlopen

RACINE = Path(__file__).resolve().parent
ARCHIVES = RACINE.parent.parent if RACINE.parent.name == "Interieurs" else RACINE
BASE = "https://raw.githubusercontent.com/bdubois-builds/mont-saint-michel-3d/65b8c9fc01176f420e4bcd1aadc5344e29ebcbc6/Films/Archives/"
INDEX = "Master-Saint-Martin.json"
SHA_INDEX = "7a7d7ec27cb082920da3e724ffc8ddf360acbe64e76fa5fdb285aad0dd535d75"
SHA_MASTER = "caf60ee384c77b035e218daa5956cf900497fd2d90d470c750ef041c49018ff3"
NOM = "Mont-Saint-Michel-Master.blend"


def empreinte(fichier):
    sha = hashlib.sha256()
    with fichier.open("rb") as flux:
        for part in iter(lambda: flux.read(1 << 20), b""):
            sha.update(part)
    return sha.hexdigest()


def lire(bloc):
    nom, taille = bloc["name"], bloc["bytes"]
    local = ARCHIVES / nom
    for essai in range(4):
        try:
            with (local.open("rb") if local.is_file() else urlopen(BASE + nom, timeout=90)) as flux:
                donnees = flux.read(taille + 1)
            if len(donnees) != taille or hashlib.sha256(donnees).hexdigest() != bloc["sha256"]:
                raise ValueError(f"Bloc incomplet ou altéré — {nom}")
            return donnees
        except (OSError, HTTPException, ValueError):
            if local.is_file() or essai == 3:
                raise
            time.sleep(2 ** essai)


def distribuer(index):
    """Répartir les plages par bloc pour lire chacun une seule fois."""
    fichier, = index["files"]
    if index["version"] != 1 or fichier["name"] != NOM or fichier["sha256"] != SHA_MASTER:
        raise ValueError("Édition du master inattendue")
    bornes, lots = [0], []
    for b in index["blocks"]:
        bornes.append(bornes[-1] + b["bytes"])
        lots.append([])
    total = 0
    for position, n in fichier["ranges"]:
        if position < 0 or n < 1 or position + n > bornes[-1]:
            raise ValueError("Plage de données invalide")
        while n:
            i = bisect_right(bornes, position) - 1
            k = min(n, bornes[i + 1] - position)
            lots[i].append((position - bornes[i], total, k))
            total += k
            position += k
            n -= k
    if total != fichier["bytes"]:
        raise ValueError("Longueur incohérente")
    return lots


def assembler(index, sortie):
    lots = distribuer(index)
    blocs = index["blocks"]
    # Limiter la mémoire des téléchargements simultanés à quatre blocs.
    with ThreadPoolExecutor(max_workers=4) as pool:
        for i in range(0, len(blocs), 4):
            for j, data in enumerate(pool.map(lire, blocs[i:i + 4]), i):
                buf = memoryview(data)
                for src, dst, n in lots[j]:
                    sortie.seek(dst)
                    sortie.write(buf[src:src + n])
                print(f"Bloc {j + 1}/{len(blocs)} vérifié", flush=True)


def recuperer(dossier):
    cible = dossier / NOM
    if cible.is_symlink() or cible.exists():
        if not cible.is_symlink() and cible.is_file() and empreinte(cible) == SHA_MASTER:
            print("Master déjà présent et vérifié", cible)
            return
        raise FileExistsError(f"Fichier différent déjà présent. Destination conservée — {cible}")
    manifeste = lire(dict(name=INDEX, bytes=144486, sha256=SHA_INDEX))
    index = json.loads(manifeste)
    dossier.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(dir=dossier) as tmp:
        fichier = Path(tmp) / "master.part"
        with fichier.open("wb") as sortie:
            assembler(index, sortie)
        if empreinte(fichier) != SHA_MASTER:
            raise ValueError("La vérification finale SHA-256 a échoué")
        # Création atomique sans remplacer une autre version apparue entre-temps.
        os.link(fichier, cible)
    print("Master Blender reconstitué et vérifié", cible.resolve())


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--dossier", type=Path, default=Path.cwd(), help="Dossier de sortie du fichier .blend")
    try:
        recuperer(p.parse_args().dossier)
    except (OSError, HTTPException, ValueError, KeyError) as erreur:
        raise SystemExit(f"Récupération interrompue — {erreur}") from None
