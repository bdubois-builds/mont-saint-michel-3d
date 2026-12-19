"""Atlas autonome des voies et des murets du Mont. Exécuter avec Python et Pillow."""
import argparse
import base64
import hashlib
import io
import json
import math
from pathlib import Path
import re

from PIL import Image, ImageOps

ICI = Path(__file__).resolve().parent
WEB = 'https://raw.githubusercontent.com/bdubois-builds/mont-saint-michel-3d/main/Films/Archives/V62/'


def lire(p):
    return json.loads(p.read_text(encoding='utf-8-sig'))


def json_html(obj):
    return json.dumps(obj, ensure_ascii=False, separators=(',', ':'), allow_nan=False).replace('<', r'\u003c')


def xy(point):
    x, y = point[:2]
    return [round(float(x), 3), round(float(y), 3)]


def tracer(lignes):
    return ''.join('M' + ' '.join(f'{x:.2f},{y:.2f}' for x, y in map(xy, points))
                   for points in lignes if len(points) > 1)


def comparer(avant, apres):
    etats = []
    for jeu in (avant, apres):
        index = {q['id']: q for q in jeu['voies']}
        if len(index) != len(jeu['voies']):
            raise ValueError('Deux tronçons de même identifiant')
        etats.append(index)
    a, b = etats
    if not b or set(a) != set(b):
        raise ValueError('Les inventaires du réseau ne correspondent pas')
    tableau = []
    for cle in b:
        v = b[cle]
        fiche = {k: v[k] for k in ('id', 'nom', 'type', 'largeur', 'longueur')}
        fiche['surface'] = v.get('surface', '')
        for dest, voie in (('avant', a[cle]), ('apres', v)):
            if len(voie['profil']) != voie['stations'] or voie['stations'] < 2 or len(voie['xyz']) < 2:
                raise ValueError('Profil incompatible pour '+cle)
            for g in voie['alertes']:
                if not 0 <= g['debut'] <= g['station'] <= g['fin'] < voie['stations']:
                    raise ValueError(f'Plage d’alerte invalide pour {cle} ({dest})')
            fiche[dest] = {k: voie[k] for k in ('etat', 'profil', 'alertes')}
            fiche[dest]['xy'] = [xy(p) for p in voie['xyz']]
            fiche[dest]['longueur'] = voie['longueur']
        for k in ('xy', 'profil'):
            if fiche['avant'][k] == fiche['apres'][k]:
                del fiche['avant'][k]
        tableau.append(fiche)
    return tableau


def image(p, info, largeur):
    if info.get('sha256') and info['sha256'] != hashlib.sha256(p.read_bytes()).hexdigest():
        raise ValueError('Empreinte différente pour '+str(p))
    with Image.open(p) as im:
        src = ImageOps.exif_transpose(im).convert('RGB')
    w, h = src.size
    src.thumbnail((largeur, largeur), Image.Resampling.LANCZOS)
    flux = io.BytesIO()
    src.save(flux, 'JPEG', optimize=True, quality=87)
    return dict(taille=[w, h], uri='data:image/jpeg;base64,'+base64.b64encode(flux.getvalue()).decode())


def egal(a, b):
    if isinstance(a, (list, tuple)):
        return (isinstance(b, (list, tuple)) and len(a) == len(b)
                and all(egal(x, y) for x, y in zip(a, b)))
    if isinstance(a, (int, float)):
        return isinstance(b, (int, float)) and math.isclose(a, b, abs_tol=.00005)
    return a == b


def galerie(root, largeur):
    vues = []
    for fichier in sorted((root/'Photos').glob('*.jpg')):
        ident = fichier.stem
        info = lire(fichier.with_suffix('.json'))
        if info['id'] != ident or not re.fullmatch('[A-Za-z0-9_-]+', ident):
            raise ValueError(ident)
        q = dict(id=ident, titre=info.get('titre', ident), eye=xy(info['eye']), look=xy(info['look']),
                 apres=image(fichier, info, largeur))
        ref = root/'Comparaisons'/fichier.name
        if ref.exists():
            ancienne = lire(ref.with_suffix('.json'))
            if ancienne['id'] != ident:
                raise ValueError(f'Identifiant avant différent pour {ident}')
            for k in ('eye', 'look', 'mm', 'shift', 'soleil', 'ciel', 'exposition'):
                if (k in info or k in ancienne) and not egal(ancienne.get(k), info.get(k)):
                    raise ValueError(f'Réglage différent pour {ident} ({k})')
            q['avant'] = image(ref, ancienne, largeur)
            if q['avant']['taille'] != q['apres']['taille']:
                raise ValueError('Résolutions différentes pour '+ident)
        vues.append(q)
    return vues


def generer(root, largeur=1024):
    d = root/'Controle'
    a, b = [lire(d/f'reseau-{v}.json') for v in ('avant', 'apres')]
    fond = lire(ICI/'fond.json')
    base = lire(d/'atlas.json')
    mur = lire(d/'traits.json') if (d/'traits.json').exists() else base
    relief = lire(d/'relief.json')['courbes'] if (d/'relief.json').exists() else {}
    data = dict(voies=comparer(a, b), murets=tracer(mur['murets']), toits=fond['toits'],
                courbes={k:tracer(v) for k,v in relief.items()}, interventions=base['interventions'],
                images=galerie(root, largeur), web=WEB, avant=a['bilan'], apres=b['bilan'])
    toits = lire(d/'toitures.json')['hauteurs'] if (d/'toitures.json').exists() else {}
    data['abbaye'] = {n:tracer(v) for n,v in toits.items()}
    data['methode'] = b.get('methode', '')
    for nom,jeu in (('avant',a), ('apres',b)):
        src = d / f'raccords-{nom}.json'
        data[nom]['noeuds'] = []
        if src.exists():
            stations = {v['id']:v['stations'] for v in jeu['voies']}
            carrefours = lire(src)
            data[nom]['topologie'] = carrefours['bilan']
            for q in carrefours['raccords']:
                branche = [[p['id'],p['station']] for p in q['branches']]
                if not branche or any(not 0 <= i < stations[cle] for cle,i in branche):
                    raise ValueError(f'Branche invalide dans {src} à {q["xyz"]}')
                data[nom]['noeuds'].append(dict(xy=xy(q['xyz']), etat=q['etat'], bandes=q['bandes'],
                                                 type=q['type'], branches=branche))
    # Les sondages horizontaux ont leur propre décompte et leur propre calque.
    lat = [d / ('laterales-' + k + '.json') for k in ('avant', 'apres')]
    if all(f.exists() for f in lat):
        routes = {v['id']:v for v in data['voies']}
        for k,src in zip(('avant', 'apres'),lat):
            r = lire(src)
            data[k]['lat'] = r['bilan']
            data['methode_lat'] = r['methode']
            for g in r['groupes']:
                q = routes[g['id']][k]
                item = {n:g[n] for n in ('debut','fin','objet','hauteurs','classe','modes')}
                # Projection au sol des impacts. Plusieurs hauteurs peuvent avoir le même XY.
                item['xy'] = sorted({tuple(xy(c[3])) for c in g['contacts']})
                q.setdefault('contacts', []).append(item)
    page = (ICI/'atlas.html').read_text(encoding='utf-8')
    sortie = root/'Atlas.html'
    sortie.write_text(page.replace('/*atlas-v62*/', json_html(data)), encoding='utf-8')
    print(f"{sortie} · {len(data['voies'])} tronçons · {len(data['interventions'])} interventions · "
          f"{len(data['images'])} vues · {sortie.stat().st_size:,} octets")


if __name__ == '__main__':
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('dossier', type=Path)
    p.add_argument('--largeur', type=int, default=1024, help='Côté long des aperçus intégrés, en pixels')
    args = p.parse_args()
    generer(args.dossier, args.largeur)
