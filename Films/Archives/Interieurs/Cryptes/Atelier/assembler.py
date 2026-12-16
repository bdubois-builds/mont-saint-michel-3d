"""Copie de visite des salles, avec ouvertures locales sur le parcours des cryptes."""
from pathlib import Path
import sys,bpy,bmesh,argparse,math,os
from mathutils import Vector as V
base=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(base/'Atelier'))
from mouvement import AJOUT
ap=argparse.ArgumentParser()
ap.add_argument('--origine',type=Path,default=base.parent/'Merveille/Mont-Saint-Michel-Merveille.blend')
ap.add_argument('--sortie',type=Path,default=base/'Mont-Saint-Michel-Cryptes.blend')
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

def creuser(bm,mini,maxi):
    # Bissection locale des triangles aux six limites du dégagement.
    def chevauche(face):
        return all(max(v.co[i] for v in face.verts)>mini[i]-.00005 and min(v.co[i] for v in face.verts)<maxi[i]+.00005 for i in range(3))
    fs=[f for f in bm.faces if chevauche(f)]
    for i in range(3):
        for t in (mini[i],maxi[i]):
            coupes=[f for f in fs if min(v.co[i] for v in f.verts)<t-.000006 and max(v.co[i] for v in f.verts)>t+.000006]
            if coupes:
                sel=list(set(coupes+[e for f in coupes for e in f.edges]+[p for f in coupes for p in f.verts]))
                n=V((0,0,0));n[i]=1.
                out=bmesh.ops.bisect_plane(bm,geom=sel,dist=.000005,plane_co=n*t,plane_no=n)
                fs=list(set([f for f in fs if f.is_valid]+[f for f in out['geom'] if isinstance(f,bmesh.types.BMFace) and f.is_valid]))
    a=[]
    for f in fs:
        c=f.calc_center_median()
        if all(mini[i]<c[i]<maxi[i] for i in range(3)):a.append(f)
    if a:bmesh.ops.delete(bm,geom=a,context='FACES')
    return len(a)
def fixe(o):
    # Les objets liés et non évalués peuvent porter une matrice monde identité.
    if o.parent:return fixe(o.parent)@o.matrix_parent_inverse@o.matrix_basis
    return o.matrix_basis.copy()
def decoupe(o,mat,volumes):
    ob=o.copy();ob.data=o.data.copy();ob.name='CR • '+o.name
    transfo=mat.inverted()@fixe(o)
    bm=bmesh.new();bm.from_mesh(ob.data);bm.transform(transfo);bm.normal_update()
    nb=sum(creuser(bm,bas,haut) for bas,haut in volumes)
    print('Découpe',o.name,nb)
    if not nb:
        bm.free();bpy.data.objects.remove(ob);return o
    bm.transform(transfo.inverted());bm.normal_update();bm.to_mesh(ob.data);bm.free()
    ob.data.update()
    return ob
def remplacer(col,subst):
    if not any(o in subst for o in col.all_objects):return col
    n=col.copy();n.name='CR • '+col.name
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
    s,v23=map(scene,['00','23'])
    bpy.context.window.scene=s;bpy.context.view_layer.update()
    bpy.data.scenes.remove(vide)
    ref=fixe(v23.camera.parent)
    sm=fixe(s.objects['SM • Repère du transept sud'])
    ro=fixe(s.objects['Roue • axe du poulain'])
    gp=next(c for c in s.collection.children_recursive if 'La forêt de pierre' in c.name)
    crypte=next(c for c in s.collection.children_recursive if c.name=='Crypte Saint-Martin')
    assert abs((sm.inverted()@ro).translation.z+1.14)<.003
    commun=bpy.data.collections.new('CR • Liaisons sous le transept')
    rep=bpy.data.objects.new('CR • Repère de Saint-Martin',None);commun.objects.link(rep)
    rep.matrix_world=sm
    rep['Références']='Gout, t. II, niveau du promenoir après restauration. Corroyer, fig. 16. Nombre de marches, détail des paliers et des voûtes restitués.'
    import ouvrage
    ouvrage.realiser(commun,rep,sm.inverted()@ro)
    occ={}
    def taille(n,mat,volumes):
        o=s.objects[n]
        mod=decoupe(o,mat,volumes)
        if mod!=o:occ[o]=mod
    taille('Mur occidental, déambulatoire et chapelles',sm,[((9.716,4.562,.735),(10.535,6.124,3.388))])
    for nom in ('SM • Granit • nez des assises','SM • Joints • corps des murs'):
        taille(nom,sm,[((4.79,4.543,.731),(6.926,6.205,4.55)),((-9.544,-5.131,-.028),(-8.546,1.,6.16))])
    occ[s.objects['SM • Escalier ouest • retour du palier']]=None
    taille('Au-delà des portes • galerie basse',ro,[((3.952,15.186,-.041),(5.72,15.814,2.716))])
    taille('NS • Saut-Gaultier • dégagement de la salle',sm,[((-12.03,-3.486,.711),(-6.341,-.977,4.565)),
        ((-11.939,-1.12,1.158),(-9.891,2.435,4.566)),((-16.609,.494,-1.221),(-11.813,2.453,4.541)),
        ((-19.324,.267,-1.217),(-16.38,2.461,1.765))])
    # Conserver le barreaudage. La moitié nord glisse sur la moitié sud en position ouverte.
    grille=s.objects['Barreaudage • tubes et montants forgés.002']
    g=grille.copy();g.data=grille.data.copy();g.name='CR • Grille coulissante • deux vantaux repliés'
    tr=ro.inverted()@fixe(grille)
    import bmesh
    bm=bmesh.new();bm.from_mesh(g.data);bm.transform(tr)
    bmesh.ops.bisect_plane(bm,geom=bm.verts[:]+bm.edges[:]+bm.faces[:],plane_co=(0.,10.213,0.),plane_no=(0.,1.,0.),dist=.000001)
    nord=[f for f in bm.faces if f.calc_center_median().y>10.213]
    bmesh.ops.split_edges(bm,edges=[e for e in bm.edges if all(abs(v.co.y-10.213)<1e-5 for v in e.verts)])
    for p in set(v for f in nord for v in f.verts):p.co+=V((.084,-1.126,0))
    bm.transform(tr.inverted());bm.to_mesh(g.data);bm.free();g.data.update()
    occ[grille]=g
    # Recul du portillon de la travée nord uniquement, derrière le platelage de visite.
    for nom in ('Portillons • traverses et seuils de la fosse','Paumelles et loquets des portillons'):
        initial=s.objects[nom]
        n=initial.copy();n.data=initial.data.copy();n.name='CR • '+nom
        ouvrage.decaler(n,ro.inverted()@fixe(initial))
        occ[initial]=n
    cache={}
    def variante(c):
        if c not in cache:cache[c]=remplacer(c,occ)
        return cache[c]
    v=v23.copy();v.name='24 • Des Gros Piliers à l’Aumônerie';v.use_fake_user=True
    v.animation_data_clear()
    v.collection.objects.unlink(v23.camera)
    for c in (gp,crypte):v.collection.children.link(c)
    for sc in [v,*origine.values()]:
        if sc.name[:2] in ('00','01','02','03','24'):
            for c in list(sc.collection.children):
                r=variante(c)
                if c!=r:
                    sc.collection.children.unlink(c);sc.collection.children.link(r)
            sc.collection.children.link(commun)
            sc['Liaisons sud']='Scène 24. Coude, palier haut, volée restituée vers la porte nord de la Roue.'
    assert occ[grille] in list(v.objects) and grille in list(v23.objects)
    assert all(o in list(s.objects) for o in occ.values() if o)
    assert all(o in list(v.objects) for o in occ.values() if o and not o.name.startswith("CR • NS"))
    bpy.context.window.scene=v;bpy.context.view_layer.update()
    from lumiere import eclairer
    eclairer(v,v23,rep)
    from mouvement import installer_camera
    installer_camera(v,v23,ref.inverted()@sm,ref.inverted()@ro)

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
    assert len(bpy.data.scenes)==28
    bpy.ops.wm.save_as_mainfile(filepath=str(dest),compress=True,relative_remap=False)
    print(dest,dest.stat().st_size)
    if args.examen:
        from controle import verif,cadre
        xy=cadre(v)[:1848];verif(v,xy,True);verif(s,xy,True)
if __name__=='__main__':installer()
