"""Maison 022 • deux terrasses en retrait et leurs chambres côté baie."""
from taille import *
from degager import pts
A=np.array([78.369,.006]);B=np.array([79.453,8.564])
L=np.linalg.norm(B-A);u=(B-A)/L;d=u[::-1]*[1,-1]
X=4.306
def plan(p):return np.c_[(p[:,:2]-A)@u,(p[:,:2]-A)@d,p[:,2]]
def elevation(p):return np.c_[A+p[:,0,None]*u+p[:,2,None]*d,p[:,1]]
def horizontal(q):return elevation(np.c_[L-q[:,0],q[:,2],q[:,1]])
def devant(o,j):
    x,y,z=plan(pts(o)).T
    if j==4371:return np.ones(len(x),bool)
    if j==337:return (y>.095)&(y<5.751)&(((x>7.968)&(x<9.39))|((x>-.319)&(x<.805)))
    return (x>.234)&(x<L-.231)&(y>-.056)&(y<.181)&(z>36.842)
def terrain(o):
    # Abaisser seulement les petites bosses du sol qui dépassent la plateforme basse.
    M=np.asarray(o.matrix_world)
    q=pts(o,False)
    x,y,z=plan(q).T
    a=(x>-.28)&(x<L+.13)&(y>1.472)&(y<6.136)&(z>35.984)&(z<37.244)
    if not a.any():return
    cle=o.shape_key_add(name='V57 • Lit des terrasses',from_mix=False)
    delta=np.linalg.inv(M[:3,:3])[:,2]
    for j in np.flatnonzero(a):
        e=cle.data[int(j)]
        e.co=np.asarray(e.co)+(35.966-z[j])*delta
    cle.value=1.
    print('Terrain des terrasses',int(a.sum()))
def maison(lots):
    mur=Lot();baie=Lot();toit=Lot();sol=Lot();corps=Lot();garde=Lot()
    # Poser le seuil de la terrasse haute à la cote du nuage, et laisser un
    # retrait de 9 cm devant le vitrage dans le parement de schiste.
    for haut,z,Z,y in [(False,36.143,39.244,2.15),(True,39.484,42.396,.163)]:
        h=2.245 if haut else 2.399
        v=[2.169,6.436]
        w=1.723
        for c in v:
            a=c-w/2;b=c+w/2
            baie.bloc(a,b,z+.017,z+h+.048,y-.162,y-.14,'ombre')
            for i,f in enumerate([a-.069,c-.028,b-.024]):
                baie.bloc(f,f+.087,z+.036,z+h+.067,y-.134,y+.017,'chene',.004)
            for i,j in [(a+.013,c-.021),(c+.033,b-.016)]:
                baie.bloc(i,j,z+.081,z+h-.043,y-.131,y-.104,'vitra2'if haut else'verre')
                # Voilages de part et d’autre du vitrage, sans texture photographique.
                for t in range(4):
                    f=(i+t*.055 if i<c else j-.189+t*.05)
                    baie.bloc(f,f+.041,z+.134,z+h-.056,y-.105,y-.093+(t%2)*.012,'acier' if t%2 else 'solin',.003)
                baie.bloc(i,j,z+.061,z+.177,y-.119,y-.046,'planches',.004)
                baie.bloc(i,j,z+h-.086,z+h-.028,y-.119,y-.046,'chene',.003)
            baie.bloc(a-.106,b+.106,z+h-.031,z+h+.117,y-.156,y+.026,'chene',.006)
            baie.bloc(a-.113,b+.113,z-.046,z+.072,y-.152,y+.157,'ter2',.008)
            baie.tube((c+.079,z+.963,y+.014),(c+.079,z+1.154,y+.014),.014,'laiton')
            baie.tube((c+.079,z+1.084,y+.031),(c+.185,z+1.084,y+.031),.016,'laiton')
            sol.bloc(c-.49,c+.49,z+.005,z+.028,y+.238,y+.687,'chene',.004)
        if not haut:
            parement(mur,L-.075,z,Z,[(c-w/2,c+w/2,z,z+h+.063) for c in v],ep=.397,h=.216,pas=.461,nu=y,base=.057)
            corps.bloc(.049,L-.049,32.1,z,-.06,5.762,'mortier')
            corps.bloc(.071,L-.086,z,Z,.056,1.801,'mortier')
            mur.bloc(.01,L-.01,Z,39.388,-.049,y+.089,'ter7')
            mur.bloc(.016,L-.013,39.334,39.438,-.077,y+.126,'zinc',.013)
            mur.tube((0.,39.39,y+.151),(L,39.39,y+.151),.063,'bac')
            for a in [.044,L-.105]:mur.tube((a,36.144,y+.045),(a,39.37,y+.106),.051,'bac')
        else:
            for i in range(23):
                u0,u1=np.linspace(z,Z,24)[i:i+2]
                trous=[(c-w/2,c+w/2) for c in v] if u0<z+h+.056 else []
                for a,b in hors(.056,L-.07,trous):
                    toit.bloc(a,b,u0,u1,.01,y-.023,'schiste5')
                    for r,t in coupe(a,b,.229):
                        toit.bloc(r+.002,t-.002,u0+.001,u1-.002,y-.035,y+R.uniform(-.004,.001),R.choice(['schiste1','schiste2','schiste2','schiste3','schiste5']),.002)
    # Sols en pierre, perrons et murets latéraux. Les abouts s’arrêtent au
    # départ de la pente. La galerie supérieure porte un garde-corps fin.
    for z,a,b,n in [(36.148,2.132,5.671,9),(39.488,.063,2.234,6)]:
        sol.bloc(.059,L-.053,z-.124,z-.016,a,b,'mortier')
        for i in range(n):
            y,Y=np.linspace(a,b,n+1)[i:i+2]
            for l,r in coupe(.06,L-.059,.753):
                sol.bloc(l+.003,r-.003,z-.084,z+R.uniform(-.002,.002),y+.004,Y-.004, R.choice(['dalle1','dalle2','dalle3']),.004)
    # Tablettes et maçonnerie communes aux deux niveaux, sans murets parallèles.
    for droite in [False,True]:
        v=L-.307 if droite else -.073
        def F(p):
            a,z,e=p.T
            return elevation(np.c_[v+e,z,-a])
        b=Lot()
        for a,f,z,Z in [(0.,2.268,35.48,40.254),(2.268,5.843,33.038,37.142)]:
            b.bloc(-f,-a,z,Z,-.056,.385,'mortier')
            for j in range(round((Z-z)/.223)):
                c,d0=np.linspace(z,Z,round((Z-z)/.223)+1)[j:j+2]
                for x1,x2 in coupe(-f,-a,.485):
                    b.moellon(x1,x2,c,d0,-.082,-.039)
                    b.moellon(x1,x2,c,d0,.367,.414)
            for x1,x2 in coupe(-f,-a,.581):
                b.bloc(x1+.004,x2-.004,Z,Z+.131,-.106,.437,rive(),.008,.009)
        lots.ajouter('Maison 022 • Retours maçonnés',b,F)
    # Parement du soutènement inférieur joint au niveau du balcon bas.
    for j in range(21):
        a,b=np.linspace(32.734,37.102,22)[j:j+2]
        for p,q in coupe(.184,L-.109,.539):
            mur.moellon(p,q,a,b,5.673,5.976)
            if j>=16:mur.moellon(p,q,a,b,5.557,5.692)
    mur.bloc(.203,L-.113,32.,37.101,5.638,5.938,'mortier')
    for p,q in coupe(.191,L-.097,.648):
        mur.bloc(p+.004,q-.004,37.088,37.225,5.532,6.036,rive(),.01,.009)
    for z in (39.657,40.464):
        garde.tube((.215,z,2.17),(L-.158,z,2.17),.019,'fer')
    for i,x in enumerate(np.linspace(.292,L-.23,71)):
        fort=i%10==0
        garde.tube((x,39.431 if fort else 39.66,2.17),(x,40.467,2.17),.018 if fort else .007,'fer')
    for z,a,b,h in [(36.15,2.17,5.612,1.72),(39.482,.15,2.154,1.451)]:
        for t in (a,(a+b)/2,b):
            garde.bloc(X-.041,X+.041,z,z+h+.035,t-.041,t+.041,'chene',.003)
        for t in (z+.078,z+h-.12):garde.bloc(X-.043,X+.043,t,t+.099,a,b,'planches')
        for p,q in coupe(a,b,.111):garde.bloc(X-.021,X+.021,z+.121,z+h-.061,p+.004,q-.005,R.choice(['chene','planches']),.004)
    for n,o in [('Pierre des deux terrasses',mur),('Soubassement',corps),('Portes-fenêtres côté baie',baie),('Bardage de schiste',toit),('Paliers et seuils',sol),('Fer et claustras',garde)]:
        lots.ajouter('Maison 022 • '+n,o,elevation)

