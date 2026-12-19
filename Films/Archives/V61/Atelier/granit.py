"""Reporter l'échelle métrique du granite V60 sur les pans coupés du socle V61.
La seule donnée modifiée est une couche UV, sans retouche des images.
"""
from commun import *

def projeter(ma):
    assert not ma.uv_layers
    uv=ma.uv_layers.new(name='UVMap')
    # Même projection que dans Traverse/Construction/Rue/zones/venelles/venelles.py.
    for f in ma.polygons:
        axe=max(range(3),key=lambda i:abs(f.normal[i]))
        i,j=((1,2),(0,2),(0,1))[axe]
        for k in f.loop_indices:
            p=ma.vertices[ma.loops[k].vertex_index].co
            uv.data[k].uv=(p[i],p[j])
    ma.update()

def verifier(s):
    o=next(o for o in s.objects if o.name.startswith('V61 • Jeanne d’Arc • socle'))
    ma=o.data
    uv=ma.uv_layers['UVMap']
    assert len(uv.data)==len(ma.loops)
    minimum=1
    for f in ma.polygons:
        q=[uv.data[i].uv for i in f.loop_indices]
        aire=abs(sum(a.x*b.y-a.y*b.x for a,b in zip(q,q[1:]+q[:1]))*.5)
        assert aire>0 and .56<aire/f.area<1.01,(aire,f.area)
        minimum=min(minimum,aire/f.area)
    return dict(objet=o.name,faces=len(ma.polygons),sommets=len(ma.vertices),coins=len(uv.data),
                projection='Granite des venelles, projection cubique en mètres',rapport_aire_min=round(minimum,4))

def corriger(av,ap):
    bpy.ops.wm.open_mainfile(filepath=str(P(av).resolve()),use_scripts=False,load_ui=False)
    s=bpy.context.scene
    o=next(o for o in s.objects if o.name.startswith('V61 • Jeanne d’Arc • socle'))
    assert not o.library and not o.data.library and o.data.users==1
    coords=[tuple(v.co)for v in o.data.vertices]
    projeter(o.data)
    q=verifier(s)
    assert coords==[tuple(v.co)for v in o.data.vertices]
    sauver(ap)
    q.update(avant=sha(av),scene=sha(ap))
    print(q,flush=True)
    ecrire('Controle/granit.json',q)

if __name__=='__main__':corriger(*sys.argv[1:])
