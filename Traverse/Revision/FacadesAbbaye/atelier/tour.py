"""Créer Tour-360.html, un document autonome à partir des PNG Cycles et des poses."""
import base64
import json
import math
import re
from pathlib import Path
from PIL import Image

ICI = Path(__file__).resolve().parent
R = ICI.parent
ESSAIS = ('35-Chevaliers', '37-Galerie', '40-Massif', '41-Lancettes')


def lire(f):
    return json.loads(f.read_text(encoding='utf-8'))


def image(dossier, nom):
    f = R / dossier / (nom + '.png')
    meta = lire(f.with_suffix('.json'))
    with Image.open(f) as im:
        if im.format != 'PNG' or list(im.size) != meta['taille'] or im.mode != 'RGB':
            raise ValueError(f'Format ou dimensions inattendus dans {f}')
        im.verify()
    src = 'data:image/png;base64,' + base64.b64encode(f.read_bytes()).decode('ascii')
    return dict(src=src, meta=meta)


def orbite():
    vues = [image('orbite', f'{i:02d}') for i in range(16)]
    for i, v in enumerate(vues):
        m = v['meta']
        angle = math.tau*i/16
        position = (155*math.sin(angle), 155*math.cos(angle), 126)
        if math.dist(position, m['position']) > .01:
            raise ValueError(f'Veuillez vérifier la position de la caméra {i:02d}.')
        if m['projection'] != 'PERSP' or abs(m['focale'] - 18/math.tan(math.radians(51/2))) > .01:
            raise ValueError(f'Champ de vision différent de 51° pour la caméra {i:02d}.')
        if m['taille'] != vues[0]['meta']['taille']:
            raise ValueError('Les dimensions des vues du tour varient.')
    return vues


def essais():
    serie = []
    for nom in ESSAIS:
        normal = image('apres', nom)
        soleil = image('soleil', nom)
        a, b = normal['meta'], soleil['meta']
        if a['projection'] != b['projection']:
            raise ValueError(f'Projection incompatible pour {nom}')
        for cle in ('position', 'decalage', 'focale', 'exposition'):
            valeurs = [(a[cle], b[cle])] if isinstance(a[cle], (int, float)) else zip(a[cle], b[cle])
            if not all(math.isclose(u, v, abs_tol=2.e-5) for u, v in valeurs):
                raise ValueError(f'Veuillez vérifier {cle} pour {nom}')
        produit = sum(u*v for u, v in zip(a['rotation'], b['rotation']))
        if not math.isclose(abs(produit), 1., abs_tol=1.e-5):
            raise ValueError(f'Orientation différente pour {nom}')
        w, h = a['taille']
        x, y = b['taille']
        # L'arrondi en pixels peut différer d'un format à l'autre.
        if abs(w*y - h*x) > max(w, h, x, y) * 1.1:
            raise ValueError(f'Rapport largeur / hauteur différent pour {nom}')
        if soleil['src'] == normal['src']:
            raise ValueError(f'Les deux éclairages sont identiques pour {nom}')
        serie.append(dict(numero=nom[:2], normal=normal, soleil=soleil))
    return serie


def generer():
    op = lire(R / 'mesures/operations.json')
    if not re.fullmatch('[a-fA-F0-9]{64}', op['sha256']):
        raise ValueError('Vérifier l’empreinte de la scène.')
    fiche = R / 'mesures/soleil.json'
    if fiche.exists() and lire(fiche)['scene'] != op['sha256']:
        raise ValueError('L’essai de lumière est issu d’une autre scène.')
    contenu = dict(orbite=orbite(), essais=essais(), source=op['fichier'], empreinte=op['sha256'])
    code = (ICI / 'tour.html').read_text(encoding='utf-8')
    if code.count('__VUES__') != 1:
        raise ValueError('Emplacement des vues absent ou dupliqué.')
    data = json.dumps(contenu, ensure_ascii=False, separators=(',', ':'), allow_nan=False)
    sortie = R / 'Tour-360.html'
    sortie.write_text(code.replace('__VUES__', data.replace('<', r'\u003c')), encoding='utf-8')
    print(f'{sortie} · {sortie.stat().st_size:,} octets · 16 angles et 4 paires')


if __name__ == '__main__':
    generer()
