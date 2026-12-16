"""Copie de visite des salles, avec ouvertures locales sur le parcours du cloître."""
from pathlib import Path
import sys,bpy,bmesh,argparse,math,os
from mathutils import Vector as V
base=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(base/'Atelier'))
from mouvement import AJOUT
ap=argparse.ArgumentParser()
ap.add_argument('--origine',type=Path,default=base.parent/'Refectoire/Mont-Saint-Michel-Refectoire.blend')
ap.add_argument('--sortie',type=Path,default=base/'Mont-Saint-Michel-Cloitre.blend')
ap.add_argument("--liens",type=Path,help="Dossier final pour les chemins relatifs en cas de compression différée")
ap.add_argument("--examen",action="store_true")
args=ap.parse_args()
dest=args.sortie.resolve()
assert not dest.exists() or args.examen,"Choisir une sortie libre"
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.context.preferences.filepaths.save_version=0
def charger(path):
    with bpy.data.libraries.load(str(path.resolve()),link=True,relative=False) as (src,dst):
        dst.scenes=list(src.scenes)
    res={}
    for sc in dst.scenes:
        nom=sc.name;nouveau=sc.copy()
        nouveau.use_fake_user=True;nouveau.name=nom
        res[nom]=nouveau
    for sc in dst.scenes:bpy.data.scenes.remove(sc)
    print('Bibliothèque',path,len(res))
    return res

def fixe(o):
    # Les objets liés et non évalués peuvent porter une matrice monde identité.
    if o.parent:return fixe(o.parent)@o.matrix_parent_inverse@o.matrix_basis
    return o.matrix_basis.copy()
def installer():
    vide=bpy.context.scene
    origine=charger(args.origine)
    def scene(n):return next(s for n0,s in origine.items() if n0.startswith(n+' •') and not n0.endswith('Vues'))
    s,v26=map(scene,['00','26'])
    bpy.context.window.scene=s;bpy.context.view_layer.update()
    bpy.data.scenes.remove(vide)
    ref=fixe(v26.camera.parent)
    rep=s.objects['HT • Repère des Hôtes']
    ht=fixe(rep)
    v=v26.copy();v.name='27 • Du cloître à l’Aumônerie';v.use_fake_user=True
    v.animation_data_clear()
    v.collection.objects.unlink(v26.camera)
    from passage import ajouter
    ajouter(s,v,rep)
    bpy.context.window.scene=v;bpy.context.view_layer.update()
    from lumiere import eclairer
    eclairer(v,v26,rep)
    from mouvement import installer_camera
    installer_camera(v,v26,ref.inverted()@ht)
    v.frame_set(1)
    print('Décors',[(c.name,len(c.all_objects)) for c in v.collection.children])
    bpy.context.view_layer.update()
    for scr in bpy.data.screens:
        for area in scr.areas:
            if area.type=='VIEW_3D':
                a=area.spaces.active;a.camera=v.camera;a.clip_start=.014;a.clip_end=2200
                a.overlay.show_overlays=False;a.region_3d.view_perspective='CAMERA'
                a.shading.color_type='MATERIAL';a.shading.show_cavity=True
    bpy.data.orphans_purge(do_local_ids=True,do_linked_ids=True,do_recursive=True)
    for lib in list(bpy.data.libraries):
        if not lib.users_id:bpy.data.libraries.remove(lib)
        elif not lib.parent:lib.filepath=bpy.path.relpath(lib.filepath,start=str((args.liens or dest.parent).resolve()))
    print('Liens',[(l.filepath,l.parent and l.parent.name) for l in bpy.data.libraries])
    print('Scènes',len(bpy.data.scenes),len(s.objects),len(v.objects))
    assert len(bpy.data.scenes)==31
    bpy.ops.wm.save_as_mainfile(filepath=str(dest),compress=True,relative_remap=False)
    print(dest,dest.stat().st_size)
    if args.examen:
        from controle import verif,cadre
        xy=cadre(v)[:AJOUT*24+24];verif(v,xy,True,4);verif(s,xy,True,4)
if __name__=='__main__':installer()
