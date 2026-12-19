"""Raccord du soubassement est et de la salle des Gardes."""
from arcatures import *
u0,z0=.078,64.82
r0=.733
def oculus(m,c,v,f):
    def p(t,r,square=False):
        if square:r/=max(abs(cos(t)),abs(sin(t)))
        return (u0+r*cos(t),z0+r*sin(t))
    def couronne(lot,r,R,a,b,w,n,nuance=rive):
        for i in range(n):
            for joint in (0,.011):
                t=2*pi*(i+joint)/n;T=2*pi*(i+1-joint)/n
                q=[p(t,r),p(t,R),p(T,R),p(T,r)]
                if joint:lot.panneau(q,a,b,nuance(),.006,.005)
                else:lot.panneau(q,a-.006,b-.017,'mortier')
    for i in range(32):
        t=i*pi/16;T=t+pi/16
        m.panneau([p(t,.92),p(t,1.196,1),p(T,1.196,1),p(T,.92)],-.72,.05,'mortier')
        a=t+.003;b=T-.003
        m.panneau([p(a,.92),p(a,1.196,1),p(b,1.196,1),p(b,.92)],-.23,.077,ton(),.008,.006)
    couronne(c,r0,.814,-.435,.096,None,32)
    couronne(c,.813,.947,-.362,.132,None,32)
    for j in range(3):
        r,d,w=[(.743,.08,.035),(.83,.122,.024),(.93,.108,.04)][j]
        for i in range(56):
            c.tube((*p(i*pi/28,r),d),(*p((i+1)*pi/28,r),d),w,rive(),10)
    cintre(c,u0,.961,z0,.961,.135,.117,.197,k=0,nb=18,debord=.099)
    for i in (-1,1):
        c.bloc(u0+i*1.03-.108,u0+i*1.03+.108,z0-.11,z0+.028,-.1,.216,rive(),.016,.013)
    v.panneau([p(t*pi/32,.78)for t in range(64)],-.48,-.256,'vitra1')
    for j in (-1,1):
        for i in range(-7,8):
            if not i:continue
            a=.102*i;b=sqrt(r0*r0-a*a)
            q,r=[(u0+a,z0+s*b,-.249) if j==1 else (u0+s*b,z0+a,-.249)for s in (-1,1)]
            f.tube(q,r,.006,'came',6)
    for i in (0,1):
        a,b=[(*p((i/2+j)*pi,.75),-.199)for j in (0,1)]
        f.tube(a,b,.039,'fer',12)
        f.tube((*a[:2],-.155),(*b[:2],-.155),.014,'came')
    f.tube((u0,z0,-.19),(u0,z0,-.122),.062,'fer',12)
def salle(m,c,v,f,bois):
    a,b=-4.693,3.872
    mur(m,a,b,61.092,61.49,face)
    x=.054;r=.958;z=61.49;Z=63.38
    mur(m,a,x-r,z,Z,face)
    mur(m,x+r,b,z,Z,face)
    mur(m,a,b,Z,z0-1.196,face)
    mur(m,a,u0-1.196,z0-1.196,z0+1.196,face)
    mur(m,u0+1.196,b,z0-1.196,z0+1.196,face)
    mur(m,a,b,z0+1.196,67.068,face)
    oculus(m,c,v,f)
    table(c,x,r,z,Z,-.414,.106,.218)
    for i in range(3):
        c.bloc(x-r-.22+i*.786,x-r+.562+i*.786,Z,Z+.231,-.417,.091,ton(),.008,.006)
    # Vantail clos et grille en saillie. Seul l'extérieur est interprété.
    v.bloc(x-r-.062,x+r+.062,z-.065,Z+.06,-.561,-.361,'ombre')
    for i in range(14):
        w=x-r+i*2*r/14
        bois.bloc(w+.004,w+2*r/14-.004,z+.018,Z-.015,-.39,-.264+R.uniform(-.014,.009),'chene' if i%4 else 'planches',.006,.005)
    for t in (61.745,62.448,63.129):
        bois.bloc(x-r+.018,x+r-.027,t-.083,t+.077,-.284,-.213,'chene',.008,.007)
    for i,y in enumerate(np.linspace(x-r+.037,x+r-.037,11)):
        f.tube((y,z-.04,.091),(y,z+.16,.239),.019,'fer')
        f.tube((y,z+.155,.239),(y,Z-.121,.239),.019,'fer')
        f.tube((y,Z-.121,.239),(y,Z+.04,.081),.019,'fer')
        for t in (61.69,62.42,63.224):
            if not i%2:f.tube((y,t,.224),(y,t,.285),.029,'fer')
    for t in (61.69,62.07,62.42,62.825,63.224):
        f.bloc(x-r-.024,x+r+.024,t-.023,t+.023,.197,.25,'fer',.006)
        for y in [x-r,x+r]:f.tube((y,t,.228),(y,t,.041),.022,'fer')
def assise(u,z):
    if z<59.92:return 1.088-.583*(z-59.565)/.355
    return .505-.421*(z-59.92)/1.172
def renfort(u,z):
    return .46-.0064*(z-59.58)-max(0.,u-5.41)*.155-max(0.,min(1.,(z-65.98)/1.776))*.356
def epaulements(m,p,j):
    a,b=-4.693,3.872
    mur(m,a,b,59.565,59.92,assise,.324,.53,1.54)
    mur(m,a,b,59.92,61.092,assise,.248,.477)
    mur(m,a,b,67.068,68.415,face,.241,.463)
    for x,y in [(-6.274,a),(b,5.791)]:
        mur(p,x,y,59.57,65.98,renfort,.281,.514,2.554)
        mur(p,x,y,65.98,67.757,renfort,.253,.477,2.44)
        for u,U in coupe(x,y,.48):
            p.bloc(u+.002,U-.002,65.815,66.024,.099,.486,rive(),.012,.008)
        # Entablement à fruit de chaque côté de la salle.
        x0,x1=(-6.235,-5.853) if x<0 else (5.147,4.977)
        if x<0:q=[(x,67.753),(y,67.753),(y,68.418),(x1,68.418)]
        else:q=[(x,67.753),(y,67.753),(y,68.418),(x,68.418)]
        p.panneau(q,-2.086,face,ton(),.009,.01)
    for u,U in coupe(a-.073,b+.073,.557):
        m.bloc(u,U,67.045,67.174,-.101,.146,rive(),.014,.005)
    # Joues des contreforts posées à angle droit au nu de façade.
    for c,s in [(-6.271,-1),(5.79,1)]:
        lat=Sud(lambda d,z,t:nef(c+s*t,z,-s*d))
        for z,Z in assises(59.58,67.792,.274):
            for u,U in coupe(-2.105,renfort(c,Z)-.01,.506,.199):
                lo,hi=sorted([-s*u,-s*U])
                pierre(lat,lo,hi,z,Z,-.186,.014)
        joindre(j,lat)
    # Pied des appuis, liaison avec la corniche ancienne.
    for x,X,d in [(-6.27,-4.678,1.611),(3.87,5.791,1.331)]:
        mur(p,x,X,59.55,59.846,lambda u,z:d-(d-.447)*(z-59.55)/.296,.31,.436,1.83)
def joindre(a,b):
    n=len(a.v);a.v+=b.v;a.f.extend([tuple(n+k for k in f) for f in b.f]);a.m+=b.m;a.nb+=b.nb
def aile(m,f,v):
    def nu(u,z):return -2.078+.068*(u+6.)-.0063*(z-60.)
    a,b=-10.676,-6.199
    def zone(u,U,z,Z):mur(m,u,U,z,Z,nu,.277,.493,1.628)
    zone(a,b,59.56,60.39)
    for x,r,z,Z in [(-8.414,.684,60.39,62.116),(-8.363,.107,64.179,65.041),(-8.252,.106,68.116,68.898)]:
        if z>63:zone(a,b,62.116 if z<66 else 65.041,z)
        zone(a,x-r,z,Z);zone(x+r,b,z,Z)
        d=nu(x,z)
        baie_basse(m,v,f,x,r,z,Z,6 if r>.2 else 1,d)
    zone(a,b,68.898,69.054)
    # Un retour de dalle recouvre l’ancien massif sous la tour.
    m.bloc(a,b,59.521,59.588,-3.49,1.06,'mortier')
    for u,U in coupe(a,b,.486):
        for d,D in coupe(-2.39,1.095,.426):
            m.bloc(u+.003,U-.003,59.567,59.654+R.uniform(-.01,.009),d+.003,D-.003,nuance_pied(),.009,.008)

