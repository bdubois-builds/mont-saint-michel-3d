"""Formes et repère métrique de la restitution. L'axe x suit le mur sud de la chapelle."""
from appareil import *
from mathutils import Matrix
from math import asin,atan
import matieres as mat
HT=(-2.12,-16.33,.99)
ANGLE=.162
def place():return Matrix.Translation(HT)@Matrix.Rotation(ANGLE,4,'Z')
A='01 • Petite salle et seuil du promenoir'
V1='02 • Quatre croisées et chapiteau'
B='03 • Passage rampant et reprise du degré'
C='04 • Chapelle et baies sur la Merveille'
D='05 • Arêtes et doubleau peint'
E='06 • Sanctuaire et verrière'
F='07 • Autel, Vierge et mobilier'
L='08 • Éclairage de restitution'
O=-1.80;EST=2.12;S=-3.10;N=3.32;CX=.16;CY=.11
X=6.97;K=10.98;J=15.29;YS=-4.02;YN=2.22;Y=-.90
AX=16.72;AY=-2.085;AR=1.91
def palette():
    d=mat.fabriquer()
    for k,nom,c,r,metal in [('or','Dorure',(.75,.415,.087),.31,.76),('cire','Cire pâle',(.85,.714,.48),.68,0),('grenat','Pigment laque',(.26,.037,.019),.75,0),('bleu','Manteau',(.022,.073,.13),.65,0),('filet','Ocre rouge',(.36,.082,.032),.89,0),('peau','Bois polychrome',(.49,.301,.19),.77,0),('plomb','Résille de plomb',(.045,.044,.045),.53,.69),('gris','Pigment de charbon',(.085,.063,.043),.89,0)]:
        d[k]=mat.peinture(nom,c,r,metal)
    for k,c in [('croûte',(.414,.357,.309)),('parement',(.357,.320,.272)),('rose',(.416,.315,.261))]:
        d[k]=mat.roche(k.capitalize(),c,'granit')
    # Le verre est un seul panneau coupé à l'intrados. Sa transmission diffuse est complétée par une branche transparente.
    m=d['verre'];t=m.node_tree;b=t.nodes['Principled BSDF']
    b.inputs['Roughness'].default_value=.163
    cle=t.nodes.new('ShaderNodeBsdfTransparent');cle.inputs[0].default_value=(.63,.79,.85,1)
    mix=t.nodes.new('ShaderNodeMixShader');mix.inputs[0].default_value=.65
    t.links.new(b.outputs[0],mix.inputs[1]);t.links.new(cle.outputs[0],mix.inputs[2])
    t.links.new(mix.outputs[0],t.nodes['Material Output'].inputs[0])
    return d
def pave(t,q,a=.526,b=.74,m='pave',alt=0,jeu=.005):
    t.extrusion(q,sol,alt-.168,alt-.009,'sable')
    x,y,X1,Y1=q.bounds
    zz=pas(y,Y1,a,.145)
    for z,u in zip(zz,zz[1:]):
        xx=pas(x,X1,b*uni(.73,1.17),.28)
        for g,h in zip(xx,xx[1:]):
            r=shp.intersection(rect(g+jeu,z+jeu,h-jeu,u-jeu),q,grid_size=.0001)
            for bloc in composants(r):
                if bloc.area>.003:t.extrusion(bloc,sol,alt-.064,alt+uni(-.0027,.0029),m)
def lathe(t,c,profile,m,n=32,start=0,god=0):
    x,y=c
    t.prisme([[(x+r*(1+god*cos(9*a))*cos(a),y+r*(1+god*cos(9*a))*sin(a),z) for a in progression(start,tau+start,n)[:-1]] for z,r in profile],m)
def olive(t,c,rx,ry,rz,m,n=12):
    x,y,z=c
    t.prisme([[(x+rx*cos(a)*cos(b),y+ry*cos(a)*sin(b),z+rz*sin(a)) for b in progression(0,tau,n)[:-1]] for a in progression(-1.53,1.53,8)],m)
def rang(lot,g,poly,h=.295,w=.49,m='granit',**kw):
    mur(lot,g,poly,h,w,m,jeu=.010,**kw)
def arc(t,mp,u,v,c,h,r,m='moellon',nb=21,l=.35):
    # Doublure de berceau formée de lits indépendants avec clefs alternées.
    def lit(a,b,j,k,r1,r2,m):
        t.prisme([[mp(c+d*cos(w),h+d*sin(w),x) for d,x in [(r1,a),(r2,a),(r2,b),(r1,b)]] for w in progression(j,k,4 if k-j<.45 else 48)],m)
    lit(u,v,0,pi,r+.006,r+.16,'joint')
    for i in range(nb):
        xx=pas(u,v,l*uni(.79,1.2),.26)
        for a,b in zip(xx,xx[1:]):
            lit(a+.003,b-.003,i*pi/nb+.002,(i+1)*pi/nb-.002,r+uni(-.006,.003),r+.066,m)
def tunnel(t,g,c,h,r,prof,m='arc',sill=0):
    claveaux(t,g,c,h,r,.196,-.040,.21,13,m,pieds=sill)
    arc(t,g,.152,prof,c,h,r+.004,'granit',11,.333)
    for sg in [-1,1]:
        def mp(u,z,d):return g(c+sg*(r+.008+d),z,u)
        rang(t,mp,rect(.153,sill,prof,h+.013),.34,.51,'granit',t=.134)
def ogive(t,p0,p1,z0,z1,r=.105,pointe=.29,m='arc',profil=True):
    # Une ogive à deux centres entre deux départs, le long d'une droite quelconque en plan.
    a=V((*p0,z0));b=V((*p1,z0));v=(b-a).normalized()
    e=V((-v.y,v.x,0));w=V((0,0,1));R=(b-a).length/2
    for cote in (-1,1):
        def rang0(u):
            x=R*(1+pointe)*(1-cos(u));y=(z1-z0)*sin(u)/sin(lim)
            p=(a if cote==1 else b)+v*x*cote+w*y
            d=(w*(R*(1+pointe)*sin(u))-v*cote*(z1-z0)*cos(u)/sin(lim)).normalized()
            return p,d
        lim=math.acos(pointe/(1+pointe));n=max(5,round(R*4.5))
        for j in range(n):
            us=progression(lim*j/n+.001,lim*(j+1)/n-.001,3)
            t.prisme([[p+e*r*l+d*r*z for l,z in [(-1.14,1.5),(1.14,1.5),(1.14,-.04),(.85,-.33),(.8,-.66),(.36,-.83),(-.36,-.83),(-.80,-.66),(-.85,-.33),(-1.14,-.04)]] for p,d in map(rang0,us)],m)
            if profil:
                t.prisme([[p+d*(r*(-.83+.434*sin(u)))+e*(r*.43*cos(u)) for u in progression(0,tau,11)[:-1]] for p,d in map(rang0,us)],m)
def voute(t,x0,x1,y0,y1,z,h,m,pointe=.0,grain=0):
    # Intrados de quatre quartiers. La limite de chacun suit exactement la diagonale.
    # Discrétisation angulaire pour le départ vertical, sans triangles inversés au sommet.
    cx=(x0+x1)/2;cy=(y0+y1)/2;rx=(x1-x0)/2;ry=(y1-y0)/2
    lim=math.acos(pointe/(1+pointe));n=24
    for j in range(4):
        secteur=[]
        for a in progression(0,lim,n):
            r=max(.0005,(1+pointe)*cos(a)-pointe)
            zz=z+(h-z)*sin(a)/sin(lim)
            ligne=[]
            for k in range(21):
                s=(k-10)*r*.1;u,v=[(s,r),(r,-s),(-s,-r),(-r,s)][j]
                bruit=grain*uni(-1,1)*sin(k*pi/20)*r
                pente=math.acos((abs(s)+pointe)/(1+pointe))
                toit=z+(h-z)*sin(pente)/sin(lim)
                ligne.append((cx+u*rx,cy+v*ry,toit+bruit))
            secteur.append(ligne)
        # Coque fermée, épaisseur verticale 13 cm.
        verts=[(x,y,zz+ep) for ep in [0,.13] for l in secteur for x,y,zz in l]
        faces=[];k=(n+1)*21
        for l in range(n):
            for i in range(20):
                a=l*21+i
                faces.extend([(a,a+1,a+22,a+21),(a+k,a+k+21,a+k+22,a+k+1)])
        bord=[*range(21),*range(41,k,21),*range(k-2,k-22,-1),*range(k-42,0,-21)]
        for a,b in zip(bord,bord[1:]+bord[:1]):faces.append((a,b,b+k,a+k))
        t.piece(verts,faces,m)
    t.bloc(cx-.004,cx+.004,cy-.004,cy+.004,h-.003,h+.06,m)
