"""Relevé sur la figure 35 et coupes de la figure 55, Corroyer (1877)."""
from math import sqrt,atan2
from taille import *
CLE=5.045
FAITE=4.818
def courbe(t,k):
    return sqrt(max(0,t*(2-t*k)/(2-k)))

def param(r,h):
    return min(.99,2*r*r/(r*r+h*h))

def panneau(t,A,B,O):
    # Les deux diagonales et le formeret ont exactement les mêmes profils
    # que les nervures ci-dessous. Le faîte monte vers la clef.
    n=14
    k=param((B-A).length*.5,FAITE-Z)
    ka=param((O-A).length,CLE-Z);kb=param((O-B).length,CLE-Z)
    base=len(t.v)
    for j in range(n):
        v=(j/n)**1.6
        for i in range(2*n+1):
            d=(min(i,2*n-i)/n)**1.75
            u=.5*d if i<=n else 1-.5*d
            xy=A.lerp(B,u).lerp(O,v)
            r=v+(1-v)*d
            w=d*(1-v)/max(1.e-8,r)
            kd=ka if u<=.5 else kb
            z=Z+(CLE-Z-(CLE-FAITE)*w)*courbe(r,kd+(k-kd)*w)
            xy.z=z
            a=len(t.v);t.v.append(xy)
            if j and i:t.face((a-2*n-2,a-1,a,a-2*n-1),'enduit',True)
    a=len(t.v)
    t.v.append(O+V((0,0,CLE)))
    for i in range(2*n):
        t.face((a-2*n-1+i,a,a-2*n+i),'enduit',True)


def section(e):
    # L'ogive à tore unique est plus fine que le doubleau.
    if e>1:
        cote=[(.151,-.121),(.151,.091),(.143,.113),(.115,.132),(.086,.135),(.066,.128),(.058,.136),(.056,.152),(.046,.177),(.028,.193),(.007,.198)]
    else:
        cote=[(.096,-.125),(.096,.045),(.088,.072),(.069,.08),(.061,.087),(.063,.107),(.058,.126),(.04,.144),(.014,.155)]
    return cote+[(-a,b) for a,b in cote[::-1]]
def arc(t,A,B,h,e):
    R=(B-A).length
    droit=(B-A).normalized()
    lat=V((-droit.y,droit.x,0)); haut=V((0,0,1))
    k=param(R,h-Z)
    def point(f):
        return A.lerp(B,f*f)+haut*(Z+(h-Z)*courbe(f*f,k))
    rep=[0.]
    for i in range(1,101):
        rep.append(rep[-1]+(point(i/100)-point((i-1)/100)).length)
    def abscisse(s):
        i=next((i for i in range(1,len(rep)) if rep[i]>=s),100)
        return (i-1+(s-rep[i-1])/(rep[i]-rep[i-1]))/100
    def cadre(s):
        f=abscisse(s)
        tan=(point(min(1,f+.0002))-point(max(0,f-.0002))).normalized()
        intrados=lat.cross(tan)
        # Plan de joint vertical à la clef, y compris pour le demi-doubleau
        # court. Le profil se redresse sur les derniers claveaux.
        w=max(0,1-(rep[-1]-s)/.462)
        intrados=intrados.lerp(-haut/max(.63,abs(intrados.z)),w*w)
        return [point(f)+lat*a+intrados*b for a,b in reversed(section(e))]
    n=round(rep[-1]/.422);lits=[cadre(0.)];types=[]
    for j in range(n):
        a=rep[-1]*j/n;b=rep[-1]*(j+1)/n
        if j:
            lits.append(cadre(a+.0057));types.append('joint')
        mat=alea.choice(['colonne','pierre','bloc2','bloc5','bloc3'])
        for i in range(1,4):
            lits.append(cadre(a+(b-a)*i/3-(.0057 if i==3 and j!=n-1 else 0)))
            types.append(mat)
    t.volume(lits,types[0],True,types)

def voutes(c,m):
    vus=set()
    for i in range(6):
        for j in (0,1):
            nerv=Taille();enduit=Taille()
            v=[sommet(i,j),sommet(i+1,j),sommet(i+1,j+1),sommet(i,j+1)]
            O=sum(v,V((0,0,0)))/4
            for A,B in zip(v,v[1:]+v[:1]):
                panneau(enduit,A,B,O)
                arc(nerv,A,O,CLE,1)
                ident=tuple(sorted([tuple(A),tuple(B)]))
                if ident not in vus:
                    vus.add(ident)
                    for P in (A,B):arc(nerv,P,A.lerp(B,.5),FAITE,2)
            nom=('Nord' if j==0 else 'Sud')+f' • travée {i+1}'
            # Faces orientées vers la salle. Les quatre voûtains se joignent
            # selon les mêmes profils que les nervures et les formerets.
            enduit.f=[tuple(reversed(f)) for f in enduit.f]
            enduit.fin(c,m,nom+' • chaux sur maçonnerie',normales=False)
            nerv.fin(c,m,nom+' • doubleaux et ogives',normales=False)
    # Couvert de protection au-dessus des reins.
    t=Taille();t.pose(-.31,27.2,-3.52,3.45,5.132,5.29,'fond');t.fin(c,m,'Couvert • au revers des voûtains')

def carre(t,x,y,cotes,mat):
    t.volume([[(x+i*a,y+j*a,z) for i,j in [(-1,-1),(1,-1),(1,1),(-1,1)]] for z,a in cotes],mat)

def fut(c,m,i):
    x=AXES[i];pt=V((x,0,0));t=Taille()
    # Socles quadrangulaires érodés, avec griffes aux angles.
    carre(t,x,0,[(-.025,.326),(.105,.326),(.153,.293)],'colonne')
    t.profil(pt,[(.091,.323),(.135,.324),(.167,.32),(.201,.301),(.24,.262),(.261,.246),(.28,.239),(.297,.246),(.312,.243),(.322,.218)],'pierre',40)
    for j in range(4):
        a=(j+.5)*pi/2
        u=V((cos(a),sin(a),0));v=V((-sin(a),cos(a),0))
        t.volume([[pt+u*dist+v*large*cos(k*pi/6)+V((0,0,z+h*sin(k*pi/6))) for k in range(12)]
                  for dist,z,h,large in [(.199,.214,.09,.082),(.262,.209,.07,.066),(.329,.131,.068,.049),(.402,.106,.059,.042),(.437,.1,.027,.016)]],'colonne',True)
    r=.215+(.002,-.003,.001,0,.002)[i-1]
    t.profil(pt,[(.31,r+.006),(.338,r),(.52,r+.002),(1.88,r-.004),(1.928,r-.004)],'colonne',52)
    t.profil(pt,[(1.92,r-.005),(1.932,.225),(1.944,.234),(1.971,.236),(1.987,.225),(1.996,.216)],'sculpture',44)
    t.fin(c,m,f'{i:02d} • fût monolithe, astragale et base à griffes')
    # Corbeille passant du cercle au carré. Le tracé de chaque arcature
    # monte en coquille puis se retourne sous le tailloir.
    t=Taille()
    def point(theta,z,dr=0):
        s=max(0,min(1,(z-1.99)/.303))
        e=.212+.113*s**1.56
        ca,sa=cos(theta),sin(theta)
        r=e*((1-s*s)+s*s/(ca**10+sa**10)**.10)
        return pt+V(((r+dr)*ca,(r+dr)*sa,z))
    t.volume([[point(k*pi/48,z) for k in range(96)] for z in (1.987,2.05,2.126,2.175,2.22,2.261,2.29)],'sculpture',True)
    nombre=[8,12,8,8,12][i-1]
    for j in range(nombre):
        a=j*2*pi/nombre
        dec=pi/nombre
        # Arcatures et cornes aux angles, selon les photos 071 et 075.
        # Deux gorges se rejoignent au-dessus d'une feuille enroulée.
        coeff=1.+.07*sin(3*a+i)
        for b in (-1,1):
            rang=[]
            for k in range(21):
                f=k/20
                phi=f*pi/2
                ang=a+b*dec*(.028+.972*(1-cos(phi)))
                z=1.987+.244*sin(phi)
                ray=.003+.026*f**.695
                d=.004-.012*(1-f)**5
                rang.append([point(ang+b*(.023+.061*f)*cos(q*pi/7)*cos(phi),
                             z+ray*cos(q*pi/7)*sin(phi),d+ray*.99*sin(q*pi/7)) for q in range(14)])
            t.volume(rang,'sculpture',True)
        a+=dec
        angle=abs(sin(2*a))
        large=dec*.876
        an=[]
        for z,vr,fac,dr in [(2.139,.007,.155,-.009),(2.167,.017,.464,.009),
               (2.178,.027,.676,.022),(2.188,.042,.833,.031),(2.205,.045,.93,.041),
               (2.228,.049,.996,.043),(2.244,.046,1,.033),(2.25,.039,.987,.027),
               (2.273,.021,.979,.009),(2.293,.008,.93,-.007)]:
            an.append([point(a+large*fac*cos(k*pi/16),z+.008*sin(a*4.2)*fac,
                       (dr+vr*sin(k*pi/16)*(.94+.06*cos(4*pi*cos(k*pi/16))))*coeff*(.8+.32*angle)) for k in range(32)])
        t.volume(an,'sculpture',True)
    # Très léger écart de taille dans le granit, local au chapiteau.
    t.v=[(x+.0017*sin(57*y+33*z),y+.0018*cos(58*z+31*x),z+.0019*cos(62*x+13*y)) for x,y,z in t.v]
    t.fin(c,m,f'{i:02d} • corbeille à {nombre} lobes')
    t=Taille()
    carre(t,x,0,[(2.273,.336),(2.3,.356),(2.32,.355),(2.379,.375),(2.395,.397),(2.411,.42),(2.447,.42),(2.46,.415)],'pierre')
    t.fin(c,m,f'{i:02d} • tailloir chanfreiné',.007)

def supports(c,m):
    for i in range(1,6):fut(c,m,i)
    t=Taille()
    for i in range(7):
        for y in (sud(AXES[i]),N):
            a=AXES[i]
            if y<0:
                carre(t,a,y,[(2.25,.292),(2.325,.333),(2.36,.335),(2.412,.38),(Z,.38)],'pierre')
                t.pose(a-.298,a+.298,y-.31,y+.13,-.02,2.265,'bloc3')
                for k in range(8):
                    t.pose(a-.28,a+.28,y+.10,y+.17,k*.282+.005,(k+1)*.282-.005,bloc())
            else:
                carre(t,a,y,[(2.285,.118),(2.365,.205),(2.404,.242),(Z,.242)],'bloc3')
    for x in (0.,AXES[-1]):
        carre(t,x,0,[(2.22,.148),(2.36,.254),(2.41,.29),(Z,.29)],'pierre')
    t.fin(c,m,'Coussinets, pilastres et retombées latérales',.0035)
