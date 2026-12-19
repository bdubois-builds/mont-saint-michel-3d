"""Deux mouvements de caméra à 24 i/s dans l'extrait local."""
import bpy,math
from mathutils import Vector
from axe import xyz3 as xyz
def itineraire(k,a):
    t=.34*a+.66*a*a*(3-2*a)
    if k==0:
        return xyz(7.4-8.61*t,83.94-19.85*t,16.15-4.06*t),xyz(-.58+.42*t,77.2-12.85*t,-.26)
    return xyz(-5.71+10.73*t,70.3+4.44*t,7.95+1.27*math.sin(math.pi*t)),xyz(-2.17+4.35*t,71.48+1.51*t,-.091)
def sequence(s):
    s.render.fps=24;s.frame_start=1;s.frame_end=361
    for cle,nom in enumerate(['Des combles à l’oculus','Le long des arcatures']):
        name='Visite • '+nom
        obj=bpy.data.objects.new(name,bpy.data.cameras.new(name))
        obj.data.lens=38 if not cle else 39;obj.data.clip_start=.04;obj.data.clip_end=250
        s.collection.objects.link(obj)
        if not cle:s.camera=obj
        obj.rotation_mode='QUATERNION'
        q=None
        for f in range(1,s.frame_end+1):
            o,p=itineraire(cle,(f-1)/360.)
            obj.location=o
            v=(Vector(p)-Vector(o)).to_track_quat('-Z','Y')
            if q and q.dot(v)<0:v.negate()
            q=v.copy();obj.rotation_quaternion=v
            for key in ['location','rotation_quaternion']:obj.keyframe_insert(data_path=key,frame=f)
        for courbe in obj.animation_data.action.fcurves:
            for point in courbe.keyframe_points:point.interpolation='LINEAR'
    s.frame_set(1)
