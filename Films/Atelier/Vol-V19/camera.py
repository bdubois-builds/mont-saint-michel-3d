"""Création de la caméra V19 dans un fichier dédié ou dans une copie ouverte de la maquette.
Python avec bpy 4.5 ou éditeur de texte Blender. Chemin défini par la feuille vol.json.
La mise en lumière et les passes utilisées pour le film sont réglées par tourner.py.
"""
import bpy, json, math
from mathutils import Quaternion, Vector
from pathlib import Path
import sys
ROOT=Path(__file__).resolve().parent
def vol(s):
    poses=json.loads((ROOT/'vol.json').read_text())
    for m in s.timeline_markers:
        m.camera=None
    s.animation_data_clear()
    o=bpy.data.objects.new('V19 • Entre la pierre et la lumière',bpy.data.cameras.new('Optique • 36 mm'))
    s.collection.objects.link(o)
    s.camera=o
    s.frame_start=1;s.frame_end=2088
    r=s.render
    r.fps=24;r.fps_base=1.
    r.resolution_x=2560;r.resolution_y=1072;r.resolution_percentage=100
    r.pixel_aspect_x=r.pixel_aspect_y=1.
    s.view_settings.view_transform='AgX'; s.view_settings.look='AgX - Medium High Contrast'
    o.rotation_mode='QUATERNION'
    o.data.sensor_fit='HORIZONTAL';o.data.sensor_width=36
    o.data.clip_start=.03;o.data.clip_end=80000
    o.data.display_size=.6
    prec=None
    for p in poses:
        i=p['frame']+1
        o.location=p['eye'];q=Quaternion(p['rotation'])
        if prec:q.make_compatible(prec)
        o.rotation_quaternion=q
        prec=q
        o.data.lens=p['lens'];o.data.clip_start=p['near']
        s.view_settings.exposure=p['expo']
        for a,key in ((o,'location'),(o,'rotation_quaternion'),(o.data,'lens'),(o.data,'clip_start'),(s,'view_settings.exposure')):
            a.keyframe_insert(data_path=key,frame=i)
    for ob in (o,o.data,s):
        a=ob.animation_data
        for f in a.action.layers[0].strips[0].channelbag(a.action_slot).fcurves:
            for k in f.keyframe_points:
                k.interpolation='CONSTANT' if int(k.co.x) in (877,1944,2016) else 'LINEAR'
            f.update()
    for i,n in [(0,'Reflet'),(324,'Marée'),(352,'Orbite'),(816,'Le triplet'),(877,'Cloître'),(960,'Baie du transept'),(1056,'Archange'),(1152,'Plongée'),(1279,'Rue'),(1417,'Châtelet'),(1560,'Grand Degré'),(1680,'Terrasse'),(1750,'Nef'),(1872,'Verrières'),(1944,'Salle des Hôtes'),(2016,'Le large')]:
        s.timeline_markers.new(n,frame=i+1)
    for i,p in enumerate(poses):
        if len(s.objects)>2 and i%48!=0:continue
        s.frame_set(i+1)
        assert (o.matrix_world.translation-Vector(p['eye'])).length<.00016
        assert abs(Quaternion(p['rotation']).dot(o.matrix_world.to_quaternion()))>.999998
        assert abs(s.view_settings.exposure-p['expo'])<.00001
        assert abs(o.data.lens-p['lens'])<.00001
    s.frame_set(1)
    return o
if __name__=='__main__':
    if '--camera-seule' in sys.argv:
        bpy.ops.wm.read_factory_settings(use_empty=True)
        s=bpy.context.scene
        vol(s)
        s.name='V19 • Caméra seule'
        t=bpy.data.texts.new('Lire avant utilisation')
        t.write('Caméra seule, 2 088 poses à 24 i/s. Maquette fournie séparément. Utiliser camera.py sur une copie de Traverse-Tournage.blend ou importer les données de caméra et les clés. La copie du monde et les adaptations des matériaux par prise se trouvent dans les scripts. Les 72 dernières images du film sont un carton de montage.')
        bpy.ops.wm.save_as_mainfile(filepath=str(ROOT/'Camera-V19.blend'),compress=True)
    else:
        vol(bpy.context.scene)
