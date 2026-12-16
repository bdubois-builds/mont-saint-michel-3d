"""Extraire la seule visite depuis la salle des Hôtes et rendre ses bibliothèques locales."""
from pathlib import Path
import bpy,sys,argparse
ap=argparse.ArgumentParser()
ap.add_argument('maitre',type=Path)
ap.add_argument('sortie',type=Path)
args=ap.parse_args()
assert not args.sortie.exists()
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.context.preferences.filepaths.save_version=0
nul=bpy.context.scene
with bpy.data.libraries.load(str(args.maitre.resolve()),link=False) as (src,dst):
    dst.scenes=[n for n in src.scenes if n.startswith('25 •')]
s,=dst.scenes
bpy.context.window.scene=s;bpy.data.scenes.remove(nul)
bpy.ops.object.make_local(type="ALL")
print('Décors',[(c.name,len(c.all_objects)) for c in s.collection.children])
s.use_fake_user=True
for scene in list(bpy.data.scenes):
    if scene!=s:bpy.data.scenes.remove(scene)
for o in list(bpy.data.objects):
    if o.type=='CAMERA' and o!=s.camera:bpy.data.objects.remove(o,do_unlink=True)
bpy.data.orphans_purge(do_local_ids=True,do_linked_ids=True,do_recursive=True)
for l in list(bpy.data.libraries):
    if not l.users_id:bpy.data.libraries.remove(l)
print('Résultat',len(s.objects),[l.filepath for l in bpy.data.libraries],s.camera)
assert len(bpy.data.libraries)==0 and s.camera and len(bpy.data.scenes)==1
bpy.context.view_layer.update()
for scr in bpy.data.screens:
    for ar in scr.areas:
        if ar.type=='VIEW_3D':
            a=ar.spaces.active;a.camera=s.camera;a.clip_start=.014;a.clip_end=1700;a.overlay.show_overlays=False
            a.shading.color_type='MATERIAL';a.shading.show_cavity=True
            a.region_3d.view_perspective='CAMERA'
bpy.ops.wm.save_as_mainfile(filepath=str(args.sortie.resolve()),compress=True)
print('Octets',args.sortie.stat().st_size)
