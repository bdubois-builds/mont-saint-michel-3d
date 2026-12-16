"""Branche indépendante. Départ calé sur la 27, approche du seuil et reprise du parcours 28."""
from outils import *
def lisse(t):
    t=np.clip(t,0.,1.)
    return t**3*(10+t*(-15+6*t))
def chemin(ecart=.16):
    a=np.loadtxt(cache/'approche.csv',delimiter=',')
    a=a[(a[:,0]>=8641)&(a[:,0]<=8786),1:]
    b=np.loadtxt(TC/'Trajectoire.csv',delimiter=',',skiprows=1,usecols=(2,3,4,5,6,7))
    assert len(a)==146 and len(b)==768
    x=b[:,0].copy()
    poids=lisse((x-7.04)/.78)*lisse((9.38-x)/1.55)-.48*lisse((x-6.35)/.66)*lisse((7.61-x)/.57)
    b[:,1]-=poids*ecart
    # Raccord hermitien des positions et des directions sur quatre secondes.
    q=np.arange(1,96)[:,None]/96
    u=(2*q**3-3*q**2+1)*a[-2]+(-2*q**3+3*q**2)*b[0]
    u+=96*((q**3-2*q**2+q)*.5*(a[-1]-a[-3])+(q**3-q**2)*(b[1]-b[0]))
    c=np.vstack((a[:-1],u,b))
    c[:,3:]/=np.linalg.norm(c[:,3:],axis=1)[:,None]
    foc=18.8+3.2*lisse((np.arange(1008)-144)/96)
    return np.c_[c,foc]
def connaitre(r,curve):
    rads=[(math.cos(t),math.sin(t),0) for t in np.arange(48)*math.tau/48]
    gardes=[]
    for i,(x,y,z,*_) in enumerate(curve):
        dmin=3;nom=''
        for z0 in (.10,.45,.79,.91,1.10,1.50,1.85,1.95):
            for dir in rads:
                o,d,_=r((x,y,z0),dir,dmin)
                if d is not None:dmin,nom=d,o
        sols=[];hauts=[]
        for dx,dy,dz in [(0,0,0)]+rads:
            bas,haut,_,_=sol_ciel(r,x+dx*.30,y+dy*.30)
            if bas is None or haut is None:raise ValueError([i,x,y,bas,haut])
            sols.append(bas);hauts.append(haut)
        gardes.append([dmin,min(hauts)-max(sols),min(sols),max(sols),nom])
    return gardes
def bilan(dev=False):
    ray=arbre()
    if dev:
        for d in (0.,.09,.13,.16,.19,.205,.218):
            v=chemin(d)
            j=np.where((v[:,0]>6.1)&(v[:,0]<8.4))[0]
            u=connaitre(ray,v[j])
            print(d,*(tuple([round(min(t),4),int(j[np.argmin(t)]+1)]) for t in np.array([p[:2] for p in u]).T))
        return
    v=chemin();a=chemin(0)
    gardes=connaitre(ray,v)
    j=np.where((v[:,0]>6.1)&(v[:,0]<8.4))[0]
    prev=connaitre(ray,a[j])
    def mini(g,ix,ind):
        m=min(ind,key=lambda k:g[k][ix]);return round(g[m][ix],5),int(m+1)
    def detail(g,ind):
        return dict(rayon=mini(g,0,ind),hauteur=mini(g,1,ind))
    result=dict(debut27=8641,fin27=8785,n=len(v),longueur=round(float(np.linalg.norm(np.diff(v[:,:3],axis=0),axis=1).sum()),4),avant=detail(prev,range(len(prev))),apres=detail([gardes[k] for k in j],range(len(j))),
                total=detail(gardes,range(len(gardes))),virage=[int(j[0]+1),int(j[-1]+1)],deplacement=round(float(max(abs(v[:,1]-a[:,1]))),4))
    for k in ('avant','apres'):
        for b in ('rayon','hauteur'):result[k][b]=(result[k][b][0],result[k][b][1]+int(j[0]))
    print(result)
    assert result['total']['rayon'][0]>.30 and result['total']['hauteur'][0]>1.95
    assert max(abs(f) for p in gardes for f in p[2:4])<.04
    assert result['apres']['rayon'][0]>result['avant']['rayon'][0]
    (D/'Trajet.json').write_text(json.dumps(result,indent=2))
    ecrire(D/'Camera.csv','Image,X,Y,Z,Dx,Dy,Dz,Focale_mm,Rayon,Hauteur,Sol_min,Sol_max,Objet_proche'.split(','),
        [[i+1,*np.round(p,8),*np.round(g[:4],5),g[4]] for i,(p,g) in enumerate(zip(v,gardes))])
if __name__=='__main__':
    import sys
    bilan('--essai' in sys.argv)
