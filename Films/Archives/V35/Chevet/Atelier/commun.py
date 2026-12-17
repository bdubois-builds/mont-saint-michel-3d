from pathlib import Path
import sys,bpy,math,json,csv,os
import numpy as np
from mathutils import Vector as V
from mathutils.bvhtree import BVHTree
from collections import Counter
def coins(o):
    a=np.empty((len(o.data.vertices),3),'f')
    o.data.vertices.foreach_get('co',a.reshape(-1))
    m=np.array(o.matrix_world)
    return a@m[:3,:3].T + m[:3,3]
def triangles(o):
    f=np.empty((len(o.data.loop_triangles),3),'i')
    o.data.loop_triangles.foreach_get('vertices',f.reshape(-1))
    return f
D=Path(__file__).resolve().parents[1];M=Path(os.environ.get('CACHE35',D/'Calcul'))
def ecrire(f,v):f.write_text(json.dumps(v,ensure_ascii=False,indent=1)+'\n')
def ouvrir(path):
    bpy.ops.wm.open_mainfile(filepath=str(Path(path).resolve()),load_ui=False,use_scripts=False)
    bpy.context.preferences.filepaths.save_version=0
    return bpy.context.scene

