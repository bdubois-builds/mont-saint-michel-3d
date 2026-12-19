"""Deux traversées dans l'extrait uniquement. Chaque axe correspond à une ligne contrôlée dans parcours.py."""
from trace import *
from vues import pt
import bpy,math
from mathutils import Vector
def lisser(x):
    t=min(1.,max(0.,x))
    return t*t*(3-2*t)
def itineraire(k,a):
    if k==0:
        u,v=29.8-a*21.3,-.55
        # L'œil anticipe la première marche et se stabilise sur le plat.
        t=lisser((G0+.26-u)/(G0-G2+.52))
        z=(1-t)*bas(u,v)+t*nef(u,v)
        cible=pt(.05,-.375,84.07-1.93*a-.8*math.sin(math.pi*a))
        return pt(u,v,z+1.61),cible
    u,v=23.69,4.87+a*10.73
    t=lisser((v-A0+.22)/(A3-A0+.44))
    z=(1-t)*bas(u,v)+t*nord(u,v)
    j=lisser((a-.27)/.73)
    cible=pt(u-1.33-16*j,v+6.06-10.31*j,80.7+j*2.02)
    return pt(u,v,z+1.61),cible
def sequence(s):
    s.render.fps=24;s.frame_start=1;s.frame_end=361
    for cle,nom in enumerate(['Vers le portail','Passage nord']):
        name='Visite • '+nom
        obj=bpy.data.objects.new(name,bpy.data.cameras.new(name))
        obj.data.lens=23 if not cle else 21;obj.data.clip_start=.04;obj.data.clip_end=250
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

