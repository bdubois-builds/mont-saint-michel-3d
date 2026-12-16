"""Mouvements des trois caméras. Pose dans le repère de l’église."""
from mathutils import Vector as V
import bpy,math
plans=[(1,144,'La nef et les bancs',23.),(145,240,'Les deux sanctuaires',21.5),(241,360,'Autel et rocher',35.)]
def pose(i):
    j=next(k for k,(a,b,_,_) in enumerate(plans) if a<=i<=b)
    lo,hi,nom,f=plans[j]
    t=(i-lo)/(hi-lo);t=t-.63*math.sin(2*math.pi*t)/(2*math.pi)
    if j==0:
        a=(4.02+5.57*t,-2.34+.204*t,1.486+.093*t)
        b=(16.93,-2.018+.27*t,2.521+.224*t)
    elif j==1:
        a=(13.402+.13*math.sin(math.pi*t),2.366-4.749*t,1.491-.064*t)
        b=(17.773,2.478-4.999*t,1.79-.137*t)
    else:
        a=(14.218+1.342*t,-2.795+.856*t,1.601-.405*t)
        b=(17.646,-2.356,2.02-.657*t)
    return j,V(a),(V(b)-V(a)).to_track_quat('-Z','Y'),(V(b)-V(a)).length
def inserer(scene,rep):
    s=scene.copy();s.name='Notre-Dame-sous-Terre • Parcours 15 s';s.use_fake_user=True
    c=bpy.data.collections.new('ND 10 • Séquence de 15 s')
    s.collection.children.link(c)
    s.frame_start=1;s.frame_end=360;s.render.fps=24
    s.render.resolution_x=2560;s.render.resolution_y=1072;s.render.resolution_percentage=100
    s.render.use_motion_blur=True;s.render.motion_blur_shutter=.418;s.render.filepath='//Rendus/Sequence-'
    for j,(a,b,nom,f) in enumerate(plans):
        d=bpy.data.cameras.new('ND • '+nom);d.lens=f;d.sensor_width=36;d.clip_start=.024;d.display_size=.16
        o=bpy.data.objects.new(d.name,d);o.parent=rep;c.objects.link(o)
        o.rotation_mode='QUATERNION'
        s.timeline_markers.new(nom,frame=a).camera=o
        if not j:s.camera=o
        if j==2:d.dof.use_dof=True;d.dof.aperture_fstop=8
        last=None
        for i in range(a,b+1):
            _,p,q,dist=pose(i)
            if last:q.make_compatible(last)
            last=q.copy()
            o.location=p;o.rotation_quaternion=q
            o.keyframe_insert(data_path='location',frame=i);o.keyframe_insert(data_path='rotation_quaternion',frame=i)
            if j==2:
                d.dof.focus_distance=dist+.045;d.keyframe_insert(data_path='dof.focus_distance',frame=i)
        for data in (o,d) if j==2 else (o,):
            ad=data.animation_data
            for courbe in ad.action.layers[0].strips[0].channelbag(ad.action_slot).fcurves:
                for cle in courbe.keyframe_points:cle.interpolation='LINEAR'
                courbe.update()
    s.frame_set(1);scene.frame_set(1);bpy.context.window.scene=scene
    return s

