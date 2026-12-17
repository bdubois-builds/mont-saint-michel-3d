from maillage import *
import json,csv,re
s=ouvrir(V30/'Scenes/Mont-V30.blend')
axe=np.array([[q[k]for k in ('x','y','z')] for q in json.load(open(J/'Axe.json'))])
def charge(o,k):
    v=vertices(o);me=o.data
    mi=np.empty(len(me.loop_triangles),'i');me.loop_triangles.foreach_get('material_index',mi)
    ix=np.empty(3*len(mi),'i');me.loop_triangles.foreach_get('vertices',ix)
    np.savez_compressed(E/('%04d.npz'%k),v=np.float32(v),f=ix.reshape(-1,3),i=mi)
def proches(a,b):
    delta=np.maximum(0,np.maximum(a-axe,axe-b));return np.linalg.norm(delta[:,:2],axis=1)
records=[];z=[]
for o in s.objects:
    if o.hide_render or o.type not in ['MESH','CURVE','EMPTY','FONT','LIGHT']:continue
    a,b=bounds(o)
    if o.type=='EMPTY':
        if not o.instance_collection:continue
        a=b=np.array(o.matrix_world.translation)
    if b[1]<-136 or b[0]<7 or a[0]>154 or a[1]>32 or b[2]<3 or a[2]>60:continue
    ids=np.where(proches(a,b)<9.0)[0];ns=[]
    if o.type=='MESH':ns=[m.name if m else '' for m in o.data.materials]
    k=len(records)
    L=len(o.data.vertices) if o.type=='MESH'else -1
    records.append(dict(n=o.name,lo=a.tolist(),hi=b.tolist(),s=ids.tolist(),m=ns,V=L,c=o.users_collection[0].name,parent=getattr(o.parent,'name',None)))
    z.append([k,o.type,o.name,L,*a.round(2),*b.round(2),ids.min()if len(ids)else '',ids.max()if len(ids)else ''])
    if len(ids) and 0<L<90000 and (re.search('aison|auberge|Poste|erge|utins|eines|Bois|heval|ign|rtichaut|ont-levis|oulard|hôtel|Roy|oy |Mouton|oupe|Colom|irène|Essent|Pan de|Devant|Façade|acade|Entrée|ouver|Porte|aies',o.name,re.I) or re.match(r'\d\d\d ',o.name)):charge(o,k)
(E/'obj.json').write_text(json.dumps(records,ensure_ascii=False));csv.writer(open(E/'liste.csv','w')).writerows(z)
print('Objets',len(z),len(list(E.glob('*.npz'))))
print('IMAGES',sum(sum(len(t.data) for t in m.packed_files) for m in []))
