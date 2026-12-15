"""Contrôle de l’avant-porte, en lecture seule. Python, bpy 4.5 et Numpy.

Arguments : dossier des modèles géographiques, dossier contenant bourg.npz et guide.npz.
Les fenêtres ont été choisies sur les coupes du relevé. Les quantiles décrivent
les points sélectionnés, et ne sont pas des intervalles d’incertitude du modèle.
Le test de hauteur ne concerne que le volume ajouté et les points échantillonnés.
"""
import sys
import bpy  # Rend mathutils disponible.
from mathutils.bvhtree import BVHTree
import avantporte as av
from pathlib import Path
import json
import struct

import numpy as np


class Releve:
    """Lecture des primitives triangulaires du GLB d'origine.

    Le calage fourni par recaler_drones.py s'applique aux positions brutes,
    avant toute transformation des nœuds de la scène Sketchfab.
    """
    def __init__(self, chemin, calage):
        self.chemin = chemin
        self.t = np.asarray(json.loads(calage.read_text(encoding="utf-8"))["raw_to_local"])
        with chemin.open("rb") as fichier:
            magic, version, _, n, nature = struct.unpack("<4sIII4s", fichier.read(20))
            if (magic, version, nature) != (b"glTF", 2, b"JSON"):
                raise ValueError("Le fichier attendu est le GLB Drones-Center d'origine.")
            self.meta = json.loads(fichier.read(n))
            if struct.unpack("<I4s", fichier.read(8))[1] != b"BIN\x00":
                raise ValueError("Le tampon binaire incorporé est absent.")
            self.debut = fichier.tell()

    def tableau(self, indice):
        a = self.meta["accessors"][indice]
        b = self.meta["bufferViews"][a["bufferView"]]
        adresse = self.debut + b.get("byteOffset", 0) + a.get("byteOffset", 0)
        dtype = np.dtype({5126: "<f4", 5125: "<u4", 5123: "<u2"}[a["componentType"]])
        dim = {"VEC3": 3, "VEC2": 2, "SCALAR": 1}[a["type"]]
        pas = b.get("byteStride", dim*dtype.itemsize)
        taille = (a["count"]-1)*pas + dim*dtype.itemsize
        bloc = np.memmap(self.chemin, mode="r", dtype="u1", offset=adresse, shape=(taille,))
        return np.ndarray((a["count"], dim), dtype=dtype, buffer=bloc,
                          strides=(pas, dtype.itemsize))


def reperes(modeles):
    p = Releve(modeles/'Drones-Center.glb',modeles/'recalage_Drones.json')
    arr = []
    for mesh in p.meta['meshes']:
        for m in mesh['primitives']:
            v = p.tableau(m['attributes']['POSITION'])@p.t[:3,:3].T+p.t[:3,3]
            arr.append(v[np.all((v > [44,33,50]) & (v < [53.5,35,58.2]),axis=1)])
    x,y,z = np.unique(np.vstack(arr),axis=0).T
    u = y + .012*(x-49.85)
    def stats(a):
        return {'sommets':len(a),'q10_mediane_q90_m':np.quantile(a,[.1,.5,.9]).round(3).tolist()}
    axe = abs(x-49.85)<.58
    pieds = (51<z)&(z<53)&(u>33.51)&(u<34.52)
    return {
        'nu_rectifie_y': stats(u[(54<z)&(z<57.8)&(34.42<u)&(u<34.54)]),
        'pied_gauche_x': stats(x[pieds&(abs(x-48.18)<.13)]),
        'pied_droit_x': stats(x[pieds&(abs(x-51.52)<.13)]),
        'clef_face_z': stats(z[axe&(34.21<u)&(u<34.51)&(abs(z-53.80)<.13)]),
        'clef_revers_z': stats(z[axe&(33.54<u)&(u<34.21)&(abs(z-55.67)<.15)]),
        'palier_z': stats(z[(33.50<u)&(u<33.95)&(abs(z-56.44)<.12)]),
        'merlons_z': stats(z[(33.96<u)&(u<34.50)&(abs(z-57.93)<.11)]),
    }


def points(dossier):
    b=np.load(dossier/'bourg.npz')
    pas,x0,y0,_,_,dim=b['schema'].tolist()
    dim=int(dim)
    tiles,blocks=b['tiles'],b['blocks']
    grille=[]
    for i in range(round((32.8-y0)/pas),round((35.7-y0)/pas)+1):
        for j in range(round((43-x0)/pas),round((54-x0)/pas)+1):
            tuile=tiles[i//dim,j//dim]
            for couche in (0,1):
                z=(int(blocks[tuile,couche,i%dim,j%dim])&65535)*.001
                if z:
                    grille.append([x0+j*pas,y0+i*pas,z])
    g=np.load(dossier/'guide.npz')['chemin']
    guide=g[np.all((g>[48,33.35,49])&(g<[51,34.7,53]),axis=1)]
    return np.unique(grille,axis=0),np.vstack([guide+[dx,0,0] for dx in (-.30,0,.30)])


def test(points, arbres):
    hauteurs=[]
    alertes=[]
    for p in points:
        dmin=float('inf')
        for nom,tree in arbres:
            _,n,_,dist=tree.ray_cast(p+(0,0,.005),(0,0,1))
            if dist is not None:
                dmin=min(dmin,dist)
                if n.z>=0 or dist < 1.9:
                    alertes.append((nom,p.round(3).tolist(),round(dist,3),round(n.z,2)))
        if np.isfinite(dmin):
            hauteurs.append((dmin,p.tolist()))
    d,p=min(hauteurs,key=lambda dp:dp[0])
    return {'points':len(points),'sous_ouvrage':len(hauteurs),
            'minimum_depuis_sol_plus_5mm':round(d,3),'position_minimum_m':np.round(p,3).tolist(),
            'anomalies':len(alertes),'exemples':alertes[:6]}


def bilan(modeles,dossier):
    # Chaque prisme possède ses propres faces. Tester les volumes séparément
    # détecte aussi une origine intérieure à l’un d’eux, même en cas de reprise.
    arbres=[]
    for nom,g in av.dessin().items():
        for i,k in enumerate(g.debut):
            fin=g.debut[i+1] if i+1<len(g.debut) else len(g.v)
            faces=[[j-k for j in f] for f in g.f if k<=f[0]<fin]
            arbres.append((f'{nom} / {i}',BVHTree.FromPolygons(g.v[k:fin],faces)))
    grille,guide=points(dossier)
    return {'source':'Drones-Center • CMN, calage du projet raw_to_local',
            'fenetres_manuelles':reperes(modeles),
            'grille_bourg':test(grille,arbres),
            'chemin_et_deports_30_cm':test(guide,arbres)}


if __name__=='__main__':
    r=bilan(*map(Path,sys.argv[-2:]))
    print(json.dumps(r,ensure_ascii=False,indent=2))
    if r['grille_bourg']['anomalies'] or r['chemin_et_deports_30_cm']['anomalies']:
        sys.exit(1)
