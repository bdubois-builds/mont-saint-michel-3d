"""Petit jardin enclos de la maison Mal-Clos. L'implantation est une restitution d'après vues."""
import random
from math import pi,sin,cos,sqrt,hypot,ceil
from pierre import Lot,matiere
from plantations import feuille,tige

def cote(u,v):return 36.058+.0108*(v+1.9)+.002*(u-28)
def uv(s,t):
    # Coordonnées du clos, côté mer et côté façade non parallèles.
    x=28.02+14.28*s
    y=-1.93+.117*(x-28.02)
    return x-.248*t,y+(9.67+.045*(x-27.7)-y)*t
def zst(s,t):
    x,y=uv(s,t)
    return x,y,cote(x,y)
def sol_clos(col,mats,rng):
    mats['mousse']=matiere('Joints enherbés',(.039,.047,.011),(.173,.186,.044),6,54,.9,.019,.56)
    mats['humus']=matiere('Terre des bordures',(.017,.012,.006),(.12,.086,.042),3,77,.93,.017,.49)
    sol=Lot();dalles=Lot()
    # Semelle indivisible sous tout le dallage, jusque sous les bordures et le seuil.
    a=[(-.009,0),(1.014,0),(1.014,1.014),(-.009,1.014)]
    for h in (-1.15,.003):
        for s,t in a:
            x,y,z=zst(s,t);sol.v.append((x,y,z+h))
    sol.face((0,3,2,1),'humus');sol.face((4,5,6,7),'mousse')
    for i in range(4):
        j=(i+1)%4;sol.face((i,j,j+4,i+4),'humus')
    # Pierres de largeur variable, rives légèrement décalées sur la trame.
    n=39
    for i in range(n):
        count=rng.randint(30,40)
        xs=[0]+[(j+rng.uniform(-.295,.295))/count for j in range(1,count)]+[1]
        for left,right in zip(xs,xs[1:]):
            s,t=(left+right)*.5,(i+.5)/n
            if (.07<t<.91 and (s<.084 or (s>.932 and t<.58))) or t>.887:continue
            if .37<t<.663 and (.186<s<.452 or .56<s<.828):continue
            d=rng.uniform(.00055,.0011)
            h=rng.uniform(.028,.043)
            def point(s,t):
                x,y,z=zst(s,t+.0017*sin(s*57+3*i))
                return x,y,z
            A=[point(left+d,i/n+d),point(right-d,i/n+d),
               point(right-d,(i+1)/n-d),point(left+d,(i+1)/n-d)]
            X,Y,Z=zst(s,t)
            k=len(dalles.v)
            for f,b in ((1,-.022),(1,h-.009),(.934,h)):
                for x,y,z in A:dalles.v.append((X+(x-X)*f,Y+(y-Y)*f,z+b))
            tone=rng.choice([0,1,2,2,3,3,4,5])
            dalles.face(range(k+8,k+12),tone)
            for j in range(4):
                a1=k+j;b1=k+(j+1)%4
                for l in (0,4):
                    dalles.face((a1+l,b1+l,b1+l+4,a1+l+4),tone)
    sol.poser(col,'Clos • lit de terre et joints végétalisés',mats)
    dalles.poser(col,'Clos • pavage de granite',mats)
    return len(dalles.v)//12

def mobilier(col,mats):
    bancs=Lot();entree=Lot()
    mats['chene']=matiere('Chêne grisé',(.032,.018,.009),(.157,.101,.051),7,82,.76,.007,.57)
    mats['penture']=matiere('Fer de la porte',(.009,.012,.009),(.074,.062,.044),8,88,.53,.004,.6)
    for x in [33.24,37.52]:
        def P(u,y,h):return (u,-1.93+.117*(u-28)+y,cote(x,0)+h)
        def bloc(a,b,y,h,l,H,m):
            bancs.bloc(P(x+a,y,h),P(x+b,y,h),l,H,m)
        for dx in (-.99,.99):
            bloc(dx-.117,dx+.117,.534,0,.465,.405,2)
        bloc(-1.31,1.31,.53,.375,.52,.117,'banc')
        bloc(-1.27,1.27,.285,.49,.127,.372,4)
        bloc(-1.31,1.31,.289,.84,.191,.068,2)
    for x in (31.37,35.38,39.61,41.62):
        y=-1.93+.117*(x-28)
        bancs.bloc((x-.194,y,36.1),(x+.194,y+.046,36.1),.573,1.02,2)
        bancs.bloc((x-.226,y,37.12),(x+.226,y+.051,37.12),.626,.128,3)
    for y in [6.345,7.606]:
        entree.bloc((41.89,y,35.8),(42.33,y,35.8),.33,1.91,1)
        entree.bloc((41.83,y,37.70),(42.38,y,37.70),.39,.125,'banc')
    for j in range(10):
        v=6.486+j*.098
        entree.bloc((42.115,v,36.16),(42.112,v+.094,36.16),.073,1.17+.11*sin(j*pi/9),'chene',.006)
    for h in (36.36,37.12):
        entree.bloc((42.064,6.52,h),(42.064,7.43,h),.05,.061,'penture',.008)
    bancs.poser(col,'Clos • deux assises sous le chaperon',mats)
    entree.poser(col,'Clos • portillon du retour',mats)

def plantation_privee(col,mats,rng):
    buis=Lot();fleurs=Lot();sol=Lot()
    for i,t in enumerate([(.52,.069,.022),(.81,.45,.051),(.74,.381,.36),
            (.817,.76,.52),(.35,.068,.047),(.213,.273,.021),(.427,.202,.023),(.046,.118,.023)]):
        m=mats['feuille',2].copy()
        m.name='Sud • Clos • Teinte %d'%i;m.diffuse_color=(*t,1)
        for n in m.node_tree.nodes:
            if n.type=='BSDF_PRINCIPLED':n.inputs['Base Color'].default_value=(*t,1)
            if n.type=='BSDF_TRANSLUCENT':n.inputs['Color'].default_value=(*t,1)
        mats['clos',i]=m
    def arbuste(s,t,r,h,teinte):
        x,y,z=zst(s,t)
        for j in range(34):
            a=2.4*j
            v=rng.uniform(-.8,1.)
            l=sqrt(1-v*v)*r*rng.uniform(.62,.91)
            u=x+l*cos(a);w=y+l*sin(a)
            d=z+h*(.47+.38*v)
            tige(buis,(x,y,z),(u,w,d),.0089)
            for j in range(19):
                b=rng.uniform(0,6.283);p=rng.uniform(0,.32*r)
                key=('feuille',rng.randrange(5))
                if teinte and rng.random()>.29:key=('clos',rng.choice(teinte))
                feuille(buis,u+p*cos(b),w+p*sin(b),d+rng.uniform(-.089,.106),b,
                        rng.uniform(.078,.189),.041,rng.uniform(-.078,.10),key)
    def touffe(s,t,k,taille):
        x,y,z=zst(s,t)
        for j in range(8):
            a=j*2.4
            feuille(fleurs,x,y,z+.035,a,.166,.032,taille*rng.uniform(.27,.79),('feuille',rng.randrange(1,5)))
        for j in range(3):
            a=j*2.39
            u=x+.083*cos(a);w=y+.083*sin(a)
            h=z+taille*rng.uniform(.86,1.14)
            tige(fleurs,(x,y,z+.023),(u,w,h),.005)
            for b in range(5):
                q=a+b*2*pi/5
                dx=.061*cos(q);dy=.061*sin(q)
                fleurs.quad([(u,w,h),(u+dx*.52+dy*.39,w+dy*.52-dx*.39,h+.017),
                  (u+dx,w+dy,h+.028),(u+dx*.52-dy*.39,w+dy*.52+dx*.39,h+.024)],('clos',k))
    # Planches bordées de pierre basse. La traverse conserve une ouverture face au portillon.
    parterres=[(.075,.918,.894,.987),(.012,.072,.063,.903),(.939,.99,.028,.578),
               (.19,.452,.372,.665),(.562,.824,.372,.665)]
    for i,(a,b,c,d) in enumerate(parterres):
        rect=[(a,c),(b,c),(b,d),(a,d)]
        sol.quad([(x,y,z+.061)for x,y,z in map(lambda st:zst(*st),rect)],'humus')
        for (s,t),(S,T) in zip(rect,rect[1:]+rect[:1]):
            x,y,z=zst(s,t);X,Y,Z=zst(S,T)
            nb=ceil(hypot(X-x,Y-y)/.46)
            for n in range(nb):
                sol.bloc(zst(s+(S-s)*n/nb,t+(T-t)*n/nb),
                    zst(s+(S-s)*(n+1)/nb,t+(T-t)*(n+1)/nb),.079,.113,rng.choice([1,2,4]),.006)
        for _ in range(68 if i!=2 else 29):
            s=rng.uniform(a+.007,b-.007);t=rng.uniform(c+.01,d-.01)
            touffe(s,t,rng.choice(([0,1,3,4],[1,2,3],[2,3],[1,2,3,3],[0,0,4,2])[i]),rng.uniform(.25,.62))
        for j in range(5 if i<3 else 6):
            s=a+(b-a)*(.16+.68*(j%3)/2);t=c+(d-c)*(.31+.38*(j//3))
            if i==0:s=a+(b-a)*(j+.48)/5
            if i in (1,2):t=c+(d-c)*(j+.46)/5
            arbuste(s,t,.42,.75 if i!=1 else 1.1, [5,7] if i%2 else None)
    arbuste(.116,.108,.86,1.42,[5,6,6])
    arbuste(.194,.061,.52,.83,None)
    arbuste(.071,.206,.51,1.09,[5,7])
    arbuste(.883,.11,.64,.91,None)
    sol.poser(col,'Clos • cinq bordures en pierre',mats)
    buis.poser(col,'Clos • arbustes et feuillage doré',mats)
    fleurs.poser(col,'Clos • fleurs basses',mats)

def construire(col,mats):
    rng=random.Random(943)
    n=sol_clos(col,mats,rng)
    mobilier(col,mats)
    plantation_privee(col,mats,rng)
    return {'paves':n,'parterres':5,'bancs':2,'portillon':1}

