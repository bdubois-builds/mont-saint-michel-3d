"""Espace métrique du film, orientations en quaternions Blender wxyz."""
from math import pi,tau,sqrt,hypot,sin,cos
import bpy,sys,csv,os,math,json
from pathlib import Path
from mathutils import Vector as V,Quaternion,Quaternion as Q
from mathutils.bvhtree import BVHTree
import numpy as np
D=Path(__file__).resolve().parents[1];J=D/'Etudes';C=D/'Calcul';B=D/'Scenes'
C.mkdir(exist_ok=True)
X,Y,Z=map(V,np.eye(3))
W=D.parent/'Jardins-de-rue'
master=W/'Scenes/Mont-V32.blend'
src=D.parent/'Grande-Rue/Scenes/Grande-Rue.blend'
def ouvrir(f):
    bpy.ops.wm.open_mainfile(filepath=str(f),load_ui=False,use_scripts=False)
    bpy.context.preferences.filepaths.save_version=0
    return bpy.context.scene
def secteur():
    s=ouvrir(src)
    with bpy.data.libraries.load(str(W/'Scenes/Plantations.blend'),link=False)as (a,b):
        b.collections=[n for n in a.collections if n.startswith('V32 •')]
    assert len(b.collections)==1
    s.collection.children.link(b.collections[0]);s.frame_set(39)
    return s
def tab(n):return json.loads((J/n).read_text())
def note(n,x):(J/n).write_text(json.dumps(x,indent=2,ensure_ascii=False)+'\n')
def sommets(o):
    v=np.empty(len(o.data.vertices)*3,'f')
    o.data.vertices.foreach_get('co',v)
    M=np.array(o.matrix_world)
    return v.reshape(-1,3)@M[:3,:3].T+M[:3,3]
def faces(o):
    v=np.empty(len(o.data.loop_triangles)*3,'i')
    o.data.loop_triangles.foreach_get('vertices',v)
    return v.reshape(-1,3)
vol=tab('Vol.json')
mun='Murets, terrasses et garde-corps'
sol='Versants et grève du Mont'
pave='Pavés et marches • réseau public'
def vise(p,t,l=24,e=.54,dy=0):
    return list(p),list((V(t)-V(p)).to_track_quat('-Z','Y')),l,e,dy
def vol29(i):
    v=vol[i-1]
    return tuple(v[k] for k in ['eye','rotation','lens','expo','shift_y'])
def cadres():
    return [
        vise((70.23,66.91,36.06),(64.54,66.52,37.46),20,.74),
        vise((63.45,64.38,51.7),(67.29,68.61,35.34),21,.42),
        vise((100.0,38.35,47.48),(86.4,34.,28.3),24,.35),
        vise((99.2,27.1,43.18),(90.4,26,27.4),22,.4),
        vise((81.62,65.52,54.6),(73.12,53.62,31.48),23,.45),
        vise((106.68,47.34,22.7),(103.69,46.92,17.87),18,3.14),
        vise((79.56,56.81,36.1),(74.22,52.46,34.01),20,1.89),
        vise((89.9,36.5,35.8),(85.88,35.74,27.22),19,.47),
        vise((104.75,48.54,26.55),(104.73,45.03,24.63),22,1.11),
        vise((112.02,48.53,32.26),(108.1,44.61,23.29),23,.64),
        vise((89.26,38.16,29.55),(86.10,34.31,29.24),19,1.23),
        vise((65.9,65.8,37.98),(63.4,67.3,38.76),19,.82),
        vol29(140),vol29(149)]
def nouvelle(s,c,n,p):
    d=bpy.data.cameras.new(n);o=bpy.data.objects.new(n,d);c.objects.link(o)
    o.rotation_mode='QUATERNION'
    o.location,o.rotation_quaternion,d.lens,o['EV'],d.shift_y=p
    d.clip_start=.03;d.clip_end=40000;d.sensor_width=36;d.sensor_fit='HORIZONTAL';d.display_size=.13
    return o

def arbre_bvh(o):
    v=sommets(o);f=faces(o)
    return BVHTree.FromPolygons(v.tolist(),f.tolist(),all_triangles=True)
