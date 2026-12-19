"""Coupe de la surface haute tous les 10 cm. Échos dans une bande d'un mètre.
Une interruption correspond à une cote sans mesure dans la photographie 3D."""
from altitude import *
import math
from repere import a as axe
def produire():
    fiches=json.loads((base/'fiches.json').read_text())
    grilles=[np.load(f+'.npz')['z'] for f in ('avant-z','cmn','apres-z')]
    with np.load('ign.npz')as a:
        p=a['xyz']*.01;c,r,b=a['feat'].T
    k=np.isin(c,[2,6])&(r==1)
    x,y,z=p[k].T;c,b=c[k],b[k]
    li=np.linspace(-9.,9.,181)
    for i,d in enumerate(fiches,1):
        u,v=float(d['x']),float(d['y'])
        al=axe+math.pi*.5 if i==12 else math.atan2(v+49.005,u+114.037) if i in (4,15) else -.46 if i in (3,5,7) else .221 if i in (11,18) else math.pi/4 if i in (2,8,10) else 0.
        C,S=math.cos(al),math.sin(al)
        J=np.floor(1750-10*(v+li*S)).astype(int);I=np.floor(1820+10*(u+li*C)).astype(int)
        courbes=[[float(round(float(t),2))if t>-20 else None for t in g[J,I]]for g in grilles]
        k=(abs(x-u)<10)&(abs(y-v)<10)
        xf,yf=x[k]-u,y[k]-v
        ab=xf*C+yf*S
        m=(abs(-xf*S+yf*C)<.5)&(abs(ab)<9.01)
        nuage=np.c_[ab,z[k],c[k],b[k]][m]
        points=[[round(t,2),round(h,2),int(cl),int(bb)] for t,h,cl,bb in nuage]
        tous=[val for l in courbes for val in l if val is not None]+[s[1]for s in points]
        lo=min(tous);hi=max(tous)
        if hi-lo<5:
            lo-=2.;hi+=2.
        d['profil']=dict(courbes=courbes,tirs=points,deg=round(math.degrees(al),2),min=math.floor(lo-.4),max=math.ceil(hi+.4))
    (base/'profils.json').write_text(json.dumps(fiches,ensure_ascii=False,separators=(',',':')))
if __name__=='__main__':produire()
