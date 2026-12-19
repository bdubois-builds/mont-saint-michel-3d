"""Retours du levant. Fermeture au droit des parties conservées des logis et de la courtine."""
from comble import *
def retour(m,chaines,f,v):
    def nu(x,z):return -2.078+.068*(x+6.)-.0063*(z-60.)
    a,b=-10.677,-5.827
    def zone(u,U,z,Z):mur(m,u,U,z,Z,nu,.261,.441,1.343,claire)
    zone(a,b,69.046,70.622)
    for x,z,Z in [(-8.219,70.622,71.438),(-8.228,73.915,74.885)]:
        if z>73:zone(a,b,71.438,z)
        zone(a,x-.116,z,Z);zone(x+.116,b,z,Z)
        if z<73:baie_basse(m,v,f,x,.116,z,Z,1,nu(x,z))
        else:v.bloc(x-.147,x+.147,z-.034,Z+.033,-2.929,-2.519,'ombre')
    zone(a,b,74.885,76.121)
    mur(m,a,b,76.117,77.771,decal(nu,.148),.248,.487,1.196,claire)
    for u,U in [(a,-9.918),(-9.345,-8.622),(-7.953,-6.996),(-6.412,b)]:
        mur(chaines,u,U,77.761,78.202,decal(nu,.132),.241,.436,.712,claire)
    # Pierre de liaison au décroché. Les lits s'engagent dans les deux murs.
    for z,Z in assises(67.71,69.183,.254):
        chaines.bloc(-6.387,-5.795,z+.002,Z-.002,-2.375,-1.841,ton(),.014,.009)
    m.bloc(-10.664,-5.819,68.964,77.881,-4.613,-2.591,'mortier')
    for z,Z in assises(59.557,69.087,.289):
        for d,D in coupe(-3.402,-2.386,.497):
            chaines.bloc(-10.684,-10.243,z+.004,Z-.004,d+.004,D-.004,claire(),.01,.009)
    m.bloc(-6.742,-5.482,76.039,78.692,-6.786,-2.752,'mortier')
    for z,Z in assises(76.003,78.621,.231):
        for d,D in coupe(-6.82,-2.782,.49):
            m.bloc(-5.648,-5.426,z+.002,Z-.005,d+.004,D-.004,claire(),.012,.008)
    m.bloc(-10.571,-5.754,77.526,78.499,-7.113,-2.72,'ter4')
def claire():
    return R.choice(['ter1','ter3','ter2','ter3','ter7','ter4','ter5'])
def courtine(m,c,f,v):
    a,b=5.778,9.193
    def nu(u,z):
        return .458-.148*(u-5.32)-.005*(z-60)-min(.363,max(0,z-65.95)*.199)
    # Raccord de la maçonnerie au glacis d'origine.
    mur(m,a,b,59.542,59.935,lambda u,z:nu(u,z)+(59.935-z)*1.97,.386,.497,1.582)
    mur(m,a,b,59.926,65.955,nu,.281,.435,2.018,claire)
    mur(m,a,b,65.951,67.776,nu,.276,.41,1.52)
    mur(m,a,b,67.773,68.418,nu,.247,.431,1.061)
    # Fenêtre d'archère dans la courtine. Parement biais sous le chemin de ronde.
    u=6.571;z=69.094;Z=69.378
    mur(m,4.965,b,68.414,z,nu,.262,.443,1.264,claire)
    mur(m,4.965,u-.079,z,Z,nu,.262,.443,1.264,claire)
    mur(m,u+.079,b,z,Z,nu,.262,.443,1.264,claire)
    v.bloc(u-.106,u+.106,z-.087,Z+.083,-1.039,nu(u,z)-.243,'ombre')
    mur(m,4.965,b,Z,72.274,nu,.248,.415,1.264,claire)
    mur(c,4.965,b,72.274,72.604,nu,.31,.467,.724,claire)
    for x,X in [(4.965,6.187),(6.947,8.834)]:
        mur(c,x,X,72.598,73.023,nu,.241,.42,.69,claire)
        for t,T in coupe(x-.015,X+.015,.491):
            c.bloc(t+.003,T-.003,73.01,73.126,decal(nu,-.71),decal(nu,.026),rive(),.008,.01)
    for x,X in ((6.187,6.947),(8.834,b)):
        c.bloc(x,X,72.538,72.662,decal(nu,-.72),decal(nu,.019),rive(),.012,.014)
    # Éviter le jour entre le vieux remplissage et la tourelle nord.
    for z,Z in assises(59.544,71.66,.31):
        c.bloc(9.172,9.419,z+.003,Z-.003,-2.181,nu(9.253,z)-.024,claire(),.012,.012)
    m.bloc(5.39,9.38,59.544,70.71,-2.679,-1.042,'mortier')
    m.bloc(5.343,5.926,59.55,67.777,-1.937,.026,'ter3')
    # Trace de la conduite sous la rangée des merlons.
    for x,X in coupe(4.989,9.261,.54):
        c.bloc(x,X,71.986,72.097,decal(nu,-.091),decal(nu,.047),rive(),.012,.006)
def cheminee(m,c,v):
    # Section à huit pans, profil calé sur le nuage de points et le modèle CMN.
    x,d=4.808,-12.413
    for z,Z in assises(75.714,77.405,.277):
        m.bloc(x-.679,x+.537,z+.002,Z-.002,d-.645,d+.642,ton(),.021,.019)
    n=8
    def pan(r,z,t):
        a=(t+.5)*pi/4
        return (x+r*cos(a),z,d-r*sin(a))
    for z,Z in assises(77.387,80.768,.203):
        r=.614-.023*(z-77.38)
        profil(m,x,d,[(z-.007,r-.005),(Z+.011,r-.01)],'mortier',8)
        for j in range(n):
            m.anneaux([[pan(rr,h,t)for t,rr in ((j+.009,r-.109),(j+.009,r+.013),(j+.988,r+.013),(j+.988,r-.109))]for h in (z+.004,Z-.004)],ton())
    for z,Z,r in [(77.335,77.51,.741),(77.504,77.727,.683),(78.61,78.741,.674),(79.883,80.041,.638),(80.568,80.711,.646),(80.701,80.981,.608)]:
        profil(c,x,d,[(z,r-.062),(z+.057,r),(Z-.023,r),(Z,r-.03)],rive(),8)
    profil(v,x,d,[(80.978,.448),(80.995,.452)],'bas',8)
    for j in range(8):
        c.anneaux([[pan(rr,z,t) for t,rr in ((j,.383),(j,.604),(j+.999,.604),(j+.999,.383))] for z in (80.964,81.057)],rive())
def pavillon(lot,planches,rive):
    # Quatre arêtiers inégaux sur un égout non rectangulaire.
    xy=np.array([[-10.529,78.802,-2.97],[-5.397,78.675,-2.623],[-5.451,78.693,-6.784],[-10.433,78.824,-7.389]])
    sommet=np.array([-8.113,82.424,-5.164])
    for a,b in zip(xy,np.roll(xy,-1,axis=0)):
        def point(t,v):return ((1-t)*a+t*b)*(1-v)+sommet*v
        def dalle(lot,q,m,e,b):
            p=np.array(q)
            if np.cross(p[1]-p[0],p[-1]-p[0])[1]<0:p=p[::-1]
            lot.anneaux([p-[0,e,0],p+[0,b,0]],m)
        dalle(planches,[a,b,sommet],'schiste3',.189,-.019)
        for j in range(30):
            s=j/30;t=(j+.999)/30
            n=max(1,round(np.linalg.norm(b-a)*(1-s)/.214))
            w=np.r_[0,(np.arange(1,n)+(.24 if j%2 else -.212))/n,1]
            for k,K in zip(w,w[1:]):
                r=.0013
                q=[point(k+r,s),point(K-r,s),point(K-r,t),point(k+r,t)]
                q[0][1]+=.023;q[1][1]+=.023
                dalle(lot,q,'schiste'+str(R.randint(1,5)),.045,R.uniform(-.004,.005))
        for j in range(7):
            rive.tube(point(0,j/7),point(0,(j+1)/7),.052,'solin',10)
        rive.tube(a,b,.064,'zinc',10)
        floor=[a.copy(),b.copy()];floor[0][1]=77.66;floor[1][1]=77.66
        for i in range(4):
            def p(t,h):
                x=(1-t)*a+t*b
                x[1]+=h;return x
            for j in range(11):
                u=(a+b)*.5-sommet;u[1]=0;u=u/np.linalg.norm(u)*.281
                v=-.226*(i+1)
                q=np.array([p((j+.008)/11,v),p((j+.992)/11,v),p((j+.992)/11,v+.224),p((j+.008)/11,v+.224)])
                if np.dot(np.cross(q[1]-q[0],q[-1]-q[0]),u)<0:q=q[::-1]
                planches.anneaux([q-u,q],claire())

