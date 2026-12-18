"""Détecter toute nouvelle paire à examiner sur le réseau initial. La numérotation peut changer."""
from contacts import test
from murs import trier
from collections import Counter
import numpy as np, sys
def controle(T):
    P=T[:,1:].reshape(-1,4,3)
    def empreinte(p):
        return tuple(sorted(tuple(int(y)for y in v)for v in np.rint(p*1000)))
    A=(P[:,0]+P[:,3])*.5;B=(P[:,1]+P[:,2])*.5
    w=np.linalg.norm(P[:,0,:2]-P[:,3,:2],axis=1)
    axes=[dict(cle='M'+str(i),ouvrage='Réseau initial',x=x,y=y,z=z,u=u,v=v,h=h,largeur=d)for i,((x,y,z),(u,v,h),d) in enumerate(zip(A,B,w))]
    seen=Counter();loc={}
    for r in trier(axes,0):
        i=int(r['a'][1:]);j=int(r['b'][1:])
        _,inter=test(P[i],P[j])
        why='collision' if inter>.005 else 'axe' if r['distance']<.08 else 'proximité' if r['jeu']<.16 and r['dz']<.4 and r['longueur']>.5 else None
        if why:
            key=(why,*sorted((empreinte(P[i]),empreinte(P[j]))))
            seen[key]+=1;loc[key]=(int(T[i,0]),int(T[j,0]),r['x'],r['y'])
    return seen,loc
def delta(A,B):
    if len(B)<len(A)*.80:raise ValueError('Trop de profils manquants. Contrôler la sélection.')
    a,_=controle(A);b,idx=controle(B)
    print('Paires de référence',a.total(),'retirées ou modifiées',(a-b).total(),'nouvelles',(b-a).total())
    for k in b-a:print(k[0],'faces évaluées, XY',*idx[k])
    return (b-a).total()
if __name__=='__main__':
    A=np.loadtxt(sys.argv[1]);B=np.loadtxt(sys.argv[2])
    if '--test' in sys.argv:
        assert delta(A,A[::-1])==0
        assert delta(A,np.vstack([A,A[0]]))>=1
        assert delta(A,np.vstack([A,A[0]+np.r_[0,np.tile([0,.08,0],4)]]))>=1
    sys.exit(int(delta(A,B)>0))
