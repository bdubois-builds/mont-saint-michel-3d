"""Sondes de circulation devant la porte. Dans Blender 4.5 après murets.appliquer().
Appeler verifier(dossier) avec le dossier des fichiers bourg.npz et guide.npz.
Le test concerne les deux nouvelles maçonneries et la zone indiquée, pas la scène entière.
"""
from pathlib import Path
import numpy as np
import bpy
from mathutils.bvhtree import BVHTree


def verifier(dossier):
    dossier=Path(dossier)
    b=np.load(dossier/'bourg.npz')
    pas,x0,y0,_,_,dim=b['schema'].tolist()
    dim=int(dim)
    tiles,blocks=b['tiles'],b['blocks']
    pts=[]
    for i in range(round((34-y0)/pas),round((36.65-y0)/pas)):
        for j in range(round((47.5-x0)/pas),round((52-x0)/pas)):
            k=tiles[i//dim,j//dim]
            for t in (0,1):
                z=(int(blocks[k,t,i%dim,j%dim])&65535)*.001
                if z:
                    pts.append((x0+j*pas,y0+i*pas,z+.005))
    g=np.load(dossier/'guide.npz')['chemin']
    guide=g[np.all((g>[48,34,49])&(g<[51.4,36.65,53]),axis=1)]
    sondes=np.vstack([guide+[dx,0,.005] for dx in (-.30,0,.30)])
    dg=bpy.context.evaluated_depsgraph_get()
    result={}
    for nom in ['retour sur le palier','parapet du Châtelet']:
        obj=bpy.data.objects['Montée • 06 • '+nom]
        tree=BVHTree.FromObject(obj,dg)
        def detail(points):
            n=sum(tree.ray_cast(p,(0,0,1),20.)[0] is not None for p in points)
            assert n==0,(nom,n)
            return {'positions':len(points),'impacts_verticaux':n,
                    'ecart_minimum_points_m':round(min(tree.find_nearest(p)[3] for p in points),3)}
        result[nom]={'grille':detail(pts),'guide':detail(guide),'avec_deports_de_30_cm':detail(sondes)}
    return result
