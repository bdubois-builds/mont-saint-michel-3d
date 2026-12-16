"""Sondes de contrôle de la géométrie après réouverture."""
from mathutils import Vector as V
from reperes import *
def controler(s,dg,m):
    inv=m.inverted()
    def rayon(p,q,dist=60):
        h,point,n,j,o,mw=s.ray_cast(dg,m@V(p),m.to_3x3()@V(q).normalized(),distance=dist)
        return inv@point if h else None,o.name if h else None
    for x,X in zip(AXES,AXES[1:]):
        for y,Y in zip(RANGS,RANGS[1:]):
            a=(x+X)/2;d=(y+Y)/2
            # Sur la nef médiane, partir au-dessus des trois suspensions.
            p,n=rayon((a,d,7.33),(0,0,1))
            q,l=rayon((a,d,6.5),(0,0,-1))
            assert n and 'quartiers d’arêtes' in n and abs(p.z-CLE)<.025,(n,p)
            assert l and abs(q.z)<.015,(l,q)
            print('Travée',round(a,2),round(d,2),'• hauteur',round(p.z-q.z,3),'m')
    for x in AXES[1:-1]:
        for signe in [-1,1]:
            p,n=rayon((x,-8.515,1.84),(0,signe,0))
            assert n and 'CL • Pile' in n and abs(abs(p.y+8.515)-2.377)<.008,(n,p)
    for c in JOURS:
        for z in (3.281,5.164):
            p,n=rayon((c+.041,-4.213,z),(0,1,0))
            assert n and 'CL • Vitrages' in n and abs(p.y+.1615)<.005,(c,z,n,p)
            q,l=rayon(p+V((0,.009,0)),(0,1,0),2.0)
            print('Jour nord',round(c,2),'à',z,'m •',n,'• derrière',l or 'libre')
            assert not l,(q,l)
    for i in range(5):
        q,n=rayon((O-.107-i*.265,-3.654,1.68),(0,0,-1))
        assert n and 'Chevaliers' in n and abs(q.z-(.149*(i+1)+.002))<.005,(i,q,n)
    for z in (.31,1.599,2.055):
        q,n=rayon((E-1.5,AUM,z),(1,0,0))
        print('Vers l’Aumônerie à',z,'m •',n,q)
        if s.name.startswith('00'):
            assert n and 'CL • Retour des vantaux' in n
        else:
            assert n and 'AU •' in n and q.x>1,(n,q)
    print('Contrôlé • 21 clefs et sols, 12 piles, 5 jours à deux hauteurs, 5 marches, 3 hauteurs du passage.')
