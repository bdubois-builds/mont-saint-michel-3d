"""Petit comble contre le degré sud. Les deux versants sont établis sur le nuage de points.
Le traitement des pignons et le matériau restent proposés par analogie."""
from taille import *
from degager import pts
K=sqrt(.5)
def P(q):
    a,y,z=q.T;d=y-.5016-.10864*a
    return np.c_[48+K*(a+d),-39+K*(d-a),z]
def pente(x,y):return 41.945+.01084*x+min(-.82439*y,.91626*y)
def sol(sc,o):
    # Sous la couronne des arbres, la cote du terrain interpolé remonte jusqu'au toit.
    p=pts(o,False)
    x,y,z=p.T;a=(x-y-87)*K;d=(x+y-9)*K+.5016+.10864*a
    k=(a>-2.06)&(a<3.76)&(d>-1.703)&(d<1.487)&(z>39.687)&(z<43.223)
    assert k.sum()>5
    cle=o.shape_key_add(name='V57 • Assise du petit comble',from_mix=False)
    dz=np.linalg.inv(np.asarray(o.matrix_world)[:3,:3])[:,2]
    for i in np.flatnonzero(k):
        e=cle.data[int(i)]
        e.co=np.asarray(e.co)+(39.667-z[i])*dz
    cle.value=1.
    # Les deux instances du couvert végétal traversaient le faîtage.
    for n,x,y,z in [('Feuillu • port bas 170',45.35,-40.39,40.75),('Buisson 672',46.006,-39.79,40.9)]:
        t=sc.objects.get(n)
        if not t:continue
        assert t.instance_type=='COLLECTION'and not t.parent
        t['V57 • Plantation initiale']=list(t.location)
        t.location=(x,y,z)
def appui(lots):
    ardoise=Lot();mur=Lot();r=Lot();lin=Lot()
    a,b=-1.942,3.356
    for y,Y,n in [(-1.237,0.,11),(0.,1.309,12)]:
        mur.bloc(a+.136,b-.141,y*.894,Y*.894,36.398,lambda x,y:pente(x,y)-.083,'mortier')
        ardoise.bloc(a,b,y,Y,decal(pente,-.158),decal(pente,-.031),'chene')
        ardoise.bloc(a,b,y,Y,decal(pente,-.056),decal(pente,-.014),'schiste5')
        for j in range(n):
            c,d=np.linspace(y,Y,n+1)[j:j+2]
            for l,f in coupe(a,b,.229):
                h=R.choice(['schiste2','schiste2','schiste3','schiste1','schiste4','schiste5'])
                ardoise.bloc(l+.0017,f-.0017,c+.0014,d-.0014,decal(pente,-.02),decal(pente,R.uniform(-.004,.004)),h,.001)
        for x in (a,b-.04):
            r.bloc(x-.012,x+.054,y,Y,decal(pente,-.134),decal(pente,.009),'solin',.003)
    for y in [-1.105,1.148]:
        for j in range(18):
            z,Z=np.linspace(36.712,40.824,19)[j:j+2]
            for u,v in coupe(a+.136,b-.141,.481):
                mur.bloc(u+.005,v-.005,y-.045,y+.046,z+.005,Z-.005,ton(),.006,.009)
    for i in range(22):
        z,Z=np.linspace(36.735,41.873,23)[i:i+2]
        c=max(-1.103,(Z-41.893)/.916);d=min(1.153,(41.913-Z)/.824)
        if d-c<.046:continue
        for u,v in coupe(c,d,.472):
            for x in [a+.082,b-.184]:
                mur.bloc(x,x+.093,u+.005,v-.005,z+.005,Z-.005,ton(),.005,.007)
    # Rive, faîtière et gouttière au-dessus du mur de l'escalier.
    for u,v in coupe(a,b,.41):
        h=lambda t:41.945+.01084*t
        r.tube((u-.006,0.,h(u)),(v,0.,h(v)),.057,'solin',12)
    for t in (-1.239,1.318):
        r.tube((a,t,pente(a,t)-.058),(b,t,pente(b,t)-.058),.06,'bac',12)
    for z in np.arange(38.33,40.21,.351):
        lin.bloc(b-.11,b-.032,-.508,.493,z,z+.039,'fer',.006)
    lin.bloc(b-.099,b-.084,-.49,.474,38.142,40.072,'planches')
    for y in np.linspace(-.45,.45,9):
        lin.bloc(b-.086,b-.063,y-.048,y+.048,38.147,40.073,'chene',.003)
    for z in (38.12,40.09):lin.bloc(b-.184,b-.021,-.645,.644,z-.083,z+.081,'ter4',.01)
    for n,l in [('Pignons du petit comble',mur),('Deux pans d’ardoise',ardoise),('Faîtière et rives',r),('Huis du pignon',lin)]:
        lots.ajouter('Jardin sud • '+n,l,P)

