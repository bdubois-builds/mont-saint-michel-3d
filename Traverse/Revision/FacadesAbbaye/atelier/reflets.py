"""Mesurer les tons des vitrages par lancer de rayons dans les deux pans du mur nord."""
from pathlib import Path
import sys

import bpy
import numpy as np
from mathutils import Quaternion, Vector
from mathutils.bvhtree import BVHTree
from PIL import Image

from album import R, D, bilan, enregistrer, lire, sha
from mer import EST, OUEST

VITRES = {'Cloître • reflets des vitrages côté mer', 'Hôtes • petits plombs en losange'}


def pan(fichier, ajout):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    with bpy.data.libraries.load(str(fichier)) as (a,b):
        b.objects = [EST,OUEST] + ajout
    points, faces, verre = [], [], []
    for o in b.objects:
        assert o and not o.modifiers
        base = len(points)
        points.extend(o.matrix_world @ v.co for v in o.data.vertices)
        for p in o.data.polygons:
            faces.append(tuple(i + base for i in p.vertices))
            verre.append(o.material_slots[p.material_index].material.name in VITRES)
    return BVHTree.FromPolygons(points,faces), verre


def echantillon(arbre, verre, dossier, nom):
    """Pixel central des rayons en perspective. Les prises ont un capteur horizontal de 36 mm."""
    f = R / dossier / (nom + '.png')
    md = lire(f.with_suffix('.json'))
    assert md['decalage'] == [0,0] and md['projection']=='PERSP'
    w,h = md['taille']
    q = Quaternion(md['rotation'])
    oeil = Vector(md['position'])
    dx = q @ Vector((36/w,0,0))
    dy = q @ Vector((0,-36/w,0))
    axe = q @ Vector((0,0,-md['focale']))
    vitre = np.zeros((h,w),bool)
    cols = [dx*(x+(1-w)/2) for x in range(w)]
    for y in range(h):
        ligne = axe + dy*(y+(1-h)/2)
        for x,increment in enumerate(cols):
            i = arbre.ray_cast(oeil, ligne+increment)[2]
            if i is not None and verre[i]:
                vitre[y,x] = True
    # Enlever une couronne de 1 px. Au bord des meneaux un pixel peut
    # contenir simultanément du verre, de la pierre et l'ombre du châssis.
    centre = np.lib.stride_tricks.sliding_window_view(vitre,(3,3)).all(axis=(-2,-1))
    with Image.open(f) as im:
        assert im.size == (w,h) and im.mode == 'RGB'
        rgb = np.asarray(im)[1:-1,1:-1][centre]
    gris = rgb @ np.array((.2126,.7152,.0722))
    assert gris.size > 100
    etat = dict(sha256=sha(f),pixels=int(gris.size),
                luma_mediane_p99_max=np.round([*np.quantile(gris,[.5,.99]),gris.max()],1).tolist(),
                quasi_blancs=int(np.all(rgb>=248,axis=1).sum()),
                canaux_satures=int((rgb==255).sum()))
    print(dossier,nom,etat['pixels'],etat['luma_mediane_p99_max'],etat['quasi_blancs'],flush=True)
    return etat


def verifier(base, modele):
    op=lire(D/'operations.json')
    assert sha(base)==op['empreinte'] and sha(modele)==op['sha256']
    essai=lire(D/'soleil.json')
    assert essai['scene']==op['sha256']
    etudes={k:{} for k in essai['vues']}
    for fichier, ajout, dossiers in [
            (base,[],['avant']),
            (modele,[o['nom'] for bloc in op['mer'].values() for o in bloc['ouvrages']],['apres','soleil'])]:
        arbre, verre = pan(fichier,ajout)
        for dossier in dossiers:
            for nom,sortie in etudes.items():
                sortie[dossier]=echantillon(arbre,verre,dossier,nom)
    enregistrer(D/'reflets.json',etudes)
    complement={}
    for nom in [*['orbite/%02d'%i for i in range(16)], *['soleil/'+k for k in etudes]]:
        complement[nom] = bilan(R/(nom+'.png'),lire(R/(nom+'.json'))['taille'])
    enregistrer(D/'vues-complementaires.json',complement)


if __name__ == '__main__':
    verifier(*(Path(s).resolve() for s in sys.argv[1:]))
