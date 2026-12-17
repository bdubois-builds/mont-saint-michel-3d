"""Coordonnées en mètres de la maquette du film. Le projet garde ses caméras."""
import bpy,sys,os,csv,json,math,numpy as np
from mathutils import Vector as V,Quaternion
from mathutils.bvhtree import BVHTree
from pathlib import Path
from math import pi,cos,sin,tau,hypot,sqrt
D=Path(__file__).resolve().parents[1];J=D/'Etudes';B=D/'Scenes';C=D/'Calcul'
C.mkdir(exist_ok=True)
src=D.parent/'Grande-Rue/Scenes/Grande-Rue.blend'
master=D.parent/'Porte-du-Roy/Scenes/Mont-V31.blend'
X,Y,Z=[V(x) for x in np.eye(3)]
def ouvrir(f):
    bpy.ops.wm.open_mainfile(filepath=str(f),load_ui=False,use_scripts=False)
    bpy.context.preferences.filepaths.save_version=0
    return bpy.context.scene
def ecrire(n,x):
    (J/n).write_text(json.dumps(x,indent=2,ensure_ascii=False)+'\n')
def tab(n):return json.loads((J/n).read_text())
vol=tab('Vol.json')
def vue(p,q,l=26,e=.78):
    return list(p),list((V(q)-V(p)).to_track_quat('-Z','Y')),l,e,0.
def vol29(n):
    v=vol[n-1]
    return tuple(v[k] for k in ['eye','rotation','lens','expo','shift_y'])
def cadrages():
    return [vue((106.4,16.2,23.15),(101.05,24.7,24.85),22),
    vue((104.80,21.42,24.32),(101.08,24.91,24.69),26,.86),
    vue((112.35,20.1,47.1),(94.5,29.6,23.85),25,.32),
    vue((96.56,37.87,26.05),(92.98,43.24,26.88),19),
    vol29(101),vol29(119),
    vue((51.8,61.35,48.82),(64.81,55.4,32.42),23,.31),
    vue((60.78,57.1,40.08),(60.61,46.38,40.62),29,.46),
    vue((59.39,61.92,40.05),(60.36,49.2,39.11),23,.41),
    vue((54.44,55.3,45.08),(64.25,50.4,38.98),22,.37),
    vue((100.65,29.75,25.21),(98.63,32,25.47),29,.84),
    vue((96.26,34.,39.13),(91.5,30.79,24.71),23,.3)]
def nouvelle(s,coll,n,cadre):
    d=bpy.data.cameras.new(n);c=bpy.data.objects.new(n,d);coll.objects.link(c)
    c.rotation_mode='QUATERNION'
    c.location,c.rotation_quaternion,d.lens,c['EV'],d.shift_y=cadre
    d.sensor_width=36;d.sensor_fit='HORIZONTAL';d.clip_start=.035;d.clip_end=40000;d.display_size=.12
    return c
