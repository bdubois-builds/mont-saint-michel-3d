"""Construire/revérifier une bibliothèque de caméras dans un Blender vide.

blender -b --factory-startup -P bibliotheque_cameras.py -- /chemin/Cameras.blend
blender -b Cameras.blend -P bibliotheque_cameras.py -- controle
"""
from pathlib import Path
import bpy
import hashlib
import importlib
import math
import sys
from mathutils import Vector, Quaternion

ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT))
FILMS = (
    ('lent', 'Sous le chœur', 'SC'),
    ('drone', 'Vol sacré', 'VM'),
)
FPS = 24
NOTICE = """Caméras du Mont-Saint-Michel

Les deux scènes contiennent les caméras et les marqueurs de coupe, dans le repère métrique du projet Traverse.blend. Choisissez une scène puis utilisez la vue caméra et lancez la lecture. Le fond est vide dans cette bibliothèque. Pour retrouver le monument, travaillez dans une copie du projet et ajoutez le décor ou la collection de caméras. L’import d’une collection seule conserve ses actions mais ne transporte pas les marqueurs ni l’exposition de la scène.

La chronologie de Sous le chœur comporte 2 016 images. Celle de Vol sacré en comporte 1 440. Les deux séquences sont à 24 images/s. Chaque propriété « Exposition du plan (IL) » est animée sur sa caméra et correspond à l’exposition animée dans sa scène. Les matériaux, lumières et sons sont fournis par la production séparée. Les fichiers lent.py et drone.py règlent la lumière pour le calcul.
"""

def checksum(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()

def set_camera_keys(camera, frame, previous):
    rotation=camera.rotation_quaternion.copy() if camera.rotation_mode=='QUATERNION' else camera.rotation_euler.to_quaternion()
    if previous is not None: rotation.make_compatible(previous)
    camera.rotation_mode='QUATERNION'
    camera.rotation_quaternion=rotation
    camera.keyframe_insert(data_path='location', frame=frame)
    camera.keyframe_insert(data_path='rotation_quaternion', frame=frame)
    for prop in ('lens','shift_x','shift_y'):
        camera.data.keyframe_insert(data_path=prop,frame=frame)
    return rotation

def create(dest):
    if dest.exists():raise FileExistsError(dest)
    bpy.ops.wm.read_factory_settings(use_empty=True)
    for film_index,(name,title,prefix) in enumerate(FILMS):
        module=importlib.import_module(name)
        scene=bpy.context.scene if film_index==0 else bpy.data.scenes.new(title)
        scene.name=title
        group=bpy.data.collections.new('Caméras • '+title)
        scene.collection.children.link(group)
        scene.render.resolution_x=1920;scene.render.resolution_y=1080
        scene.render.resolution_percentage=100;scene.render.fps=FPS
        scene.unit_settings.system='METRIC';scene.unit_settings.scale_length=1.
        scene.view_settings.view_transform='AgX'
        scene.view_settings.look='AgX - Medium High Contrast'
        scene.render.use_motion_blur=True
        scene.render.motion_blur_shutter=.34 if name=='drone' else .42
        scene['Source caméra (SHA-256)']=checksum(ROOT/(name+'.py'))
        if name=='drone':scene['Rails (SHA-256)']=checksum(ROOT/'drone_rails.json')
        scene['Maquette de référence (SHA-256)']='ae0b5c8bd78a4e1a547431618bd6e351a15ff7567fc6fb55c94d2959955ff20c'
        exposures=[]
        markers=[]
        start=1
        for number,(seconds,label) in enumerate(zip(module.DURATIONS,module.TITLES),1):
            count=seconds*FPS
            ident=f'{prefix}{number:02d} • {label}'
            data=bpy.data.cameras.new(ident)
            cam=bpy.data.objects.new(ident,data)
            group.objects.link(cam)
            scene.camera=cam
            module.prepare(scene,number)
            markers.append((ident,start,cam))
            previous=None
            for i in range(count):
                frame=start+i
                t=i/(count-1)
                cam.rotation_mode='XYZ'
                module.configure(scene,number,t)
                previous=set_camera_keys(cam,frame,previous)
                value=scene.view_settings.exposure
                cam['Exposition du plan (IL)']=value
                cam.keyframe_insert(data_path='["Exposition du plan (IL)"]',frame=frame)
                exposures.append((frame,value))
            cam.animation_data.action.name=ident+' • trajectoire'
            data.animation_data.action.name=ident+' • focale et décentrement'
            start+=count
        for name_mark, start_mark, camera in markers:
            marker=scene.timeline_markers.new(name_mark,frame=start_mark)
            marker.camera=camera
        for frame,value in exposures:
            scene.view_settings.exposure=value
            scene.keyframe_insert(data_path='view_settings.exposure',frame=frame)
        scene.animation_data.action.name=title+' • exposition'
        scene.frame_start=1;scene.frame_end=start-1
        scene.frame_set(scene.frame_end);scene.frame_set(1)
    text=bpy.data.texts.new('Lire les caméras.txt')
    text.write(NOTICE)
    bpy.context.window.scene=bpy.data.scenes[FILMS[0][1]]
    bpy.context.preferences.filepaths.save_version=0
    bpy.ops.wm.save_as_mainfile(filepath=str(dest),compress=True)
    print('Bibliothèque',dest,flush=True)

def verify():
    for name,title,_ in FILMS:
        scene=bpy.data.scenes[title]
        bpy.context.window.scene=scene
        graph=bpy.context.evaluated_depsgraph_get()
        module=importlib.import_module(name)
        assert all(o.type=='CAMERA'for o in scene.objects)
        assert len(scene.timeline_markers)==len(module.TITLES)
        assert scene['Source caméra (SHA-256)']==checksum(ROOT/(name+'.py'))
        start=1;maxp=maxrot=maxlens=maxexp=maxshift=0.
        for j,seconds in enumerate(module.DURATIONS,1):
            count=seconds*FPS
            for i in range(count):
                frame=start+i;t=i/(count-1)
                scene.frame_set(frame)
                camera=scene.camera.evaluated_get(graph)
                if name=='lent':
                    p,target,lens,expo,shift=module.pose(j,t)
                    rot=(target-p).to_track_quat('-Z','Y')
                else:
                    p,direction,lens,roll,expo=module.configuration(j,t)
                    rot=direction.to_track_quat('-Z','Y')@Quaternion((0,0,1),math.radians(roll))
                    shift=0.
                maxp=max(maxp,(camera.location-p).length)
                # Valeur absolue pour les deux signes équivalents d’un quaternion unitaire.
                q=camera.rotation_quaternion.normalized()
                dot=abs(sum(a*b for a,b in zip(q,rot)))/(math.sqrt(sum(a*a for a in q))*math.sqrt(sum(a*a for a in rot)))
                maxrot=max(maxrot,math.degrees(2*math.acos(min(1.,dot))))
                maxlens=max(maxlens,abs(camera.data.lens-lens))
                maxexp=max(maxexp,abs(scene.evaluated_get(graph).view_settings.exposure-expo))
                maxshift=max(maxshift,abs(camera.data.shift_y-shift))
            start+=count
        print(title,len(module.TITLES),scene.frame_end,'erreurs max (m, degrés, mm de focale, IL, décentrement)',maxp,maxrot,maxlens,maxexp,maxshift,flush=True)
        assert maxp<.001 and maxrot<.1 and maxlens<.0001 and maxexp<.0001 and maxshift<.0001
    print('Réouverture, marqueurs et évaluation de 3 456 images vérifiés.',flush=True)

target=sys.argv[sys.argv.index('--')+1]
if target=='controle':verify()
else:create(Path(target).resolve())
