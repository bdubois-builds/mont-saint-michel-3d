"""Études Cycles des matériaux du master V50 ou V51. Chargement sélectif, sans modification du fichier."""
from pathlib import Path
import json
import sys,time,hashlib
A=Path(__file__).resolve().parent
sys.path.insert(0,str(A.parent/'Atelier'))
from repere import xyz as p
from piste import cadre,N,COUPE,REPERES
avant='--v50' in sys.argv
empreinte=('008976f63fbe9465f5e10b3f3ba5c75b94865cfda0aadc3f90f9c5b0668c79e2' if avant else
           '2944d22a4662aa755b5ae88d5093f2eb0889eac8f2455c4185bdabd5f38d8a9b')
with open(sys.argv[1],'rb')as f:assert hashlib.file_digest(f,'sha256').hexdigest()==empreinte
D=Path(__file__).resolve().parents[1]
import bpy,sys,math
from mathutils import Vector
bpy.ops.wm.read_factory_settings(use_empty=True)
sc=bpy.context.scene
from voisinage import liste,choeur
with bpy.data.libraries.load(str(Path(sys.argv[1]).resolve()),link=False)as (src,out):
    out.objects=[n for n in src.objects if n in liste or n in choeur or n.startswith(('V47 •','V48 •','V50 •','V51 •'))]
for ob in out.objects:
    if ob:sc.collection.objects.link(ob)
print('Extrait',len(sc.objects),'objets',len(bpy.data.materials),'matières',len(bpy.data.images),'images')
for im in bpy.data.images:
    if im.source=='FILE' and im.packed_file is None and not Path(bpy.path.abspath(im.filepath,library=im.library)).exists(): print('Image absente',im.name)
sc.frame_set(398);bpy.context.view_layer.update()

from ciel import installer
r=sc.render;r.engine='CYCLES';r.threads_mode='FIXED';r.threads=4
r.resolution_x=int(sys.argv[2]);r.resolution_y=r.resolution_x//2;r.resolution_percentage=100
r.use_persistent_data=True;r.use_simplify=True
r.image_settings.file_format='JPEG';r.image_settings.quality=96
c=sc.cycles
c.samples=int(sys.argv[3]);c.debug_use_spatial_splits=False;c.texture_limit_render='2048'
c.use_adaptive_sampling=False;c.use_denoising=True;c.use_light_tree=False
c.denoising_prefilter='FAST'
if hasattr(c,'denoising_quality'):c.denoising_quality='FAST'
c.max_bounces=2;c.diffuse_bounces=1;c.glossy_bounces=2;c.transparent_max_bounces=6
sc.view_settings.view_transform='AgX';sc.view_settings.look='AgX - Medium High Contrast'
cam=bpy.data.cameras.new('Survol du versant sud');sc.camera=bpy.data.objects.new('Survol du versant sud',cam);sc.collection.objects.link(sc.camera)
cam.clip_start=.04;cam.clip_end=25000
eclairer=installer(sc)
eclairer('Panorama')
sc.world.cycles.sampling_method='AUTOMATIC';sc.world.cycles.sample_map_resolution=256
for m in bpy.data.materials:
    if not m.library:m.cycles.emission_sampling='NONE'
def regler(f):
    pos,cible,l=cadre(f)
    sc.camera.location=pos;cam.lens=l
    sc.camera.rotation_euler=(Vector(cible)-Vector(pos)).to_track_quat('-Z','Y').to_euler()
    return sc.camera.rotation_euler.to_matrix().transposed(),Vector(pos),l
d=A/sys.argv[4];d.mkdir(exist_ok=True)
debut,fin,pas=map(int,sys.argv[5:8])
# Un seul ensemble de surfaces pendant tout le plan. Les voisins peuvent porter ombre.
cadres=[regler(f)for f in list(range(debut,fin,9))+[fin-1]]
def visible(o,M,pos,l):
    pts=[M@(o.matrix_world@Vector(b)-pos) for b in o.bound_box]
    return not(all(q.z>5 for q in pts)or any(all(a*q[j]>e*max(-q.z,0.)+12. for q in pts)
              for j,e in enumerate((18./l,9./l))for a in (-1,1)))
for o in sc.objects:
    if o.type=='MESH':o.hide_render=not any(visible(o,*g)for g in cadres)
print('CONTEXTE',sum(not o.hide_render for o in sc.objects),flush=True)
for f in range(debut,fin,pas):
    if avant and f not in REPERES:continue
    out=d/('%04d.jpg'%f)
    if out.exists() and out.stat().st_size>3000:continue
    regler(f);r.filepath=str(out);t=time.monotonic()
    bpy.ops.render.render(write_still=True)
    print('CADRE',f,round(time.monotonic()-t,2),flush=True)

