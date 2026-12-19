"""Vérification avant tournage. Ne modifie aucune scène sur disque."""
from inventaire import *
sc=charger(sys.argv[1])
mur=sc.objects['Murets, terrasses et garde-corps']
assert not mur.hide_render
for t in mur.modifiers:t.show_viewport=t.show_render
mur.hide_viewport=False
bpy.context.view_layer.update()
def sommets(ob):
 me=ob.data
 m=np.asarray(ob.matrix_world)
 P=np.empty(len(me.vertices)*3,'f')
 me.vertices.foreach_get('co',P)
 P=P.reshape(-1,3)@m[:3,:3].T+m[:3,3]
 for p in me.polygons:
    if len(p.vertices)!=4 or p.normal.z<=.01 or p.material_index!=2:continue
    q=P[list(p.vertices)]
    assert min(abs(np.linalg.norm(q[0,:2]-q[3,:2])-w)for w in (.37,.475))<.001,'Profil différent'
    yield [p.index,*q.ravel()]
rows=list(sommets(mur.evaluated_get(bpy.context.evaluated_depsgraph_get())))
if len(rows)<100:raise ValueError("Réseau incomplet ou structure modifiée")
np.savetxt(sys.argv[2],rows,fmt='%.6f')
print(len(rows),'tronçons évalués')
