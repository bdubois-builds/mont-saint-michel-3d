"""Reconstruction V40 à partir d'une copie contrôlée du fichier Mont-V39.blend."""
import bpy,sys,hashlib,bmesh,argparse
from pathlib import Path
d=Path(__file__).resolve().parent
sys.path[:0]=[str(d),str(d/'Sud')]
import calage,terrasse_sud as sud
from prepare import *
from couvertine import joint,axe
from mathutils.bvhtree import BVHTree
duo='V40 • Raccords du Mont'
mur=calage.MUR
pare='Moellons • '+mur
def sha(p):
    with p.open('rb')as f:return hashlib.file_digest(f,'sha256').hexdigest()
def masquage(ob,index):
    nom=calage.MOD
    try:
        calage.MOD=duo
        calage.masque(ob,index,'FACE')
    finally:calage.MOD=nom

def meshdata(o):
    m=o.data
    v=np.empty(len(m.vertices)*3,'f');m.vertices.foreach_get('co',v)
    t=np.empty(len(m.loops),'i');m.loops.foreach_get('vertex_index',t)
    p=np.array([[f.loop_start,f.loop_total,f.material_index]for f in m.polygons])
    return dict(pts=v.reshape(-1,3),ids=t,p=p)
def faces(o):
    obj=o.evaluated_get(bpy.context.evaluated_depsgraph_get())
    m=obj.data;P=np.empty(len(m.vertices)*3,'f')
    m.vertices.foreach_get('co',P);P=P.reshape(-1,3)
    return np.array([[p.index,*P[list(p.vertices)].ravel()] for p in m.polygons if len(p.vertices)==4 and p.material_index==2 and p.normal.z>.01])
def comparer(X,Y):
    assert X.shape==Y.shape and np.max(abs(X[:,1:]-Y[:,1:]))<.000002,(X.shape,Y.shape)
def visible(s,actif):
    c=s.collection.children[duo]
    c.hide_viewport=c.hide_render=not actif
    for n in [mur,pare]:
        m=s.objects[n].modifiers[duo]
        m.show_render=m.show_viewport=actif
    bpy.context.view_layer.update()
def creer(s,lots):
    c=bpy.data.collections.new(duo);s.collection.children.link(c)
    defaut=s.objects[mur].data.materials[1]
    for n,j,zone,V,F,mats in lots:
        nom='Murs • %03d.%d • '%(n,j)+{'M12':'Saint-Pierre','M63':'Grande Rue','M57':'Jardin sud'}.get(zone,zone)
        m=bpy.data.meshes.new(nom);m.from_pydata(V.tolist(),[],F);m.update()
        m.materials.append(defaut);m.materials.append(joint(bpy.data.materials['Sud • Granite %02d'%([1,3,4,5,6][n%5])]))
        m.polygons.foreach_set('material_index',np.asarray(mats,dtype='i'))
        layer=m.uv_layers.new(name='UVMap')
        D=axe(V)
        for f in m.polygons:
            nx,ny,nz=f.normal
            for loop in f.loop_indices:
                x,y,z=m.vertices[m.loops[loop].vertex_index].co
                u,v=(x,y) if abs(nz)>.7 else ((x if abs(ny)>abs(nx) else y),z)
                layer.data[loop].uv=((D[0]*x+D[1]*y)/.82,z) if f.material_index==1 else (u/3.,v/3.)
        assert not m.validate(verbose=False),nom
        o=bpy.data.objects.new(nom,m);c.objects.link(o)
        o['Reprise']=n;o['Zone']=zone
        o['Fonction']='Couronnement et corps réunis, retour sur les maçonneries voisines'
    bpy.context.view_layer.update()
def valider(s):
    errs=[];n=0;auto=[]
    for o in s.collection.children[duo].objects:
        b=bmesh.new();b.from_mesh(o.data)
        assert all(e.is_manifold and e.is_contiguous for e in b.edges),o.name
        assert b.calc_volume(signed=True)>0,o.name
        arbre=BVHTree.FromBMesh(b)
        b.faces.ensure_lookup_table()
        pairs=[(i,j)for i,j in arbre.overlap(arbre) if i<j and set(b.faces[i].verts).isdisjoint(b.faces[j].verts)]
        if pairs:auto.append([o['Reprise'],len(pairs)])
        n+=len(b.faces);b.free()
    print('faces',n,'auto-contacts',auto)
    return n,auto

def construire(src,dst):
    assert not dst.exists() and dst.suffix=='.blend'
    base=sha(src)
    assert base=='8790991f39f391c8f132d29b0c880e7d8e1a3e20fc8444438c8b7f90b2507144'
    bpy.ops.wm.open_mainfile(filepath=str(src),load_ui=False,use_scripts=False)
    assert not any(l.is_missing for l in bpy.data.libraries)
    s=bpy.context.scene;instant=s.frame_current;c=s.camera;nb=len(s.objects);s.frame_set(398)
    for n,nm in [(mur,'mur'),(pare,'pare')]:
        o=s.objects[n];assert np.allclose(o.matrix_world,np.eye(4))
        np.savez(root/(nm+'.npz'),**meshdata(o))
    s0=sud.appliquer(s);bpy.context.view_layer.update();print('jardin installé',len(s.objects))
    comparer(faces(s.objects[mur]),raw)
    from chantier import produire
    K,hide,stones,lots=produire()
    masquage(s.objects[mur],hide)
    masquage(s.objects[pare],[11*i+j for i in stones for j in range(11)])
    creer(s,lots)
    n,auto=valider(s)
    visible(s,False);comparer(faces(s.objects[mur]),raw)
    visible(s,True)
    T=faces(s.objects[mur]);comparer(T,raw[~np.isin(raw[:,0],K)])
    np.savetxt(mes/'restants.txt',T,fmt='%.6f')
    s.frame_set(instant)
    assert c==s.camera
    info=dict(source=base,objet_initial=nb,objets=len(s.objects),jardin=s0,origine=len(raw),masques=len(K),restants=len(T),faces_masquees=len(hide),pierres=len(stones),volumes=len(lots),faces=n,auto=auto,frame=instant,camera=c.name)
    (mes/'integration.json').write_text(json.dumps(info,indent=1,ensure_ascii=False,default=str)+'\n')
    if auto:raise ValueError('Reprendre les intersections internes')
    bpy.ops.wm.save_as_mainfile(filepath=str(dst),relative_remap=False,compress=True)
    print('empreinte V40',sha(dst))
    assert sha(src)==base
if __name__=='__main__':
    construire(Path(sys.argv[1]).resolve(),Path(sys.argv[2]).resolve())
