"""Carnet autonome des passages du Mont.

    python3 Bureau/visite.py Livre
    python3 Bureau/visite.py Livre --en-ligne https://.../V61/

Les aperçus, plans et profils restent dans Visite.html. Le tirage pleine
définition s'ouvre depuis Photos/ ou à l'adresse passée en option.
"""
import argparse
import base64
import hashlib
from io import BytesIO
import json
import math
from pathlib import Path
import re
from urllib.parse import urlsplit

from PIL import Image, ImageOps

HERE = Path(__file__).resolve().parent
LIEUX = {
    'MH': 'Maison haute',
    'OF': 'Cour du cellier',
    'CO': 'Ruelle du Cimetière',
    'SP': 'Saint-Pierre',
    'TI': 'Logis Tiphaine',
}
SERIES = {
    'MH': ['CO5','CO1','CO2','MH1','MH2','MH3'],
    'OF': ['CO3','OF1','OF2','OF3'],
    'CO': ['CO4'],
    'SP': ['SP1','FA3'],
    'TI': ['TI1','TI2'],
}
GITHUB = 'https://raw.githubusercontent.com/bdubois-builds/mont-saint-michel-3d/main/Films/Archives/V61/'


def lire(p):
    return json.loads(p.read_text(encoding='utf-8-sig'))


def compact(data):
    return json.dumps(data, ensure_ascii=False, allow_nan=False, separators=(',', ':'))


def fond(v59):
    """Extraire les pans et les axes du modèle en XY, sans les inverser."""
    toits, voies, rue, degres = [], [], [], []
    def trace(dst, points, fermer=False):
        s = []
        for x, y, *_ in points:
            p = f'{x:.2f},{y:.2f}'
            if not s or s[-1] != p:
                s.append(p)
        if len(s) > 1:
            dst.append('M'+' '.join(s)+('Z' if fermer else ''))

    p, v = v59/'Controle/pans.json', v59/'Atelier/voies-axes.json'
    for obj in lire(p).values():
        if obj['type'] in ('maison', 'annexe'):
            for f in obj['faces']:
                if f[2] > .4 and f[3] > .05:
                    trace(toits, f[4], True)
    axes = lire(v)
    for seg in axes['voies']:
        if seg['id'].startswith('w'):
            ensemble = rue if seg['nom']=='Grande Rue' else degres if seg['type']=='steps' else voies
            trace(ensemble, seg['xyz'])
    return dict(source={f.name:hashlib.sha256(f.read_bytes()).hexdigest() for f in (p,v)},
                droits=axes['licence'], toits=''.join(toits), voies=''.join(voies),
                degres=''.join(degres), rue=''.join(rue))


def coord(point):
    p = [float(x) for x in point]
    if len(p) != 3 or not all(map(math.isfinite, p)):
        raise ValueError(f'Coordonnées invalides {point}')
    return p


def parcours(root):
    routes = []
    rapport = root/'Controle/etude.json'
    etude = lire(rapport) if rapport.is_file() else {}
    pieces = {'CO1':'maison', 'CO3':'office', 'CO5':'maison'}
    for t in lire(root/'Controle/trajets.json'):
        pts = []
        for p in map(coord, t['points']):
            if not pts or pts[-1] != p:
                pts.append(p)
        if len(pts) < 2:
            raise ValueError(f"Tracé vide {t['id']}")
        cle = t['id']
        route = dict(id=cle, points=pts, largeur=t.get('largeur'), hauteur=t.get('hauteur'))
        if cle in pieces:
            bloc = etude.get(pieces[cle], {})
            annexe = bloc.get('details') or bloc
            if annexe.get('contour'):
                route['contour'] = [coord([x,y,0])[:2] for x,y,*_ in annexe['contour']]
            borne = annexe.get('seuil')
            if borne:
                route['seuil'] = coord(borne)
        if cle == 'CO5':
            acces = etude.get('portillon', {})
            porte = (acces.get('details') or acces).get('seuil')
            if porte:
                route['portillon'] = coord(porte)
        routes.append(route)
    return routes


AVANT = {i:i for i in 'CO1 CO2 CO3 CO4 SP1 FA3 TI1 TI2'.split()}


def apercu(photo, info, qualite):
    if info.get('sha256') and info['sha256'] != hashlib.sha256(photo.read_bytes()).hexdigest():
        raise ValueError(f'Empreinte de vue différente {info["id"]}')
    with Image.open(photo) as src:
        img = ImageOps.exif_transpose(src).convert('RGB')
    largeur, hauteur = img.size
    if img.width > 1152:
        img = img.resize((1152, round(1152 * hauteur / largeur)), Image.Resampling.LANCZOS)
    buf = BytesIO()
    img.save(buf, format='JPEG', optimize=True, quality=qualite)
    return dict(id=info['id'], w=largeur, h=hauteur,
                jpg='data:image/jpeg;base64,'+base64.b64encode(buf.getvalue()).decode('ascii'))


def comparaison(root, info, photo, qualite):
    ident = AVANT.get(info['id'])
    if not ident:
        return None
    chemin = root/'Comparaisons'/(ident+'.jpg')
    avant = lire(chemin.with_suffix('.json'))
    # L'exposition réellement appliquée est déterminante, le paramètre ev est relatif.
    for cle in ('eye', 'look', 'mm', 'shift', 'ciel', 'soleil', 'exposition'):
        a,b = avant[cle],info[cle]
        if isinstance(a, str):
            egal = a == b
        elif isinstance(a, list):
            egal = len(a) == len(b) and all(math.isclose(u,v,abs_tol=1.e-5) for u,v in zip(a,b))
        else:
            egal = math.isclose(a,b,abs_tol=1.e-5)
        if not egal:
            raise ValueError(f'Comparaison {ident} / {info["id"]} impossible sur {cle}')
    v = apercu(chemin, avant, qualite)
    if avant['id'] != ident or v['w'] * photo['h'] != photo['w'] * v['h']:
        raise ValueError(f'Fichier ou proportions incompatibles pour {ident}')
    return v


def vues(root, qualite):
    resultat = []
    for photo in (root/'Photos').glob('*.jpg'):
        info = lire(photo.with_suffix('.json'))
        ident = info['id']
        code = next((k for k,ids in SERIES.items() if ident in ids), ident[:2])
        if ident != photo.stem or code not in LIEUX or not re.fullmatch('[A-Za-z0-9_-]+', ident):
            raise ValueError(f'Vue inconnue {photo.name} / {ident}')
        cadre = apercu(photo, info, qualite)
        cadre.update(code=code, titre=info['titre'], eye=coord(info['eye']),
                     look=coord(info['look']), mm=float(info['mm']),
                     avant=comparaison(root, info, cadre, qualite))
        resultat.append(cadre)
    if not resultat:
        raise ValueError('Aucun rendu dans Photos/')
    def ordre(q):
        return (list(LIEUX).index(q['code']), SERIES[q['code']].index(q['id']) if q['id'] in SERIES[q['code']] else 99, q['id'])
    return sorted(resultat,key=ordre)


def generer(root, en_ligne=GITHUB, qualite=90):
    if en_ligne and (urlsplit(en_ligne).scheme!='https' or not urlsplit(en_ligne).netloc):
        raise ValueError('Une adresse HTTPS est requise')
    photos = vues(root, qualite)
    routes = parcours(root)
    donnees = dict(photos=photos, routes=routes, lieux=LIEUX, plan=lire(HERE/'fond.json'),
                   web=en_ligne.rstrip('/')+'/' if en_ligne else '')
    page=(HERE/'visite.html').read_text(encoding='utf-8')
    page=page.replace('/*DONNEES*/', compact(donnees).replace('<',r'\u003c'))
    sortie=root/'Visite.html'
    sortie.write_text(page, encoding='utf-8')
    print(f'{sortie} · {len(photos)} vues · {len(routes)} tracés · {sortie.stat().st_size:,} octets')
    return sortie


if __name__ == '__main__':
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('dossier', type=Path)
    p.add_argument('--en-ligne', default=GITHUB, help='Racine HTTPS des fichiers ou chaîne vide')
    p.add_argument('--qualite', type=int, default=90)
    p.add_argument('--fond', type=Path, help='Reconstituer le fond depuis le dossier du livre V59')
    args = p.parse_args()
    if args.fond:
        (HERE/'fond.json').write_text(compact(fond(args.fond)), encoding='utf-8')
    generer(args.dossier, args.en_ligne, args.qualite)
