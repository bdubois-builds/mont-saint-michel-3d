"""Outils métriques communs au secteur et au master V31."""
import bpy,numpy as np,math,sys,os
from pathlib import Path
from mathutils import Matrix,Vector as V
from mathutils.bvhtree import BVHTree
D=Path(__file__).resolve().parents[1]
E=Path(os.getenv("TRAVAIL",str(D/"Calcul")));E.mkdir(exist_ok=True)
V30=D.parent/'Grande-Rue';J=D/'Etudes'
T=Matrix.Identity(4)
def ouvrir(path):
    bpy.ops.wm.open_mainfile(filepath=str(path),load_ui=False,use_scripts=False)
    bpy.context.preferences.filepaths.save_version=0
    s=bpy.context.scene;s.frame_set(1)
    return s
def save(n):
    bpy.ops.wm.save_as_mainfile(filepath=str(E/(n+'.blend')),compress=True,relative_remap=True,copy=True)
def bounds(o):
    v=[o.matrix_world@V(c) for c in o.bound_box];return np.min(v,axis=0),np.max(v,axis=0)
def near(o,x0,y0,z0,x1,y1,z1):
    a,b=bounds(o)
    return not ((b<[x0,y0,z0]).any() or (a>[x1,y1,z1]).any())
def vertices(o):
    M=np.array(o.matrix_world);me=o.data
    v=np.empty(len(me.vertices)*3,'f');me.vertices.foreach_get('co',v)
    return v.reshape(-1,3)@M[:3,:3].T+M[:3,3]
