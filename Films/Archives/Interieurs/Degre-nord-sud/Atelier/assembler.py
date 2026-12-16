"""Master connecté. Réversible, bibliothèque de l'Aquilon préservée."""
from pathlib import Path
import sys,bpy,bmesh,argparse,math,os
from mathutils import Vector as V
base=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(base/'Atelier'))
from niveaux import *
ap=argparse.ArgumentParser()
ap.add_argument('--origine',type=Path,default=base.parent/'Aquilon/Mont-Saint-Michel-Aquilon.blend')
ap.add_argument('--module',type=Path,default=base/'Galerie-nord-sud.blend')
ap.add_argument('--sortie',type=Path,default=base/'Mont-Saint-Michel-Galerie.blend')
args=ap.parse_args()
dest=args.sortie.resolve()
assert not dest.exists(),'Choisir une sortie libre.'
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
    ob=o.copy();ob.data=o.data.copy();ob.name='NS • '+o.name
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
    n=col.copy();n.name='NS • '+col.name
    for o in list(n.objects):
        if o in subst:
            n.objects.unlink(o)
            if subst[o]:n.objects.link(subst[o])
    for k in list(n.children):
        c=remplacer(k,subst)
        if c!=k:n.children.unlink(k);n.children.link(c)
    return n
def poser(sc,source,autres):
    for c in list(sc.collection.children):
        if c in autres:
            sc.collection.children.unlink(c);sc.collection.children.link(autres[c])
    sc.collection.children.link(source)
def ident(nom,v):
    return next(c for c in v.collection.children if c.name==nom)
def scene(no,scs):
    return next(s for s in scs.values() if s.name.startswith(no+' •') and not s.name.endswith('Vues'))
def installer():
    vid=bpy.context.scene
    anc=charger(args.origine);studio=list(charger(args.module).values())[0]
    s=scene('00',anc)
    bpy.context.window.scene=s;bpy.context.view_layer.update()
    bpy.data.scenes.remove(vid)
    geom=ident('Galerie nord-sud',studio)
    ref=fixe(s.objects['Promenoir • repère de la Merveille']);chap=fixe(s.objects['SE • Repère de la chapelle'])
    module=fixe(studio.objects['NS • Repère du promenoir'])
    print('Originaux',ref,module)
    for v in (s,studio,scene('18',anc),scene('20',anc)):
        print('Éclairage',v.name,v.view_settings.exposure,[(c.name,len(c.all_objects)) for c in v.collection.children])
    assert max(((ref@V(p))-(module@V(p))).length for p in [(0,0,0),(0,-26,0)])<.005
    subst={s.objects['Ouest • retour de la galerie']:None}
    # Retirer le fond de l'ancienne amorce de galerie, sans toucher aux deux marches de la chapelle.
    for nom in ['SE • Parement • murs longitudinaux','SE • Joints à la chaux • enveloppe','SE • Galerie montante • accès et seuils']:
        o=s.objects[nom];nouveau=decoupe(o,chap,[((-.356,3.49,-.5),(2.412,4.998,3.737))])
        if o!=nouveau:subst[o]=nouveau
    ouvrages=[((O-.017,S-.033,BAS-.119),(E+.027,-3.234,4.05)),((O-.012,-3.29,-.12),(-1.117,N+.063,3.719)),
              ((E-.043,J-D-.034,BAS-.122),(6.531,J+D+.021,1.811)),((3.622,-25.361,-1.479),(5.12,-24.95,1.3))]
    for nom in ['Parvis • retrait derrière le promenoir','Saut-Gaultier • dégagement de la salle','Remblais et soutènements ouest • Aquilon','Versants et grève du Mont • Aquilon']:
        o=s.objects[nom];nouveau=decoupe(o,ref,ouvrages)
        if o!=nouveau:subst[o]=nouveau
    groupes={}
    for col in s.collection.children:
        v=remplacer(col,subst)
        if v!=col:groupes[col]=v
    for sc in anc.values():
        if sc.name[:2] in ['00','01','02','03']:
            poser(sc,geom,groupes)
            sc['Galerie nord-sud']='Du palier de Saint-Étienne aux portes du promenoir. Scène 22 • visite éclairée.'
    # Collections de décors communes aux deux secteurs. Les scènes historiques restent intactes.
    visite=studio.copy();visite.name='22 • De la Roue à l’Aquilon • 112 s';visite.use_fake_user=True
    visite.collection.children.unlink(ident('NS • Étude • limites',studio))
    for source in [scene('20',anc),scene('18',anc)]:
        for col in source.collection.children:
            g=groupes.get(col)
            if not g:g=remplacer(col,subst)
            if g not in list(visite.collection.children):visite.collection.children.link(g)
        for o in source.collection.objects:
            if o.type!='CAMERA' and o not in list(visite.objects):visite.collection.objects.link(o)
    bpy.context.window.scene=visite;bpy.context.view_layer.update()
    assert 'Ouest • retour de la galerie' not in s.objects and 'Ouest • retour de la galerie' not in visite.objects
    assert all(k in visite.objects for k in ['SE • Portillon ouvert sur le palier','Promenoir • repère de la Merveille','AQ • Repère du dallage'])
    from mouvement import installer_camera
    installer_camera(visite,scene('18',anc))
    from construire import apercu
    bpy.context.view_layer.update()
    apercu(visite)
    bpy.data.orphans_purge(do_local_ids=True,do_linked_ids=True,do_recursive=True)
    for lib in list(bpy.data.libraries):
        if not lib.users_id:bpy.data.libraries.remove(lib)
        elif not lib.parent:lib.filepath=bpy.path.relpath(lib.filepath,start=str(dest.parent))
    print('Liens',[(l.filepath,l.parent and l.parent.name) for l in bpy.data.libraries])
    print('Scènes',len(bpy.data.scenes),len(s.objects),len(visite.objects))
    assert len(bpy.data.scenes)==26
    bpy.ops.wm.save_as_mainfile(filepath=str(dest),compress=True,relative_remap=False)
    print(dest,dest.stat().st_size)
if __name__=='__main__':installer()
