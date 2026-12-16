"""Créer une nouvelle copie du master à partir du master autonome du Cellier."""
from pathlib import Path
import sys,bpy,argparse,hashlib
base=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(base/'Atelier'))

ap=argparse.ArgumentParser()
ap.add_argument('--base',type=Path,default=base.parent/'Mont-Saint-Michel-Cellier.blend')
ap.add_argument('--salle',type=Path,default=base/'Notre-Dame-sous-Terre.blend')
ap.add_argument('--sortie',type=Path,default=base.parent/'Mont-Saint-Michel-Notre-Dame.blend')
args=ap.parse_args()
sortie=args.sortie.resolve()
assert not sortie.exists(),'Choisir un fichier de sortie nouveau'
with args.base.open('rb') as f:
    provenance=hashlib.file_digest(f,'sha256').hexdigest()
    assert provenance=='2b9266b18e3cab9536785df26bc809ba69587c4756781bd43110fa26d9f12e0d',provenance
bpy.ops.wm.open_mainfile(filepath=str(args.base.resolve()),load_ui=False,use_scripts=False)
s=bpy.data.scenes['00 • Le Mont • master']
bpy.context.window.scene=s
dec=s.collection.children['Intérieurs • sept salles intégrées']
with bpy.data.libraries.load(str(args.salle.resolve()),link=False) as (src,dst):
    dst.scenes=list(src.scenes)
scenes=dst.scenes
assert len(scenes)==2
room=scenes[0].collection.children['Notre-Dame-sous-Terre']
dec.children.link(room)
dec.name='Intérieurs • huit salles intégrées'
for sc in scenes:
    sc.use_fake_user=True
    sc.name='17 • Notre-Dame-sous-Terre'+(' • 15 s' if len(sc.timeline_markers)==3 else ' • Vues')
    sc.render.filepath='//Rendus/'+sc.name.replace(' ','-')+'-'
    assert sc.camera and sc.camera.name in sc.objects
s['Notre-Dame-sous-Terre']='Église à deux nefs sous la partie occidentale. Éclairage des scènes 17 isolé. Position verticale hypothétique, accès non relié.'
bpy.context.preferences.filepaths.save_version=0
bpy.data.orphans_purge(do_local_ids=True,do_linked_ids=True,do_recursive=True)
for lib in list(bpy.data.libraries):
    if not lib.users_id:bpy.data.libraries.remove(lib)
assert len(bpy.data.libraries)==0 and len(bpy.data.scenes)==20
bpy.context.view_layer.update()
print('Scènes',len(bpy.data.scenes),'objets',len(s.objects),'images',len(bpy.data.images),flush=True)
bpy.ops.wm.save_as_mainfile(filepath=str(sortie),compress=True,relative_remap=True)
print('Fichier',sortie,sortie.stat().st_size,flush=True)
