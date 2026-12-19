"""Deux mouvements de caméra à 24 i/s dans l'extrait local."""
import bpy,math
from mathutils import Vector
from repere import xyz
def itineraire(k,a):
    t=.34*a+.66*a*a*(3-2*a)
    if k==0:
        return xyz(-79.3+1.85*t,-19.+15.*t,83.8-17.85*t),xyz(-65.8,-11.55+4.3*t,74.3-7*t)
    return xyz(-72.8,-5.09-2.25*t,77.85-12.2*t),xyz(-63.82,-6.21,76.9-11.49*t)
def sequence(s):
    s.render.fps=24;s.frame_start=1;s.frame_end=361
    for cle,nom in enumerate(['Du belvédère au grand éperon','Les six ouvertures']):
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
