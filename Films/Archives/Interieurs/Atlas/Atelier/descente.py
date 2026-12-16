"""V04-05. Profil le long de l'escalier et sondage d'une bande piétonne dans la scène 00."""
from coupes import *
from mathutils.bvhtree import BVHTree
from bisect import bisect_right
def tracer(src):
    master,_,T=ouvrir(src)
    escalier=next(o for o in master.objects if 'granite usé des dix' in o.name)
    P,F=geometrie(escalier,T,True)
    sol=BVHTree.FromPolygons(P.tolist(),F.tolist(),all_triangles=True)
    origine=P[:2,:2].mean(0)
    travers=P[1,:2]-P[0,:2];travers/=np.linalg.norm(travers)
    along=np.array([-travers[1],travers[0]])
    print('Départ et direction de la volée',origine,along)
    points=[];faces=[];index=[];noms=[];profil=[]
    for o in sorted(master.objects,key=lambda o:o.name):
        if o.name.startswith('Atmosphère de l’abbatiale') or o.type!='MESH' or o.hide_render or not o.data.vertices:continue
        B=boite(o,T)
        if (B.min(0)>[4.5,-6,15]).any() or (B.max(0)<[-3,-24,8]).any():continue
        V,F=geometrie(o,T,True)
        Q=np.column_stack(((V[:,:2]-origine)@travers,(V[:,:2]-origine)@along,V[:,2]))
        if (Q.min(0)>[.55,12,15]).any() or (Q.max(0)<[-.55,-3,8]).any():continue
        U=Q[F];m=np.all((U.min(1)<[.55,12,15])&(U.max(1)>[-.55,-3,8]),1)
        if not m.any():continue
        ids,I=np.unique(F[m].ravel(),return_inverse=True)
        if couche(o):
            seg=coupe(Q[ids],I.reshape(-1,3),0,0,(1,2),(-3,8,12,15))
            if seg:profil.append([couche(o),o.name,seg])
        noms.append(o.name);index.append(len(faces))
        faces.extend((I.reshape(-1,3)+len(points)).tolist());points.extend(V[ids].tolist())
    bvh=BVHTree.FromPolygons(points,faces,all_triangles=True)
    with (p/'Profil-V04.json').open('w') as f:
        json.dump(dict(origine=origine.tolist(),direction=along.tolist(),travers=travers.tolist(),lignes=profil),f,ensure_ascii=False,separators=(',',':'))
    def rayon(b,x,y,z,sgn,d):
        hit,_,j,_=b.ray_cast((float(x),float(y),float(z)),(0.,0.,sgn),d)
        if hit is None:return None,''
        return round(hit.z,4),noms[bisect_right(index,j)-1] if b==bvh else ''
    bilan=collections.Counter();alertes=collections.Counter()
    with (p/'Passage-V04.csv').open('w',encoding='utf-8-sig') as f:
        w=csv.writer(f)
        w.writerow(['s_m','deport_m','X_HT','Y_HT','Sol prévu','Impact bas','Support','Impact haut','Objet au-dessus','Échappée','Résultat'])
        for s in np.arange(-100,445)*.025:
            for u in [-.35,-.175,0.,.175,.35]:
                x,y=origine+along*s+travers*u
                z,_=rayon(sol,x,y,11.,-1.,3.)
                if z is None:z=10.72 if s<=0 else 9.
                bas,b=rayon(bvh,x,y,z+1.,-1.,1.75)
                haut,h=rayon(bvh,x,y,z+1.,1.,3.)
                hauteur=round(haut-bas,4) if bas is not None and haut is not None else None
                etat='Contrôle'
                if bas is None or bas<z-.05:etat='Sol à vérifier'
                elif bas>z+.05:etat='Obstacle bas'
                elif hauteur is not None and hauteur<1.95:etat='Obstacle haut'
                bilan[etat]+=1
                if etat!='Contrôle':alertes[etat,h if etat=='Obstacle haut' else b]+=1
                w.writerow([round(s,3),u,round(x,4),round(y,4),z,bas,b,haut,h,hauteur,etat])
    print(bilan,alertes.most_common(10))
if __name__=='__main__':tracer(sys.argv[1])
