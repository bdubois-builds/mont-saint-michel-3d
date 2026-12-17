from site33 import *
s=secteur()
for k,n in enumerate([mun,sol,pave]):
    o=s.objects[n];me=o.data
    print(n,'lié',o.library,'données',me.library,'modifs',len(o.modifiers),'géométrie',len(me.vertices),len(me.polygons),'M',np.array(o.matrix_world).tolist())
    v=sommets(o);f=faces(o)
    m=np.empty(len(f),'i');me.loop_triangles.foreach_get('material_index',m)
    print([(j,t.name,int((m==j).sum())) for j,t in enumerate(me.materials)])
    sel=(v[f].min(1)<[130,84,64]).all(1)&(v[f].max(1)>[38,-5,13]).all(1)
    np.savez_compressed(C/('geo%d.npz'%k),v=v,f=f[sel],m=m[sel])
with (C/'liste.csv').open('w') as f:
    for o in s.objects:
        if o.type!='MESH' or o.hide_render:continue
        v=np.array([o.matrix_world @ V(a) for a in o.bound_box])
        a=v.min(0);b=v.max(0)
        if (b<[39,10,14]).any() or (a>[129,79,63]).any():continue
        print(o.name,len(o.data.polygons),*np.round(a,2),*np.round(b,2),sep=';',file=f)
print('Fin')
