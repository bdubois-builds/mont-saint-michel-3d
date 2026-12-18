"""Comparaison à réglages fixes sur la scène du film à l'image 398.
Usage : python Atelier/photographier.py Avant 3840 32 E03 Terrasse Ensemble Baies
Remplacer Avant par Apres pour reconstruire la V39 sur la V38 vérifiée.
"""
from plateau import *
from math import radians
from accord import appliquer,LIBRE,SOLEIL

angles=json.loads((R/'angles.json').read_text())
phase,w,spp=sys.argv[1:4];w=int(w);spp=int(spp)
d=Path('photos');d.mkdir(exist_ok=True)
if not phase.startswith('Avant'):
    stats=appliquer(s)
    save(d/(phase+'-objets.json'),stats)
    assert all(bpy.data.materials[n].node_tree.nodes[LIBRE].inputs[1].default_value==0 for n in stats['materiaux'].values())
assert s.objects[SOLEIL].hide_render
r.image_settings.file_format='JPEG';r.image_settings.quality=94
c.samples=spp;c.adaptive_threshold=.023 if w>2000 else .042;c.adaptive_min_samples=min(spp,12)
reg={o.name:[o.hide_render,round(o.data.energy,6),list(o.data.color)] for o in s.objects if o.type=='LIGHT' and o.data.type=='SUN'}
opt=bpy.data.cameras.new('Contrôle du chevet')
opt.clip_start=.04;opt.clip_end=50000.;opt.dof.use_dof=False
cam=bpy.data.objects.new(opt.name,opt)
s.collection.objects.link(cam);s.camera=cam
cam.rotation_mode='QUATERNION'
def prise(k):
    a,v,deg=angles[k]
    cam.location=a;cam.rotation_quaternion=(Vector(v)-cam.location).to_track_quat('-Z','Y')
    vertical=k=='E03'
    opt.sensor_fit='VERTICAL' if vertical else 'HORIZONTAL'
    if vertical:opt.angle_y=radians(deg)
    else:opt.angle_x=radians(deg)
    r.resolution_x,r.resolution_y=(round(w*9/16),w) if vertical else (w,round(w*9/16))
    bpy.context.view_layer.update()
    p=d/(phase+'-'+k+'.jpg')
    assert not p.exists()
    r.filepath=str(p.resolve())
    assert 'FINISHED' in bpy.ops.render.render(write_still=True)
    save(p.with_suffix('.json'),dict(source=h,sha256=sha(p),gpu=gpu,vue=k,
        position=list(cam.location),rotation=list(cam.rotation_quaternion),focale=opt.lens,angle=deg,
        taille=[r.resolution_x,r.resolution_y],profil=s.view_settings.look,exposition=s.view_settings.exposure,
        echantillons=spp,soleils=reg,monde=s.world.name,temps=time.time()-debut))
    print('PHOTO',phase,k,'terminée',time.time()-debut,flush=True)
for k in sys.argv[4:]:prise(k)
print('FIN',flush=True)

