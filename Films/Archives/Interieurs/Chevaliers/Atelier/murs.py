"""Maçonnerie par assises, baies et clôtures. Axe U le long du mur, D vers l'extérieur."""
from metier import *
from math import sqrt,atan2
from dataclasses import dataclass

@dataclass
class Baie:
    x:float
    r:float
    bas:float
    naissance:float
    fleche:float
    genre:str
    profondeur:float=.72
    brise:float=0.
    @property
    def rond(self):return self.genre=='oculus'
    @property
    def pic(self):return self.naissance+self.fleche
    def demi(self,z):
        if self.bas-.00001<=z<=self.pic+.00001:
            h=abs((z-self.naissance)/self.fleche) if self.rond else max(0,(z-self.naissance)/self.fleche)
            return self.r*max(0,sqrt(max(0,(1+self.brise)**2-h*h*(1+2*self.brise)))-self.brise)
        return 0
    def haut(self,u):
        return self.naissance+self.fleche*sqrt(max(0,(1-abs(u/self.r))*(1+abs(u/self.r)+2*self.brise)/(1+2*self.brise)))

def eclairage(c,nom,p,cible,w,teinte,taille,hauteur=0,mode='AREA'):
    l=bpy.data.lights.new(nom,mode)
    l.energy=w;l.color=teinte
    if mode=='AREA':
        l.shape='RECTANGLE' if hauteur else 'DISK'
        l.size=taille
        if hauteur:l.size_y=hauteur
    else:
        l.shadow_soft_size=taille
    ob=bpy.data.objects.new(nom,l);c.objects.link(ob);ob.location=p
    ob.rotation_euler=(V(cible)-V(p)).to_track_quat('-Z','Y').to_euler()
    return ob

def maconnerie(t,a,b,baies,prof):
    # Chaque assise est clippée aux tableaux. Les joints continus se
    # prolongent dans l'épaisseur des ébrasements et derrière les claveaux.
    limites=[-.12,.245]
    while limites[-1]<7.59:limites.append(limites[-1]+alea.uniform(.274,.415))
    for j,(z0,z1) in enumerate(zip(limites,limites[1:])):
        coupes={z0,z1}
        for w in baies:
            for z in (w.bas,w.pic,w.naissance):
                if z0+.001<z<z1-.001:coupes.add(z)
        bornes=[a];x=a
        while b-x>1.01:
            x+=alea.uniform(.43,.862);bornes.append(x)
        bornes.append(b)
        props=[(bloc(),alea.uniform(-.014,.0)) for _ in bornes]
        for lo,hi in zip(sorted(coupes),sorted(coupes)[1:]):
            act=[w for w in baies if w.bas<(lo+hi)*.5<w.pic]
            def bandes(z):
                return [a]+[k for w in act for k in (w.x-w.demi(z),w.x+w.demi(z))]+[b]
            pieces=[(a,b,'joint',.016,prof,lo,hi)]
            for i,(g,d) in enumerate(zip(bornes,bornes[1:])):
                m,p=props[i]
                pieces.append((g+.008,d-.008,m,p,.017,max(z0+.008,lo),min(hi,z1-.008)))
            for g,d,m,p,q,bas,haut in pieces:
                if haut-bas<.0004:continue
                # Découpe en tranches si la limite cintrée se déplace.
                for i in range(0,len(bandes(bas)),2):
                    def limite(z):
                        l,r=bandes(z)[i:i+2]
                        return max(g,l),min(d,r)
                    if all((r-l)<.001 for l,r in (limite(bas),limite(haut))):continue
                    n=1 if limite(bas)==limite(haut) else 7
                    lits=[]
                    for k in range(n+1):
                        z=bas+(haut-bas)*k/n
                        l,r=limite(z)
                        if r-l<=.001:
                            if l>g:l=d-.001;r=d
                            else:l=g;r=g+.001
                        lits.append([(l,p,z),(r,p,z),(r,q,z),(l,q,z)])
                    t.volume(lits,m)

def ouverture(t,fer,glass,w,ouest):
    x,r,b,s,h,d=w.x,w.r,w.bas,w.naissance,w.fleche,w.profondeur
    porte=w.genre=='porte'
    low=w.genre=='jumelle'
    # Trois rouleaux distincts autour du tableau.
    def arc(f,e=0):
        a=pi*f
        if w.rond:return x+(r+e)*cos(a),s+(h+e)*sin(a)
        u=r*cos(a)
        return x+(r+e)*cos(a),w.haut(u)+e*sin(a)
    def rouleau(obj,m,g,p,ep,rayon,n,gap=0):
        for i in range(n):
            lits=[]
            for k in range(5):
                f=(i+gap+(1-2*gap)*k/4)/n*(2 if w.rond else 1)
                X1,Z1=arc(f,rayon);X2,Z2=arc(f,rayon+ep)
                lits.append([(X1,g,Z1),(X2,g,Z2),(X2,p,Z2),(X1,p,Z1)])
            obj.volume(lits,m if m!='bloc' else bloc())
        if not w.rond:
            for signe in (-1,1):
                a=x+signe*(r+rayon);z=a+signe*ep
                nb=max(1,round((s-b)/.37)) if gap else 1
                for i in range(nb):
                    obj.pose(min(a,z),max(a,z),g,p,b+(i+gap)*(s-b)/nb,b+(i+1-gap)*(s-b)/nb,m if m!='bloc' else bloc())
    # Lit continu entre les claveaux. À angle rasant aucun rayon ne doit
    # traverser un joint du meneau pour rejoindre le vitrage voisin.
    rouleau(t,'joint',-.087,d+.022,.093,-.046,23 if w.rond else 15)
    rouleau(t,'bloc',-.062,.055,.173,-.021,22 if w.rond else (15 if r>1 else 9),.014)
    rouleau(t,'colonne',-.094,.13,.057,-.052,18 if w.rond else 11,.008)
    rouleau(t,'pierre',.046,d+.028,.087,-.038,17 if w.rond else 11,.004)
    cadre='bois' if porte or low else 'fer'
    rouleau(fer,cadre,d-.04,d+.009,.077,-.083,23 if w.rond else 13)
    if not w.rond and not porte:
        t.pose(x-r-.117,x+r+.117,-.17,d+.02,b-.136,b+.018,'pierre')
        t.pose(x-r-.094,x+r+.094,-.118,.038,b-.202,b-.135,'colonne')
    if porte:
        n=round(2*r/.154)
        fer.pose(x-r,x+r,d+.039,d+.085,b,s,'suie')
        for i in range(n):
            u=-r+(i+.012)*2*r/n;v=-r+(i+.988)*2*r/n
            fer.volume([[(x+a,d,b),(x+a,d+.047,b),(x+a,d+.047,w.haut(a)),(x+a,d,w.haut(a))] for a in (u,v)],'bois')
        for dz in (.28,1.28):
            z=b+dz
            fer.pose(x-r,x+.49*r,d-.017,d,z-.037,z+.037,'fer')
            for i in range(5):
                a=x-.81*r+i*.29*r
                fer.axe((a,d-.032,z),(a,d,z),.017,'laiton')
        fer.pose(x+r*.58-.06,x+r*.58+.06,d-.024,d,b+.842,b+1.075,'fer')
        for k in range(14):
            def pt(i):return (x+r*.58+.071*cos(i*pi/7),d-.061,b+.912+.071*sin(i*pi/7))
            fer.axe(pt(k),pt(k+1),.012,'laiton')
        fer.axe((x+r*.58,d-.074,b+.978),(x+r*.58,d,b+.978),.023,'laiton')
        return
    # Baie indépendante du quadrillage métallique, joints en plomb et vergettes.
    arcs=[arc(i/48,.012) for i in range(96 if w.rond else 49)]
    if not w.rond:arcs.extend([(x-r-.012,b-.008),(x+r+.012,b-.008)])
    glass.volume([[(u,q,z) for u,z in arcs] for q in (d+.002,d+.022)],'verre2' if ouest else 'verre')
    nx=10 if r>1.8 else (5 if r>.86 else 2)
    nz=max(3,round((s+h-b)/.377))
    for i in range(1,2*nx):
        u=r*(i/nx-1);zt=w.haut(u)
        ep=.006 if i%2 else .014
        fer.pose(x+u-ep,x+u+ep,d-2*ep,d+.003,(2*s-zt if w.rond else b),zt,'plomb')
    for i in range(1,2*nz):
        z=b+(s+h-b)*i/(2*nz)
        rr=w.demi(z)
        ep=.005 if i%2 else .014
        fer.pose(x-rr,x+rr,d-ep*2.6,d+.003,z-ep,z+ep,'plomb')
    if low:
        fer.pose(x-r,x+r,d-.082,d+.004,b,b+.099,'bois')
        fer.pose(x-r,x+r,d-.07,d+.008,b+.46*(s-b),b+.46*(s-b)+.05,'bois')

def mur(collection,lampes,mats,nom,pt,angle,a,b,baies,prof=.54,ouest=False):
    t=Taille();fer=Taille();glass=Taille()
    baies.sort(key=lambda w:w.x)
    maconnerie(t,a,b,baies,prof)
    u=V((cos(angle),sin(angle),0));v=V((-sin(angle),cos(angle),0));o=V((*pt,0))
    for i,w in enumerate(baies):
        ouverture(t,fer,glass,w,ouest)
        if w.genre=='porte':continue
        centre=o+w.x*u+V((0,0,(w.bas+w.pic)/2))
        p=centre+v*(w.profondeur-.144)
        # Sources diffuses indépendantes du verre pour les baies donnant sur une double peau.
        teinte=(1,.883,.708) if ouest else (.632,.853,1)
        watts=(w.pic-w.bas)*w.r*2*(218 if ouest else 159)
        eclairage(lampes,nom+f' • Jour {i+1:02d}',p,centre-v*4+V((0,0,-.85)),watts,teinte,w.r*1.52,(w.pic-w.bas)*.795)
    for mesh,txt,arr in [(t,'appareil et claveaux',.0032),(fer,'huisseries et plombs',.0016),(glass,'verrières',0)]:
        if not mesh.f:continue
        obj=mesh.fin(collection,mats,nom+' • '+txt,arr)
        obj.location=o;obj.rotation_euler.z=angle

def construire(c,l,mats):
    nord=[]
    for i in range(7):
        x=(AX[i]+AX[i+1])/2-(.664 if i==0 else 0)
        if i in (3,4):
            nord.append(Baie(x,1.07,4.69,5.76,1.07,'oculus',.66))
        else:
            r=1.002 if i==0 else 1.105
            nord.append(Baie(x,r,4.64,5.86 if i==0 else 5.81,r,'haute',.67))
        if i in (0,1,2,6):
            u=x+{0:.012,1:.456,2:-.346,6:-.269}[i]
            r={0:.833,1:.656}.get(i,.756)
            for e in (-1,1):
                nord.append(Baie(u+e*(r+.104)/2,(r-.104)/2,1.08 if i!=6 else 1.02,3.475 if i!=6 else 3.05,.112,'jumelle',.57))
        if i in (3,5):
            for e in (-1,1):nord.append(Baie(x-.52+.439*e,.356,.716,1.807,.212,'jumelle',.525))
            nord.append(Baie(x+.992,.476,.014,1.89,.28,'porte',.276))
    mur(c,l,mats,'Nord • Merveille',(0,Y[0]),0,X[7]-.13,.542,nord,1.24)
    mur(c,l,mats,'Ouest • Grand jour',(X[7],0),pi/2,Y[3]-.1,Y[0]+.54,[
        Baie(-15.96,.466,.005,1.763,.31,'porte',.28),
        Baie(-14.07,.434,3.17,5.69,.772,'lancette',1.108,.83),
        Baie(-8.515,1.996,2.003,4.271,2.27,'haute',1.158,.25),
        Baie(-4.01,.695,.002,2.167,.755,'porte',.376,.38)],1.34,True)
    mur(c,l,mats,'Est • Vers les Hôtes',(X[0],0),-pi/2,-Y[0]-.25,-Y[3]+.115,
        [Baie(4.04,.695,.005,2.045,.79,'porte',.271,.35)],.396)
    for i,j in [(7,6),(2,0)]:
        mur(c,l,mats,'Sud • Ressaut '+str(i),(0,Y[3]),pi,-X[j]-.014,-X[i]+.01,[])
    for i,s in [(2,-1),(6,1)]:
        mur(c,l,mats,'Galerie • Retour '+str(i),(X[i],0),s*pi/2,
            min(sud(X[i])*s,Y[3]*s)-.11,max(sud(X[i])*s,Y[3]*s)+.12,
            [Baie(18.62,.525,1.86,3.643,.652,'porte',.303,.51)] if i==2 else [],.402)
    mur(c,l,mats,'Galerie • Mur de soutènement',(X[2],sud(X[2])),pi+atan2(.116,1),
          -.063,(X[2]-X[6])*hypot(1,.116)+.06,[],.462)
