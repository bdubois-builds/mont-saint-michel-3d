"""Pureau des deux versants brisés et du rampant gauche de la nef."""
from blocs import *

def rangs(lot,u,v,n,position):
    # x,y du support orientés en sens direct ou indirect suivant le versant.
    largeur=(v-u)/round((v-u)/.219)
    for j in range(n):
        e=j/n;E=(j+1)/n
        L=[u]+list(np.arange(u+(.5 if j%2 else 1.)*largeur,v-.03,largeur))+[v]
        for a,b in zip(L,L[1:]):
            a+=.0015;b-=.0016
            r=R.uniform(.001,.007);g=R.uniform(-.002,.002)
            # Nez en biseau décalés de quelques millimètres, pas de trou au droit des joints.
            q=[(a+r,e),(b-r,e),(b,e+.025/n),(b,E),(a,E),(a,e+.025/n)]
            x,y,z=position(a,e);X,Y,_=position(b,e);xx,yy,_=position(a,E)
            if (X-x)*(yy-y)-(Y-y)*(xx-x)<0:q=q[::-1]
            def face(haut):
                return [(x,y,z+(-.003 if not haut else .0078+.017*(1-(k-e)*n)+g)) for l,k in q for x,y,z in [position(l,k)]]
            lot.anneaux([face(False),face(True)],'schiste'+str(R.choices([1,2,3,4,5],[27,37,20,7,9])[0]))
def couvrir(p,f,b,r):
    for lot,y,Y,creux,pointe,faîtage,g,d in [
      (p,9.303,19.434,93.46,98.84,-1.06,-6.112,4.153),
      (f,5.366,9.344,96.66,101.83,-.49,-6.122,5.223)]:
        for x in (g,d):
            def versant(u,t):return (x+(faîtage-x)*t,u,creux+t*(pointe-creux))
            n=round(math.hypot(x-faîtage,pointe-creux)/.184)
            rangs(lot,y,Y,n,versant)
            # Noquets de raccord aux deux pignons.
            for bord in (y+.028,Y-.028):
                for k in range(12):
                    a=np.array(versant(bord,k/12));h=np.array(versant(bord,(k+1)/12))
                    r.tube(a+[0,0,.023],h+[0,0,.023],.045,'solin',8)
        r.tube((faîtage,y,pointe+.02),(faîtage,Y,pointe+.02),.073,'solin',12)
        for l in np.linspace(y+.11,Y-.103,1+round((Y-y)/.67)):
            r.tube((faîtage,l-.014,pointe+.02),(faîtage,l+.014,pointe+.02),.085,'zinc',12)
    def appentis(x,t):
        bas=8.5484+.040*(x+28.79)
        haut=5.1222+.042893*(x+27.86208)
        h=88.881+.002004*(x+28.79)
        return (x,bas+(haut-bas)*t,h+(91.298-h)*t)
    rangs(b,-28.779,-6.56,23,appentis)

    # Bande horizontale derrière les ardoises à l'est.
    for x,X in coupe(-20.72,-6.70,.665):
        haut=appentis(x,1)[1];H=appentis(X,1)[1]
        r.panneau([(x,5.306+.008*(x+26)),(X,5.306+.008*(X+26)),(X,H+.016),(x,haut+.016)],91.289,91.308,'solin')
        if haut>5.333+.008*(x+26):
            r.tube((x,5.307+.008*(x+26),91.316),(x,haut,91.316),.012,'zinc')

