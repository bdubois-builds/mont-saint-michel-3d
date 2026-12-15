"""Relie l'atelier intérieur et le décor du film, sans écrire dans les originaux."""
from pathlib import Path
import bpy,bmesh,math,sys
from mathutils import Matrix,Vector
base=Path(__file__).resolve().parent.parent
interieur=base/'Salle-des-Chevaliers.blend'
film=base.parent/'Tournage'/'Traverse-Tournage.blend'
mur='Merveille • mur des Chevaliers'

def alleger(o):
    """Les 4 blocs de l'enveloppe sont indépendants. Conserver tout le
    chaînage supérieur et les deux retours. Seule la partie centrale du
    premier bloc est remplacée par le parement intérieur percé."""
    assert len(o.data.polygons)==24
    me=o.data.copy()
    origine=Vector((0.,39.98,70.35))
    rot=Matrix.Rotation(math.atan(.104),3,'Z')
    inv=o.matrix_world.inverted()
    b=bmesh.new();b.from_mesh(me)
    b.faces.ensure_lookup_table()
    depart=list({v for f in list(b.faces)[:6] for v in f.verts})
    assert len(depart)==8
    geo=depart+list({e for v in depart for e in v.link_edges})+list(b.faces)[:6]
    copie=bmesh.ops.duplicate(b,geom=geo)
    arr=[v for v in copie['geom'] if isinstance(v,bmesh.types.BMVert)]
    for bloc,signe,x in [(depart,1,-27.242),(arr,-1,.537)]:
        for v in bloc:
            local=rot.transposed()@(o.matrix_world@v.co-origine)
            if local.x*signe>0:
                local.x=x
                v.co=inv@(origine+rot@local)
    b.to_mesh(me);b.free()
    me.update()
    assert len(me.polygons)==30 and not me.validate()
    return me

def incorporer(master,out):
    # Pour produire un seul fichier autonome sur un poste disposant de la place nécessaire.
    bpy.ops.wm.open_mainfile(filepath=str(master),load_ui=False,use_scripts=False)
    s=bpy.context.scene
    o=s.objects[mur]
    o.data=alleger(o)
    with bpy.data.libraries.load(str(interieur),link=False) as (a,b):
        b.collections=['Salle des Chevaliers']
    c=b.collections[0];s.collection.children.link(c)
    s['Salle ajoutée']=c.name
    bpy.context.view_layer.update()
    assert len([o for o in s.objects if o.name.startswith('Pile libre •')])==15
    for lib in list(bpy.data.libraries):
        if not lib.users_id:
            bpy.data.libraries.remove(lib)
        else:
            raise RuntimeError((lib.filepath,[a.name for a in lib.users_id][:5]))
    if out is None:
        print('Vérification en mémoire',len(s.objects),'objets et aucune bibliothèque liée.')
        return
    bpy.ops.wm.save_as_mainfile(filepath=str(out),compress=True)

def raccorder(master,out):
    bpy.ops.wm.open_mainfile(filepath=str(interieur),load_ui=True,use_scripts=False)
    sc=bpy.context.scene
    with bpy.data.libraries.load(str(master),link=True,relative=True) as (a,b):
        b.scenes=['La Traversée']
    ex=b.scenes[0]
    assert ex is not None
    groupe=bpy.data.collections.new('Le Mont • décor lié au film')
    sc.collection.children.link(groupe)
    for lot in ex.collection.children:
        if lot.name!='Abbaye':
            groupe.children.link(lot)
            continue
        local=bpy.data.collections.new('Abbaye • raccord au scriptorium')
        groupe.children.link(local)
        for sous in lot.children:local.children.link(sous)
        for ob in lot.objects:
            if ob.name==mur:
                nouveau=ob.copy();nouveau.data=alleger(ob)
                nouveau.name='Merveille • liaisons autour des baies'
                local.objects.link(nouveau)
            else:local.objects.link(ob)
    for ob in ex.collection.objects:groupe.objects.link(ob)
    sc.frame_set(398)
    sc.name='Le Mont • Salle des Chevaliers'
    sc['Géométrie extérieure']='Bibliothèque liée, façade conservée. Le mur de doublage du nord est évidé dans la copie locale.'
    sc['Dépendance']=ex.library.filepath
    bpy.context.view_layer.update()
    assert mur not in sc.objects
    assert len(sc.objects)==len(ex.objects)+len(bpy.data.collections['Salle des Chevaliers'].all_objects)
    print('Objets de la scène',len(sc.objects),sc['Dépendance'])
    bpy.ops.wm.save_as_mainfile(filepath=str(out),compress=True,relative_remap=True)

if __name__=='__main__':
    bpy.context.preferences.filepaths.save_version=0
    args=sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else []
    if args:film=Path(args[0]).resolve()
    if not film.is_file():raise FileNotFoundError(film)
    if len(args)>1:
        out=Path(args[1]).resolve()
        assert not out.exists() and out.suffix=='.blend'
        incorporer(film,out)
    else:raccorder(film,base/'Mont-et-Chevaliers.blend')
