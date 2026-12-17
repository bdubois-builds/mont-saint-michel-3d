"""Réouverture des scènes livrées, contrôle des parcours et inspection des matériaux."""
from passage import *
import hashlib,csv
mont='mont' in sys.argv
titre='Mont-V31'if mont else 'Descente'
s=ouvrir(Path(os.getenv('SORTIE',str(D/'Scenes')))/(titre+'.blend'))
t,b=trace()
def val(o,nom,taille,nb):
    anim=o.animation_data;act=anim.action
    cur=sorted((f for f in act.layers[0].strips[0].channelbag(anim.action_slot).fcurves if f.data_path==nom),key=lambda f:f.array_index)
    assert len(cur)==taille,(o.name,nom,len(cur))
    return np.array([[f.evaluate(i)for f in cur]for i in range(1,nb+1)])
c=s.objects['V31 • Descente de la Grande Rue']
xyz=val(c,'location',3,960);rotation=val(c,'rotation_quaternion',4,960)
err=float(max(abs(xyz-np.array([q[0]for q in b])).max(),abs(rotation-np.array([q[1]for q in b])).max()))
assert err<.00002 and c.data.lens==20
pos=dict(poses=960,erreur=err,longueur=float(np.linalg.norm(np.diff(xyz,axis=0),axis=1).sum()),vitesse_max=float(np.linalg.norm(np.diff(xyz,axis=0),axis=1).max()*24))
lib=[i.filepath for i in bpy.data.libraries]
def source(o):return Path(bpy.path.abspath(o.filepath,library=o.library))
assert len(lib)==int(mont)and all(source(l).is_file()for l in bpy.data.libraries),lib
im=[i for i in bpy.data.images if i.source=='FILE'and i.users]
missing=[i.name for i in im if not i.packed_file and (not mont or not source(i).is_file())]
assert not missing,missing
new=[o for o in s.objects if o.name.startswith('V31 •')and o.type=='MESH']
assert len(new)==86
assert len([o for o in s.objects if o.type=='CAMERA' and o.name.startswith('V31 /')])==12
assert len([o for o in s.objects if o.type=='LIGHT' and o.name.startswith('V31 •')])==8
for o in new:
    v=vertices(o)
    assert not o.hide_render and np.isfinite(v).all() and np.ptp(v,axis=0).max()<=14.1,o.name
    assert all(m and m.use_nodes and all(q.is_valid for q in m.node_tree.links)for m in o.data.materials)
    if any(n in o.name for n in ['Mouton Blanc • Le Mouton Blanc','Devise de la sirène']):assert np.ptp(v,axis=0).max()<1.1
if mont:
    assert [s.camera.name,s.frame_end,s.render.fps,s.render.resolution_x,s.render.resolution_y]==json.load(open(J/'Origine.json'))
    old=next(o for o in s.objects if o.name.startswith('V29 • Le vol'))
    P=json.load(open(V30/'Etudes/Vol.json'))
    diff=max(float(abs(val(o,k,n,216)-np.array([v[v0]for v in P]).reshape(-1,n)).max())for o,k,n,v0 in [(old,'location',3,'eye'),(old,'rotation_quaternion',4,'rotation'),(old.data,'lens',1,'lens'),(old.data,'shift_y',1,'shift_y')])
    assert diff<1e-5;pos['ecart_vol_216']=diff
    assert len([o for o in s.objects if o.name.startswith('V30 / Angle')])==16
else:assert s.camera==c and s.frame_end==960 and s.render.fps==24
pos.update(objets=len(s.objects),camera_active=s.camera.name,images=len(im),bibliotheques=lib,maillages=len(new),faces=sum(len(o.data.polygons)for o in new),materiaux=len({m.name for o in new for m in o.data.materials}))
print('DONNÉES',pos,flush=True)
dist,hits=controle(s,xyz)
with open(J/('Trajet-'+titre+'.csv'),'w')as fich:
    w=csv.writer(fich);w.writerow(['image','seconde','axe','x','y','z','qw','qx','qy','qz','distance_plafonnee_1_2_m','obstacle'])
    for i,(x,q,(d,o))in enumerate(zip(xyz,rotation,dist)):
        w.writerow([i+1,round(i/24,5),round(t[i],5),*x,*q,round(d,5),o or ''])
j=int(np.argmin([d for d,o in dist]));pos.update(marge_min=dist[j][0],image_min=j+1,obstacle=dist[j][1],intersections=hits)
print('VÉRIFIÉ',titre,dist[j],j+1,len(hits),flush=True)
(J/('Controle-'+titre+'.json')).write_text(json.dumps(pos,indent=2,ensure_ascii=False))
assert not hits and dist[j][0]>.22
