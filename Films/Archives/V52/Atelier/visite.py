"""Deux mouvements de caméra à 24 i/s dans l'extrait local."""
import bpy,math
from mathutils import Vector
from repere import xyz
def itineraire(k,a):
    # Départ décalé à l'ouest, élévation à travers le sud de la croisée.
    t=.28*a+.72*a*a*(3-2*a)
    if k==0:
        ang=-2.35+2.40*t
        r=12.9-5.55*t
        z=116.72+38.56*t
        cible=119.10+36.34*t
    else:
        ang=-2.66+2.508*t
        r=7.65+.65*math.cos(2*math.pi*t)
        z=128.3+4.13*t
        cible=130.1+1.7*t
    return xyz(.132+r*math.cos(ang),-.067+r*math.sin(ang),z),xyz(.132,-.067,cible)
def sequence(s):
    s.render.fps=24;s.frame_start=1;s.frame_end=361
    for cle,nom in enumerate(['Du toit à la statue','Le balcon à jour']):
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


