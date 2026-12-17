"""Récupérer les scènes de la montée et du Mont-Saint-Michel avec Python 3.9 ou ultérieur."""
import argparse
import hashlib
import json
import os
from pathlib import Path
import tempfile
import time
import urllib.request

BASE = "https://raw.githubusercontent.com/bdubois-builds/mont-saint-michel-3d/main/Films/Archives/"
INDEX = "498d6e397c6fac0b5af1d587725997ab2d575d0a68d2a1553ca51a394880c3a8"
ARCHIVE = Path(__file__).resolve().parent
BIB = "Traverse-Tournage.blend"
RUE = "Terrasses.blend"
MONT = "Mont-V33.blend"


def lire(v, nom, sha, limite):
    p = ARCHIVE / nom if v == 'V33' else ARCHIVE.parent / v / nom
    for i in range(3):
        try:
            with (p.open('rb') if p.is_file() else
                  urllib.request.urlopen(BASE + v + '/' + nom, timeout=100)) as fichier:
                data = fichier.read(limite + 1)
            if len(data) > limite or hashlib.sha256(data).hexdigest() != sha:
                raise ValueError(f'Empreinte incorrecte pour {nom}')
            return data
        except OSError:
            if p.is_file() or i == 2:
                raise
            time.sleep(2 ** i)


def scene(nom, fiche, controle):
    empreinte, blocs = fiche
    cible = Path('Tournage' if nom == BIB else 'Terrasses/Scenes') / nom
    somme = hashlib.sha256()
    if cible.is_symlink():
        raise ValueError(f'Lien symbolique ignoré pour {cible}')
    if cible.exists():
        with cible.open('rb') as f:
            for data in iter(lambda: f.read(1048576), b''):
                somme.update(data)
        if somme.hexdigest() != empreinte:
            raise FileExistsError(f'{cible} existe et diffère. Fichier préservé.')
        print(f'{cible} déjà présent et vérifié.')
        return
    if not controle:
        cible.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(dir=cible.parent if not controle else None) as tmp:
        copie = Path(tmp) / 'copie.part'
        with copie.open('wb') as sortie:
            for i, (h, n) in enumerate(blocs, 1):
                data = lire('V19' if nom == BIB else 'V33', 'Blocs/' + h + '.bin', h, n)
                somme.update(data)
                if not controle:
                    sortie.write(data)
                print(f'{nom} · {i}/{len(blocs)}', flush=True)
        if somme.hexdigest() != empreinte:
            raise ValueError(f'Scène incomplète pour {nom}')
        if not controle:
            os.link(copie, cible)
    print(f'{cible} vérifié · {empreinte}')


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('choix', choices=['terrasses', 'mont', 'tout'], nargs='?', default='terrasses')
    p.add_argument('--verifier', action='store_true', help='Vérifier sans créer les scènes')
    args = p.parse_args()
    table = json.loads(lire('V33', 'index.json', INDEX, 1048576))
    for nom in {'terrasses': [RUE], 'mont': [BIB, MONT], 'tout': [RUE, BIB, MONT]}[args.choix]:
        scene(nom, table[nom], args.verifier)


if __name__ == '__main__':
    main()
