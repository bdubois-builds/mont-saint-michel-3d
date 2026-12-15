"""Générer le comparateur autonome de la terrasse et de la Merveille."""
from base64 import b64encode
import hashlib
import json
import math
from pathlib import Path
import re
import sys

import numpy as np
from PIL import Image

R = Path(__file__).resolve().parents[1]
S = R / 'atelier'
D = R / 'mesures'
NUMEROS = (4, 5, 6, 27, 31, 35, 36, 37, 38, 39, 40, 41)


def lire(f):
    return json.loads(f.read_text(encoding='utf-8'))


def enregistrer(f, donnees):
    f.write_text(json.dumps(donnees, indent=2, ensure_ascii=False) + '\n', encoding='utf-8')


def sha(f):
    with f.open('rb') as flux:
        return hashlib.file_digest(flux, 'sha256').hexdigest()


def url(f):
    mime = 'jpeg' if f.suffix.lower() == '.jpg' else 'png'
    return f'data:image/{mime};base64,' + b64encode(f.read_bytes()).decode('ascii')


def egal(a, b):
    """Tolérer les arrondis flottants des paramètres de la caméra."""
    if isinstance(a, dict):
        return (isinstance(b, dict) and a.keys() == b.keys()
                and all(egal(v, b[k]) for k, v in a.items()))
    if isinstance(a, list):
        return (isinstance(b, list) and len(a) == len(b)
                and all(egal(v, w) for v, w in zip(a, b)))
    if isinstance(a, float) and isinstance(b, (int, float)):
        return math.isclose(a, b, abs_tol=.00001)
    return a == b


def bilan(f, taille):
    with Image.open(f) as im:
        if im.format != 'PNG' or im.mode != 'RGB' or list(im.size) != taille:
            raise ValueError(f'PNG RVB de taille {taille} attendu pour {f}')
        v = np.asarray(im)
        k = v @ np.array([.2126, .7152, .0722])
        rose = int(((v[:, :, 0] > 208) & (v[:, :, 2] > 208) & (v[:, :, 1] < 62)).sum())
        ecart = float(k.std())
        if rose or ecart <= 4:
            raise ValueError(f'Contrôler {f} ({rose} pixels magenta, écart type {ecart:.2f})')
        return dict(sha256=sha(f), magenta=rose,
                    luminance_moyenne=round(float(k.mean()), 2), ecart_type=round(ecart, 2),
                    pixels_tres_clairs=int(np.all(v >= 248, axis=2).sum()))


def programme():
    """Le PDF et le comparateur utilisent les numéros des caméras, non contigus."""
    poses = sorted(lire(S / 'prises.json').items())
    notes = (S / 'legendes.txt').read_text(encoding='utf-8').splitlines()
    if len(notes) != len(poses) or tuple(int(k.split('-')[0]) for k, _ in poses) != NUMEROS:
        raise ValueError('Vérifier les numéros de prises et les douze lignes de légende.')
    for numero, (cle, pose), note in zip(NUMEROS, poses, notes):
        lieu, titre, notice = [champ.strip() for champ in note.split('|')]
        if not all((lieu, titre, notice, pose['photo'])):
            raise ValueError(f'Légende ou photographie manquante pour {cle}')
        yield dict(id=numero, cle=cle, lieu=lieu, titre=titre, notice=notice, photo=pose['photo'])


def controles(vues, verifier_originaux=True):
    """Charger les paires et écrire le même bilan par image que dans Accords."""
    controle = {}
    poses = lire(S / 'prises.json')
    # Les nouveaux cadrages sont recalculés. Un éventuel relevé des témoins
    # de cette série permet aussi de comparer leurs empreintes PNG.
    temoins = {}
    if verifier_originaux and (D / 'provenance.json').is_file():
        provenance = lire(D / 'provenance.json')
        if provenance['base'] != lire(D / 'operations.json')['empreinte']:
            raise ValueError('Le relevé des témoins correspond à une autre révision.')
        temoins = provenance.get('rendus', {})
    for v in vues:
        k = v['cle']
        meta = v['meta'] = lire(R / 'avant' / (k + '.json'))
        # Une paire issue d'une ancienne série pourrait être cohérente en elle-même.
        # Comparer aussi le cadrage à la version actuelle de prises.json.
        pose = poses[k]
        if 'position' in meta and 'rotation' in meta:
            w, x, y, z = meta['rotation']
            regard = np.array([-2*(x*z+w*y), -2*(y*z-w*x), 2*(x*x+y*y)-1])
            cible = np.subtract(pose['target'], pose['eye'])
            direction = cible / np.linalg.norm(cible)
            if not (egal(meta['position'], pose['eye'])
                    and np.allclose(regard, direction, atol=2e-5)
                    and egal(meta['focale'], 18 / math.tan(math.radians(pose['fov']/2)))
                    and egal(meta['exposition'], pose['expo'])):
                raise ValueError(f'Le cadrage de {k} ne correspond plus à prises.json.')
        paire = controle[k] = {}
        for etat in ('avant', 'apres'):
            f = R / etat / (k + '.png')
            if not egal(meta, lire(f.with_suffix('.json'))):
                raise ValueError(f'Les réglages diffèrent entre les deux rendus de {k}')
            paire[etat] = bilan(f, meta['taille'])
            v[etat] = url(f)
        if k in temoins and paire['avant']['sha256'] != temoins[k]['apres']:
            raise ValueError(f'Le témoin de {k} diffère de celui du relevé.')
        if paire['avant']['sha256'] == paire['apres']['sha256']:
            print('Image inchangée', k)
    if len(controle) != len(NUMEROS):
        raise ValueError('Douze paires distinctes sont requises.')
    enregistrer(D / 'rendus.json', controle)


def livrer(vues, sortie):
    catalogue = lire(D / 'photos.json')
    op = lire(D / 'operations.json')
    revisions = {etat: op[champ] for etat, champ in [('avant', 'empreinte'), ('apres', 'sha256')]}
    if not all(re.fullmatch('[a-fA-F0-9]{64}', h) for h in revisions.values()):
        raise ValueError('Empreinte SHA-256 invalide dans operations.json')
    refs = {}
    for k in sorted({v['photo'] for v in vues}):
        a = catalogue[k]
        f = R / 'photos' / (k + '.jpg')
        if sha(f) != a['sha256']:
            raise ValueError(f'La photo {k} diffère du fichier crédité.')
        refs[k] = dict(a, url=url(f))
    data = json.dumps(dict(vues=vues, photos=refs, revisions=revisions),
                      ensure_ascii=False, separators=(',', ':'), allow_nan=False)
    code = (S / 'album.html').read_text(encoding='utf-8')
    if code.count('__DONNEES__') != 1:
        raise ValueError('Emplacement des données introuvable ou dupliqué.')
    sortie.write_text(code.replace('__DONNEES__', data.replace('<', r'\u003c')), encoding='utf-8')
    print(sortie, sortie.stat().st_size)


if __name__ == '__main__':
    vues = list(programme())
    controles(vues, '--recalcul' not in sys.argv)
    livrer(vues, R / 'Comparer.html')
