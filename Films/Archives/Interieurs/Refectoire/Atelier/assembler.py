"""Copie de visite des salles, avec ouvertures locales sur le parcours du réfectoire."""
from pathlib import Path
import sys,bpy,bmesh,argparse,math,os
from mathutils import Vector as V
base=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(base/'Atelier'))
from mouvement import AJOUT
ap=argparse.ArgumentParser()
ap.add_argument('--origine',type=Path,default=base.parent/'Hotes/Mont-Saint-Michel-Hotes.blend')
ap.add_argument('--sortie',type=Path,default=base/'Mont-Saint-Michel-Refectoire.blend')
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
def remplacer(col,subst):
    if not any(o in subst for o in col.all_objects):return col
    n=col.copy();n.name='RF • '+col.name
    for o in list(n.objects):
        if o in subst:
            n.objects.unlink(o)
            if subst[o]:n.objects.link(subst[o])
    for k in list(n.children):
        c=remplacer(k,subst)
        if c!=k:n.children.unlink(k);n.children.link(c)
    return n
def installer():
    vide=bpy.context.scene
    origine=charger(args.origine)
    def scene(n):return next(s for n0,s in origine.items() if n0.startswith(n+' •') and not n0.endswith('Vues'))
    s,v25=map(scene,['00','25'])
    bpy.context.window.scene=s;bpy.context.view_layer.update()
    bpy.data.scenes.remove(vide)
    ref=fixe(v25.camera.parent)
    rep=s.objects['HT • Repère des Hôtes']
    ht=fixe(rep)
    v=v25.copy();v.name='26 • Du réfectoire à l’Aumônerie';v.use_fake_user=True
    v.animation_data_clear()
    v.collection.objects.unlink(v25.camera)
    for c in s.collection.children_recursive:
        if c.name.startswith('Réfectoire • '):
            v.collection.children.link(c)
            print('Décor',c.name,len(c.all_objects))
            for o in c.all_objects:
                if o.type=='MESH' and 'Mur ' in o.name:
                    for m in o.data.materials:
                        if 'grisaille' in m.name:
                            print(m.name,[(n.type,n.label) for n in m.node_tree.nodes if n.type.startswith('BSDF') or n.type=='EMISSION'])
    for o in s.objects:
        if o.name.startswith('Réfectoire • banquettes'):v.collection.objects.link(o)
    print('Soleils',[(o.name,o.hide_render) for o in v.objects if o.type=='LIGHT' and o.data.type=='SUN'])
    import ouvrage
    ouvrage.ajouter(s,v,rep,remplacer)
    bpy.context.window.scene=v;bpy.context.view_layer.update()
    from lumiere import eclairer
    eclairer(v,v25,rep)
    from mouvement import installer_camera
    installer_camera(v,v25,ref.inverted()@ht)
    v.frame_set(1)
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
    assert len(bpy.data.scenes)==30
    bpy.ops.wm.save_as_mainfile(filepath=str(dest),compress=True,relative_remap=False)
    print(dest,dest.stat().st_size)
    if args.examen:
        from controle import verif,cadre
        xy=cadre(v)[:AJOUT*24+24];verif(v,xy,True,3);verif(s,xy,True,3)
if __name__=='__main__':installer()
