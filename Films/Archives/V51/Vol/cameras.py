"""Deux caméras importables dans Blender et une feuille de route numérique à 24 i/s."""
from pathlib import Path
import bpy,sys,json,math
from mathutils import Vector
A=Path(__file__).resolve().parent
sys.path.insert(0,str(A.parent/'Atelier'))
from piste import cadre,COUPE,N,REPERES

bpy.ops.wm.read_factory_settings(use_empty=True)
sc=bpy.context.scene
sc.render.fps=24;sc.render.fps_base=1.
sc.render.resolution_x=800;sc.render.resolution_y=400;sc.render.resolution_percentage=100
sc.frame_start=1;sc.frame_end=N
col=bpy.data.collections.new('V51 • Caméras du versant sud')
sc.collection.children.link(col)
vol=[]
ranges=[('01 • Des infirmeries à la nef',0,COUPE),('02 • La galerie du Grand Degré',COUPE,N)]
for nom,start,stop in ranges:
    c=bpy.data.cameras.new(nom)
    o=bpy.data.objects.new(nom,c);col.objects.link(o)
    o.rotation_mode='QUATERNION';c.clip_start=.04;c.clip_end=25000;c.sensor_width=36
    c.sensor_fit='HORIZONTAL';c.display_size=.8
    key=sc.timeline_markers.new(nom,frame=start+1);key.camera=o
    q=None;longueur=0.;vmax=0.
    for i in range(start,stop):
        pos,cible,l=cadre(i)
        r=(Vector(cible)-Vector(pos)).to_track_quat('-Z','Y')
        if q and q.dot(r)<0:r.negate()
        if i>start:
            v=(Vector(pos)-o.location).length
            vmax=max(vmax,v*24);longueur+=v
        q=r
        o.location=pos;o.rotation_quaternion=r;c.lens=l
        o.keyframe_insert(data_path='location',frame=1+i)
        o.keyframe_insert(data_path='rotation_quaternion',frame=1+i)
        c.keyframe_insert(data_path='lens',frame=1+i)
        vol.append(dict(image=i+1,temps_s=i/24,plan=nom,position=pos,cible=cible,rotation_wxyz=list(q),focale_mm=l))
    for item in (o,c):
        for fcu in item.animation_data.action.fcurves:
            for k in fcu.keyframe_points:k.interpolation='LINEAR'
    o['longueur_m']=longueur;o['vitesse_max_m_s']=vmax
    print(nom,longueur,vmax)
sc.camera=col.objects[0];sc.frame_set(1)
sc['usage']='Importer la collection seule. Pour les deux plans, lier les caméras aux marqueurs des images 1 et 169. Le rendu du film emploie le décor figé à l’image 398.'
(A/'Trajectoire.json').write_text(json.dumps(vol,indent=1,ensure_ascii=False))
dst=A/'Cameras-sud.blend'
bpy.ops.wm.save_as_mainfile(filepath=str(dst),compress=True)
bpy.ops.wm.open_mainfile(filepath=str(dst),load_ui=False,use_scripts=False)
sc=bpy.context.scene
assert not bpy.data.libraries and len(sc.objects)==2
for i in range(N):
    sc.frame_set(i+1)
    cam=sc.camera
    pos,cible,l=cadre(i)
    assert cam.name==vol[i]['plan'] and (cam.location-Vector(pos)).length<1.e-5
    assert abs(cam.data.lens-l)<1.e-4
    v=cam.matrix_world.to_quaternion()@Vector((0.,0.,-1.))
    assert v.dot((Vector(cible)-Vector(pos)).normalized())>.999999
print('Relecture des deux caméras et des focales',N,flush=True)

