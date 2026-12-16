"""Créer une nouvelle copie du master à partir de la version de l’Aumônerie."""
from pathlib import Path
import sys,bpy,argparse,hashlib
base=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(base/'Atelier'))
import percements
ap=argparse.ArgumentParser()
ap.add_argument('--base',type=Path,default=base.parent/'Aumonerie/Master-lie.blend')
ap.add_argument('--salle',type=Path,default=base/'Cellier.blend')
ap.add_argument('--sortie',type=Path,default=base/'Master-lie.blend')
args=ap.parse_args()
sortie=args.sortie.resolve()
assert not sortie.exists(),'Choisir un fichier de sortie nouveau'
with args.base.open('rb') as f:
    provenance=hashlib.file_digest(f,'sha256').hexdigest()
    bibliotheques={'ccb6b303ee6da3e6ebce929690e8318c7d77d7e84981482bfbade0966521638f':1,
                   '481124d9f0b9bcbf6bde04be9aecf56b206aea46cf33630a29443237370e38c8':0}
    assert provenance in bibliotheques
bpy.ops.wm.open_mainfile(filepath=str(args.base.resolve()),load_ui=False,use_scripts=False)
s=bpy.data.scenes['00 • Le Mont • master']
bpy.context.window.scene=s
old={o.name:o for o in s.objects if o.name.startswith('AU ')}
dec=s.collection.children['Intérieurs • six salles intégrées']
with bpy.data.libraries.load(str(args.salle.resolve()),link=False) as (src,dst):
    dst.scenes=list(src.scenes)
    dst.collections=['CL • Revers fermé']
ferme=dst.collections[0]
scenes=dst.scenes
assert len(scenes)==2 and ferme
room=scenes[0].collection.children['Cellier']
view=scenes[0].collection.children['CL • Contrechamp ouvert']
for obj in list(view.objects):
    if not obj.name.startswith('AU '):continue
    original=old[obj['Source AU']]
    view.objects.unlink(obj);view.objects.link(original)
view.objects['CL • Revers ouvert'].parent=old['AU • Repère de l’Aumônerie']
ecl=room.children['CL 09 • Éclairage']
room.children.unlink(ecl)
dec.children.link(room);dec.children.link(ferme);ferme.use_fake_user=False
dec.name='Intérieurs • sept salles intégrées'
for sc in scenes:
    sc.collection.children.link(ecl)
    sc.use_fake_user=True
    sc.name='16 • Cellier'+(' • 15 s' if len(sc.timeline_markers)==3 else ' • Vues')
    sc.render.filepath='//Rendus/'+sc.name.replace(' ','-')+'-'
    assert sc.camera and sc.camera.name in sc.objects
percements.appliquer(s)
s['Cellier']='Trois nefs, sept travées, cinq jours au nord. Le passage vers l’Aumônerie est ouvert dans les scènes 16 uniquement.'
bpy.context.preferences.filepaths.save_version=0
bpy.data.orphans_purge(do_local_ids=True,do_linked_ids=True,do_recursive=True)
for lib in list(bpy.data.libraries):
    if not lib.users_id:bpy.data.libraries.remove(lib)
assert len(bpy.data.libraries)==bibliotheques[provenance] and len(bpy.data.scenes)==18
bpy.context.view_layer.update()
print('Scènes',len(bpy.data.scenes),'objets',len(s.objects),'images',len(bpy.data.images),flush=True)
bpy.ops.wm.save_as_mainfile(filepath=str(sortie),compress=True,relative_remap=True)
print('Fichier',sortie,sortie.stat().st_size,flush=True)
