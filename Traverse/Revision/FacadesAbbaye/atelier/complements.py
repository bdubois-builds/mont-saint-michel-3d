"""Série complète des façades, orbite et test de soleil. Aucune sauvegarde de la scène."""
import math,sys,json,os
from pathlib import Path
import bpy
from mathutils import Vector
import cadres,rendre
from assembler import sha,rendre_compte

def calculer(f):
    rac=f.parent
    gen=json.loads((rac/'mesures/operations.json').read_text())
    assert gen['sha256']==sha(f)
    bpy.ops.wm.open_mainfile(filepath=str(f),load_ui=False,use_scripts=False)
    sc=bpy.context.scene
    sc.frame_set(398)
    poses=cadres.lire()
    ordre=[next(k for k in poses if k.startswith(str(i).zfill(2)))for i in
            (37,35,36,41,40,38,27,39,4,5,6,31)]
    orbite={}
    for i in range(16):
        angle=i*math.tau/16
        orbite[f'{i:02d}']=dict(eye=[155*math.sin(angle),155*math.cos(angle),126],
                target=[0,0,99],fov=51,aspect=1.0,expo=.1,photo=None,format='o')
    def poser(s):
        cadres.installer(s)
        for k,v in orbite.items():
            o=bpy.data.objects.new("Tour • "+k,bpy.data.cameras.new("Tour • "+k))
            s.collection.objects.link(o)
            o.location=v['eye']
            o.rotation_mode='QUATERNION'
            o.rotation_quaternion=(Vector(v['target'])-Vector(v['eye'])).to_track_quat('-Z','Y')
            o.data.lens=18/math.tan(math.radians(v['fov']/2))
            o.data.clip_start=.035
            o.data.clip_end=80000
            o.data.sensor_fit='HORIZONTAL'
            o.data.sensor_width=36.
            o['exposition']=v['expo']
            rendre.CAMERAS[k]=o.name
            rendre.VUES[k]=(660,660)
        bpy.context.view_layer.update()
    rendre.cadrer=poser
    formats={k:((800,6)if v['format']=='n' else (980,8))for k,v in poses.items()}
    formats.update({k:(660,4) for k in orbite})
    rendre_compte(rac/'mesures/orbite.json',orbite)
    rendre.rendre(rac/'apres',496,4,ordre+list(orbite),formats)
    sun=sc.objects['Soleil du sud-ouest']
    avant=list(sun.matrix_world.to_quaternion())
    sun.animation_data_clear()
    sun.rotation_mode='QUATERNION'
    sun.rotation_quaternion=(-Vector((.424024,.734431,.529919))).to_track_quat('-Z','Y')
    bpy.context.view_layer.update()
    vues=[k for k in ordre if k[:2]in ('35','37','40','41')]
    rendre_compte(rac/'mesures/soleil.json',dict(orientation_initiale=avant,
            orientation_essai=list(sun.matrix_world.to_quaternion()),vues=vues,scene=gen['sha256']))
    rendre.cadrer=cadres.installer
    rendre.rendre(rac/'soleil',496,4,vues,{k:(640,5) for k in vues})

if __name__=='__main__':
    calculer(Path(sys.argv[1]).resolve())
