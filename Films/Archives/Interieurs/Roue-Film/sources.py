"""Contrôle des intersections entre les panneaux lumineux et les objets de la salle."""
import bpy,math
from mathutils import Vector as V
from pathlib import Path
from collections import Counter
def sources(scene):
    dg=bpy.context.evaluated_depsgraph_get()
    nab=0
    for o in scene.objects:
        if o.type!='LIGHT' or o.data.type!='AREA':continue
        nab+=1
        data=o.data;d=data.size/2;h=data.size_y/2 if data.shape=='RECTANGLE' else d
        retour=Counter()
        M=o.matrix_world
        for k in range(2):
            for i in range(81):
                f=(i/40-1)*.9999
                r=math.sqrt(1-f*f) if data.shape=='DISK' else 1.
                a=V((d*f,-h*r,0)) if not k else V((-d*r,h*f,0))
                b=V((d*f,h*r,0)) if not k else V((d*r,h*f,0))
                p=M@a;q=M@b
                ok,pos,_,_,obj,_=scene.ray_cast(dg,p,q-p,distance=(q-p).length)
                if ok:retour[obj.name]+=1
        assert not retour,(o.name,retour)
        print(o.name,'• aucun croisement détecté')
    print('Surfaces contrôlées',nab)
if __name__=='__main__':
    bpy.ops.wm.open_mainfile(filepath=str(Path('Roue-15s.blend').resolve()),use_scripts=False)
    s=bpy.data.scenes['Roue • Parcours 15 s'];bpy.context.window.scene=s;s.frame_set(1)
    sources(s)
