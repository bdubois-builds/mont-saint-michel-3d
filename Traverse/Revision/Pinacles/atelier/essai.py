"""Isoler les pièces et écrire les triangles utilisés pour la comparaison."""
import bpy, numpy as np, json, sys
from pathlib import Path
import pinacles as pn

def zones():
    return {pn.siège(l["id"]) for l in pn.lire('axes')}

def extraire(objs,f):
    a=[]
    for o in objs:
        m=o.data
        v=np.empty((len(m.vertices),3),'f')
        m.vertices.foreach_get('co',v.ravel())
        M=np.asarray(o.matrix_world)
        v=(v@M[:3,:3].T+M[:3,3]).astype('f')
        m.calc_loop_triangles()
        t=np.empty((len(m.loop_triangles),3),'i')
        m.loop_triangles.foreach_get('vertices',t.ravel())
        a.append(v[t])
    np.savez_compressed(f,triangles=np.concatenate(a))

def charger(f):
    with bpy.data.libraries.load(str(f),link=False) as (d,ob):ob.objects=sorted(zones())
    for o in ob.objects:bpy.context.scene.collection.objects.link(o)
    bpy.context.view_layer.update()
    return ob.objects

if __name__=='__main__':
    src,out=[Path(x).resolve() for x in sys.argv[1:]]
    objs=charger(src)
    extraire(objs,out/'avant.npz')
    mod=pn.appliquer()
    print(sum(v["faces"] for v in mod["ouvrages"]),flush=True)
    bpy.context.view_layer.update()
    ajouts=[bpy.data.objects[i['objet']] for i in mod['ouvrages']]
    extraire(objs+ajouts,out/'apres.npz')
    (out/'objets.json').write_text(json.dumps(mod,ensure_ascii=False,indent=2))
