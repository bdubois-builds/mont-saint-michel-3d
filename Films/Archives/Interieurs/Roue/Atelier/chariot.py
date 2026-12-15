"""Traîneau à galets suspendu, garde-corps métalliques et portillon."""
from treuil import *

def grille(c,m,x,y0,y1,h=1.03):
    t=Taille()
    for z,e in [(.11,.019),(.547,.012),(.812,.013),(h,.022)]:
        t.pose(x-e,x+e,y0,y1,z-e*.66,z+e*.66,'fer')
    n=round((y1-y0)/.127)
    for j in range(n+1):
        y=y0+(y1-y0)*j/n
        e=.018 if not j%6 or j==n else .009
        t.pose(x-e,x+e,y-e,y+e,-.08 if e>.01 else .08,h if e>.01 else h-.116,'fer')
        if e>.01:
            t.pose(x-.047,x+.047,y-.047,y+.047,0,.02,'rouille')
        else:
            t.profil((x,y,h-.138),[(0,.013),(.02,.018),(.045,.006)],'fer',6)
    t.fin(c,m,'Barreaudage • tubes et montants forgés',.0019)

def portillon(c,m):
    t=Bois();f=Taille()
    for y in [4.77,11.138]:
        for x in [-1.131,-.074,.164,1.647,2.048]:
            t.poutre((x,y,-1.49),(x,y,1.034 if x<=.2 else -.147),.109,.103,'chene5',brut=.003)
        t.poutre((-1.16,y,-.205),(2.107,y,-.205),.104,.16,'chene1',(0,1,0))
        for z in (.083,.868):
            t.poutre((-1.133,y,z),(.12,y,z),.052,.109,'chene4',(0,1,0))
            f.pose(-.314,-.062,y-.037,y-.022,z-.021,z+.021,'rouille')
            for x in [-.282,-.093]:clou(f,V((x,y-.036,z)),(0,-1,0),.011)
        for k in range(5):
            x=-.981+k*.189
            t.poutre((x,y,.104),(x,y,.886),.058,.048,'chene5')
        f.pose(-1.15,-.877,y-.052,y-.027,.837,.892,'fer')
        t.poutre((.206,y,-.58),(1.683,y,-.58),.145,.179,'chene1',(0,1,0))
    t.fin(c,m,'Portillons • traverses et seuils de la fosse',.0048)
    f.fin(c,m,'Paumelles et loquets des portillons',.0022)

def maillon(t,p0,r,d,g,h):
    pts=[];w=g.cross(h)
    for j in (0,1):
        for i in range(9):
            u=pi*(i/8+j)
            pts.append(p0+g*(cos(u)*r)+h*((1-2*j)*d+r*sin(u)))
    rings=[]
    for i,pt in enumerate(pts):
        n=w.cross((pts[(i+1)%len(pts)]-pts[i-1]).normalized())
        rings.append([pt+.0062*(n*cos(k*tau/7)+w*sin(k*tau/7)) for k in range(7)])
    nr=len(rings);a=len(t.v)
    for i,ring in enumerate(rings):
        t.v.extend(ring)
        for k in range(7):
            t.face([a+q*7+(b%7) for q,b in [(i,k),(i,k+1),((i+1)%nr,k+1),((i+1)%nr,k)]],'rouille',True)
def chariot(c,m):
    t=Bois();f=Taille()
    x0=2.84;y=4.623
    for x in (x0-.484,x0+.484):
        # Longeron à extrémités en crosse.
        lits=[]
        for z,dec,dep in ((.18,-.088,.103),(.218,-.055,.147),(.37,-.006,.144),
                          (.595,0,.12),(1.992,0,.12),(2.127,-.062,.148),(2.22,-.11,.127),(2.288,-.179,.051)):
            lits.append([(x+d*.066,y+dec+k*dep,z) for d,k in [(-1,-1),(1,-1),(1,1),(-1,1)]])
        t.volume(lits,'chene5')
        for z in (.257,2.142):
            f.pose(x-.068,x+.068,y-.204,y+.048,z-.017,z+.017,'rouille')
        v=V((x,y-.068,2.197))
        f.axe(v+V((-.092,0,0)),v+V((.092,0,0)),.024,'rouille',12)
        a=V((x,4.951,2.574));f.axe(a,V((x,4.7,2.574)),.018,'fer')
        f.axe(V((x,4.7,2.574)),V((x,4.7,2.487)),.018,'fer')
        u=(V((x,4.7,2.525))-v).normalized()
        for j in range(8):
            maillon(f,v+u*(j*.052),.0178,.0146,V((1,0,0)) if j%2 else u.cross(V((1,0,0))),u)
    for j,z in enumerate([.484,.976,1.473,1.966]):
        t.axe((x0-.439,y,z),(x0+.439,y,z),.109,'chene4' if j%2 else 'chene3',32)
        for s in (-1,1):
            x=x0+s*.484
            f.axe((x-s*.085,y,z),(x+s*.09,y,z),.031,'fer',12)
            f.axe((x-s*.09,y,z),(x-s*.048,y,z),.116,'rouille',28)
            clou(f,V((x+s*.084,y,z)),(s,0,0),.032,'rouille')
    for z in (.32,.686,.834,1.239,1.687,1.818,2.089):
        t.poutre((x0-.448,y-.069,z),(x0+.448,y-.069,z),.062,.096,'chene7',(0,1,0),.003)
        for s in (-1,1):
            clou(f,V((x0+s*.483,y-.12,z)),(0,-1,0),.017,'rouille')
    t.fin(c,m,'Traîneau • longerons recourbés, quatre galets et traverses',.007)
    f.fin(c,m,'Traîneau • axes et chaînes de suspension',.0012)
