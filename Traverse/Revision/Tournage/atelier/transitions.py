"""Variante de Vol sacré à durée inchangée.

Agit seulement autour de trois raccords spatiaux. Conserver les autres coupes
comme coupes franches. Les valeurs des poses d’origine demeurent disponibles.
"""
from pathlib import Path
import json,sys
import numpy as np
from verifier_mouvement import angle

def ease(t):
    a=np.clip(t,0.,1.)
    return a*a*a*(10+a*(-15+6*a))

def indicateurs(table,k):
    p=table[:,0:3];q=table[:,3:7]
    # Stats sur les deux tiers centraux, incluant le raccord de plans.
    s=slice(k-10,k+10)
    dp=np.diff(p,axis=0)
    return dict(pas_au_raccord_m=np.linalg.norm(dp[k-1]),
                saut_vertical_m=abs(dp[k-1,2]),variation_pas_max_m=np.max(np.linalg.norm(np.diff(dp,axis=0)[s],axis=1)),
                rotation_au_raccord_deg=angle(q[k-1],q[k]),rotation_max_deg=np.max(angle(q[:-1],q[1:])[s]),
                ecart_IL_max=np.abs(np.diff(table[:,8]))[s].max(),ecart_focale_max_mm=np.abs(np.diff(table[:,7]))[s].max())

def controle(table,k):
    return {i:round(float(v),6) for i,v in indicateurs(table,k).items()}

def corriger(poses):
    import copy
    d=copy.deepcopy(poses)
    rapport={}
    for n in [1,3,6]:
        a,b=d[f'VM{n:02d}'],d[f'VM{n+1:02d}']
        bloc=a[-32:]+b[:32]
        x=np.array([r['eye']+r['rotation']+[r['lens'],r['expo']] for r in bloc])
        # Choisir le même signe du quaternion d’une image à la suivante.
        for i in range(1,len(x)):
            if x[i-1,3:7]@x[i,3:7]<0:x[i,3:7]*=-1
        y=x.copy()
        k=32
        s=np.arange(-31.5,32.5,dtype=float)
        if n==1:
            # L’orbite s’achève exactement au point de départ. Une décélération
            # progressive sur le dernier segment assure la transition vers le zoom.
            for i in range(12,k):
                # Avance douce (t=0..1) avec dérivée nulle au dernier point.
                t=(i-11)/20.
                u=11+20*(t+t**3*(1-t)*(1+3*(1-t)))
                j=min(int(u),k-2)
                y[i]=x[j]+(x[j+1]-x[j])*(u-j)
            for i in range(k,k+10):
                u=(i-k)/10.
                v=k+10*(u-u*(1-u)**3*(1+3*u))
                j=int(v)
                y[i]=x[j]+(x[j+1]-x[j])*(v-j)
        else:
            # Mouvement sans à-coup sur la transition. À l’auberge, le centre
            # reste sur la ligne brisée des centres optiques contrôlés.
            p=x[:,:3]
            abscisse=np.r_[0,np.cumsum(np.linalg.norm(np.diff(p,axis=0),axis=1))]
            sigma=2.9 if n==3 else 3.7
            w=np.exp(-.5*((s[:,None]-s[None,:])/sigma)**2)
            w/=w.sum(axis=1,keepdims=True)
            f=ease((17-np.abs(s))/9)
            if n==3:
                recalage=abscisse+f*(w@abscisse-abscisse)
                assert np.all(np.diff(recalage)>0)
                y[:,:3]=np.array([np.interp(recalage,abscisse,axe) for axe in p.T]).T
            else:y[:,:3]=p+f[:,None]*(w@p-p)
        # Raccord des rotations par moyenne locale des quaternions unitaires,
        # puis focale et compensation d’exposition.
        for j,sigma in [(slice(3,7),3.4),(slice(7,9),5.5)]:
            if n==1 and j==slice(3,7):
                # Conserver l’axe de fin d’orbite et faire partir le zoom de cet axe.
                y[k:k+16,j]+=(1-ease(np.arange(16)/16))[:,None]*(y[k-1,j]-y[k,j])
                continue
            w=np.exp(-.5*((s[:,None]-s[None,:])/sigma)**2)
            w/=w.sum(axis=1,keepdims=True)
            z=y[:,j]
            facteur=ease((21-np.abs(s))/11)
            y[:,j]=z+facteur[:,None]*(w@z-z)
        y[:,3:7]/=np.linalg.norm(y[:,3:7],axis=1,keepdims=True)
        for i,r in enumerate(bloc):
            if abs(s[i])>=21:continue
            r['eye']=list(y[i,:3]);r['rotation']=list(y[i,3:7]);r['lens'],r['expo']=y[i,7:]
        delta=y[:,:3]-x[:,:3]
        rapport[str(b[0]['image'])]=dict(avant=controle(x,k),apres=controle(y,k),
            deplacement_max_m=round(float(np.max(np.linalg.norm(delta,axis=1))),5),
            plage=[bloc[11]['image'],bloc[52]['image']])
    return d,rapport
if __name__=='__main__':
    f=Path(sys.argv[1]);data=json.loads(f.read_text())
    d,r=corriger(data)
    (f.parent/'variante.json').write_text(json.dumps(d,ensure_ascii=False)+'\n')
    (f.parent/'raccords.json').write_text(json.dumps(r,ensure_ascii=False,indent=2)+'\n')
