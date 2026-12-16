"""Copie de visite des salles, avec ouvertures locales sur le tracé de la Merveille."""
from pathlib import Path
import sys,bpy,bmesh,argparse,math,os
from mathutils import Vector as V
base=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(base/'Atelier'))
from reperes import *
ap=argparse.ArgumentParser()
ap.add_argument('--origine',type=Path,default=base.parent/'Degre-nord-sud/Mont-Saint-Michel-Galerie.blend')
ap.add_argument('--sortie',type=Path,default=base/'Mont-Saint-Michel-Merveille.blend')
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
    ob=o.copy();ob.data=o.data.copy();ob.name='MV • '+o.name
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
    n=col.copy();n.name='MV • '+col.name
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
    s,v22,v19,ch=map(scene,['00','22','19','13'])
    bpy.context.window.scene=s;bpy.context.view_layer.update()
    bpy.data.scenes.remove(vide)
    ref=fixe(s.objects[ROLE]);pmref=fixe(s.objects[PROM])
    assert ((ref.inverted()@pmref).translation-V((-53.2,-33.12,0))).length<.002
    assert ((ref.inverted()@fixe(s.objects['CL • Repère du Cellier'])).translation-V((0,0,CELL))).length<.004
    commun=bpy.data.collections.new('MV • Liaisons de la Merveille')
    rep=bpy.data.objects.new('MV • Repère commun',None);commun.objects.link(rep)
    rep.matrix_world=ref
    rep['Principes']='Galerie sud, Gout plan du promenoir après restauration. Vis, Gout fig. 303 et Corroyer p. 155. Les girons et les niveaux intermédiaires sont restitués.'
    import ouvrage
    ouvrage.realiser(commun,rep)
    occ={}
    def taille(n,mat,volumes):
        o=s.objects[n]
        mod=decoupe(o,mat,volumes)
        if mod!=o:occ[o]=mod
    # Le premier arc de l’ancien vestibule est conservé.
    taille('Est • passage voûté et retour',pmref,[((27.69,-4.12,-.49),(31.,4.35,5.87))])
    taille('Calepinage • dalles de granit et joints',pmref,[((27.692,-4.,-.4),(31.,4.35,.016))])
    occ[s.objects['Est • porte au-delà de la travée']]=None
    taille('Galerie • Mur de soutènement • appareil et claveaux',ref,[((L-.02,-21.82,1.853),(D+.016,-20.42,4.565))])
    # Vantail et plaque de fond, sans toucher à la grande verrière à l'ouest.
    vol=[((-28.684,-4.913,-.069),(-26.976,-3.21,3.133))]
    for n in ('Ouest • Grand jour • huisseries et plombs','Joints des vantaux'):taille(n,ref,vol)
    taille('CL • Vers les Chevaliers',ref,[((-29.21,-4.48,CELL-.22),(-28.488,-2.88,CELL+3.45)),
        ((-28.51,-4.48,CELL+.85),(-27.424,-2.88,CELL+3.45))])
    # Libérer seulement l'intérieur du massif, derrière les parements.
    bloc=[((-32.393,-3.418,BAS-.05),(-29.691,-.665,2.725)),
          ((-30.43,-4.237,BAS-.071),(-28.467,-2.047,BAS+2.72)),
          ((-30.43,-4.708,-.08),(-28.467,-2.047,2.84))]
    for n in ['Merveille • salle des Chevaliers','Merveille ouest • Chevaliers et arcades sur la mer','Merveille ouest • Pignon nord','Merveille ouest • Portail des jardins','Merveille • mur des Chevaliers','Terrasse ouest et soubassements • Aquilon','Merveille']:
        taille(n,ref,bloc)
    # Garder les studios et les bibliothèques d’origine inchangés.
    cache={}
    def variante(c):
        if c not in cache:cache[c]=remplacer(c,occ)
        return cache[c]
    for sc in origine.values():
        if sc.name[:2] in ('00','01','02','03'):
            for c in list(sc.collection.children):
                r=variante(c)
                if c!=r:
                    sc.collection.children.unlink(c);sc.collection.children.link(r)
            sc.collection.children.link(commun)
            sc['Merveille']='Voir scène 23. Vis et galerie reconstituées sur les seuils des salles du master.'
    # Réutiliser les décors complets des scènes de visite sans additionner quatre soleils.
    v=bpy.data.scenes.new('23 • De la Roue à l’Aumônerie')
    v.use_fake_user=True
    v.collection.children.link(commun)
    for studio in [v22,ch,v19]:
        for c in studio.collection.children:
            if 'soleil de prise de vues' in c.name.lower() or 'Film de 15 secondes' in c.name:continue
            r=variante(c)
            if r not in list(v.collection.children):v.collection.children.link(r)
        for obj in studio.collection.objects:
            if obj.type=='LIGHT' and obj.data.type!='SUN' and obj not in list(v.objects):v.collection.objects.link(obj)
    for n in ('MV • Est • passage voûté et retour','MV • CL • Vers les Chevaliers','MV • Ouest • Grand jour • huisseries et plombs','MV • Galerie • Mur de soutènement • appareil et claveaux'):
        assert n in v.objects and n in s.objects,n
    bpy.context.window.scene=v;bpy.context.view_layer.update()
    from lumiere import eclairer
    eclairer(v,v22,rep)
    from mouvement import installer_camera
    installer_camera(v,v22,rep)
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
    assert len(bpy.data.scenes)==27
    bpy.ops.wm.save_as_mainfile(filepath=str(dest),compress=True,relative_remap=False)
    print(dest,dest.stat().st_size)
    if args.examen:
        from controle import verif,cadre
        xy=cadre(v);verif(v,xy,None);verif(s,xy,None)
if __name__=='__main__':installer()
