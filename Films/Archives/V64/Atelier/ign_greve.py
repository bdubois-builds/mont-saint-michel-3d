"""Contre-épreuve locale F13, rive des Fanils.

python3 Atelier/ign_greve.py
    Relit les 830 échos et les cotes de terrain en Python standard.
python Atelier/ign_greve.py --scenes
    Recalcule les cotes avec bpy 4.5, NumPy, Voirie.blend et Retouches.blend.
python Atelier/ign_greve.py --source DALLE.copc.laz
    Vérifie la sélection depuis la dalle IGN avec laspy[lazrs] et les scènes.

Conserve les deux bandes de vol. Une distance verticale sol-terrain ne mesure
ni la précision d'un bord horizontal, ni la continuité des faces adjacentes.
"""
import argparse
import hashlib
import json
import math
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[1]
FICHE = ROOT/'Controle/ign-greve.json'
IGN = dict(
    titre='© IGN, LiDAR HD, mission 25LHDEE, acquisition du 4 mars 2026, édition du 20 novembre 2026',
    licence='Licence Ouverte 2.0',
    conditions='https://www.etalab.gouv.fr/licence-ouverte-open-licence/',
    catalogue='https://www.data.gouv.fr/datasets/nuages-de-points-lidar-hd',
    dalle='LHD_FXX_0367_6847_PTS_LAMB93_IGN69.copc.laz',
    sha256='c5b7a1dc1a8397403d415f4518fcac00af122e8348e6f19ff248a7f48622242b',
    origine_m=[367760,6846810,0],
    reference='X, Y locaux dans RGF93 / Lambert-93 EPSG 2154. Z en NGF-IGN69.',
    usage="Extrait de la dalle IGN et comparaison par le projet Mont-Saint-Michel 3D. Les observations IGN demeurent sous Licence Ouverte 2.0.")
IGN['url']='https://data.geopf.fr/telechargement/download/LiDARHD-NUALID/NUALHD_1-0__LAZ_LAMB93_EE_2026-11-20/'+IGN['dalle']
METHOD=[
    'Échos de classe 2 (sol), sans filtrage des bandes ni des retours multiples. Coordonnées arrondies au centimètre.',
    'Limites ouvertes, en mètres. −43 < X < −16, −121,8 < Y < −110,4, 6,2 < Z < 8,45.',
    'Lancer vertical de 8 m depuis la cote 10 m. Écarter les points qui rencontrent le support de voirie initial.',
    'Conserver les points où la cote du terrain change de plus de 2 cm entre V62 et V64. La V63 reprend le terrain V62.',
    'Comparer en valeur absolue la cote du premier impact sur le terrain à celle du même écho IGN. Même sélection avant et après.',
    'Les statistiques portent uniquement sur la zone modifiée. Ce relevé a guidé la reprise et ne constitue pas une validation indépendante.']

def centile(a, quantile):
    u = (len(a)-1)*quantile
    i = int(u)
    return a[i]+(u-i)*(a[i+1]-a[i])


def bilan(rows):
    out = {'echos':len(rows)}
    for col,key in [(3,'avant'),(4,'apres')]:
        delta = sorted(abs(r[col]-r[2]/100) for r in rows)
        out[key] = {'mediane_m':round(centile(delta,.5),6),
                    'p95_m':round(centile(delta,.95),6)}
    return out


def extraire(dalle):
    import laspy
    import numpy as np
    with dalle.open('rb') as f:
        if hashlib.file_digest(f,'sha256').hexdigest()!=IGN['sha256']:
            raise ValueError('Identité de la dalle IGN à vérifier')
    origine = np.array(IGN['origine_m'],float)
    with laspy.CopcReader.open(str(dalle)) as r:
        p = r.query(bounds=laspy.copc.Bounds(origine+[-46,-124,1],origine+[-11,-105,11]))
        return np.rint(100*(np.column_stack((p.x,p.y,p.z))-origine))[p.classification==2].astype(int)


def relever(terrain, support, xyz_cm):
    import numpy as np
    import greve
    def arbre(obj,haut):
        v = greve.points(obj)
        return greve.arbre(v,greve.triangles(obj,v,haut))
    t = arbre(terrain,False)
    v = arbre(support,True) if support is not None else None
    def coup(bvh,x,y):
        return bvh.ray_cast((x,y,10.),(0.,0.,-1.),8.)[0]
    points=[]
    for x,y,z in np.asarray(xyz_cm,dtype=int):
        if not (-4300<x<-1600 and -12180<y<-11040 and 620<z<845):
            continue
        if v and coup(v,x/100,y/100) is not None:
            continue
        p = coup(t,x/100,y/100)
        if p is None:
            raise ValueError((x,y,z))
        points.append([int(x),int(y),int(z),float(p.z)])
    return sorted(points)


def selection(avant,apres):
    if [p[:3] for p in avant]!=[p[:3] for p in apres]:
        raise ValueError('Les points comparés ne correspondent pas')
    return [p[:3]+[round(p[3],7),round(q[3],7)]
            for p,q in zip(avant,apres) if abs(p[3]-q[3])>.02]


def scenes(xyz):
    import bpy
    import greve
    def ouvrir(f, points,avant):
        bpy.ops.wm.open_mainfile(filepath=str(ROOT/'Village/Scenes'/f),load_ui=False,use_scripts=False)
        if any(x.is_missing for x in bpy.data.libraries):
            raise ValueError('Bibliothèque manquante')
        s=bpy.context.scene
        s.frame_set(1)
        dg=bpy.context.evaluated_depsgraph_get()
        def trouver(nom):
            o, = [o for o in s.objects if o.name.startswith(nom) and not o.hide_render]
            return o.evaluated_get(dg)
        return relever(trouver(greve.TERRE),trouver(greve.VOIES) if avant else None, points)
    v62 = ouvrir('Voirie.blend',xyz,True)
    v64 = ouvrir('Retouches.blend',[p[:3]for p in v62],False)
    return selection(v62,v64)


if __name__=='__main__':
    arg=argparse.ArgumentParser(description=__doc__)
    arg.add_argument('--source',type=Path)
    arg.add_argument('--scenes',action='store_true')
    params=arg.parse_args()
    fiche=json.loads(FICHE.read_text(encoding='utf-8'))
    rows=fiche['points']
    info=bilan(rows)
    if info!=fiche['bilan'] or len(rows)!=830 or fiche['source']!=IGN:
        raise ValueError('Relevé IGN ou statistiques incohérents')
    print(json.dumps(info,ensure_ascii=False),flush=True)
    if params.scenes or params.source:
        sys.path.insert(0,str(ROOT/'Atelier'))
        mesures=scenes(extraire(params.source) if params.source else [p[:3]for p in rows])
        if [p[:3]for p in mesures]!=[p[:3]for p in rows]:
            raise ValueError('Sélection de contrôle différente')
        erreur=max(abs(p[j]-q[j]) for p,q in zip(rows,mesures)for j in (3,4))
        print('Écart maximal des cotes en mètres',erreur)
        if erreur>.0005:
            raise ValueError('Écart supérieur à 0,5 mm sur terrain réouvert')
        print('Contrôle réussi',bilan(mesures))
