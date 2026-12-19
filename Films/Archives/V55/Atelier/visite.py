"""Deux mouvements de caméra à 24 i/s dans l'extrait local."""
import bpy,math
from mathutils import Vector
from repere import xyz
def itineraire(k,a):
    t=.34*a+.66*a*a*(3-2*a)
    if k==0:
        return xyz(-43.2+9.6*t,-36.45+3.75*t,76.8-8.8*t),xyz(-37.1+.77*t,-20.43,70.1-3.78*t)
    return xyz(-36.37-4.81*t,-26.28-.68*math.sin(math.pi*t),73.4-.76*t),xyz(-37.119-3.174*t,-19.3,73.41-.78*t)
def sequence(s):
    s.render.fps=24;s.frame_start=1;s.frame_end=361
    for cle,nom in enumerate(['Le long des infirmeries','Devant les trois lancettes']):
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
