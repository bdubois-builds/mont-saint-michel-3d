"""Jardin sud. Un profil par rive. Les joints d'angle sont calculés sur la bissectrice."""
from taille import *
from degager import pts
# Indices de faces d'origine, avant les masques de reprise. Dans ce maillage
# le corps plein et la tablette sont composés chacun de cinq faces successives.
PLAGES=[(6560,6690),(6950,7040),(21548,21658),(22008,22118),
        (24238,24328),(25098,25228),(24088,24118)]
def doubles(o):
    p=pts(o)
    assert len(p)==48798
    k=np.zeros(len(p),bool)
    for a,b in PLAGES:k[a:b]=True
    x,y,z=p[k].T
    assert (x>36).all() and (x<60).all() and (y>-49.1).all() and (y<-34.62).all()
    return k
def chaine(lot,bloc,lit,pts,ep,profondeur=3.22):
    q=np.array(pts,dtype=float)
    p=q[:,:2];u=np.diff(p,axis=0)
    longueurs=np.linalg.norm(u,axis=1)
    u/=longueurs[:,None];v=np.c_[-u[:,1],u[:,0]]
    v0=np.vstack((v[0],v));v1=np.vstack((v,v[-1]))
    normals=(v0+v1)/(1+(v0*v1).sum(1))[:,None]
    assert np.max(np.linalg.norm(normals,axis=1))<2.1
    n=round(profondeur/.219)
    for i,L in enumerate(longueurs):
        def xy(t,e):
            return p[i]+t*u[i]+e*(normals[i]*(1-t/L)+normals[i+1]*t/L)
        def dalle(o,a,b,d,e,z,Z,mat,bis=.0):
            t=[xy(a,d),xy(b,d),xy(b,e),xy(a,e)]
            h=[(1-s/L)*q[i,2]+s/L*q[i+1,2]for s in (a,b,b,a)]
            def corps(dz,cond):
                return [(*p,s+dz)for p,s in zip(cond,h)]
            bas=corps(z,t)
            if bis:
                g=np.mean(t,axis=0)
                t1=[w+(g-w)*min(.12,bis/max(.02,np.linalg.norm(w-g)))for w in t]
                o.anneaux([bas,corps(Z-bis,t),corps(Z,t1)],mat)
            else:o.anneaux([bas,corps(Z,t)],mat)
        dalle(lit,0,L,-ep+.019,ep-.019,-profondeur-1.14,-.147,'mortier')
        for j in range(n):
            t,T=np.linspace(-profondeur,-.144,n+1)[j:j+2]
            for a,b in coupe(0,L,.486):
                dalle(bloc,a+.005,b-.005,-ep+R.uniform(-.005,.003),ep+R.uniform(-.003,.006),t+.005,T-.005,ton(),.005)
        dalle(lit,0,L,-ep-.031,ep+.031,-.162,-.021,'mortier')
        for a,b in coupe(0,L,.554):
            dalle(lot,a+.004,b-.004,-ep-.046,ep+.046,-.145,R.uniform(-.003,.004),rive(),.009)
def degre(lots):
    ch=Lot();bloc=Lot();lit=Lot()
    # Ligne des deux parapets le long des degrés existants, et retour de la plateforme
    # plantée. Les extrémités basses recouvrent de quelques centimètres le lit suivant.
    chaine(ch,bloc,lit,[(57.574,-48.106,35.96),(56.514,-46.79,36.805),
        (55.232,-45.43,37.65),(53.438,-43.526,38.05),(51.104,-41.064,38.638),
        (49.185,-39.043,39.172),(47.153,-36.985,39.58),(45.91,-35.39,41.07)],.211)
    chaine(ch,bloc,lit,[(37.795,-44.355,40.218),(39.645,-42.859,41.57),
        (42.154,-40.939,41.917),(44.236,-39.261,42.74),
        (45.253,-38.478,42.167),(47.144,-37.065,39.583)],.266,4.51)
    chaine(ch,bloc,lit,[(50.762,-34.72,40.056),(49.232,-36.639,39.419),
        (51.531,-39.071,38.641),(53.663,-41.357,38.029),(55.976,-43.829,37.729),
        (57.248,-45.239,37.237),(58.873,-47.148,35.991),(59.36,-47.364,35.716)],.206)
    for n,o in [('Blocage du degré',lit),('Retour du bosquet et parapets',bloc),('Chaperons et joints d’angle',ch)]:
        lots.ajouter('Jardin sud • '+n,o)

