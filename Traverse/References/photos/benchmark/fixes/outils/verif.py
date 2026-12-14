
import bpy, json, sys, os, hashlib
D=bpy.data
out=dict(objects=len(D.objects),meshes=len(D.meshes),materials=len(D.materials),images=len(D.images),collections={c.name:sorted(o.name for o in c.objects) for c in D.collections},
 obj={o.name:[o.type,(len(o.data.vertices),len(o.data.polygons)) if o.type=='MESH' else None,[round(x,4) for x in o.matrix_world.translation],o.data.name if o.data else None,[m.name if m else None for m in (o.data.materials if o.type=='MESH' else [])]] for o in D.objects},
 meshusers={m.name:m.users for m in D.meshes})
json.dump(out,open(os.environ['VOUT'],'w'),ensure_ascii=False)
print('VERIF_OK',out['objects'],out['meshes'],out['materials'])
