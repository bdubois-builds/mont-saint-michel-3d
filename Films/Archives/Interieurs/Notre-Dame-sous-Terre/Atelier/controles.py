"""Mesurer la scène dans le repère de l’église."""
from reperes import *
from mathutils import Vector as V
def controles(s,dg):
    m=s.objects['ND • Repère des deux nefs'].matrix_world
    iv=m.inverted()
    def sonde(pos,d):
        h,p,n,j,o,_=s.ray_cast(dg,m@V(pos),m.to_3x3()@V(d),distance=30)
        return (iv@p,o.name) if h else (None,'')
    for x,y,z in [(10.46,(N+A)/2,H+.043+(N-A)/2),(10.24,(S-A)/2,H+(-S-A)/2),(2.35,-1.876,6.221),(3.15,3.332,4.436)]:
        q,n=sonde((x,y,1.64),(0,0,1))
        print('Clef',n,q)
        assert 'Berceau' in n and abs(q.z-z)<.034
        q,n=sonde((x,y,1.62),(0,0,-1))
        assert abs(q.z)<.024,(n,q)
    for u,v in OUVERTURES:
        c=(u+v)/2
        q,n=sonde((c,-2.19,1.825),(0,1,0))
        print('Passage transversal',c,n,q)
        assert q and q.y>N-.09
        q,n=sonde((c,0,1.64),(0,0,1))
        print('Intrados',n,q)
        assert 'arcades de briques' in n and abs(q.z-(2.704+(v-u)/2))<.023
    for x,y in [(17.039,CN),(17.108,CS)]:
        q,n=sonde((x,y,2.34),(0,0,-1));print('Autel',n,q)
        assert 'Autel' in n and abs(q.z-1.136)<.005
        q,n=sonde((x,y,1.955),(1,0,0));print('Fond du chœur',n,q)
        assert ('Image peinte' if y>0 else 'Granodiorite') in n
    for nom,x,h,r in JOURS:
        y,d=(S,-1) if nom=='S' else (N if x>D else 4.316,1)
        for z in [h+.251,h+.679]:
            q,n=sonde((x,y-d*.53,z),(0,d,0))
            print('Verrière',nom,x,n,q)
            assert 'ND • Jour' in n and abs(q.y-y-d*1.17)<.01
    q,n=sonde((D+.744,1.527,3.112),(-1,0,0));print('Fente ouest',n,q)
    assert q and abs(q.x-D+.597)<.007
def verifier_travelling(s):
    import bpy
    iv=s.objects['ND • Repère des deux nefs'].matrix_world.inverted()
    for i,rep in [(145,'Image peinte'),(150,'Image peinte'),(192,'médian'),(232,'Granodiorite'),(240,'Granodiorite')]:
        s.frame_set(i)
        dg=bpy.context.evaluated_depsgraph_get();dg.update()
        M=s.camera.matrix_world
        h,q,n,j,o,_=s.ray_cast(dg,M.translation,M.to_3x3()@V((0,0,-1)),distance=10)
        print('Au centre du champ',i,o.name if h else 'vide',iv@q)
        assert h and rep in o.name
