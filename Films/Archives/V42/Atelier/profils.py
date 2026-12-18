"""Extraire les profils supérieurs et les segments de coupe à partir de la relecture du master."""
from mesurer import *
X=np.arange(38.45,49.05,.014)
out={}
plans={'A':44.185,'B':46.51}
for nom in ('avant','apres'):
    tr,h=arbre(nom,(36,52,39,55))
    for label,y in plans.items():
        out[label+nom]=np.array([[x,h(x,y)[0]]for x in X])
    if nom=='avant':continue
    for label,y in plans.items():
        for k in (0,1):
            segments=[]
            for i,n,v,f,p,m in geometrie(nom):
                if n.startswith('V42')!=bool(k) or any(t in n for t in ('feuilles','Buisson','Arbre')):continue
                V=v[f]
                a=V[:,:,1]
                sel=(a.min(1)<=y)&(a.max(1)>y)&(V[:,:,0].min(1)<49)&(V[:,:,0].max(1)>38)
                for q in V[sel]:
                    S=[]
                    for u,w in zip(q,np.roll(q,1,axis=0)):
                        if (u[1]>y)!=(w[1]>y):
                            M=u+(w-u)*(y-u[1])/(w[1]-u[1]);S.append(M[[0,2]])
                    if len(S)==2:segments.append(S)
            out[label+str(k)]=np.array(segments)
out.update(plans)
np.savez_compressed(D/'Mesures/profils.npz',**out)
