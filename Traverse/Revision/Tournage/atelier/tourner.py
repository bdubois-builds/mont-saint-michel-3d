# Modifier le code entre guillemets, puis lancer ce texte dans une copie ouverte.
# Plans VM01 à VM07 et SC01 à SC06. Rouvrir le fichier pour changer de plan.
PLAN = 'VM03'

import sys,json
import bpy
from pathlib import Path
from math import radians
from mathutils import Vector,Quaternion

if __file__:
    sys.path.insert(0,str(Path(__file__).resolve().parent))
from raccord import soleil
from Production.lent import inlay
def preparer(s,plan):
    if not s.get('msm_tournage') or s.get('prise_active'):
        raise RuntimeError('Rouvrir Traverse-Tournage.blend avant de choisir une prise.')
    data=json.loads(bpy.data.texts['Tournage • poses.json'].as_string())
    poses=data[plan]
    cam=s.camera
    assert cam.parent is None and not cam.constraints
    code=plan[:2]
    s.frame_set(398)
    # Départ sur la marée de référence. Comme en production, les vagues restent animées.
    for ob in s.objects:
        if ob.animation_data:ob.animation_data_clear()
    cam.data.animation_data_clear()
    s.animation_data_clear()
    s.timeline_markers.clear()
    soleil(s,code)
    if code=='SC':inlay(s)
    s['prise_active']=plan
    s.render.fps=24
    s.render.fps_base=1
    s.render.resolution_x=1920
    s.render.resolution_y=1080
    s.render.resolution_percentage=100
    s.render.use_motion_blur=True
    s.render.motion_blur_shutter=.34 if code=='VM' else .42
    s.render.motion_blur_position='CENTER'
    s.render.film_transparent=False
    s.render.image_settings.file_format='PNG'
    s.render.image_settings.color_mode='RGB'
    s.render.image_settings.color_depth='16'
    s.render.filepath='//rendus/'+plan+'/image_'
    s.frame_start=1
    s.frame_end=len(poses)
    s.frame_step=1
    s.timeline_markers.new(poses[0]['photo'],frame=1)
    s.timeline_markers.new('Fin du plan',frame=len(poses))
    cam.rotation_mode='QUATERNION'
    d=cam.data
    d.type='PERSP'
    d.sensor_fit='HORIZONTAL'
    d.sensor_width=36.
    d.dof.use_dof=False
    d.clip_start=poses[0]['near']
    d.clip_end=poses[0]['far']
    n=int(plan[2:])
    avant=data[f'VM{n-1:02}'][-1] if code=='VM' and n in (2,4,7) else poses[0]
    apres=data[f'VM{n+1:02}'][0] if code=='VM' and n in (1,3,6) else poses[-1]
    precedent=None
    for i,p in enumerate([avant,*poses,apres]):
        cam.location=p['eye']
        q=Quaternion(p['rotation'])
        if precedent is not None:q.make_compatible(precedent)
        cam.rotation_quaternion=q
        precedent=q
        for prop in ('location','rotation_quaternion'):cam.keyframe_insert(data_path=prop,frame=i)
        for prop in ('lens','shift_x','shift_y'):
            setattr(d,prop,p[prop])
            d.keyframe_insert(data_path=prop,frame=i)
        s.view_settings.exposure=p['expo']
        s.keyframe_insert(data_path='view_settings.exposure',frame=i)
    for prop in (cam,d,s):
        a=prop.animation_data
        for fc in a.action.layers[0].strips[0].channelbag(a.action_slot).fcurves:
            for key in fc.keyframe_points:key.interpolation='LINEAR'
            fc.update()
    s.frame_set(1)
    return poses

def lancer():
    s=bpy.context.scene
    args=sys.argv[sys.argv.index('--')+1:] if bpy.app.background and '--' in sys.argv else []
    if args and len(args) not in (1,4,6):
        raise ValueError('PLAN [début fin dossier [largeur échantillons]]')
    plan=args[0] if args else PLAN
    poses=preparer(s,plan)
    print('PRISE',poses[0]['photo'],len(poses),'images',flush=True)
    if len(args)<4:return
    debut,fin=map(int,args[1:3])
    assert 1<=debut<=fin<=len(poses)
    dossier=Path(args[3]).expanduser().resolve()/plan
    dossier.mkdir(exist_ok=True,parents=True)
    if len(args)==6:
        largeur,samples=map(int,args[4:])
        assert largeur>=128 and largeur%16==0 and samples>=1
        s.render.resolution_x=largeur
        s.render.resolution_y=largeur*9//16
        s.cycles.samples=samples
    s.render.filepath=str(dossier/'image_')
    s.render.use_overwrite=False
    s.render.use_persistent_data=True
    s.frame_start=debut
    s.frame_end=fin
    s.frame_set(debut)
    assert 'FINISHED' in bpy.ops.render.render(animation=True)

if __name__=='__main__':lancer()
