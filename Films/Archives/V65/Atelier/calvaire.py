"""Contourner le soubassement du calvaire en suivant l'allée en granite décomposé."""
from commun import *
from mathutils.bvhtree import BVHTree
from scipy.ndimage import gaussian_filter1d
from random import Random

AXE='w948635360'
SOL='V24 • 01   Allées de granite décomposé'
SOCLE='V24 • 04   Croix et emmarchement • arêtes'

def parcours(a):
    film=lire('Controle/cameras-v64.json')
    reseau=lire('Controle/chemins-v64.json')
    p=film['plans'][33]
    plan=reseau['plans'][33]
    assert plan['id']==p['id']=='P034' and plan['troncons'][0]==dict(id=AXE,debut=16,fin=0)
    route=next(o for o in a.s.objects if o.type=='CURVE' and o.get('source')==AXE)
    old=np.asarray(plan['xyz'][:17])
    xyz=old.copy()
    # Épouser la rive sud de la première marche et ménager le retour à l'ouest.
    xyz[1:11,:2]=[[93.336,-21.564],[93.356,-21.735],[93.457,-21.867],
                 [93.690,-21.933],[93.984,-21.976],[94.241,-22.009],
                 [94.502,-22.029],[94.753,-21.987],[95.004,-21.821],[95.223,-21.550]]
    xyz[11:13,:2]=[[95.511,-21.413],[95.834,-21.361]]
    o=a.obj(SOL)
    dg=bpy.context.evaluated_depsgraph_get()
    arbre=BVHTree.FromObject(o,dg)
    inv=o.matrix_world.inverted()
    def altitude(x,y):
        h=arbre.ray_cast(inv@Vector((x,y,29)),inv.to_3x3()@Vector((0,0,-1)),8)[0]
        assert h is not None,(x,y)
        return float((o.matrix_world@h).z)
    for v in xyz[1:13]:
        v[2]=altitude(*v[:2])
    assert np.array_equal(old[[0,-1]],xyz[[0,-1]])
    courbe=a.local(route.name)
    origine=courbe.matrix_world.inverted()
    for point,v in zip(courbe.data.splines[0].points,xyz[::-1],strict=True):
        point.co=(*(origine@Vector(v)),1)
    a.appliquer()
    def abscisses(t):return np.r_[0.,np.cumsum(np.linalg.norm(np.diff(t[:,:2],axis=0),axis=1))]
    avant,apres=abscisses(old),abscisses(xyz)
    c=np.array(p['poses'])
    cache=c.copy()
    N=int(np.argmin(np.linalg.norm(c[:,:2]-old[-1,:2],axis=1)))+1
    assert 48<N<70
    x=abscisses(c[:N])
    # Limiter l'accélération au coude, puis fondre la position sur le tracé conservé.
    d=x*(apres[-1]/x[-1])
    lissage=np.clip((x-avant[-4])/(x[-1]-avant[-4]),0.,1.)
    for k in range(2):
        v=gaussian_filter1d(np.interp(d,apres,xyz[:,k]),1.55,mode='nearest')
        v+=np.linspace(1.,0.,N)**12*(xyz[0,k]-v[0])
        c[:N,k]=v*(1-lissage)+lissage*cache[:N,k]
    z=np.array([altitude(*pt[:2]) for pt in c[:N-5]])
    h=gaussian_filter1d(z+film['hauteur_cible'],3)
    w=np.minimum(1.,np.minimum(x[:N-5],x[N-6]-x[:N-5])/.50)
    c[:N-5,2]+=w*(h-c[:N-5,2])
    # L'axe optique suit la courbe sans pivoter brusquement au changement de plan.
    u=abscisses(c[:N+20])
    def direction(t):
        return np.column_stack([np.interp(t,u,r)for r in c[:N+20,:2].T])
    v=direction(u[:N]+.93)-direction(u[:N]-.34)
    a0=np.degrees(gaussian_filter1d(np.unwrap(np.arctan2(v[:,1],v[:,0])),3.4))
    c[:N,3]=a0*(1-lissage)+lissage*c[:N,3]
    p['poses']=c.round(5).tolist()
    p['vitesse_max']=round(float(np.linalg.norm(np.diff(c[:,:3],axis=0),axis=1).max()*15),4)
    p['rotation_max']=round(float(abs(np.diff(c[:,3])).max()*15),4)
    plan['xyz'][:17]=xyz.round(5).tolist()
    plan['longueur_m']=round(float(abscisses(np.array(plan['xyz']))[-1]),6)
    plan['developpe_m']=round(float(np.linalg.norm(np.diff(plan['xyz'],axis=0),axis=1).sum()),6)
    for k in ('longueur_m','developpe_m'):
        reseau['bilan'][k]=round(sum(t[k] for t in reseau['plans']),4)
    reseau['methode']+=' V65 · Au calvaire, contourner la première marche côté sud, à extrémités et durée identiques.'
    for nom,val in (('cameras',film),('chemins',reseau)):
        P('Controle/'+nom+'-v65.json').write_text(json.dumps(val,separators=(',',':'),ensure_ascii=False)+'\n')
    return dict(axe=AXE,longueurs_m=[round(float(f[-1]),5) for f in (avant,apres)],
                decalage_max_m=round(float(np.linalg.norm(c[:,:2]-cache[:,:2],axis=1).max()),5),images=N)

def gravillons(a):
    # Granit fin repoussé contre le pied du socle, hors des bandes de marche.
    o=a.obj(SOL)
    arbre=BVHTree.FromObject(o,bpy.context.evaluated_depsgraph_get())
    inv=o.matrix_world.inverted()
    cible=a.obj(SOCLE)
    ev=cible.evaluated_get(bpy.context.evaluated_depsgraph_get())
    faces=[f for f in ev.data.polygons if abs((ev.matrix_world@f.center).z-27.623)<.001 and abs(f.normal.z)>.98]
    assert faces
    co=np.array([ev.matrix_world@ev.data.vertices[j].co for j in max(faces,key=lambda f:f.area).vertices])
    assert 1.5<np.ptp(co[:,0])<1.65
    rng=Random(6514);pts=[];tri=[];indices=[]
    for a0,b0 in zip(co,np.roll(co,-1,axis=0)):
        d=b0[:2]-a0[:2]
        n=np.array([d[1],-d[0]])/np.linalg.norm(d)
        if n@(a0[:2]-co[:,:2].mean(axis=0))<0:n=-n
        for _ in range(210):
            r=rng.uniform(.002,.009)
            x,y=a0[:2]+d*rng.random()+n*(r+.085*rng.random()**3)
            h=arbre.ray_cast(inv@Vector((x,y,28)),inv.to_3x3()@Vector((0,0,-1)),4)[0]
            if not h:continue
            z=(o.matrix_world@h).z
            if not 27.34<z<27.616:continue
            j=len(pts);rot=rng.random()*6.283
            for i in range(5):
                t=rot+i*1.256637
                pts.append([x+cos(t)*r,y+sin(t)*r*.76,z-.001])
            pts.extend([[x+.18*r,y,z+.51*r],[x,y,z-.42*r]])
            mat=rng.randrange(4)
            for i in range(5):
                u,v=j+i,j+(i+1)%5
                tri.extend([[u,v,j+5],[v,u,j+6]]);indices.extend([mat,mat])
    m=bpy.data.meshes.new('V65 • Éclats au pied du calvaire')
    m.from_pydata(pts,[],tri)
    for i,rgb in enumerate(((.17,.136,.104),(.36,.299,.243),(.213,.20,.186),(.463,.418,.358))):
        mat=bpy.data.materials.new('V65 • Granit concassé '+str(i+1))
        mat.use_nodes=True
        bs=next(n for n in mat.node_tree.nodes if n.type=='BSDF_PRINCIPLED')
        bs.inputs['Base Color'].default_value=(*rgb,1)
        bs.inputs['Roughness'].default_value=.91
        mat.diffuse_color=(*rgb,1)
        m.materials.append(mat)
    m.polygons.foreach_set('material_index',indices)
    m.update()
    assert not m.validate()
    a.coll.objects.link(bpy.data.objects.new(m.name,m))
    return len(pts)//7

def construire(a):
    return dict(passage=parcours(a),granulats=gravillons(a))

