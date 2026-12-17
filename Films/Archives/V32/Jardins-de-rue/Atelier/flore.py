"""Les feuillages sont des surfaces pliées, indépendantes de l'angle de prise de vue."""
from matiere import *

def feuille(g,p,d,long,demi,c,pli=.16,nerf=False):
    a=d.normalized()
    t=a.cross(Z).normalized()
    if t.length<.01:t=X
    t=Quaternion(a,u(-.64,.64))@t
    n=t.cross(a)
    # Limbe pointu, nervure remontée et bords à des hauteurs différentes.
    m=p+a*(long*.43)+n*(long*pli)
    v=p+a*(long*.78)+n*(long*pli*.64)
    e=p+a*long
    g.ajout([p,m-t*demi,m-n*(.146*demi),m+t*demi,v-t*demi*.67,v+t*demi*.67,e],
        [(0,1,2),(0,2,3),(1,4,6,2),(2,6,5,3)],c)
    if nerf:g.axe(p,m,max(.0005,.009*long),'Sauge',3,.00026)
    inventaire['limbes']+=1

def lobe(g,p,d,n,h,c,nerf=False):
    d=d.normalized();a=n.cross(d).normalized()
    n=d.cross(a)
    a=Quaternion(d,u(-.46,.46))@a
    n=d.cross(a)
    b=p+d*(.29*h)+n*(.12*h)
    coords=[(0,0),(-.29,-.10),(-.48,-.16),(-.42,.16),(-.72,.39),(-.297,.46),(0,1.02),(.23,.45),(.69,.36),(.42,.14),(.43,-.18),(.21,-.05)]
    v=[p+(a*x+d*y+n*((.083 if i%2 else .024)+u(-.05,.033)))*h for i,(x,y)in enumerate(coords)]
    v[0]=p
    g.ajout([b]+v,[(0,i+1,(i+1)%len(v)+1)for i in range(len(v))],c)
    if nerf:
        for j in [4,6,8]:g.axe(b+n*.0007,b.lerp(v[j],.83)+n*.0007,h*.011,'Sauge',3,h*.003)
    inventaire['feuilles lobées']+=1

def fougere(g,p,h,n=8):
    a=u(0,tau)
    for j in range(n):
        f=az(a+j*2.4+u(-.3,.3));lat=Z.cross(f)
        w=h*u(.64,1.14);t=u(.48,1.31)
        def pt(k):return p+w*((.13*k+.61*k*k)*f+Z*(t*k-.47*k*k*k))
        c=pick(['Fougère','Reflet','Jeune','Fougère','Clair'])
        for k in range(13):
            s=(k+1)/13;r=1-s
            g.axe(pt(k/13),pt(s),w*(.003+.005*r),'Rameau',4)
            if k<2:continue
            for sign in [-1,1]:
                q=s-.013*sign;f0=pt(q)
                l=w*.134*(1-s**2.21)*u(.87,1.19)+.008
                v=(lat*sign+(pt(q+.07)-pt(q)).normalized()*(.41+.37*q)).normalized()
                a0=v.cross(Z).normalized()*l*.235
                m=f0+v*l*.39+Z*.116*l
                g.ajout([f0,m+a0,m-a0,f0+v*l,m],[(0,1,4),(4,1,3),(0,4,2),(2,4,3)],c)
    inventaire['fougères']+=1

def fleuron(g,p,n,r,c,npet=4):
    n=n.normalized();a,b=direction(n);angle=u(0,pi)
    for j in range(npet):
        t=angle+tau*j/npet
        e=(a*cos(t)+b*sin(t))*r*u(.84,1.2)
        t=n.cross(e)*min(.47,2.2/npet)
        v=p+e+n*r*u(.06,.485);m=p+e*.57+n*r*.16
        g.ajout([p,m-t,m+t,v-t*.55,v+t*.55,v+e*.08],[(0,1,3,5),(0,5,4,2)],c)
    if npet>5:g.boule(p+n*r*.14,r*.23,r*.24,r*.21,'Coeur',5)
    inventaire['fleurons']+=1

def erigeron(g,p,h,n=16):
    for j in range(n):
        a=az(j*2.4);taille=h*u(.48,1.32)
        sommet=p+(a*u(.26,.85)+Z*u(.43,1.04))*taille
        g.axe(p,sommet,.0012,'Rameau',4,.00063)
        for k in range(3):
            q=p.lerp(sommet,.27+.19*k)
            feuille(g,q,az(j*2.4+2.4*k)+Z*.39,u(.025,.062),u(.005,.013),pick(['Clair','Sauge','Ronce']))
        fleuron(g,sommet,Z+a*u(.19,1.3),u(.009,.017),pick(['Crème','Crème','Fleur','Rose']),9)
    inventaire['vergerettes']+=1

def hortensia(g,p,h,teinte=None):
    for k in range(19):
        a=az(2.4*k+u(-.14,.14))
        l=(k/20)**.5
        b=p+(Z*(1-l*.52)+a*.63*l)*h*u(.74,1.24)
        g.axe(p,b,.012*h,'Rameau',5,.004*h)
        for j in range(5):
            v=p.lerp(b,.38+.135*j)
            for f in (-1,1):
                d=az(j*1.43+k*2.4)*f+a*.44+Z*u(-.43,.74)
                feuille(g,v,d,u(.12,.247)*h,u(.054,.104)*h,pick(['Ombre','Lierre frais','Ronce','Reflet','Lierre']),.24,k%4==0)
        if k>14 or not teinte:continue
        c=pick(teinte)
        r=h*u(.086,.137);centre=b-Z*.02
        g.boule(centre,r*.77,r*.77,r*.64,c,7,.12)
        for j in range(38):
            z=1.-1.25*(j+.5)/38
            n=az(j*2.4)*sqrt(1-z*z)+Z*z
            fleuron(g,centre+n*r*.85,n,r*.217,c if j%4 else pick(teinte))
    inventaire['hortensias']+=1

def buis(g,p,h,l,couleurs,floraison=False):
    # Branches successives rayonnant vers l'extérieur, puis étages opposés de feuilles.
    for k in range(18):
        a=az(k*2.4+u(-.21,.21));r=sqrt((k+1)/18)
        q=p+a*l*r*.66+Z*h*u(.25,.48)
        g.axe(p,q,h*.013,'Aubier',5,h*.007)
        for j in range(6):
            f=az(k*2.4+u(-.48,.48))
            b=p+f*l*r*u(.8,1.17)+Z*h*(1-.58*r**2)*u(.86,1.09)
            g.axe(q,b,.0035*h,'Rameau',4,.001*h)
            c=pick(couleurs)
            for i in range(9):
                m=b.lerp(q,i*.088)
                for side in [-1,1]:
                    feuille(g,m,az(1.57*i+k)*side+f*.52+Z*u(-.4,1.1),u(.061,.12)*h,.031*h,c if i<6 else couleurs[0])
            if floraison and k%3==0 and j<4:
                for i in range(6):
                    d=az(2.4*i)
                    fleuron(g,b+d*.035+Z*.021,d*.61+Z,.023,pick(['Grenat','Framboise','Rose']),5)
    inventaire['arbustes']+=1

def arbre(g,p,h,r,rouge=False):
    # Fourches asymétriques, petites ramilles porteuses, silhouette ajourée.
    couleurs=['Pourpre','Pourpre','Bronze','Feu de vigne'] if rouge else ['Ronce','Buis','Ombre','Clair','Reflet']
    f=az(u(0,tau));coeur=p+Z*h*.29+f*h*.033
    g.axe(p,coeur,.026*h,'Aubier',11,.014*h)
    for j in range(8):
        a=az(j*2.4)
        g.axe(p+Z*.36,a*.38+p-Z*.045,.008*h,'Aubier',6,.035)
        b=coeur+a*r*u(.24,.6)+Z*h*u(.17,.34)
        g.axe(coeur,b,.013*h,'Aubier',8,.006*h)
        for k in range(6):
            d=az(2.4*j+u(-.8,.8))
            bout=b+d*r*u(.12,.39)+Z*h*u(.073,.254)
            g.axe(b,bout,.006*h,'Liège',6,.0027*h)
            for i in range(10):
                m=b.lerp(bout,u(.33,1))
                t=bout+az(i*2.4)*r*u(.08,.28)+Z*h*u(-.07,.088)
                g.axe(m,t,.0028*h,'Aubier',4,.00085*h)
                teinte=pick(couleurs)
                for j0 in range(6):
                    f=az(j0*2.4)
                    a0=m.lerp(t,u(.45,.94))
                    b0=t+f*r*u(.04,.19)+Z*h*u(-.061,.047)
                    g.axe(a0,b0,.004,'Rameau',3,.0015)
                    for k0 in range(8):
                        v=a0.lerp(b0,.38+.087*k0)
                        direction0=az(k0*2.38)+f*.54+Z*u(-.71,.92)
                        c=teinte if k0%3 else pick(couleurs)
                        if rouge and k0%4==0:lobe(g,v,direction0,Z,u(.044,.084),c)
                        else:feuille(g,v,direction0,u(.062,.121),u(.027,.047),c)
    inventaire['arbres']+=1
