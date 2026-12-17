"""Trajectoire souple et fiches de contrôle par maillage évalué."""
from vues import *
def trace():
    n=960
    x=np.linspace(0,1,n);t=168-170*(x-.034*np.sin(2*np.pi*x))
    def axe(s,largeur):
        # Lissage gaussien tangent aux droites à l’entrée et à la sortie.
        u=np.linspace(-2.8,2.8,29);w=np.exp(-.5*u**2);w/=w.sum()
        def pt(t):
            lat=np.interp(t,[-5,0,5,16,40,50,57,62,68,73,80,91,103,107,110,116,126,135,146,161,168],[0,0,0,0,0,0,0,0,0,0,0,0,.16,.22,.12,0,0,0,0,0,0])
            return ici(t,1.83+np.interp(t,[0,10,35,40,45,55,95,125,140,168],[0,.11,.11,0,.09,.11,.06,.1,.05,.26]),lat)
        return w@np.array([pt(v) for v in s+largeur*u])
    pa=np.array([axe(s,1.02)for s in t])
    q=np.array([axe(s-5.25,2.1)for s in t])
    q[:,2]+=.53
    angles=[];ancien=None
    for a,b in zip(pa,q):
        r=(V(b)-V(a)).to_track_quat('-Z','Y')
        if ancien and ancien.dot(r)<0:r.negate()
        angles.append([list(a),list(r),20.,.98,0.]);ancien=r
    return t,angles
def controle(s,points,portee=1.2):
    t=np.array(points);out=[(portee,None)for _ in points]
    dg=bpy.context.evaluated_depsgraph_get()
    # Inclut les maillages instanciés et les modificateurs.
    perforations=[];combien=0
    for inst in dg.object_instances:
        o=inst.object
        if o.hide_render or o.type!='MESH' or not o.data.polygons:continue
        mat=inst.matrix_world
        v=np.array([mat@V(q) for q in o.bound_box]);p=v.min(0);r=v.max(0)
        bb=np.maximum(0,np.maximum(p-t,t-r))
        ids=np.where((bb*bb).sum(1)<portee*portee)[0]
        if not len(ids):continue
        me=o.data;co=np.empty(len(me.vertices)*3,'f');me.vertices.foreach_get('co',co)
        M=np.array(mat);v=co.reshape(-1,3)@M[:3,:3].T+M[:3,3]
        f=np.empty(len(me.loop_triangles)*3,'i');me.loop_triangles.foreach_get('vertices',f)
        f=f.reshape(-1,3)
        if len(f)>30000:
            a=t[ids].min(0)-portee;b=t[ids].max(0)+portee
            f=f[((v[f].min(1)<b)&(v[f].max(1)>a)).all(1)]
            sel,inv=np.unique(f.ravel(),return_inverse=True)
            f=inv.reshape(-1,3);v=v[sel]
        if not len(f):continue
        arbre=BVHTree.FromPolygons(v.tolist(),f.tolist(),all_triangles=True)
        combien+=1
        for i in ids:
            p=V(t[i]);d=arbre.find_nearest(p,out[i][0])[3]
            if d is not None and d<out[i][0]:out[i]=(d,o.name)
            if i+1<len(t):
                u=V(t[i+1])-p
                if u.length and arbre.ray_cast(p,u,u.length)[0] is not None:perforations.append((int(i+1),o.name))
    print('Test',combien,'maillages',len(t),'points',len(perforations),'intersections',perforations[:10],flush=True)
    return out,perforations
if __name__=='__main__':
    s=ouvrir(E/'Rue.blend');t,g=trace()
    dist,inter=controle(s,[i[0]for i in g])
    for i in range(0,len(dist),24):
        j=min(range(i,i+24),key=lambda k:dist[k][0])
        print('S',round(t[j],2),round(dist[j][0],2),dist[j][1])
    import csv
    import bpy
    from bpy_extras.object_utils import world_to_camera_view
    dg=bpy.context.evaluated_depsgraph_get()
    with open(D/'Calcul/sol.csv','w') as f:
        for k in json.load(open(J/'Facades.json')):
            a,b=[V((*q,0))for q in json.load(open(J/'Facades.json'))[k]];u=(b-a).normalized();n=V((0,0,1)).cross(u)
            for x in np.arange(0,(b-a).length,.5):
                p=a+float(x)*u+.53*n;q=A[np.linalg.norm(A[:,:2]-np.array(p[:2]),axis=1).argmin()]
                p.z=q[2]+1.34;hit=s.ray_cast(dg,p,V((0,0,-1)),distance=5)
                if hit[0]:print(k,x,round(hit[1].z,2),hit[4].name[:17],file=f)
    with open(J/'Sols.csv','w')as fichier:
        w=csv.writer(fichier);w.writerow(['facade','abscisse_locale','altitude_pave'])
        for ligne in open(D/'Calcul/sol.csv'):
            k,x,z,n=ligne.split(maxsplit=3)
            if 'Pavés'in n:w.writerow([k,x,z])
