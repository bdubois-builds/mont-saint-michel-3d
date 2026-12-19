from inventaire import *
import json
s=charger(sys.argv[1]);obs=objets(s)
print(len(s.objects),len(obs),Counter(o.type for o in obs))
a=[]
for o in obs:
 mat=np.asarray(o.matrix_world)
 bb=np.asarray(o.bound_box)@mat[:3,:3].T+mat[:3,3]
 m=[(i.name if i else '?') for i in o.data.materials]
 a.append([o.name,o.users_collection[0].name,len(o.data.polygons)if o.type=='MESH' else -1,m,np.round(np.r_[bb.min(0),bb.max(0)],2).tolist(),[x.name for x in o.modifiers],o.data.library is not None,o.library is not None])
json.dump(a,open('v46.json','w'),ensure_ascii=False)
print('triangles', sum(len(o.data.loop_triangles)for o in obs if o.type=='MESH'))
