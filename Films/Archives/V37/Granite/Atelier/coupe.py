"""Vue verticale du pinacle E03 et de l'escalier de Dentelle. Même cadrage pour chaque variante."""
from plateau import *
avant=os.getenv("ETAT","avant")=="avant"
rep=Path("avant" if avant else "apres")
rep.mkdir(exist_ok=True)
if not avant:
    from granite import appliquer
    save(rep/'reprises.json',appliquer(s))
v=s.view_layers[0]
v.use_pass_object_index=True
v.use_pass_material_index=True
v.use_pass_position=True
v.use_pass_normal=True
v.use_pass_diffuse_color=True
v.use_pass_diffuse_direct=True
v.use_pass_diffuse_indirect=True
pin=s.objects['Pinacle • E03'];pied=s.objects[pin['Siège']]
for o in s.objects:
    if o.pass_index and not o.library:o.pass_index=0
pin.pass_index=371
pied.pass_index=372
if not avant:pin.material_slots[0].material.pass_index=381
cam=bpy.data.cameras.new('V37 • Élévation E03')
cam.type='PERSP';cam.sensor_fit='VERTICAL';cam.clip_start=.05;cam.clip_end=50000.;cam.dof.use_dof=False
obj=bpy.data.objects.new(cam.name,cam)
s.collection.objects.link(obj)
s.camera=obj
obj.rotation_mode='QUATERNION'
obj.location=(33.13,-22.26,105.55)
cible=(22.03,-6.65648,102.29)
obj.rotation_quaternion=(Vector(cible)-obj.location).to_track_quat('-Z','Y')
cam.angle_y=radians(62.3)
r.resolution_x=int(os.getenv('LARGEUR',990))
r.resolution_y=r.resolution_x*16//9
r.resolution_percentage=100
if not avant:bpy.data.libraries.write(str(rep/'E03.blend'),{obj},fake_user=True,compress=True)
soleil=next(o for o in s.objects if o.type=='LIGHT' and o.data.type=='SUN' and o.name.startswith('Soleil •'))
save(rep/'camera.json',dict(position=list(obj.location),cible=cible,focale=cam.lens,vertical=cam.angle_y,soleil=soleil.name,energie=soleil.data.energy,profil=s.view_settings.look,exposition=s.view_settings.exposure,taille=[r.resolution_x,r.resolution_y],spp=c.samples))
for titre in ('Mont','Ciel'):
    if titre=='Ciel':soleil.data.energy=0.
    r.image_settings.file_format='OPEN_EXR_MULTILAYER'
    r.image_settings.color_depth='32'
    r.image_settings.exr_codec='ZIP'
    r.filepath=str((rep/(titre+'.exr')).resolve())
    print('LANCE',titre,flush=True)
    assert 'FINISHED' in bpy.ops.render.render(write_still=True)
    r.image_settings.file_format='PNG';r.image_settings.color_depth='8';r.image_settings.color_mode='RGB';r.image_settings.compression=7
    bpy.data.images['Render Result'].save_render(str((rep/(titre+'.png')).resolve()),scene=s)
    print('OK',titre,time.time()-debut,flush=True)

