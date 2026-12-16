"""Trois plans de travail. Caméras 3D, 24 images par seconde. Aucun traitement vidéo."""
import bpy,math
from mathutils import Vector as V
plans=[(1,144,'La file des piles',24.),(145,240,'Le jour et le plomb',40.),(241,360,'Vers le cellier',26.)]
def pose(i):
    j=next(k for k,(a,b,_,_) in enumerate(plans) if a<=i<=b)
    lo,hi,nom,f=plans[j]
    t=(i-lo)/(hi-lo)
    t=t-.48*math.sin(2*math.pi*t)/(2*math.pi)
    if j==0:
        a=(2.34+4.13*t,-2.37+.73*t,1.44+.118*t)
        b=(17.81+2.05*t,.802-1.068*t,3.24-.592*t)
    elif j==1:
        a=(16.41+1.203*t,2.549+.947*t,1.81+.452*t)
        b=(17.85,6.917,2.518+1.341*t)
    else:
        a=(17.95-4.62*t,2.94-1.309*t,1.823-.452*t)
        b=(.45,.453+1.67*t,2.69-.434*t)
    return j,V(a),(V(b)-V(a)).to_track_quat('-Z','Y'),(V(b)-V(a)).length
def inserer(scene,rep):
    s=scene.copy();s.name='Aumônerie • Parcours 15 s';s.use_fake_user=True
    c=bpy.data.collections.new('AU 08 • Séquence de 15 s')
    s.collection.children.link(c)
    s.frame_start=1;s.frame_end=360;s.render.fps=24
    s.render.resolution_x=2560;s.render.resolution_y=1072;s.render.resolution_percentage=100
    s.render.use_motion_blur=True;s.render.motion_blur_shutter=.418;s.render.filepath='//Rendus/Sequence-'
    for j,(a,b,nom,f) in enumerate(plans):
        d=bpy.data.cameras.new('AU • '+nom);d.lens=f;d.sensor_width=36;d.clip_start=.024;d.display_size=.16
        o=bpy.data.objects.new(d.name,d);o.parent=rep;c.objects.link(o)
        o.rotation_mode='QUATERNION'
        s.timeline_markers.new(nom,frame=a).camera=o
        if not j:s.camera=o
        if j==1:d.dof.use_dof=True;d.dof.aperture_fstop=8
        last=None
        for i in range(a,b+1):
            _,p,q,dist=pose(i)
            if last:q.make_compatible(last)
            last=q.copy()
            o.location=p;o.rotation_quaternion=q
            o.keyframe_insert(data_path='location',frame=i);o.keyframe_insert(data_path='rotation_quaternion',frame=i)
            if j==1:
                d.dof.focus_distance=dist+.045;d.keyframe_insert(data_path='dof.focus_distance',frame=i)
        for data in (o,d) if j==1 else (o,):
            ad=data.animation_data
            for courbe in ad.action.layers[0].strips[0].channelbag(ad.action_slot).fcurves:
                for cle in courbe.keyframe_points:cle.interpolation='LINEAR'
                courbe.update()
    s.frame_set(1);scene.frame_set(1);bpy.context.window.scene=scene
    return s

