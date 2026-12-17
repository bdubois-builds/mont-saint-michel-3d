"""Les deux cours sont proposées à partir des alignements des façades de la maquette."""
from suspendus import *
def cour(g,points,z):
    # Dallage en pente douce jusqu'au caniveau. Découpe des pavés sur le contour convexe.
    P=[V((x,y,z))for x,y in points]
    d=(P[1]-P[0]).normalized();n=Z.cross(d)
    def hauteur(q):return q-Z*((q-P[0]).dot(n)*.012)
    g.tube([[p-Z*4.13 for p in P],[hauteur(p)-Z*.022 for p in P]],'Mortier')
    def coupe(x,w,f,h):
        pts=P
        for a,r in [(d,x),(-d,-w),(n,f),(-n,-h)]:
            def cote(p):return (p-P[0]).dot(a)-r
            out=[]
            for p,q in zip(pts,pts[1:]+pts[:1]):
                e,b=cote(p),cote(q)
                if e>=0:out.append(p)
                if (e<0)!=(b<0):out.append(p.lerp(q,e/(e-b)))
            pts=out
            if len(pts)<3:return
        c=sum(pts,V((0,0,0)))/len(pts)
        if min((q-p).length for p,q in zip(pts,pts[1:]+pts[:1]))<.003:return
        k=u(-.005,.004)
        g.tube([[hauteur(p.lerp(c,l))+Z*(a+k)for p in pts]for l,a in [(0,-.09),(.02,-.011),(.109,0)]],pick(roches))
        inventaire['pavés']+=1
    for i in range(30):
        x=-3+u(-.16,.16)
        while x<8:
            l=u(.203,.364)
            coupe(x+.004,x+l-.004,i*.168+.004,(i+1)*.168-.004)
            x+=l
    inventaire['cours pavées']+=1
    return d,n
def cours():
    g=Lot('31 • Pavés et caniveaux des deux cours')
    d,n=cour(g,[(103.22,44.10),(107.63,45.89),(104.21,49.64),(103.72,49.77),(100.95,48.16)],17.838)
    cour(g,[(108.79,42.18),(111.99,41.50),(112.37,43.23),(109.39,45.68),(107.35,45.90)],17.5)
    for x,y,z in [(104.1,46.79,17.838),(103.38,47.59,17.838)]:
        p=V((x,y,z));p.z+=.016-(p-V((103.22,44.10,z))).dot(n)*.012
        g.bloc(p-d*.24,p+d*.24,.23,.023,'Fonte')
        for k in range(-6,7):
            t=p+d*k*.035+Z*.017
            g.bloc(t-n*.12,t+n*.12,.013,.018,'Clou')
        for s in (-1,1):
            g.bloc(p-n*.122*s-d*.253,p-n*.122*s+d*.253,.022,.051,'Plomb')
    obj=g.fin();t=arbre_bvh(obj)
    b=Lot('32 • Poteries des deux cours')
    v=Lot('33 • Feuillages des cours basses')
    for x,y,h,i in [(103.42,44.99,.39,3),(103.82,44.91,.225,2),(102.1,47.53,.43,0),(102.39,47.98,.28,1),
                     (103.44,48.74,.41,3),(103.87,48.36,.34,0),(105.36,45.73,.36,2),(104.91,47.58,.27,0),
                     (108.68,44.47,.43,3),(109.09,44.33,.26,1),(109.33,43.07,.37,0)]:
        p=t.ray_cast(V((x,y,23)),-Z)[0]
        assert p and p.z>17,(x,y)
        pot(b,v,p,.629*h,h,pick(['Tuile','Argile','Brun cuit']),i,g.nom)
    b.fin();v.fin()
    # Centres des baies réels extraits des vitrages Maison.047 et Maison.012.
    b=Lot('34 • Ferrures et jardinières des baies')
    v=Lot('35 • Hortensias, lierre et vergerettes')
    for i,(x,y,z,dx,dy) in enumerate([(104.424,44.721,24.034,1.055,.428),(106.415,45.529,24.034,1.055,.428),
          (102.628,45.388,21.511,.565,-1.001),(101.594,47.22,24.393,.565,-1.001),
          (107.958,44.626,24.331,.422,-1.058),(107.958,44.626,27.051,.422,-1.058)]):
        d=V((dx,dy,0)).normalized();n=Z.cross(d)
        p=V((x,y,z))+.291*n-Z*.092
        bac(b,p,d,n,1.068,.248,.216,True)
        for j in (-1,0,1):
            q=racine(v,b.nom,p+d*(.316*j),'potée de fenêtre')
            if j==0 or (i%2==0 and j<0):
                hortensia(v,q,u(.294,.419),['Grenat','Framboise','Rose'] if i!=3 else ['Crème','Nacre'])
            elif j==1:retombe(v,q,d,n,.205,u(.53,.89),.346,6)
            else:erigeron(v,q,.22,18)
    b.fin();v.fin()
