"""Croisées d'ogives, doubleaux, formerets et clefs à rosaces."""
from math import sqrt,sin,cos,pi
from metier import Taille, sommet, V, alea, X, Y

Z=4.09
CLE=7.29
FAITE=7.095

def courbe(t,k):
    return sqrt(max(0,t*(2-t*k)/(2-k)))

def param(r,h):
    return min(.99,2*r*r/(r*r+h*h))

def panneau(t,A,B,O):
    # Les deux diagonales et le formeret ont exactement les mêmes profils
    # que les nervures ci-dessous. Le faîte monte vers la clef.
    n=20
    k=param((B-A).length*.5,FAITE-Z)
    ka=param((O-A).length,CLE-Z);kb=param((O-B).length,CLE-Z)
    base=len(t.v)
    for j in range(n):
        v=(j/n)**1.75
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
    # chanfreins, deux filets et tore entre deux gorges
    cote=[(.161,-.091),(.161,.012),(.153,.042),(.13,.049),(.124,.066),
          (.125,.088),(.115,.101),(.095,.11),(.078,.105),(.064,.094),
          (.049,.103),(.048,.12),(.061,.137),(.063,.16),(.054,.182),
          (.034,.201),(.016,.207)]
    return [(a*e,b*e) for a,b in cote+[(-a,b) for a,b in cote[::-1]]]

def arc(t,A,B,h,e):
    R=(B-A).length
    droit=(B-A).normalized()
    lat=V((-droit.y,droit.x,0)); haut=V((0,0,1))
    k=param(R,h-Z)
    # Au-dessus des cheminées, les ogives diagonales ne prennent
    # naissance qu'à la cote des deux petits culots de la hotte.
    culot=(h==CLE and abs(A.y-Y[0])<.003 and min(abs(A.x-X[i]) for i in [2,6])<.003)
    avance=V((.65 if droit.x>0 else -.65,-.52,0))
    def point(f):
        p=A.lerp(B,f*f)+haut*(Z+(h-Z)*courbe(f*f,k))
        if culot:
            # Raccord tangent à la diagonale au dernier quart du rampant.
            alpha=max(0,1-(f/.865)**2)**2
            p+=avance*alpha+haut*((5.10-Z)*(1-f)**2)
        return p
    if culot:
        # Remplissage de la gorge jusqu'au voûtain au-dessus du culot.
        lits=[]
        for q in range(18):
            f=q*.049
            bas=point(f);z=bas.z-Z
            dist=R*(1-sqrt(max(0.,1-k*(2-k)*(z/(h-Z))**2)))/k
            arriere=A+droit*(dist-.158)+haut*bas.z
            lits.append([arriere-lat*.087,bas-lat*.087,bas+lat*.087,arriere+lat*.087])
        t.volume(lits,'colonne')
    # La gorge est perpendiculaire à la tangente. Espacement des joints
    # en longueur développée pour des voussoirs de hauteur régulière.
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
        return [point(f)+lat*a+intrados*b for a,b in reversed(section(e))]
    n=round(rep[-1]/.55);lits=[cadre(0.)];types=[]
    for j in range(n):
        a=rep[-1]*j/n;b=rep[-1]*(j+1)/n
        if j:
            lits.append(cadre(a+.007));types.append('joint')
        mat=alea.choice(['colonne','colonne','bloc2','bloc5','bloc3'])
        for i in range(1,4):
            lits.append(cadre(a+(b-a)*i/3-(.007 if i==3 and j!=n-1 else 0)))
            types.append(mat)
    t.volume(lits,types[0],True,types)

def rosace(t,O,i):
    p=O+V((0,0,CLE))
    t.profil(p,[(-.282,.10),(-.265,.18),(-.231,.208),(-.223,.241),
                (-.19,.25),(-.169,.244),(-.161,.223),(-.108,.223),(.04,.198)],'pierre',24)
    n=6+(i%3)
    for a in range(n):
        b=2*pi*a/n
        l=V((cos(b),sin(b),0));u=V((-sin(b),cos(b),0))
        anneaux=[]
        for r,w,z in [(.017,.011,-.284),(.085,.034,-.293),(.131,.042,-.274),(.18,.008,-.254)]:
            anneaux.append([p+r*l+V((0,0,z+sin(j*pi/4)*w*.55))+u*w*cos(j*pi/4) for j in range(8)])
        t.volume(anneaux,'sculpture',True)
    t.profil(p,[(-.332,.02),(-.315,.046),(-.304,.053),(-.275,.048),(-.27,.033)],'sculpture',16)

def construire(collection,mats):
    vus=set()
    for j in range(4):
        cle=Taille()
        for i in range(7):
            if j==3 and i not in (2,3,4,5):continue
            enduit=Taille();nerv=Taille()
            v=[sommet(i,j),sommet(i+1,j),sommet(i+1,j+1),sommet(i,j+1)]
            O=sum(v,V((0,0,0)))/4
            for A,B in zip(v,v[1:]+v[:1]):
                panneau(enduit,A,B,O)
                arc(nerv,A,O,CLE,.955)
                ident=tuple(sorted([tuple(A),tuple(B)]))
                if ident not in vus:
                    vus.add(ident)
                    M=A.lerp(B,.5)
                    for P in (A,B):arc(nerv,P,M,FAITE,1.125)
            rosace(cle,O,i+j)
            nom=f"Nef {j+1} • travée {i+1}"
            enduit.fin(collection,mats,nom+" • voûtains",normales=False)
            nerv.fin(collection,mats,nom+" • arcs et ogives",normales=False)
        cle.fin(collection,mats,f"Nef {j+1} • clefs sculptées")
