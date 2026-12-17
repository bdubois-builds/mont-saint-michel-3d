"""Rechercher d’éventuelles coutures le long des bords libres des neuf supports.
Diagnostic métrique sur le modèle assemblé. L’échantillonnage ponctuel ne garantit pas l’étanchéité.
"""
from pathlib import Path
import bpy,bmesh,sys,json,numpy as np
from resultats import ecrire,ouvrir
from mathutils import Vector
from mathutils.bvhtree import BVHTree
from collections import Counter
p=Path(sys.argv[1]).resolve()
bpy.ops.wm.open_mainfile(filepath=str(p),load_ui=False,use_scripts=False)
s=bpy.context.scene;s.frame_set(398)
dg=bpy.context.evaluated_depsgraph_get()
met=ouvrir('aretes')['details']
noms=list(ouvrir('contacts'))
# Vérifier d’abord si une autre face de la même pièce ou d’une pièce du raccord se trouve sur le bord.
obj={}
for nom in noms+['Abbatiale','Châtelet et logis','Merveille']:
    o=s.objects[nom].evaluated_get(dg)
    arbre=BVHTree.FromObject(o,dg)
    obj[nom]=arbre,o.matrix_world.inverted()
def cible(p,nom,idx):
    arbre,inv=obj[nom]
    q=inv@p
    if any(a[2]!=idx for a in arbre.find_nearest_range(q,.0005)):return 'Même support'
    for k,(arbre,inv) in obj.items():
        if k==nom:continue
        x=arbre.find_nearest(inv@p,.0005)
        if x[0]!=None:return 'Pinacle' if k.startswith('Pinacle')else k
    return 'Libre'
bilan={};reste=[]
for nom in met:
    o=s.objects[nom].evaluated_get(dg)
    me=o.data
    faces={}
    for f in me.polygons:
        for e in f.edge_keys:faces.setdefault(e,[]).append(f.index)
    compteur=Counter();bords=[];libres=[]
    for e,fi in faces.items():
        if len(fi)!=1:continue
        u,v=[o.matrix_world@me.vertices[i].co for i in e]
        bords.append((u-v).length)
        recouvrement=[]
        for j in range(1,6):
            t=u.lerp(v,j/6)
            k=cible(t,nom,fi[0])
            recouvrement.append(k)
            compteur[k]+=1
        if 'Libre'in recouvrement:
            libres.append([list(u),list(v),recouvrement])
            reste.append((nom,u,v))
    assert len(bords)==met[nom]['aretes']
    bilan[nom]=dict(bords=len(bords),echantillons=dict(compteur),longueur=round(sum(bords),5),partiellement_libres=libres)
    print(nom,len(libres),compteur)
ecrire('bords',dict(tolerance_m=.0005,points_par_arete=5,supports=bilan))
print(len(reste),'arêtes à examiner')
