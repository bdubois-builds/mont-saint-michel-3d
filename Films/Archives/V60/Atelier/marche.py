"""La ligne brisée mesurée au sol est aussi l'axe XY de la caméra de visite."""
from commun import *
from mathutils import Quaternion

def promenade(s,c,r,debut):
    d=bpy.data.cameras.new('Marche • '+r['id'])
    d.lens=23;d.sensor_width=36;d.clip_start=.025;d.clip_end=5000
    ob=bpy.data.objects.new(d.name,d)
    c.objects.link(ob);ob.rotation_mode='QUATERNION'
    pts=np.array(r['points'],float)
    arc=np.r_[0,np.linalg.norm(np.diff(pts,axis=0),axis=1).cumsum()]
    nb=int(np.ceil(arc[-1]*s.render.fps/.88))
    def pos(u):
        return np.array([np.interp(u,arc,p) for p in pts.T])
    old=None
    for i,u in enumerate(np.linspace(0,arc[-1],nb+1)):
        p=pos(u)
        p[2]=np.mean([pos(u+t)[2]for t in (-.19,-.11,0,.11,.19)])+min(1.56,r['hauteur']-.27)
        delta=pos(u+.93)-pos(u-.54)
        if np.linalg.norm(delta[:2])<.005:delta=pos(u+.85)-pos(u-.05)
        delta[2]=np.clip(delta[2]*.47-.09,-.31,.23)
        q=Vector(delta).to_track_quat('-Z','Y')
        if old and q.dot(old)<0:q.negate()
        old=q
        ob.location=p;ob.rotation_quaternion=q
        ob.keyframe_insert(data_path='location',frame=debut+i)
        ob.keyframe_insert(data_path='rotation_quaternion',frame=debut+i)
    for curve in ob.animation_data.action.fcurves:
        for k in curve.keyframe_points:k.interpolation='LINEAR'
    return ob,debut+nb

def chronologie(s,vues,parcours):
    c=bpy.data.collections.new('V60 • Traversées en continu')
    s.collection.children.link(c)
    n=1
    plans=[]
    def inscrire(ob,id,fin):
        m=s.timeline_markers.new(id,frame=n);m.camera=ob
        plans.append(dict(id=id,camera=ob.name,debut=n,fin=fin))
    for q in vues:
        o=next(ob for ob in s.objects if ob.type=='CAMERA'and ob.get('code')==q['id'])
        inscrire(o,q['id'],n+24)
        n+=25
    for r in parcours:
        ob,fin=promenade(s,c,r,n)
        inscrire(ob,'Marche '+r['id'],fin)
        n=fin+1
    s.frame_start=1;s.frame_end=n-1;s.frame_set(1)
    return plans

