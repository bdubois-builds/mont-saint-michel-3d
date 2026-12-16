"""Huit profondes fenêtres à ébrasement, jour haut et jour bas."""
from tailleur import *
from reperes import *

def courbe(r,h,t):
    # Arc brisé tangent aux deux piédroits, hauteur h au-dessus de la naissance
    k=(h*h-r*r)/(2*r)
    a=math.acos(k/(k+r))*(1-abs(t))
    return math.copysign(max(0,(r+k)*cos(a)-k),t),(r+k)*sin(a)
def arcade(c,r,base,s,h):
    return Polygon([(c-r,base),(c+r,base)]+[(c+x,s+z) for x,z in [courbe(r,h,t) for t in progression(1,-1,32)]])
def contour(lot,mp,c,r,base,s,h,p,d,w,m):
    for signe in (-1,1):
        zs=pas(base,s,.36,.11)
        for z,Z in zip(zs,zs[1:]):
            a=uni(.025,.143)
            lot.prisme([[mp(c+signe*e,z1,u) for e,u in [(r,p),(r+w+a,p),(r+w+a,d),(r,d)]] for z1 in (z+.002,Z-.002)],m)
        for i in range(7):
            def g(t,r1,h1,k):
                x,z=courbe(r1,h1,t);return mp(c+x*signe,s+z,k)
            q=w+uni(.002,.044)
            lot.prisme([[g(t,R,H,u) for R,H,u in [(r,h,p),(r+q,h+q,p),(r+q,h+q,d),(r,h,d)]]
                        for t in progression(i/7+.0009,(i+1)/7-.0009,5)],m)
def verre(v,p,mp,r,d):
    # Le jour du bas est pris dans un dormant en bois. Le jour haut est scellé.
    def carre(a,b,z,h,dep,fin,mat):
        p.prisme([[mp(x,t,j) for x,j in ((a,dep),(b,dep),(b,fin),(a,fin))] for t in (z,h)],mat)
    k=d-.229
    sm=5.145;bh=3.542;bb=1.31;sh=.576
    for a,b in [(-r,-r+.057),(r-.057,r)]:carre(a,b,bb,3.36,k-.05,k+.041,'bois')
    for z in [bb,3.307]:carre(-r,r,z,z+.055,k-.05,k+.041,'bois')
    for z in [bb+.154,2.27,3.17]:
        carre(-r-.025,-r+.038,z,z+.091,k-.067,k-.029,'fer')
        p.barre(mp(-r+.002,z,k-.069),mp(-r+.002,z+.093,k-.069),.012,'fer')
    # Petits verres à coins coupés et plombs en relief. Épaisseur réelle 5 mm.
    for haut in (False,True):
        w=r if haut else r-.049;bas=bh if haut else bb+.049
        hautZ=sm+sh if haut else 3.316
        region=arcade(0,r,bh,sm,sh) if haut else rect(-w,bas,w,hautZ)
        n=4 if r>.4 else 3
        h=2*w/n;N=round((hautZ-bas)/h);e=(hautZ-bas)/N
        quart=.269
        vitres=[]
        for i in range(n):
            for j in range(N):
                a=-w+i*h;b=bas+j*e
                vitres.append(Polygon([(a+h*u,b+e*q) for u,q in [(0,quart),(quart,0),(1-quart,0),(1,quart),(1,1-quart),(1-quart,1),(quart,1),(0,1-quart)]]))
        for i in range(n+1):
            for j in range(N+1):
                x=-w+i*h;z=bas+j*e
                vitres.append(Polygon([(x+h*u*quart,z+e*q*quart) for u,q in [(1,0),(0,1),(-1,0),(0,-1)]]))
        for poly in vitres:
            t=shp.intersection(poly,region,grid_size=.00001)
            if t.area<.00007:continue
            v.extrusion(t,mp,k-.0025,k+.0025,'v'+str(alea.choice([0,0,1,1,2,3])))
            # Filet en plomb plus saillant, sans fond opaque
            p.extrusion(t.difference(t.buffer(-.0033,join_style='mitre')),mp,k-.006,k+.006,'plomb')
        for j in (1,2):
            z=bas+j*(sm-bas if haut else hautZ-bas)/3
            carre(-w,w,z-.013,z+.013,k-.017,k+.013,'fer')
        if haut:carre(-w,w,sm-.015,sm+.015,k-.017,k+.012,'fer')
def ouverture(f):
    face,c,b,d,r=f
    return arcade(c,1.218,.474,4.695,1.588)
def baie(bat,f,num,v,p):
    face,c,b,d,r=f
    nom=('Nord' if face=='N' else 'Est')+' %d'%num
    a=bat.lot(nom+' • embrasure et voussure',.002,2,'Fenêtres')
    bcs=bat.lot(nom+' • coussiège et appui',.006,3,'Fenêtres')
    mur=mury(R) if face=='N' else murx(L)
    def m(x,z,t):return mur(c+(b-c)*min(t/(d-.36),1.)+x,z,t)
    def ext(x,z,t):return mur(b+x,z,t)
    # Une seule voûte évasée. Dos des pierres à l'intérieur du mur.
    au=1.218;av=r+.113
    def profil(t):
        f0=min(1,max(0,t/(d-.36)))
        return au+(av-au)*f0,4.695+.494*f0,1.588-.88*f0
    for signe in [-1,1]:
        zs=pas(.46,4.695,.327,.13)
        for z,Z in zip(zs,zs[1:]):
            def profilc(t):
                w,s,h=profil(t)
                return [m(signe*(w+j),.46+(q-.46)*(s-.46)/(4.695-.46),t)
                        for j,q in [(0,z+.001),(.26,z+.001),(.26,Z-.001),(0,Z-.001)]]
            a.prisme([profilc(t) for t in [-.001,d-.36]],'embr')
    for j in range(16):
        def anneau(t):
            def pt(k,w):
                r,s,h=profil(k);x,z=courbe(r+w,h+w,t)
                return m(x,s+z,k)
            return [pt(k,w) for k,w in [(-.001,0),(-.001,.24),(d-.36,.24),(d-.36,0)]]
        a.prisme([anneau(t) for t in progression(-1+j/8,-1+(j+1)/8,4)],'embr')
    contour(a,mur,c,au,.443,4.695,1.588,-.014,.092,.202,'encad')
    # Les coins du banc ne traversent pas le parement intérieur.
    for i in range(3):
        bcs.prisme([[m(w*(2*(i+j)/3-1),z,t) for j,z in [(0,.015),(1,.015),(1,.489),(0,.489)]]
                    for w,t in [(au+.095,-.125),(au+.005,.01),(av+.052,d-.34)]],'base')
        bcs.prisme([[m(w*(2*(i+j)/3-1)+(.003 if j==0 else -.003),z,t) for j,z in [(0,.489),(1,.489),(1,.576),(0,.576)]]
                    for w,t in [(au+.108,-.146),(au+.012,.01),(av+.058,d-.34)]],'fut')
    fond=rect(-r-.49,.416,r+.49,6.81)-arcade(0,r,1.31,5.145,.576)
    a.extrusion(fond,ext,d-.392,d-.074,'embr')
    a.extrusion(rect(-r-.09,3.36,r+.09,3.542),ext,d-.445,d+.045,'encad')
    a.extrusion(rect(-r-.177,1.194,r+.177,1.31),ext,d-.473,d+.09,'arc')
    contour(a,ext,0,r,1.31,5.145,.576,d-.081,d+.077,.128,'arc')
    # Assise de remplissage, derrière le biseau intérieur. Elle bouche les joints
    # du parement sans couper les rayons entre le banc et le clair de vitrage.
    for sign in (-1,1):
        a.prisme([[m(sign*(ww+j),z,t) for j,z in [(0,.315),(.366,.315),(.366,h),(0,h)]]
                  for t,ww,h in [(.01,au+.011,4.695),(d-.36,av+.011,5.19)]],'joint')
    verre(v,p,ext,r,d)
def jours(bat):
    v=bat.lot('Vitrages traversants • huit fenêtres',grp='Verre')
    p=bat.lot('Plombs, dormants et barlotières',grp='Verre')
    for i,f in enumerate(FENETRES):baie(bat,f,i+1,v,p)

