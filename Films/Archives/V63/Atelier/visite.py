"""Assemble la visite V63 sans serveur. Python 3.10+, Pillow et ffmpeg facultatif.

Depuis le dossier du livre, lancer python3 Atelier/visite.py . --v62 CHEMIN_VERS_V62
Le plan allégé reste incorporé dans Visite.html pour les régénérations hors ligne.
"""
import argparse
import base64
import io
import json
import math
from pathlib import Path
import re
import shutil
import subprocess

from PIL import Image, ImageOps


ICI = Path(__file__).resolve().parent
WEB = 'https://raw.githubusercontent.com/bdubois-builds/mont-saint-michel-3d/main/Films/Archives/V63/'
MAX = 6_000_000


def lire(p):
    return json.loads(p.read_text(encoding='utf-8-sig'))


def compacter(data):
    return json.dumps(data, separators=(',', ':'), ensure_ascii=False, allow_nan=False).replace('<', r'\u003c')


def ligne(points, seuil=.24):
    """Douglas-Peucker en plan, à la précision utile pour le plan de repérage."""
    if len(points) < 3:
        return points
    garder = {0, len(points)-1}
    attente = [(0, len(points)-1)]
    while attente:
        a,b = attente.pop()
        x,y = points[a][:2]
        dx,dy = points[b][0]-x, points[b][1]-y
        q = dx*dx+dy*dy or 1
        maxi = seuil*seuil
        index = None
        for i in range(a+1,b):
            u,v = points[i][0]-x, points[i][1]-y
            f = max(0,min(1,(u*dx+v*dy)/q))
            r = (u-f*dx)**2+(v-f*dy)**2
            if r>maxi:
                index,maxi = i,r
        if index is not None:
            garder.add(index)
            attente.extend([(a,index),(index,b)])
    return [points[i] for i in sorted(garder)]


def tracer(lignes, seuil=.24):
    def metre(x):
        return f'{x:.1f}'.removesuffix('.0')
    return ''.join('M'+' '.join(metre(x)+','+metre(-y) for x,y,*_ in ligne(l,seuil))
                   for l in lignes if len(l)>1)


def fond(v62, cible):
    if not (v62/'Controle/relief.json').exists():
        if cible.is_file():
            m = re.search(r'<script type="application/json" id="fond">(.*?)</script>',cible.read_text(encoding='utf-8'))
            if m:
                return json.loads(m[1])
        raise FileNotFoundError('Indiquer le dossier de la V62 avec --v62 pour le premier assemblage.')
    niveaux = lire(v62/'Controle/relief.json')['courbes']
    ab = lire(v62/'Controle/toitures.json')['hauteurs']
    toits = lire(v62/'Bureau/fond.json')['toits']
    maisons = []
    for poly in re.findall(r'M([^Z]+)Z',toits):
        xy = [[float(v) for v in p.split(',')] for p in poly.split()]
        aire2 = sum(a*d-b*c for (a,b),(c,d) in zip(xy,xy[1:]+xy[:1]))
        if abs(aire2)>5:
            maisons.append(xy+xy[:1])
    return dict(ile=tracer(niveaux['5'],.48),
                courbes=tracer([l for n,v in niveaux.items() if float(n)%10==0 for l in v],.46),
                abbaye=[tracer(polys,.35) for polys in ab.values()], maisons=tracer(maisons))


def image(src, maximum, qualite):
    with Image.open(src) as im:
        im.draft('RGB',(maximum,maximum*9//16))
        out = ImageOps.exif_transpose(im).convert('RGB')
    out.thumbnail((maximum,maximum), Image.Resampling.LANCZOS)
    buf = io.BytesIO()
    out.save(buf, 'JPEG', quality=qualite, optimize=True)
    return 'data:image/jpeg;base64,'+base64.b64encode(buf.getvalue()).decode('ascii')


def affiche(film, largeur):
    cmd = ['ffmpeg','-loglevel','error','-threads','1','-i',str(film),'-frames:v','1',
           '-vf',f'scale={largeur}:-2','-c:v','mjpeg','-q:v','3','-f','image2pipe','-']
    photo = subprocess.run(cmd, capture_output=True,check=True,timeout=30).stdout
    return image(io.BytesIO(photo), largeur, 82)


def ident(code):
    if not re.fullmatch(r'[\w-]+',code,re.ASCII):
        raise ValueError('Identifiant de fichier invalide '+repr(code))
    return code


def parcours(root):
    d = root/'Controle'
    voies = lire(d/'reseau-apres.json')['voies']
    routes = {v['id']:{'n':v['nom'],'type':v['type'],'m':v['longueur']} for v in voies}
    cam = lire(d/'cameras.json')
    cameras = {q['id']:q for q in cam['plans']}
    fps = cam['fps']
    pas = max(1,round(fps/3))
    plans = []
    visites = set()
    for p in lire(d/'chemins.json')['plans']:
        code = ident(p['id'])
        c = cameras[code]
        poses = c['poses']
        if len(poses)!=c['images'] or not poses:
            raise ValueError(f'{code} • nombre de poses incohérent')
        n = len(poses)
        # Les temps de départ sont gardés à la cadence du film, sans décimation.
        starts = c['axe_poses']
        cuts = [r['id'] for r in p['troncons']]
        if not cuts or len(starts)!=len(cuts) or starts!=sorted(starts) or not 0<=starts[0]<=starts[-1]<n:
            raise ValueError(f'{code} • vérifier les index des tronçons')
        visites.update(cuts)
        points = []
        for j in sorted({*range(0,n,pas),n-1}):
            x,y,z,az,inc = poses[j][:5]
            points.append([round(x,3),round(-y,3),round(z,2),round(az,2)])
        plans.append(dict(id=code,titre=p['titre'],secteur=p['secteur'],depart=p['depart'],arrivee=p['arrivee'],
                          m=round(p['longueur_m'],2),frames=n,axes=list(zip(cuts,starts)),
                          poses=points,trait=tracer([[[r[0],-r[1]] for r in points]],.09)))
    idx = {p['id']:p for p in plans}
    if not plans or len(idx)!=len(plans) or set(idx)!=set(cameras):
        raise ValueError('Les listes de plans et de caméras diffèrent')
    if set(routes)!=visites:
        raise ValueError('Inventaire des tronçons à vérifier '+str(set(routes)^visites))
    observations = lire(d/'observations.json')['observations']
    for o in observations:
        p = idx[o['id']]
        if not 0<=o['t']<=p['frames']/fps+.001:
            raise ValueError('Observation hors film '+o['id'])
        if o.get('photo'):
            ident(o['photo'])
    axes = tracer([v['xyz'] for v in voies if v['type']!='steps'],.10)
    marches = tracer([v['xyz'] for v in voies if v['type']=='steps'],.10)
    return dict(plans=plans,voies=routes,notes=observations,fps=fps,pas=pas,axes=axes,marches=marches,web=WEB)


def generer(root, v62, affiches=True):
    cible = root/'Visite.html'
    donnees = parcours(root)
    carte = fond(v62, cible)
    template = (ICI/'visite.html').read_text(encoding='utf-8')
    template = template.replace('/*fond-v62*/', compacter(carte))
    possibles = [ident(q.stem) for q in sorted((root/'Photos').glob('*.jpg'))]
    attendues = {o['photo'] for o in donnees['notes'] if o.get('photo')}
    if attendues.difference(possibles):
        raise FileNotFoundError('Photos référencées absentes '+str(attendues.difference(possibles)))
    films = {p['id']: p for p in donnees['plans']}
    donnees['cadres'] = {}
    for nom in possibles:
        source = root/'Photos'/(nom+'.json')
        if source.is_file():
            fiche = lire(source)
            if not {'plan','image'} <= fiche.keys():
                continue
            code,frame = fiche['plan'],fiche['image']
            if code not in films or not 1<=frame<=films[code]['frames']:
                raise ValueError('Cadrage hors film pour '+nom)
            t = (frame-1)/donnees['fps']
            if abs(fiche.get('t', t)-t)>1/donnees['fps']:
                raise ValueError('Image et temps incompatibles pour '+nom)
            donnees['cadres'][nom] = dict(id=code, image=frame, t=t,
                                          titre=fiche.get('titre',films[code]['titre']))
    for o in donnees['notes']:
        cadre = donnees['cadres'].get(o.get('photo'))
        if cadre and cadre['id']!=o['id']:
            raise ValueError('La photo liée ne correspond pas au plan '+o['id'])
    if affiches and shutil.which('ffmpeg'):
        for j,p in enumerate(donnees['plans']):
            film = root/'Films'/(p['id']+'.mp4')
            if film.is_file():
                p['affiche'] = affiche(film, 1152 if j==0 else 352)
    for taille in (1260,960,720,520,320,192):
        donnees['photos'] = {key:image(root/'Photos'/(key+'.jpg'),taille,84) for key in possibles}
        html = template.replace('/*visite-v63*/', compacter(donnees)).encode('utf-8')
        if len(html)<MAX:
            break
    else:
        raise ValueError('Réduire la taille des affiches pour respecter les 6 Mo.')
    cible.write_bytes(html)
    print(cible,'•',len(donnees['plans']),'plans •',len(donnees['voies']),'tronçons •',
          len(donnees['notes']),'observations •',len(possibles),'photos •',len(html),'octets')


if __name__=='__main__':
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument('dossier',nargs='?',type=Path,default=ICI.parent)
    ap.add_argument('--v62',type=Path)
    ap.add_argument('--sans-affiches',action='store_true')
    args = ap.parse_args()
    v62 = args.v62 or args.dossier.resolve().parent/'V62'
    if not args.v62 and not v62.is_dir():
        v62 = Path('/workspace/Voirie-V62/Livre')
    generer(args.dossier,v62, not args.sans_affiches)
