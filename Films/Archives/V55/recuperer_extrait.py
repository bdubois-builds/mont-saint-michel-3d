"""Télécharge l’extrait Blender dans le dossier courant et vérifie sa somme SHA-256."""
from pathlib import Path
import hashlib
import os
import tempfile
import urllib.request

NOM = 'Poulain-V55.blend'
H = '3e18b41f8e3308bab4810d05877f2a64073ccd4ae7a3d47b3fddca14cb3fc8a2'
N = 71092219
URL = 'https://raw.githubusercontent.com/bdubois-builds/mont-saint-michel-3d/'


def traiter(source, sortie=None):
    h = hashlib.sha256()
    taille = 0
    for bloc in iter(lambda: source.read(1024 * 1024), b''):
        taille += len(bloc)
        if taille > N:
            raise ValueError('Fichier trop grand')
        h.update(bloc)
        if sortie is not None:
            sortie.write(bloc)
    if taille != N or h.hexdigest() != H:
        raise ValueError('Fichier différent de celui validé pour V55')


def recuperer():
    cible = Path(NOM)
    if cible.exists():
        with cible.open('rb') as f:
            traiter(f)
        return
    with tempfile.TemporaryDirectory(dir='.') as racine:
        copie = Path(racine) / 'scène.part'
        for branche in ('etude/infirmeries-v55', 'main'):
            url = URL + branche + '/Films/Archives/V55/' + NOM
            try:
                with urllib.request.urlopen(url, timeout=180) as f, copie.open('wb') as o:
                    traiter(f, o)
                break
            except (OSError, ValueError):
                if branche == 'main':
                    raise
        try:
            os.link(copie, cible)
        except FileExistsError:
            raise
        except OSError:
            with copie.open('rb') as f, cible.open('xb') as o:
                traiter(f, o)
        with cible.open('rb') as f:
            traiter(f)


if __name__ == '__main__':
    recuperer()
    print(NOM, 'vérifié', H)
