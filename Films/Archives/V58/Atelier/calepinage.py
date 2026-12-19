"""Optionnel. Déduire les coupes des joints de la rive à partir du modèle (Shapely 2.1.2).
Le tracé fourni dans decoupes.json permet de monter les pièces sans installer Shapely.
"""
import json
from pathlib import Path
import numpy as np
from shapely import Polygon,union_all,get_parts
from shapely.geometry.polygon import orient

def tracer(dalles,rive):
    # Fermer les joints entre dalles pour isoler les réserves plus larges.
    pierres={k:Polygon(np.asarray(v)[:,:2]).buffer(0) for k,v in (dalles|rive).items()}
    union=union_all([x.buffer(.022,join_style='mitre')for x in pierres.values()])
    resultat=[]
    for bande in get_parts(union):
        for trou in bande.interiors:
            p=Polygon(trou).buffer(.013,join_style='mitre').simplify(.003)
            if p.area<.009 or not -55.8 < p.centroid.y < -42.4:continue
            p=p.difference(union_all([t.buffer(.007,join_style='mitre')for t in pierres.values() if t.distance(p)<.007])).simplify(.0005)
            proches=[k for k,t in pierres.items()if p.distance(t)<.03]
            if not set(proches)&set(rive):continue
            assert min(p.distance(t)for t in pierres.values())>.005
            # Caler la hauteur sur les schistes du passage, avec un retrait de 2 mm.
            # Le bord extérieur suit la rive sans franchir le fil d’eau.
            z=np.array([v for k in proches if k in dalles for v in dalles[k]])
            plan=np.linalg.lstsq(np.column_stack((z[:,:2],np.ones(len(z)))),z[:,2],rcond=None)[0]
            contour=np.asarray(orient(p,1).exterior.coords)[:-1,:2]
            pts=np.column_stack((contour,contour@plan[:2]+plan[2]-.002))
            assert np.linalg.norm(plan[:2])<.095 and len(pts)>=3 and p.is_valid
            resultat.append(dict(assise=[int(k)for k in proches if k in dalles],coupe=np.round(pts,6).tolist()))
    return sorted(resultat,key=lambda a:a['coupe'][0][1])
def dessus(me):
    d={}
    for f in me.polygons:
        c=f.center
        if f.normal.z>.7 and 126<c.x<137 and -56<c.y<-40 and 15<c.z<18:
            d[str(f.index)]=[[round(float(a),6)for a in me.vertices[k].co]for k in f.vertices]
    return d
if __name__=='__main__':
    import bpy
    bpy.ops.wm.open_mainfile(filepath=str(Path('Accords/Scenes/Mont-V58.blend').resolve()),load_ui=False,use_scripts=False)
    s=bpy.context.scene
    s.frame_set(398)
    a,b=[dessus(s.objects[nom].data) for nom in ('V25 • Dalles de schiste • Est • arêtes','V25 • Rive • fil d’eau • arêtes.001')]
    with open('decoupes.json','x')as f:json.dump(tracer(a,b),f,indent=1)

