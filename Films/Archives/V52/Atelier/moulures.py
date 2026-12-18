"""Modénature commune aux lucarnes, au garde-corps et à l’étage ajouré."""
from blocs import *

def trilobe(x,z,w,h,main):
    # Une demi-voussure du sommier à la clé. Deux arcs et une pointe en retrait.
    def q(p,b,c,n):
        return [tuple((1-u)**2*a+2*u*(1-u)*d+u*u*e for a,d,e in zip(p,b,c))for u in np.linspace(0,1,n+1)[:-1]]
    pts=q((1.,0.),(.975,.304),(.551,.46),6)+[(.551,.46),(.706,.451)]
    pts+=q((.734,.49),(.676,.767),(0.,1.),7)+[(0.,1.)]
    return [(x+main*i*w,z+j*h)for i,j in pts]
def arc(m,x,z,w,h,limite,haut,d,saillie,ton='cu',broche=True,relief=.02,pignon=False):
    for main in (-1,1):
        pts=trilobe(x,z,w,h,main)
        contour=pts+[(x,haut),(x+main*limite,z+.197 if pignon else haut),(x+main*limite,z)]
        m.panneau(contour,d,saillie,ton)
        m.courbe([(u,v,saillie)for u,v in pts],relief,'cv' if broche else 'co',7)
        if broche:
            for j,(a,t,b)in enumerate([(.058,.029,.031),(.114,.060,.019)]):
                adr=[(x+main*w*(1+a)*(1-y*y)**.82,z+h*(1+t)*y,saillie+.001) for y in np.linspace(0,1,17)]
                m.courbe(adr,b if h>.65 else b*.66,'co' if j==0 else 'cu',8)
def feuille(m,pts,large,ton,dir=(1,0,0),nervure=False):
    """Limbe plié, épaissi près de la tige, pointe retroussée."""
    P=np.asarray(pts,dtype=float);anneaux=[]
    W=np.broadcast_to(large,(len(pts),))
    for p,w,v in zip(P,W,np.gradient(P,axis=0)):
        v/=np.linalg.norm(v)
        a=np.array(dir,float);a=a-v*np.dot(v,a);a=a/np.linalg.norm(a)
        b=np.cross(v,a)
        anneaux.append([p+w*(-a),p+w*(-.36*a-.21*b),p-w*.51*b,p+w*(.36*a-.21*b),p+w*a,p+w*.125*b])
    m.anneaux(anneaux,ton)
    if nervure:m.courbe([a[2] for a in anneaux],min(.006,max(W)*.14),ton,5)
def fleur(m,x,z,d,r,ton='or',n=5):
    for j in range(n):
        a=j*2*pi/n;u=sin(a);v=cos(a)
        feuille(m,[(x+u*r*t,z+v*r*t,d+r*e)for t,e in [(.08,0),(.44,.12),(.83,.31),(1.,.19)]],
             np.array([.063,.336,.286,.037])*r,ton,(v,-u,0))
    m.boule((x,z,d+r*.12),(.31*r,.31*r,.29*r),ton,9,5)

def chapiteau(m,x,z,d):
    m.tour(x,d,[(z-.27,.098),(z-.25,.111),(z-.237,.113),(z-.214,.093),(z-.087,.148),(z-.059,.154)],'br',16)
    for j in range(8):
        ang=(j+.5)*pi/4;q=sin(ang);p=cos(ang)
        feuille(m,[(x+u*q,z+v,d+u*p) for u,v in ((.093,-.229),(.108,-.177),(.147,-.12),(.168,-.108),(.178,-.129))],
          [.017,.044,.048,.032,.006],'or',(p,0,-q),True)
        m.boule((x+q*.164,z-.133,d+p*.164),.022,'or')
    m.tour(x,d,[(z-.088,.182),(z-.056,.214),(z-.039,.209),(z-.022,.228),(z,.228)],'or',4,pi/4)
    m.tour(x,d,[(z-.306,.09),(z-.286,.101),(z-.27,.097)],'or',16)

