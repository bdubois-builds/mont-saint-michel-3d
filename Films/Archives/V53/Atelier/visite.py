"""Deux mouvements de caméra à 24 i/s dans l'extrait local."""
import bpy,math
from mathutils import Vector
from repere import xyz
def itineraire(k,a):
    t=.34*a+.66*a*a*(3-2*a)
    if k==0:
        return xyz(-19.54+6.24*t,23.46-9.68*t,98.23-8.48*t),xyz(-6.84,12.13+3.49*t,91.87-2.97*t)
    return xyz(-11.2-13.14*t,15.6+3.5*math.sin(math.pi*t),94.19+2.4*t),xyz(-10.47-11.7*t,5.42,93.63)
def sequence(s):
    s.render.fps=24;s.frame_start=1;s.frame_end=361
    for cle,nom in enumerate(['Du cloître à la galerie','Les quatre fenêtres']):
        name='Visite • '+nom
        obj=bpy.data.objects.new(name,bpy.data.cameras.new(name))
        obj.data.lens=36 if not cle else 43;obj.data.clip_start=.04;obj.data.clip_end=250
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


