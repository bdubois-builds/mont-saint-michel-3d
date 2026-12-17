"""Tourner une plage du travelling en 4K UHD avec la V37 en mémoire."""
from plateau import *
from granite import appliquer
bilan=appliquer(s)
print('Pierres',len(bilan['pierre']),'pans', {k:len(v) for k,v in bilan['ardoises'].items()})
dossier=Path(os.getenv('DEST','film')).resolve()
dossier.mkdir(exist_ok=True,parents=True)
r.image_settings.compression=5
r.filepath=str(dossier/'image_')
d=bpy.data.cameras.new('V37 • inspection du chevet')
d.type='PERSP';d.sensor_fit='HORIZONTAL';d.clip_start=.04;d.clip_end=50000.;d.dof.use_dof=False
cam=bpy.data.objects.new(d.name,d)
col=bpy.data.collections.new('V37 • travellings');s.collection.children.link(col)
col.objects.link(cam)
s.camera=cam;cam.rotation_mode='QUATERNION'
pas=longueur
poses=[cadre(j,pas)for j in range(1,pas*4+1)]
prev=None
for q in poses:
    i=q['image']
    cam.location=q['oeil']
    rot=(Vector(q['cible'])-cam.location).to_track_quat('-Z','Y')
    if prev:rot.make_compatible(prev)
    prev=rot.copy()
    cam.rotation_quaternion=rot
    d.angle=radians(q['champ'])
    cam.keyframe_insert(data_path='location',frame=i)
    cam.keyframe_insert(data_path='rotation_quaternion',frame=i)
    d.keyframe_insert(data_path='lens',frame=i)
    if i%pas==1:s.timeline_markers.new(titres[q['plan']-1],frame=i)
for ob in (cam,d):
    for f in ob.animation_data.action.fcurves:
        for pt in f.keyframe_points:pt.interpolation='LINEAR'
s.frame_start=int(os.getenv('PREMIERE',1));s.frame_end=int(os.getenv('DERNIERE',len(poses)));s.frame_step=int(os.getenv('PAS','1'))
s.frame_set(s.frame_start)
bpy.data.libraries.write(str(dossier/'Travellings.blend'),{col},fake_user=True,compress=True)
conf=dict(master=h,moteur=bpy.app.version_string,gpu=gpu,images=len(bpy.data.images),absentes=files,reference=398,profil=s.view_settings.view_transform,look=s.view_settings.look,exposition=s.view_settings.exposure,gamma=s.view_settings.gamma,monde=s.world.name,soleils={o.name:dict(energie=o.data.energy,rotation=list(o.rotation_euler),couleur=list(o.data.color))for o in s.objects if o.type=='LIGHT' and o.data.type=='SUN' and not o.hide_render},resolution=[r.resolution_x,r.resolution_y],echantillons=c.samples,arbre=c.use_light_tree,plage=[s.frame_start,s.frame_end],pas=pas,fps=fps,poses=poses)
save(dossier/'reglages.json',conf)
save(dossier/'reprises.json',bilan)
chronos=[];echantillons={}
def mouvement(scene,dg):
    if dg and dg.mode=='RENDER':
        q=scene.camera.evaluated_get(dg)
        echantillons[scene.frame_current]=[round(q.data.angle*180/pi,5),[round(x,6)for x in q.location]]
bpy.app.handlers.frame_change_post.append(mouvement)
def note(scene,*etc):
    i=scene.frame_current
    p=poses[i-1]
    dur=time.time()-debut
    info=[i,round(dur,3),round(scene.view_settings.exposure,5),*echantillons.get(i,[None,None])]
    chronos.append(info)
    save(dossier/'temps.json',chronos)
    print('ECRIT',*info[:4],flush=True)
bpy.app.handlers.render_write.append(note)
print('DEBUT',r.resolution_x,c.samples,s.frame_start,s.frame_end,'t',time.time()-debut,flush=True)
assert 'FINISHED' in bpy.ops.render.render(animation=True)
print('TERMINE',time.time()-debut,flush=True)

