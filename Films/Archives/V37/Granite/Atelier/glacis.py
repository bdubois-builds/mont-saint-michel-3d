"""Identifier les faces du relief au premier plan de la verrière sud, dans le repère de l’image 150."""
import sys,bpy,numpy as np
from mathutils.bvhtree import BVHTree
from mathutils import Vector
from math import tan,radians,acos,degrees
from pathlib import Path
from resultats import ecrire,ouvrir
from prises import cadre
bpy.ops.wm.open_mainfile(filepath=str(Path(sys.argv[1]).resolve()),load_ui=False,use_scripts=False)
s=bpy.context.scene;s.frame_set(398)
g=bpy.context.evaluated_depsgraph_get()
q=cadre(150)
z=1920/tan(radians(q['champ']/2))
B=np.array(q['base'])
axe=Vector(q['oeil'])
obj={}
for nom in list(ouvrir('contacts'))+['Abbatiale','Châtelet et logis','Merveille']:
    o=s.objects[nom].evaluated_get(g)
    a=BVHTree.FromObject(o,g)
    assert o.matrix_world.is_identity
    obj[nom]=a,o
def lancer(i,j):
    direction=Vector(B.T@np.array([i+.5-1920,1080-j-.5,z])).normalized()
    dist=1.e5;vue=None
    for nom,(a,o)in obj.items():
        p,n,h,v=a.ray_cast(axe,direction)
        if v==None or v>=dist:continue
        dist=v
        t=o.data.polygons[h]
        vue=dict(objet=nom,indice=h,shader=o.material_slots[t.material_index].material.name,
            point=list(p),normale=list(n),inclinaison_deg=round(degrees(acos(max(-1.,min(1.,n.z)))),2),
            distance=round(v,4),z=round(p.z,4))
    return vue
def voir(x,y):
    v=lancer(x,y)
    if v is None:raise ValueError((x,y))
    print(x,y,v['objet'],v['indice'],v['inclinaison_deg'],v['distance'],v['shader'])
    return v
mesures={str(x)+','+str(y):voir(x,y) for x,y in [(2690,990),(2690,1060),(2690,1180),(2690,1290),(2690,1320),(2690,1440),(2470,1160),(2950,1160)]}
ecrire('glacis',dict(image=150,repere='x,y depuis le coin supérieur gauche de la vue UHD',points=mesures))
