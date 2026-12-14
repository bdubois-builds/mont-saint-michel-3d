"""Contrôles par pierre et graphe de contact dans chaque pinacle."""
import numpy as np
import bpy
from mathutils.bvhtree import BVHTree
import bpy, bmesh
import controle

def arbre(o):
    m=o.data
    m.calc_loop_triangles()
    v=[o.matrix_world@p.co for p in m.vertices]
    f=[t.vertices[:] for t in m.loop_triangles]
    return BVHTree.FromPolygons(v,f,all_triangles=True),f,v

def controle_objet(ob,support,afficher=False):
    m=ob.data
    bm=bmesh.new()
    bm.from_mesh(m)
    assert all(e.is_manifold and e.is_contiguous for e in bm.edges),ob.name
    bm.free()
    uv=int(controle.uv_plats(m,np.ones(len(m.polygons),bool)).sum())
    arbre1,f,v=arbre(ob)
    # Les pierres sont émises séquentiellement sans partage de sommets.
    par=list(range(len(v)+1))
    def racine(i):
        while par[i]!=i:
            par[i]=par[par[i]]
            i=par[i]
        return i
    def join(a,b):
        a,b=racine(a),racine(b)
        if a!=b:par[max(a,b)]=min(a,b)
    for a,b,c in f:
        join(a,b);join(b,c)
    ids=[racine(i) for i in range(len(v))]
    pièces=sorted(set(ids))
    nums=np.array([ids[t[0]] for t in f])
    W=np.array(v,dtype=float)
    a,b,c=(W[np.array(f)]-W[nums,None,:]).transpose(1,0,2)
    vol=np.bincount(nums,weights=np.einsum('ij,ij->i',a,np.cross(b,c))/6)[pièces]
    mauvais=vol<=1e-11
    auto=set()
    for i,j in arbre1.overlap(arbre1):
        if i>=j:continue
        if nums[i]!=nums[j]:join(f[i][0],f[j][0])
        elif not set(f[i]).intersection(f[j]):auto.add(int(nums[i]))
    touche=arbre1.overlap(support)
    for i,j in touche:join(f[i][0],len(v))
    libres=[i for i in pièces if racine(i)!=racine(len(v))]
    if afficher and (libres or auto or mauvais.any() or uv):
        print(ob.name,'UV',uv,'inversions',mauvais.sum(),'auto',len(auto),'isolées',len(libres))
        for k in (libres[:5]+sorted(auto)[:4]+np.array(pièces)[mauvais][:3].tolist()):
            u=W[np.array(ids)==k]
            print(k,len(u),np.round(u.mean(0),3),np.round(np.ptp(u,axis=0),3))
    return dict(pierres=len(pièces),faces=len(m.polygons),hauteur_max=float(W[:,2].max()),
        intersections_avec_support=len(touche),pierres_sans_liaison=len(libres),
        auto_intersections=len(auto),volumes_non_positifs=int(mauvais.sum()),uv_nuls=uv,
        plus_petit_volume_m3=float(min(vol)))

def test(ouvrages,afficher=False):
    arbres={}
    bilan={}
    for d in ouvrages:
        nom=d['siege']
        if nom not in arbres:arbres[nom]=arbre(bpy.data.objects[nom])[0]
        bilan[d['id']]=controle_objet(bpy.data.objects[d['objet']],arbres[nom],afficher)
    return bilan

if __name__=='__main__':
    import sys,essai,pinacles
    essai.charger(sys.argv[1])
    mod=pinacles.appliquer()
    bpy.context.view_layer.update()
    test(mod['ouvrages'],True)
