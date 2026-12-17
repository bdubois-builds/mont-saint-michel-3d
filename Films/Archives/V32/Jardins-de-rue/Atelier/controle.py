"""Réouvrir chaque fichier et contrôler les ajouts, leurs appuis et les vols enregistrés."""
import hashlib
import support
from base import *
mont='mont' in sys.argv
nom='Mont-V32' if mont else 'Plantations' if 'lot' in sys.argv else 'Jardins'
s=ouvrir(Path(os.getenv('SORTIE',B))/(nom+'.blend'))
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
objets={o.name:o for o in s.objects if o.type=='MESH' and o.name.startswith('V32 •')}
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
if nom=='Plantations':
    ecrire('Controle-'+nom+'.json',bilan)
    sys.exit(0)
assert bilan['empreinte_maillages']==tab('Controle-Plantations.json')['empreinte_maillages']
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
for i,(p,q,l,e,dy) in enumerate(cadrages(),1):
    cam=s.objects['V32 / %02d • Jardins'%i]
    assert (cam.location-V(p)).length<2e-5 and abs(cam.data.lens-l)<1e-4 and abs(cam['EV']-e)<1e-5
    assert abs(cam.rotation_quaternion.dot(Quaternion(q)))>.99999
bilan['angles']=len(cadrages())
# La position du contact est enregistrée avant l'enfoncement de la racine.
arb=support.cartes([o for o in s.objects if o.name=='Versants et grève du Mont' or o.name.startswith(('V29 • Pelouse,','V29 • Terreau •','V29 • Parement •'))and '.001' not in o.name])
terres=[v for k,v in arb.items() if k.startswith(('Versants','V29 • Terreau'))]
tables={'terre':terres,'pré':[next(v for k,v in arb.items() if k.startswith('V29 • Pelouse,'))]}
for k in range(3):
    tables['mur '+str(k)]=[arb['V29 • Parement • '+support.noms[k].split(' • ',2)[-1]]]
res={k:[]for k in tables}
for r in lire('Racines.csv'):
    p=V([float(r[a]) for a in 'xyz']);n=V([float(r['n'+a]) for a in 'xyz'])
    assert abs(n.length-1)<1e-4 and .005<=float(r['profondeur'])<=.05 and r['objet'] in objets
    key=r['surface']
    res[key].append(min(t.find_nearest(p)[3] for t in tables[key]))
bilan['contacts']={k:dict(nombre=len(t),max_mm=round(1000*max(t),5))for k,t in res.items()}
print('Contacts',bilan['contacts'])
assert all(max(t)<.002 for t in res.values())
del arb,terres,tables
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
ecrire('Controle-'+nom+'.json',bilan)
