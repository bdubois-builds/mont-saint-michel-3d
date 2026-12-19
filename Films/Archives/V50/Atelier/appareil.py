"""Pavage du parvis, retours d'assises et deux volées. Dimensions en mètres."""
from mailles import *
from trace import *
from lit import support
def partage(a,b,portee,r,var=.26):
    n=max(1,round((b-a)/portee));ds=[r.uniform(1-var,1+var)for _ in range(n)]
    return np.r_[a,a+np.cumsum(ds)*(b-a)/sum(ds)]
def bout(p):
    return np.array(p.exterior.coords[:-1])
def bords(p):
    for a,b in zip(bout(p),np.roll(bout(p),-1,axis=0)):
        t=b-a;l=np.linalg.norm(t);t/=l;ext=np.array([t[1],-t[0]])
        yield a,b,l,t,ext
def module(p,h,genre,lot,r):
    if p.area<.0015:return
    d=r.uniform(.0034,.0063)
    if genre in ['seuil','bord']:d=.0044
    nuance=r.choice(['sable','rose','perle','fauve','lin','gris','terre','perle','sable','gris'])
    if genre=='seuil':nuance=r.choice(['marche','marche','marche2'])
    if genre=='bord':nuance=r.choice(['rive1','rive2','rive3'])
    for piece in get_parts(p.buffer(-d,join_style='mitre')):
        if piece.area<.001 or piece.geom_type!='Polygon':continue
        p2=piece.simplify(.0018)
        a,b,c,e=p2.bounds
        if c-a<.034 or e-b<.034:continue
        du,dv=r.uniform(-.0013,.0013),r.uniform(-.001,.001)
        val=r.uniform(-.00145,.0015)
        def haut(x,y):return h(x,y)+val+(x-a)*du+(y-b)*dv
        coin=.014 if genre=='sol'else .006
        lot.pierre(p2,haut,.048 if genre=='sol' else .083,nuance,r,coin,r.uniform(.0025,.0052))
def dallage(G,h,genre,lot,r,largeur,longueur,trans=False):
    for p in get_parts(G):
        if p.area<.003:continue
        a,b,c,d=p.bounds
        if trans:a,b,c,d=b,a,d,c
        xx=partage(a,c,largeur,r,.115)
        for u,v in zip(xx,xx[1:]):
            ligne=box(b,u,d,v)if trans else box(u,b,v,d)
            for zone in get_parts(p.intersection(ligne)):
                if zone.area<.001:continue
                g=zone.bounds
                t=partage(g[0 if trans else 1],g[2 if trans else 3],longueur,r,.28)
                for i,j in zip(t,t[1:]):
                    el=box(i,u,j,v)if trans else box(u,i,v,j)
                    for m in get_parts(zone.intersection(el)):
                        if m.area>.001:module(m,h,genre,lot,r)
def couronnement(p,h,lot,r):
    reste=p
    for a,b,l,t,o in sorted(bords(p),key=lambda e:-e[2]):
        if l<.6 or a[0]<.05 and b[0]<.05 or max(a[1],b[1])< -9.25:continue
        g=Polygon([a,b,b-.38*o,a-.38*o])
        segments=partage(0,l,.84,r)
        for x,y in zip(segments,segments[1:]):
            A=a+t*x;B=a+t*y
            clip=Polygon([A,B,B-.38*o,A-.38*o])
            for m in get_parts(reste.intersection(clip)):
                if m.area>.001:module(m,h,'bord',lot,r)
        reste=reste.difference(g)
    return reste
def parement(g,lot,r):
    # Les joues continuent un peu sous le dallage voisin. Les lits restent horizontaux.
    for cle in ['N','S']:
        p,h=g[cle]
        for a,b,l,t,o in bords(p):
            if l<.075 or (a[0]<.05 and b[0]<.05):continue
            milieu=(a+b)*.5+o*.055
            voisins=[e for k,(q,e)in g.items()if k!=cle and q.buffer(.001).covers(Point(milieu))]
            if not voisins:continue
            hauteur=h(*milieu)-voisins[0](*milieu)
            # Le long du degré latéral, le parement doit couvrir les niveaux successifs.
            profondeur=.96 if abs(a[0]-L)<.01 and abs(b[0]-L)<.01 else hauteur
            if max(a[0],b[0])>=17.28 and min(a[1],b[1])<6.8:profondeur=max(.89,profondeur)
            lits=[0,.149,.38,.621,.835,1.05]
            for j,(haut,bas_) in enumerate(zip(lits,lits[1:])):
                if haut>profondeur+.05:break
                ab=partage(0,l,.87 if j==0 else r.uniform(.43,.70),r,.38)
                for x,y in zip(ab,ab[1:]):
                    A=a+(x+.004)*t;B=a+(y-.004)*t
                    z=np.array([h(*A),h(*B)])
                    mat=r.choice(['rive1','rive2','rive3']) if j==0 else r.choice(['mur1','mur2','mur3','mur4','mur5'])
                    lot.panneau(A,B,o,z-bas_+.004,z-haut-(.007 if j==0 else .005),r.uniform(.022,.029) if j==0 else r.uniform(.011,.018),mat,r.uniform(.003,.006))
def volet(g,lot,r,lateral_):
    # Contremarches en blocs, alignées par leurs nez. Les joints se décalent entre rangs.
    if lateral_:
        seq=[('B','M1',A0),('M1','M2',A1),('M2','M3',A2),('M3','C',A3)]
        norm=np.array([0,-1]);portee=(L,24.78)
        pt=lambda x,t:np.array([x,t])
    else:
        seq=[('B','D1',G0),('D1','D2',G1),('D2','P',G2)]
        norm=np.array([1,0]);portee=(S,N)
        pt=lambda x,t:np.array([t,x])
    for bas_,haut,t in seq:
        ab=partage(*portee,.96,r,.23)
        for x,y in zip(ab,ab[1:]):
            A,B=pt(x+.003,t),pt(y-.003,t)
            z0=np.array([g[bas_][1](*p)-.015 for p in [A,B]])
            z1=np.array([g[haut][1](*p)-.003 for p in [A,B]])
            lot.panneau(A,B,norm,z0,z1,.014,r.choice(['marche','marche2']),.005)
def batir(cont):
    g=trace(cont)
    r=random.Random(50137)
    lots=OrderedDict()
    lots['Forme continue du parvis']=support(g)
    def ajout(n):lots[n]=Lot();return lots[n]
    for k,n,w,l in [('B','Terrasse basse et belvédères',.435,.782),('P','Parvis devant les trois portes',.449,.73),('C','Passage de la Merveille',.425,.78)]:
        p,h=g[k]
        dallage(p,h,'sol',ajout(n),r,w,l)
    cour=ajout('Chaperons des deux ailes')
    for k,n in [('S','Retour au midi'),('N','Ressauts de la nef et retour nord')]:
        p,h=g[k];reste=couronnement(p,h,cour,r)
        dallage(reste,h,'sol',ajout(n),r,.397,.624)
    parement(g,ajout('Assises des murs de la terrasse'),r)
    for lateral_,cles,n in [(False,['D1','D2'],'Marches devant le portail'),(True,['M1','M2','M3'],'Marches côté Merveille')]:
        lot=ajout(n)
        for k in cles:
            p,h=g[k];dallage(p,h,'seuil',lot,r,1.05,.93,lateral_)
        volet(g,lot,r,lateral_)
    rampant(ajout("Rampant du passage nord"),r)
    return g,lots

def rampant(v,r):
    # Terminaison du parapet au-dessus du petit escalier. L'ancien couronnement
    # horizontal aboutit en U 24,78 et la remontée débute en N 7,36.
    def cote(x,y):return 80.105+(y-6.54)*.901
    def massif(a,b,c,d,fond):
        coins=[(a,c),(b,c),(b,d),(a,d)]
        pied=[v.vertex(*p,fond) for p in coins];sommet=[v.vertex(*p,cote(*p)-.134)for p in coins]
        v.face(pied[::-1],'mortier');v.face(sommet,'mortier')
        for i in range(4):
            j=(i+1)%4
            v.face([pied[i],pied[j],sommet[j],sommet[i]],'mortier')
        v.nb+=1
    massif(24.544,24.78,6.54,7.36,79.14)
    massif(24.78,25.008,6.54,7.116,79.14)
    massif(24.78,25.008,7.116,7.36,80.055)
    # Parement intérieur en pierre de taille et retour sur le palier bas.
    for i,(a,b)in enumerate(zip([79.16,79.373,79.566,79.772,79.911],[79.373,79.566,79.772,79.911,80.702])):
        sup=[cote(0,y)-.14 if i==4 else b-.005 for y in [6.544,7.357]]
        if i==4:
            # Réserver une épaisseur sous l'appui du rampant.
            sup[0]=max(79.95,sup[0])
        v.panneau([24.544,6.544],[24.544,7.357],np.array([-1,0]),[a+.005]*2,sup,.018,r.choice(['mur1','mur3','mur4']))
        if i!=4:
            v.panneau([24.546,6.54],[25.006,6.54],np.array([0,-1]),[a+.004]*2,[b-.005]*2,.017,r.choice(['mur1','mur2','mur4']))
            v.panneau([25.008,6.544],[25.008,7.093],np.array([1,0]),[a+.004]*2,[b-.005]*2,.012,'mur2')
    v.panneau([24.546,6.54],[25.006,6.54],np.array([0,-1]),[79.916]*2,[79.967]*2,.017,'rive3')
    v.panneau([25.008,6.545],[25.008,7.107],np.array([1,0]),[79.916]*2,[79.967,cote(0,7.107)-.14],.013,'mur4')
    v.panneau([25.008,7.116],[25.008,7.359],np.array([1,0]),[80.098]*2,[cote(0,7.116)-.14,80.70],.013,'mur3')
    for c,d,b in [(6.517,6.944,25.033),(6.952,7.361,25.033)]:
        v.pierre(box(24.51,c,b,d),cote,.153,'rive2',r,.006,.005)
