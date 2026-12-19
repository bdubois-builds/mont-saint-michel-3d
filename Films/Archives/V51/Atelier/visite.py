"""Deux mouvements de caméra à 24 i/s dans l'extrait local."""
import bpy,math
from mathutils import Vector
from repere import xyz
def itineraire(k,a):
    t=a*a*(3-2*a)
    if k==0:
        return xyz(-26.6+14.91*t,-23.65+6*t,99.-4.38*t),xyz(-20.64+10.52*t,-6.09,93.86)
    return xyz(-22.18+3.83*t,-22.87+.62*t,81.31+5.1*t),xyz(-12.61,-17.42,81.57+2.35*t)
def sequence(s):
    s.render.fps=24;s.frame_start=1;s.frame_end=361
    for cle,nom in enumerate(['Le long des baies','Autour de l’oratoire']):
        name='Visite • '+nom
        obj=bpy.data.objects.new(name,bpy.data.cameras.new(name))
        obj.data.lens=38 if not cle else 33;obj.data.clip_start=.04;obj.data.clip_end=250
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


