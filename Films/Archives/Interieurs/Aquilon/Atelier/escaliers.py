"""Solidarité des paliers, maçonneries inclinées, rampes et dégagements."""
from salle import *
T='Degré du promenoir'
U=17.965
D=21.82
FOND=H-2.518
HA=FOND/22
PAL=13*HA
# x origine, x d'arrivée, z pied, z arrivée, nombre de hauteurs, joues
VOLS=[(0.,2.363,-1.53,0.,9,-2.524,-.832),
      (10.364,13.848,0.,PAL,13,-3.077,-.897),
      (14.718,17.236,PAL,FOND,9,-2.966,-1.08),
      (U,D,FOND,H,14,-2.826,-1.504)]
def solmarche(x):
    for a,z,h,k,n,_,_ in VOLS:
        if x<a:return h
        if x<=z:return h+(k-h)*(x-a)/(z-a)
    return H
def enlever_condamnation():
    # Dans cette copie uniquement, récupérer le garde-corps au bord de la trémie.
    for o in list(bpy.data.collections['06 • Escalier de l’Aquilon'].objects):
        if o.name=='Aquilon • grille et garde-corps en fer':
            bm=bmesh.new();bm.from_mesh(o.data)
            bmesh.ops.delete(bm,geom=[v for v in bm.verts if v.co.z<-.15],context='VERTS')
            bm.to_mesh(o.data);bm.free();o.data.update()
            o.name='Promenoir • garde-corps conservé'
        else:bpy.data.objects.remove(o,do_unlink=True)
def rampe(f,a,c,z,Z,y,n):
    for x in progression(a,c,n):
        h=z+(Z-z)*(x-a)/(c-a)
        rond(f,x,y,[(h-.14,.017),(h+.023,.024),(h+.062,.034),(h+.084,.019),
             (h+.616,.016),(h+.633,.027),(h+.654,.026),(h+.671,.017),(h+.777,.016),
             (h+.795,.032),(h+.816,.032),(h+.835,.015),(h+.949,.018)],'fer',12)
    for r,m in [(.277,.009),(.551,.009),(.785,.01),(.946,.0215)]:
        f.barre((a,y,z+r),(c,y,Z+r),m,'fer',12)
def monter(b):
    for j,(a,c,z,Z,n,l,r) in enumerate(VOLS):
        g=O if not j else T
        p=b.lot(['Neuf hauteurs du seuil bas','Volée basse • treize hauteurs','Volée médiane • neuf hauteurs','Quatorze hauteurs • trémie du promenoir'][j],g,.00375)
        h=(Z-z)/n
        for i in range(n):
            x=a+(c-a)*i/n;u=x+(c-a)/n
            # La cote de la dernière marche coïncide avec le palier qui la suit.
            k=z+h*(i+(1 if j in (1,2) else 0))
            p.bloc(x-.005,u+.003,l-.022,r+.018,min(z-.12,0),k-.139,'granit')
            p.bloc(x+.001,u+.005,l-.005,r+.005,k-.146,k-.014,'joint')
            div=pas(l,r,.918,.224)
            for s,t in zip(div,div[1:]):
                # Dalles longues et usure douce le long de la ligne de foulée.
                def lit(y):
                    w=(y-l)/(r-l);aff=.0094*(sin(pi*w)**4)+uni(0,.002)
                    e=x-.023+aff*.58
                    return [(x+.016,y,k-.148),(e,y,k-.118),(e,y,k-.025-aff),
                            (e+.009,y,k-.009-aff),(e+.027,y,k-aff),(u+.006,y,k-.002),(u+.006,y,k-.148)]
                p.prisme([lit(y) for y in progression(s+.003,t-.003,6)],'pave')
        f=b.lot('Main courante • '+['sortie occidentale','montée sud','deuxième palier','grille repliée'][j],g,.0017)
        if j==0:
            for y in (-2.543,-.806):rampe(f,.054,2.335,.004,.004,y,3)
        if j in (1,2):
            rampe(f,a,c,z+h,Z,-.953,4 if j==1 else 3)
            if j==1:rampe(f,c,14.718,Z,Z+HA,-.953,1)
    p=b.lot('Repos, limons et blocage des marches',T,.0034)
    for a,c,h,l,r in [(13.848,14.718,PAL,-3.228,-.786),(17.236,U,FOND,-3.08,-1.064)]:
        p.bloc(a-.004,c+.016,l,r,0,h-.114,'granit')
        for i in range(3):p.bloc(a,c,l+(r-l)*i/3+.002,l+(r-l)*(i+1)/3-.002,h-.119,h,'pave')
    p.bloc(10.356,14.777,-3.555,-3.028,.025,.107,'granit')
    mur(p,mury(-.888),Polygon([(10.407,0),(10.407,.154),(13.82,PAL),(14.72,PAL),(14.72,.001)]),.21,.48,'moellon',0,.126)
    # Appuis scellés sur l'élargissement du palier et sur le limon.
    p.bloc(14.714,17.241,-1.136,-.815,0,PAL,'granit')
    for i in range(9):
        k=14.718+.27978*i
        p.bloc(k,k+.282,-1.139,-.795,PAL-.005,PAL+(i+1)*HA,'granit')
    # Joue orientale et côté sud repris sous l'ancienne trémie.
    mur(p,mury(-2.827,-1),rect(16.323,2.983,21.871,H-.017),.238,.413,'granit',.014,.426)
    mur(p,mury(-1.528),rect(U-.015,3.672,D+.022,H-.014),.235,.438,'granit',0,.341)
    p.bloc(U-.006,D,-3.242,-2.808,H-.082,H+.013,'granit')
    p.bloc(U-.006,D,-1.528,-1.209,H-.082,H+.002,'granit')
    p.bloc(16.33,21.894,-3.111,-1.125,-.12,2.97,'brut')
    mur(p,murx(21.82),rect(-2.864,.04,-1.483,H-.003),.246,.43,'granit')
    # Voûte rampante. Les reins se relèvent sous le pavement haut.
    f=b.lot('Berceau rampant sous le promenoir',T,.0023)
    def courbe(x):
        u=max(0,min(1,(x-14.52)/2.43))
        return -1.849-.301*u,1.378-.539*u,5.391+.628*u,.684-.438*u
    for x,X1 in zip(progression(14.632,17.996,12),progression(14.632,17.996,12)[1:]):
        def case(x,t,d):
            cent,r,h,fl=courbe(x)
            return x,cent+(r+d*.18)*cos(t),h+fl*(sin(t)-1)+d
        for i in range(14):
            t=i*pi/14;T1=(i+1)*pi/14
            # Le blocage rejoint l'envers de la dalle supérieure sur toute la portée.
            def comble(u):
                l=case(u,t,.009);r=case(u,T1,.009)
                return [l,r,(r[0],r[1],6.182),(l[0],l[1],6.182)]
            f.prisme([comble(x),comble(X1)],'joint')
            f.prisme([[case(u,v,h) for v,h in [(t+.004,0),(T1-.004,0),(T1-.004,.064),(t+.004,.064)]] for u in [x+.004,X1-.004]],'arc')
        for s in (-1,1):
            def joue(u):
                y,r,h,fl=courbe(u)
                v=y+s*r
                return [(u,v,2.97),(u,v,h-fl+.071),(u,v+s*.58,h-fl+.071),(u,v+s*.58,2.97)]
            f.prisme([joue(x),joue(X1)],'granit')
    # Retour du petit doubleau au raccord avec le voûtain de la travée sud-est.
    for j in range(2):
        s=(-1,1)[j]
        def position(t):
            y=-1.703+s*(1-t)*1.506
            z=Z+.046+(5.41-Z)*sqrt(t*(2-.845*t)/(2-.845))
            return [(x,y,k) for x,k in [(14.919,z),(14.999,z),(14.999,5.984),(14.919,5.984)]]
        f.prisme([position(t) for t in progression(0,1,24)],'granit')
    # Grille laissée ouverte, le long de la joue.
    f=b.lot('Grille en fer rabattue et fiches',T,.0015)
    for i in range(8):
        x=U-.061-i*.167
        f.bloc(x-.012,x+.012,-1.456,-1.424,FOND+.005,FOND+1.913,'fer')
    for h in (.019,.382,.805,1.139,1.56,1.89):
        f.bloc(U-1.255,U-.008,-1.468,-1.421,FOND+h,FOND+h+.019,'fer')
        f.barre((U-.052,-1.506,FOND+h),(U-.052,-1.403,FOND+h),.016,'clou')
    # Balises encastrées à l'image du cliché de l'accès.
    for x,y,k in [(18.57,-1.556,4.601),(16.568,-1.301,3.949),(.68,-.871,-.721)]:
        f.bloc(x-.077,x+.077,y-.037,y+.032,k-.074,k+.085,'fer')
        f.bloc(x-.051,x+.051,y-.039,y-.036,k-.034,k+.039,'balise')

