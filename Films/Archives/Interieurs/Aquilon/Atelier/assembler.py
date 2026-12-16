"""Master de visite non destructif. Deux sources relatives. Option --autonome pour intégrer les bibliothèques."""
from pathlib import Path
import sys,bpy,bmesh,argparse,hashlib,math
from mathutils import Vector as V
base=Path(__file__).resolve().parents[1]
ap=argparse.ArgumentParser()
ap.add_argument('--origine',type=Path,default=base.parent/'Mont-Saint-Michel-Notre-Dame.blend')
ap.add_argument('--module',type=Path,default=base/'Aquilon-et-Promenoir.blend')
ap.add_argument('--sortie',type=Path,default=base/'Mont-Saint-Michel-Aquilon.blend')
ap.add_argument('--autonome',action='store_true')
args=ap.parse_args()
dest=args.sortie.resolve()
assert not dest.exists(),'Choisir un nom de fichier libre'
with args.origine.open('rb') as f:
    assert hashlib.file_digest(f,'sha256').hexdigest()=='b021b08bdd21e7235b6b181f10588e15c4cd22ecae1fcb5295c363501dedca04'
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.context.preferences.filepaths.save_version=0
def charger(path):
    with bpy.data.libraries.load(str(path.resolve()),link=not args.autonome,relative=False) as (src,dst):
        dst.scenes=list(src.scenes)
    res={}
    for sc in dst.scenes:
        nom=sc.name
        nouveau=sc.copy() if sc.library else sc
        nouveau.use_fake_user=True;nouveau.name=nom
        res[nom]=nouveau
    for sc in dst.scenes:
        if sc.library:bpy.data.scenes.remove(sc)
    print('Reprise de',path,len(res),'scènes')
    return res
def fil(c,nom):
    return next(k for k in c.children if k.name==nom or k.name.startswith(nom+'.'))
def co(c,nom):
    return next(k for k in c.objects if k.name==nom or k.name.startswith(nom+'.'))
def cloner(groupe,nom):
    clone=groupe.copy();clone.name=nom;return clone
def echange(parent,a,b):
    parent.children.unlink(a);parent.children.link(b)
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
def fond(o,rep):
    ob=o.copy();ob.data=o.data.copy()
    ob.name=o.name+' • Aquilon'
    tm=rep.inverted()@fixe(o)
    bm=bmesh.new();bm.from_mesh(ob.data);bm.transform(tm);bm.normal_update()
    print('Surface',o.name,len(bm.faces),'faces')
    nb=0
    for u,v in [((-.085,-3.383,-6.514),(16.55,3.353,-.287)),((-4.826,-4.314,-8.01),(.188,3.436,-4.62)),
                ((-.09,-2.593,-8.01),(2.451,-.742,-6.421)),((16.449,-2.892,-3.561),(21.851,-1.425,-.115)),
                ((2.254,3.316,-5.493),(6.22,4.666,-3.025)),((8.239,3.31,-4.721),(10.755,4.451,-2.046))]:
        nb+=creuser(bm,u,v)
    print('Dans l’emprise de la maçonnerie',nb)
    assert nb>0,ob.name
    bm.transform(tm.inverted());bm.normal_update();bm.to_mesh(ob.data);bm.free();ob.data.update()
    ob['Intervention']='Retrait de la seule peau de terrain dans les volumes de la crypte et de l’escalier.'
    return ob
def ramener(o):
    # Le portillon tourne autour de son axe sud. Les deux potelets restent en place.
    c=o.copy();c.data=o.data.copy();c.name='SE • Portillon ouvert sur le palier'
    x0=12.45+.802;y0=-1.685-.571
    for v in c.data.vertices:
        x,y,z=v.co
        if z<1.298 or z>2.01 or min(abs(y-y0),abs(y-y0-1.144))<.057 and abs(x-x0)>.027:continue
        v.co.x=x0+y-y0
        v.co.y=y0-(x-x0)
    c.data.update()
    return c
def remplacement(col,repl):
    # Seules les branches qui contiennent les trois fermetures sont dupliquées.
    if not any(o in repl for o in col.all_objects):return col
    cp=cloner(col,'Visite • '+col.name)
    for o in list(cp.objects):
        if o in repl:
            cp.objects.unlink(o)
            if repl[o]:cp.objects.link(repl[o])
    for c in list(cp.children):
        k=remplacement(c,repl)
        if k!=c:echange(cp,c,k)
    return cp
if args.autonome:
    # Ouvrir le gros fichier directement. Seule la nouvelle salle doit être ajoutée.
    bpy.ops.wm.open_mainfile(filepath=str(args.origine.resolve()),load_ui=False,use_scripts=False)
    vid=None
    anc={sc.name:sc for sc in bpy.data.scenes}
    print("Master de départ",len(anc),"scènes")
else:
    vid=bpy.context.scene
    anc=charger(args.origine)
modules=charger(args.module)
s=anc['00 • Le Mont • master']
aq=modules['18 • Aquilon • Vues']
bpy.context.window.scene=s;bpy.context.view_layer.update()
if vid is not None:bpy.data.scenes.remove(vid)
dec=fil(s.collection,'Intérieurs • huit salles intégrées')
dec2=cloner(dec,'Intérieurs • neuf salles intégrées')
pm=fil(aq.collection,'Promenoir des moines')
salle=fil(aq.collection,'Salle de l’Aquilon')
echange(dec2,fil(dec,'Promenoir des moines'),pm);dec2.children.link(salle)
# Ouverture réversible du Cellier dans le master de visite.
au=fil(dec,'Aumônerie')
revers=next(o for sc in anc.values() if sc.name.startswith('16 •') for o in sc.objects if o.name=='CL • Revers ouvert')
repl={s.objects[n]:None for n in ['AU • Cellier • ferrures','AU • Cellier • vantaux']}
repl[s.objects['AU • Cellier • arc et tableaux']]=revers
echange(dec2,au,remplacement(au,repl))
dec2.children.unlink(fil(dec,'CL • Revers fermé'))
se=fil(dec,'Chapelle Saint-Étienne')
port=s.objects['SE • Portillon bas • palier du poulain']
se_ouvert=remplacement(se,{port:ramener(port)})
echange(dec2,se,se_ouvert)
# Lit de mortier derrière les petits joints des claveaux dans le passage biais.
mesh=bpy.data.meshes.new('SE • Blocage au-dessus de la porte biaise')
vs=[(x,y,z) for z in (3.437,3.581) for x,y in [(12.776,-2.414),(14.701,-2.414),(14.701,-.953),(12.776,-.953)]]
mesh.from_pydata(vs,[],[(3,2,1,0),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)])
enduit=bpy.data.materials.new('SE • Mortier de reprise');enduit.diffuse_color=(.331,.296,.244,1);mesh.materials.append(enduit)
clef=bpy.data.objects.new(mesh.name,mesh);clef.parent=s.objects['SE • Repère de la chapelle'];se_ouvert.objects.link(clef)

rep=fixe(s.objects['Promenoir • repère de la Merveille'])
print('PM',rep)
copies={dec:dec2}
for col,n in [('Relief','Versants et grève du Mont'),('Abbaye','Remblais et soutènements ouest'),('Abbaye','Terrasse ouest et soubassements')]:
    groupe=fil(s.collection,col)
    cp=copies[groupe] if groupe in copies else cloner(groupe,col+' • visite')
    obj=co(groupe,n)
    mod=fond(obj,rep)
    cp.objects.unlink(obj);cp.objects.link(mod)
    copies[groupe]=cp
for sc in anc.values():
    if sc.name[:2] not in ('00','01','02','03'):continue
    for old,new in copies.items():
        echange(sc.collection,old,new)
    sc['Aquilon']='Escalier et passage vers le promenoir en place. Vues éclairées et descente continue dans les scènes 18.'
    sc['Passages']='Mode de visite ouvert sur le seuil Cellier – Aumônerie et au portillon de Saint-Étienne. Les studios 10 à 17 conservent leurs états.'
    sc['Cellier']='Le seuil de l’Aumônerie est ouvert dans les scènes générales et les vues 16.'
# Deux raccords filmables, avec les mêmes géométries que celles de la visite.
def mouvement(studio,n,origine,fn,temps):
    v=studio.copy();v.name=n;v.use_fake_user=True
    v.timeline_markers.clear();v.frame_start=1;v.frame_end=24*temps;v.render.fps=24;v.render.fps_base=1
    v.render.resolution_x=2560;v.render.resolution_y=1440;v.render.resolution_percentage=100
    v.render.filepath='//Rendus/Passage-'+n[:2]+'-'
    m=bpy.data.cameras.new(n);m.clip_start=.016;m.clip_end=1500;m.lens=19.5
    o=bpy.data.objects.new(n,m);o.parent=s.objects[origine];v.collection.objects.link(o);v.camera=o
    for i in range(1,v.frame_end+1):
        t=(i-1)/(v.frame_end-1)
        k=t-.71*math.sin(t*math.tau)/math.tau
        a,az,inc=fn(k)
        o.location=a;o.rotation_euler=(math.radians(90+inc),0,math.radians(-90+az))
        o.keyframe_insert(data_path='location',frame=i);o.keyframe_insert(data_path='rotation_euler',frame=i)
    for fc in o.animation_data.action.fcurves:
        for pt in fc.keyframe_points:pt.interpolation='LINEAR'
    v.frame_set(1);return v
def passage_cl(k):
    return (-3.4+5.72*k,31.51+1.546-39.98/math.hypot(1,.104),1.433+.11*k),1.8-13.1*k**2,3.4+3.5*k**3
def passage_se(k):
    x=9.4+6.26*k
    def rampe(x):return min(1.,max(0.,(x-11.186)/(7*.261)))*1.167
    z=sum(rampe(x+t*.05) for t in range(-6,7))/13
    return (x,-1.685,z+1.414),1.8+16.2*k**4,4.1+8*math.sin(k*math.pi*2)+6.1*k**4
v19=mouvement(anc['16 • Cellier • Vues'],'19 • Du Cellier à l’Aumônerie • 9 s','CL • Repère du Cellier',passage_cl,9)
for ob in anc['15 • Aumônerie • Vues'].objects:
    if ob.type=='LIGHT' and ob.name not in v19.objects:v19.collection.objects.link(ob)
v20=mouvement(anc['14 • Saint-Étienne • Vues'],'20 • De Saint-Étienne à la Roue • 10 s','SE • Repère de la chapelle',passage_se,10)
echange(v20.collection,se,se_ouvert)
bpy.context.window.scene=s
for e in bpy.data.screens:
    for area in e.areas:
        if area.type!='VIEW_3D':continue
        v=area.spaces.active;v.camera=s.camera;v.clip_start=.023;v.clip_end=18000
        v.region_3d.view_perspective='CAMERA';v.overlay.show_overlays=False
        v.shading.color_type='MATERIAL'
bpy.data.orphans_purge(do_local_ids=True,do_linked_ids=True,do_recursive=True)
for lib in list(bpy.data.libraries):
    if not lib.users_id:bpy.data.libraries.remove(lib)
    else:lib.filepath=bpy.path.relpath(lib.filepath,start=str(dest.parent))
print('Scènes',len(bpy.data.scenes),'objets',len(s.objects),'images',len(bpy.data.images),'références',[l.filepath for l in bpy.data.libraries])
assert len(bpy.data.scenes)==24 and len(bpy.data.libraries)==(0 if args.autonome else 2)
bpy.ops.wm.save_as_mainfile(filepath=str(dest),compress=True,relative_remap=False)
print('Master',dest,dest.stat().st_size)

