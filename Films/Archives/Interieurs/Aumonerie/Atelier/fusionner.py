"""Ajout de Saint-Étienne et de l’Aumônerie au master à quatre salles complémentaires.
Exécution Python avec bpy ou dans l'éditeur de texte Blender.
Les trois fichiers sources restent intacts. Un résultat existant est refusé.
"""
import bpy,math,sys,os,hashlib,argparse
from pathlib import Path
BASE=Path(__file__).resolve().parents[1] if '__file__' in globals() else Path(bpy.data.filepath).parent
sys.path.insert(0,str(BASE/'Atelier'))
import percements
ORIGINAL='caf60ee384c77b035e218daa5956cf900497fd2d90d470c750ef041c49018ff3'
TITRE='00 • Le Mont • master'
DECO='Intérieurs • quatre salles intégrées'
ROUE='Salle de la Roue'
MUR='Ouest • vers la chapelle'
def lie(master):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    vide=bpy.context.scene
    with bpy.data.libraries.load(str(master),link=True,relative=False) as (src,dst):
        dst.scenes=list(src.scenes)
    print('Lecture des scènes liées',len(dst.scenes),flush=True)
    # Les scènes et seuls les trois niveaux qui changent sont copiés en local.
    # Les objets du Mont restent des liens directs vers la bibliothèque vérifiée.
    dec=bpy.data.collections[DECO]
    roue=dec.children[ROUE]
    murs=next(c for c in roue.children if c.objects.get(MUR))
    cop={}
    for c in [murs,roue,dec]:
        d=c.copy()
        for j in list(d.children):
            if j in cop:
                d.children.unlink(j);d.children.link(cop[j])
        if c==murs:d.objects.unlink(d.objects[MUR])
        cop[c]=d
    copies={}
    for sc in dst.scenes:
        s=sc.copy();s.use_fake_user=True
        s.name=sc.name
        copies[sc.name]=s
        for c in list(s.collection.children):
            if c in cop:s.collection.children.unlink(c);s.collection.children.link(cop[c])
    bpy.context.window.scene=copies[TITRE]
    bpy.data.scenes.remove(vide)
    for sc in dst.scenes:bpy.data.scenes.remove(sc)
    return cop[dec],cop[roue]
def autonome(master):
    bpy.ops.wm.open_mainfile(filepath=str(master),load_ui=False,use_scripts=False)
    dec=bpy.data.collections[DECO]
    roue=dec.children[ROUE]
    bpy.data.objects.remove(roue.all_objects[MUR],do_unlink=True)
    return dec,roue
def fusion(master,chapelle,aumonerie,sortie,liaison):
    assert not sortie.exists(),str(sortie)+' existe. Choisir une nouvelle destination.'
    with master.open('rb') as f:assert hashlib.file_digest(f,'sha256').hexdigest()==ORIGINAL,'La version du master diffère de celle utilisée pour les raccords.'
    dec,roue=(lie if liaison else autonome)(master)
    dec.name='Intérieurs • six salles intégrées'
    assert len(bpy.data.scenes)==12
    with bpy.data.libraries.load(str(chapelle),link=False) as (src,dst):dst.scenes=list(src.scenes)
    root=next(c for c in dst.scenes[0].collection.children if c.name=='Chapelle Saint-Étienne')
    dec.children.link(root)
    for s in dst.scenes:
        copie=next(c for c in s.collection.children if c.name.startswith('Contrechamp • Roue'))
        s.collection.children.unlink(copie)
        s.collection.children.link(roue)
        s.use_fake_user=True
        s.name='14 • Saint-Étienne'+(' • 15 s' if len(s.timeline_markers)==3 else ' • Vues')
        s.render.filepath='//Rendus/'+s.name.replace(' ','-')+'-'
    for s in bpy.data.scenes:
        if s.name.startswith('11 • Roue'):s.collection.children.link(root)
        assert s.camera and s.camera.name in s.objects,(s.name,s.camera)
        assert MUR not in s.objects
    with bpy.data.libraries.load(str(aumonerie),link=False) as (src,dst):dst.scenes=list(src.scenes)
    assert len(dst.scenes)==2
    salle=dst.scenes[0].collection.children['Aumônerie']
    # Les éclairages d'appoint ne doivent pas blanchir les jours depuis la baie.
    # L'architecture est partagée avec le vol, les deux studios gardent toutes les lampes.
    eclairage=salle.children['AU 09 • Éclairage']
    salle.children.unlink(eclairage)
    dec.children.link(salle)
    for s in dst.scenes:
        s.collection.children.link(eclairage)
        s.use_fake_user=True
        s.name='15 • Aumônerie'+(' • 15 s' if len(s.timeline_markers)==3 else ' • Vues')
        s.render.filepath='//Rendus/'+s.name.replace(' ','-')+'-'
    percements.appliquer(liaison)
    principal=bpy.data.scenes[TITRE]
    principal['Aumônerie']='Deux nefs, sept travées, huit baies. Le Cellier est fermé et le degré nord-ouest est partiel.'
    bpy.context.window.scene=principal
    bpy.context.preferences.filepaths.save_version=0
    principal['Saint-Étienne']='Escalier vers la Roue, travées et autel. Les passages ouest et nord sont partiels.'
    bpy.data.orphans_purge(do_local_ids=True,do_linked_ids=True,do_recursive=True)
    # Une bibliothèque temporaire reste parfois en mémoire pendant un append.
    # Seuls les identifiants réellement liés sont enregistrés par Blender.
    for lib in list(bpy.data.libraries):
        print(lib.name,lib.users,len(lib.users_id),flush=True)
        if Path(lib.filepath).resolve() in (chapelle,aumonerie):
            assert not lib.users_id,[o.name for o in lib.users_id][:7]
            bpy.data.libraries.remove(lib)
        elif liaison and Path(lib.filepath).resolve()==master:
            lib.filepath="//"+os.path.relpath(master,sortie.parent)
        else:raise ValueError(lib.filepath)
    for w in bpy.data.screens:
        for ar in w.areas:
            if ar.type=='VIEW_3D':
                v=ar.spaces.active;v.camera=principal.camera;v.clip_start=.05;v.clip_end=18000
                v.overlay.show_overlays=False;v.region_3d.view_perspective='CAMERA';v.shading.color_type='MATERIAL'
    bpy.context.view_layer.update()
    print('Scènes',len(bpy.data.scenes),'objets',len(principal.objects),'images',len(bpy.data.images),flush=True)
    bpy.ops.wm.save_as_mainfile(filepath=str(sortie),compress=True,relative_remap=False)
    print('Fichier',sortie,sortie.stat().st_size,flush=True)
if __name__=='__main__':
    ap=argparse.ArgumentParser(description='Intégrer la chapelle et l’Aumônerie dans une nouvelle copie du Mont')
    ap.add_argument('--lie',action='store_true')
    ap.add_argument('--base',type=Path,default=BASE.parent/'Master-Mont'/'Mont-Saint-Michel-Master.blend')
    ap.add_argument('--chapelle',type=Path,default=(BASE/'Sources' if (BASE/'Sources'/'Chapelle-Saint-Etienne.blend').is_file() else BASE.parent/'Saint-Etienne')/'Chapelle-Saint-Etienne.blend')
    ap.add_argument('--salle',type=Path,default=BASE/'Aumonerie.blend')
    ap.add_argument('--sortie',type=Path,default=BASE/'Mont-Saint-Michel-avec-Aumonerie.blend')
    args=ap.parse_args((sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else []) if not bpy.app.background or 'blender' in Path(sys.argv[0]).stem.lower() else sys.argv[1:])
    fusion(args.base.resolve(),args.chapelle.resolve(),args.salle.resolve(),args.sortie.resolve(),args.lie)
