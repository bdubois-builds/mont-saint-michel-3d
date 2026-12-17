"""Réouvrir chaque fichier et contrôler les ajouts, leurs appuis et les vols enregistrés."""
import hashlib
from assembler import cle
from site33 import *
mont='mont' in sys.argv
nom='Mont-V33' if mont else 'Ensemble' if 'lot' in sys.argv else 'Terrasses'
s=ouvrir((B if nom=='Ensemble' else Path(os.getenv('SORTIE',B)))/(nom+'.blend'))
def lire(n):return list(csv.DictReader((J/n).open()))
def val(obj,nom,k,n):
    an=obj.animation_data
    fc=sorted((f for f in an.action.layers[0].strips[0].channelbag(an.action_slot).fcurves if f.data_path==nom),key=lambda f:f.array_index)
    assert len(fc)==k
    return np.array([[f.evaluate(i)for f in fc]for i in range(1,n+1)])
def source(o):return Path(bpy.path.abspath(o.filepath,library=o.library))
bibs=[i.filepath for i in bpy.data.libraries]
print('Liens',bibs)
assert len(bibs)==int(mont) and all(source(i).is_file() for i in bpy.data.libraries),bibs
if mont:assert bibs==['//../../Tournage/Traverse-Tournage.blend']
images=[i for i in bpy.data.images if i.source=='FILE' and i.users]
absentes=[i.name for i in images if not i.packed_file and (not mont or not source(i).is_file())]
assert not absentes,absentes
objets={o.name:o for o in s.objects if o.type=='MESH' and o.name.startswith('V33 •')}
details=lire('Maillages.csv')
assert set(objets)=={r['objet'] for r in details}
h=hashlib.sha256()
mat=set()
for row in details:
    o=objets[row['objet']];me=o.data
    assert len(me.polygons)==int(row['faces']) and len(me.vertices)==int(row['sommets'])
    assert not o.hide_render and np.allclose(o.matrix_world,np.eye(4))
    for m in me.materials:
        mat.add(m.name)
        assert m.use_nodes and all(link.is_valid for link in m.node_tree.links)
    h.update(o.name.encode())
    for x,k,n,t in [(me.vertices,'co',3,'f'),(me.loops,'vertex_index',1,'i'),(me.polygons,'loop_total',1,'i'),(me.polygons,'material_index',1,'i')]:
        ar=np.empty(len(x)*n,t);x.foreach_get(k,ar)
        assert np.isfinite(ar).all()
        h.update(ar.tobytes())
bilan=dict(fichier=nom+'.blend',blender=bpy.app.version_string,bibliotheques=bibs,images=len(images),absentes=absentes,
           objets=len(objets),materiaux=len(mat),faces=sum(len(o.data.polygons) for o in objets.values()),empreinte_maillages=h.hexdigest())
print('Intégrité',bilan)
if nom=='Ensemble':
    note('Controle-'+nom+'.json',bilan)
    sys.exit(0)
assert bilan['empreinte_maillages']==tab('Controle-Ensemble.json')['empreinte_maillages']
c=next(o for o in s.objects if o.name.startswith('V29 • Le vol') and o.animation_data)
bilan.update(camera=s.camera.name,plage=[s.frame_start,s.frame_end],cadence=s.render.fps)
assert s.frame_end==(2304 if mont else 216) and (s.camera.name.startswith('V27') if mont else s.camera==c)
erreur=max(float(np.abs(val(o,k,l,216)-np.array([v[a]for v in vol]).reshape(-1,l)).max())for o,k,l,a in [(c,'location',3,'eye'),(c,'rotation_quaternion',4,'rotation'),(c.data,'lens',1,'lens'),(c.data,'shift_y',1,'shift_y')])
assert erreur<1e-5
vols={'Montée':val(c,'location',3,216)}
bilan['ecart_vol']=erreur
if mont:
    o=s.objects['V31 • Descente de la Grande Rue']
    vols['Descente']=val(o,'location',3,960)
    d=lire('Trajet-Descente.csv')
    err=max(float(np.abs(val(o,k,len(t),960)-np.array([[float(r[z]) for z in t]for r in d])).max())for k,t in [('location','xyz'),('rotation_quaternion',['qw','qx','qy','qz'])])
    assert err<2e-5 and o.data.lens==20
    bilan['ecart_descente']=err
for i,(p,q,l,e,dy) in enumerate(cadres(),1):
    cam=s.objects['V33 / %02d • Terrasses'%i]
    assert (cam.location-V(p)).length<2e-5 and abs(cam.data.lens-l)<1e-4 and abs(cam['EV']-e)<1e-5
    assert abs(cam.rotation_quaternion.dot(Quaternion(q)))>.99999
bilan['angles']=len(cadres())
# Vérifier les points d'appui sur la géométrie effectivement enregistrée.
arbs={};erreurs=[]
for r in lire('Racines.csv'):
    assert r['objet'] in objets
    ref=r['surface']
    if ref not in arbs:arbs[ref]=arbre_bvh(s.objects[ref])
    a=V(tuple(float(r[k])for k in 'xyz'))
    erreurs.append(arbs[ref].find_nearest(a)[3])
assert max(erreurs)<.002,sorted(erreurs)[-5:]
bilan['appuis']={'mesures':len(erreurs),'ecart_max_m':max(erreurs)}
print('Appuis',bilan['appuis'])
del arbs
# Contrôler le modificateur en comparant explicitement avec et sans masques.
reservations={}
for k,nomobj in enumerate([mun,'Moellons • '+mun]):
    o=s.objects[nomobj];assert not o.data.library
    mat=o.modifiers[cle];assert mat.show_render and mat.show_viewport
    me=o.data
    filtre=np.empty(len(me.polygons),bool)
    me.attributes[cle].data.foreach_get('value',filtre)
    assert int(filtre.sum())==s['V33 / Réserves'][k]>0
    if not k:
        assert set(np.flatnonzero(filtre))=={i for row in lire('Depose.csv') for i in range(int(row['face'])-9,int(row['face'])+1)}
    def compte(active):
        mat.show_viewport=active
        dg=bpy.context.evaluated_depsgraph_get()
        dg.update()
        return len(o.evaluated_get(dg).data.polygons)
    avant=compte(False);apres=compte(True)
    print('Masque',nomobj,avant,apres,int(filtre.sum()),flush=True)
    assert 0<avant-apres<=int(filtre.sum())
    reservations[nomobj]=dict(avant=avant,apres=apres,selection=int(filtre.sum()))
bilan['masques']=reservations
ge=bpy.context.evaluated_depsgraph_get()
bilan['vols']={}
for nomvol,pts in vols.items():
    distances=np.full(len(pts),5.)
    proches=['']*len(pts)
    chocs=[]
    vec=np.diff(pts,axis=0);norm=np.linalg.norm(vec,axis=1)
    for o in objets.values():
        v=np.array(o.bound_box);a=v.min(0);b=v.max(0)
        ix=np.where(((pts>=a-5)&(pts<=b+5)).all(axis=1))[0]
        seg=np.where((np.maximum(pts[:-1],pts[1:])>=a).all(1)&(np.minimum(pts[:-1],pts[1:])<=b).all(1)&(norm>1e-7))[0]
        if not (len(ix) or len(seg)):continue
        t=BVHTree.FromObject(o,ge)
        for i in ix:
            d=t.find_nearest(V(pts[i]),distances[i])[3]
            if d is not None and d<distances[i]:distances[i]=d;proches[i]=o.name
        for i in seg:
            if t.ray_cast(V(pts[i]),V(vec[i]),norm[i])[0] is not None:chocs.append((int(i)+1,o.name))
    j=int(np.argmin(distances))
    stat=dict(poses=len(pts),segments=len(vec),intersections=chocs,minimum_plafonne_5m=float(distances[j]),image=j+1,objet=proches[j])
    bilan['vols'][nomvol]=stat
    print(nomvol,stat)
    assert not chocs and distances[j]>.22
    with (J/('Degagements-'+nom+'-'+nomvol+'.csv')).open('w')as f:
        w=csv.writer(f);w.writerow(['image','distance_plafonnee_5_m','objet'])
        w.writerows((i+1,round(d,6),proches[i])for i,d in enumerate(distances))
note('Controle-'+nom+'.json',bilan)
