"""Reconstituer Mont-V57 et sa bibliothèque V19 dans le dossier courant avec Python 3.9+."""
import argparse
import hashlib
import json
import os
from pathlib import Path
import tempfile
import time
import urllib.request
import urllib.error

BASE = "https://raw.githubusercontent.com/bdubois-builds/mont-saint-michel-3d/"
BRANCHE = "06149637d5c1659c27a4abe3c6c48ef6f9675948"
INDEX = "4c8cb61d1b98c5c799c9a05e2ac99f308735ec57605e322fb33cf7163284c9b0"
ARCHIVE = Path(__file__).resolve().parent
BIB = "Traverse-Tournage.blend"
MONT = "Mont-V57.blend"


def contenu(f, nom, sha, limite):
    b = f.read(limite + 1)
    if len(b) > limite or hashlib.sha256(b).hexdigest() != sha:
        raise ValueError(f'Empreinte incorrecte pour {nom}')
    return b


def lire(v, nom, sha, limite):
    archive = ARCHIVE.parent if ARCHIVE.name == 'Atlas' else ARCHIVE
    dossier = archive if v == 'V57' else archive.parent / v
    for p in [ARCHIVE / nom, dossier / nom] if v == 'V57' else [dossier / nom]:
        if p.is_file():
            with p.open('rb') as f:
                return contenu(f, nom, sha, limite)
    branches = [BRANCHE, 'main'] if v == 'V57' else ['main', BRANCHE]
    for i in range(3):
        for branche in branches:
            url = f'{BASE}{branche}/Films/Archives/{v}/{nom}'
            try:
                with urllib.request.urlopen(url, timeout=100) as f:
                    return contenu(f, nom, sha, limite)
            except (ValueError, OSError) as erreur:
                derniere = erreur
        if i < 2:
            time.sleep(2 ** i)
    raise OSError(f'Lecture impossible de {v}/{nom} sur les deux branches') from derniere


def scene(nom, fiche, controle):
    empreinte, blocs = fiche
    cible = Path('Tournage' if nom == BIB else 'Atlas/Scenes') / nom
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

    def assembler(sortie=None):
        for i, (h, n) in enumerate(blocs, 1):
            data = lire('V19' if nom == BIB else 'V57', 'Blocs/' + h + '.bin', h, n)
            if len(data) != n:
                raise ValueError(f'Taille incorrecte du bloc {i} de {nom}')
            somme.update(data)
            if sortie is not None:
                sortie.write(data)
            print(f'{nom} · {i}/{len(blocs)}', flush=True)
        if somme.hexdigest() != empreinte:
            raise ValueError(f'Scène incomplète pour {nom}')

    if controle:
        assembler()
    else:
        cible.parent.mkdir(parents=True, exist_ok=True)
        with tempfile.TemporaryDirectory(dir=cible.parent) as tmp:
            copie = Path(tmp) / 'copie.part'
            with copie.open('wb') as sortie:
                assembler(sortie)
            try:
                os.link(copie, cible)
            except FileExistsError:
                raise
            except OSError:
                # Certains SSD exFAT refusent les liens physiques. Ne jamais écraser un fichier.
                import shutil
                with copie.open('rb') as origine, cible.open('xb') as sortie:
                    shutil.copyfileobj(origine, sortie, 1048576)
                h = hashlib.sha256()
                with cible.open('rb') as f:
                    for part in iter(lambda: f.read(1048576), b''):
                        h.update(part)
                if h.hexdigest() != empreinte:
                    raise ValueError(f'Copie sur le disque à vérifier pour {cible}')
    print(f'{cible} vérifié · {empreinte}')


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('--verifier', action='store_true', help='Vérifier sans créer les scènes')
    args = p.parse_args()
    if len(INDEX) != 64:
        p.error('Utiliser le script préparé dans le dossier V57.')
    table = json.loads(lire('V57', 'index.json', INDEX, 1048576))
    for nom in [BIB, MONT]:
        scene(nom, table[nom], args.verifier)


if __name__ == '__main__':
    main()


