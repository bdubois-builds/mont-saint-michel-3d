"""Vérifier les deux nefs et la continuité optique des huit fenêtres."""
from mathutils import Vector as V
from reperes import AXES,R,L,H,CLE,FENETRES,axe
def controler(s,dg,m):
    inv=m.inverted()
    def rayon(p,q,dist=60):
        h,point,n,j,o,mw=s.ray_cast(dg,m@V(p),m.to_3x3()@V(q).normalized(),distance=dist)
        return inv@point if h else None,o.name if h else None
    for x,X in zip(AXES,AXES[1:]):
        for y in (-R*.5,R*.5):
            a=(x+X)*.5
            point,nom=rayon((a,y,1.67),(0,0,1))
            bas,nom_sol=rayon((a,y,1.67),(0,0,-1))
            assert nom and 'quartiers d’arêtes' in nom and abs(point.z-CLE)<.025,(nom,point)
            assert bas and abs(bas.z)<.014,(nom_sol,bas)
            print('Travée',round(a,2),'nord' if y>0 else 'sud','• hauteur',round(point.z-bas.z,3),'m')
    for f in FENETRES:
        face,c,b,d,r=f
        vect=(0.,1.,0.) if face=='N' else (1.,0.,0.)
        for z in (2.271,4.383):
            p=V(axe(f,.002,.062,z))
            v=(V(axe(f,d-.36,.062,z))-p).normalized()
            # La partie du trajet dans la feuillure est normale à la vitre.
            q,n=rayon(p,v,(V(axe(f,d-.36,.062,z))-p).length-.002)
            assert not n,(c,p,n,q)
            dep=V(axe(f,d-.36,.062,z))
            q,n=rayon(dep,vect,.5)
            assert n and 'Vitrages traversants' in n,(c,dep,n,q)
            nd,nom=rayon(q+V(vect)*.009,vect,1.49)
            print('Jour',face,round(c,2),'à',z,'m •',n,'• derrière',nom or 'libre')
            assert not nom,(nd,nom)
    for x in AXES[1:-1]:
        a,n=rayon((x,1.5,1.827),(0,-1,0))
        assert n and 'tambours' in n and .38<a.y<.41
    for i in range(9):
        q,n=rayon((.834-i*.285,3.768,2.119),(0,0,-1))
        assert n and 'degré' in n and abs(q.z-(.164*(i+1)+.003))<.006,(i,q,n)
    print('Contrôlé • 14 clefs, 6 colonnes, 16 panneaux, 9 marches')
