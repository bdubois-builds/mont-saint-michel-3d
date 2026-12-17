"""Parements assisés, arrêts en pierre de taille et dalles à bord abattu."""
from matiere import *
from traces import lignes,pose
palette.update({'Mortier':(.227,.199,.16),'Bleuté':(.189,.186,.171),
                'Gris chaud':(.263,.219,.177),'Grège':(.299,.276,.242),
                'Argile':(.29,.099,.052),'Tuile':(.356,.138,.063),'Brun cuit':(.198,.072,.033)})
profils=[]
roches=['Gris doux','Gris chaud','Grège','Gris','Granit brun','Gris','Gris chaud','Bleuté','Gris chaud','Gris doux']
def part(l,m):
    k=max(1,round(l/m))
    return [0]+[(i+u(-.22,.22))*l/k for i in range(1,k)]+[l]
def taille(g,p,d,b,l,h,c,r=.016):
    # Deux lits et deux chanfreins. L'axe vertical passe par le centre de la face supérieure.
    t=Z.cross(d)
    def plan(dz,e):
        a,b1=b*.5-e,l*.5-e
        v=min(.021,min(a,b1)*.32)
        return [p+d*x+t*y-Z*dz for x,y in [(-a+v,-b1),(a-v,-b1),(a,-b1+v),(a,b1-v),(a-v,b1),(-a+v,b1),(-a,b1-v),(-a,-b1+v)]]
    g.tube([plan(h,r*.4),plan(h-r*.53,0),plan(r,0),plan(0,r)],c)
def assise(g,p,d,n,b,h,c):
    # La tranche entre dans la chaux de 22 mm. Les angles d'épaufrure varient par bloc.
    z=u(.012,.027);k=min(.069,.39*min(b,h))
    f=[u(.008,k)for i in range(8)]
    def lit(prof,r):
        a,b1=b*.5-r,h*.5-r
        xy=[(-a+f[0],-b1),(a-f[1],-b1),(a,-b1+f[2]),(a,b1-f[3]),(a-f[4],b1),(-a+f[5],b1),(-a,b1-f[6]),(-a,-b1+f[7])]
        if d.cross(Z).dot(n)<0:xy.reverse()
        # Ondulation commune aux lits contigus, à petite échelle seulement.
        def point(x,y):
            t=p+d*x+Z*y
            a=t.x*.73+t.y*.91
            t+=Z*(.019*sin(a*4.24+t.z*.73)+.009*cos(a*8.6+t.z*4.28)+.005*sin(a*20.9+t.z*6.23))
            t+=d*(.013*cos(t.z*11.87+a*5.6)+.011*sin(t.z*5.19+a*7.11))
            return t+n*(prof+u(-.004,.004))
        return [point(x,y) for x,y in xy]
    g.tube([lit(-.022,.002),lit(z-.011,0),lit(z,u(.006,.014))],c)
    inventaire['moellons']+=1
def pilier(g,p,d,h,base,l=.56):
    nb=max(2,round((h-base)/.23));j=(h-base)/nb
    g.bloc(p+Z*base,p+Z*(h-.05),l-.065,l-.065,'Mortier')
    for i in range(nb):
        taille(g,p+Z*(base+j*(i+1)),d,l+u(-.01,.01),l+u(-.008,.008),j-.006,pick(roches))
    taille(g,p+Z*(h+.106),d,l+.082,l+.082,.134,'Grège',.023)
    inventaire['chaînages']+=1
def mur(g,i,sol):
    zone,nom,_,_,_,_=lignes[i];a,d,n,L,niveaux=pose(i)
    m=len(niveaux);l=L/m;large=.422 if i<13 else .48
    # Pas de plat interrompu par un joint double quand deux tronçons partagent leur cote.
    dep=0
    for k,h in enumerate(niveaux):
        if k<m-1 and niveaux[k+1]==h:continue
        debut=dep*l;fin=(k+1)*l;dep=k+1
        b=a+d*debut;j=a+d*fin
        bas=min(sol(*(b.lerp(j,t)+n*s)[:2]).z for t in np.linspace(0,1,7) for s in (-.39,0,.39))-.38
        bas=min(bas,h-1.1)
        if i>=21:bas=min(bas,36.82)
        if 13<=i<=15:bas=min(bas,16.04 if i==13 else 15.68)
        q=h-.116
        g.bloc(b+Z*((q+bas)*.5)-d*.004,j+Z*((q+bas)*.5)+d*.004,large,q-bas,'Mortier')
        nb=round((q-bas)/(.208 if i>=13 else .178))
        lits=part(q-bas,(q-bas)/nb)
        for s in [-1,1]:
            for z,w in zip(lits,lits[1:]):
                rang=part(fin-debut,u(.254,.465))
                for u0,u1 in zip(rang,rang[1:]):
                    p=b+d*((u0+u1)*.5)+n*(s*large*.5)+Z*(q-(z+w)*.5)
                    if w-z>.20 and u1-u0>.29 and rng.random()<.27:
                        for demi in (-1,1):
                            assise(g,p+Z*(demi*(w-z)*.25),d,n*s,u1-u0-.008,(w-z)*.5-.006,pick(roches))
                    else:assise(g,p,d,n*s,u1-u0-.007,w-z-.007,pick(roches))
        # Boutisses à l'aplomb de chacune des marches du couronnement.
        for ent,sens,h2 in [(b,-1,niveaux[round(debut/l)-1] if debut else h-.86),(j,1,niveaux[k+1] if k<m-1 else h-.86)]:
            if h>h2+.05:
                r=part(h-h2,.188)
                for z,w in zip(r,r[1:]):
                    assise(g,ent+Z*(q-(z+w)*.5),n,d*sens,large-.013,w-z-.008,pick(roches))
        dallage=part(fin-debut,.64 if i<13 else .75)
        for r,t in zip(dallage,dallage[1:]):
            p=b+d*((r+t)*.5)+Z*h
            taille(g,p,d,t-r-.007,large+.099,.131,pick(['Grège','Gris doux','Gris chaud','Grège']),.014)
            inventaire['chaperons']+=1
        profils.append([zone,nom,*[round(x,4)for x in [b.x,b.y,j.x,j.y,h,bas,large,fin-debut]]])
    g.fin()
