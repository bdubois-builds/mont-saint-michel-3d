"""Le renfort oblique à grille, le petit éperon et l'échelle de la joue ouest."""
from taille import *
xg=-34.924
def limite_g(z):return -36.085-.0691*(z-60)
def limite_d(z):return -31.38-.035*(z-60)
def petit_jour(seuil,grille):
    a=68.593;b=69.442;h=.306;r=.401;e=.187
    c=xg
    for x,X in [(c-r-e,c-r),(c+r,c+r+e)]:
        for z,Z in assises(a,b,.223):
            pierre(seuil,x,X,z,Z,19.644,pente,rive(),.0038)
    for i,j in coupe(c-r-e,c+r+e,.57):
        pierre(seuil,i,j,a-.188,a,19.619,decal(pente,.034),rive(),.004)
    cintre(seuil,c,r,b,h,e,pente,.513,k=0.,nb=9,haut=70.032)
    grille.panneau(panneau(c,r+.023,a-.019,b,h+.029,0.),19.416,19.81,'ombre')
    for i in [-1,1]:
        grille.bloc(c+i*r-.018,c+i*r+.018,a,b,19.694,decal(pente,-.1),'fer',.004)
    grille.panneau(panneau(c,r,a,b,h,0.),19.764,19.831,'vitra1')
    for x in np.linspace(c-r+.048,c+r-.048,5):
        Z=b+h*math.sqrt(1-((x-c)/r)**2)
        grille.tube((x,a,19.984),(x,Z,19.984),.023,'fer')
    for z in np.linspace(a+.08,b+.093,5):
        grille.bloc(c-r,c+r,z-.019,z+.019,19.967,20.009,'fer',.004)
def grand(coeur,parement,seuil,grille):
    # Le fruit et le biais sont communs aux assises et au remplissage.
    def bloc(a,b,m,M):
        def ligne(z):return m(z),M(z)
        def face(z):return [(m(z),z),(M(z),z)]
        q=face(a)+face(b)[::-1]
        coeur.panneau(q,19.012,decal(pente,-.031),'mortier')
        for z,Z in assises(a,b,.213):
            A,B=ligne((z+Z)/2)
            for u,v in coupe(A,B,.381 if a>65 else .336,.135):
                def lit(h):
                    p,q=ligne(h)
                    return [p+(u-A)*(q-p)/(B-A)+.005,p+(v-A)*(q-p)/(B-A)-.005]
                x,X=lit(z+.005);y,Y=lit(Z-.005)
                if min(X-x,Y-y)>.019:
                    pts=[(x,z+.005),(X,z+.005),(Y,Z-.005),(y,Z-.005)]
                    parement.panneau(pts,decal(pente,-.18),decal(pente,R.uniform(-.008,.009)),nuance_pied(),.007,.014)
    bloc(58.5,68.405,limite_g,limite_d)
    bloc(68.405,70.032,limite_g,lambda z:xg-.588)
    bloc(68.405,70.032,lambda z:xg+.588,limite_d)
    bloc(70.032,70.611,limite_g,limite_d)
    # Cours retournés sur la joue. Les blocs se terminent sous le lit de face.
    for i,lim in [(-1,limite_g),(1,limite_d)]:
        for z,Z in assises(58.501,70.615,.242):
            d1=pente(lim(z),z)-.099;d2=pente(lim(Z),Z)-.099
            n=max(1,round((d1-19.13)/.427))
            for a in range(n):
                def section(h,p):
                    x=lim(h)
                    d=19.121+a*(p-19.121)/n+.005
                    D=19.121+(a+1)*(p-19.121)/n-.005
                    h1=x+min(0.,.122*-i)-.012;h2=x+max(0.,.122*-i)+.012
                    return [(h1,h,d),(h1,h,D),(h2,h,D),(h2,h,d)]
                parement.anneaux([section(z+.005,d1),section(Z-.005,d2)],nuance_pied())
    # Le couvrement rejoint le renfort sous la cheminée.
    for x,X in coupe(limite_g(70.6),limite_d(70.6),.52):
        hauteur=lambda u,h:pente(u,h)+.042-.27*(h-70.604)
        pierre(seuil,x,X,70.592,70.784,19.061,hauteur,rive())
    petit_jour(seuil,grille)

def eperon(maconnerie,rives,fer):
    # Retour en biais de la galerie ouest. Face et pan de tête distincts.
    def est(d):return -43.2-.495*(d-22.406)
    def ouest(d):return -43.2+.741*(d-22.537)
    def d(z):return min(22.416,21.566-.727*(z-70.))
    for z,Z in assises(59.51,72.244,.27):
        def table(h):
            D=d(h)
            a,b=ouest(D),est(D)
            return [(-44.86,h,18.944),(-44.857,h,min(20.32,D-.027)),(a,h,D),(b,h,D),(-41.5,h,18.944)]
        maconnerie.anneaux([table(z),table(Z)],'mortier')
        for i in [1,2,3]:
            s,t=table(z)[i:i+2]
            nb=max(1,round(math.dist(s,t)/.463))
            for j in range(nb):
                def section(h):
                    p,q=table(h)[i:i+2]
                    x,_,u=p;X,_,U=q
                    l=math.hypot(X-x,U-u)
                    a=(X-x)/l;b=(U-u)/l
                    def point(v,off):
                        return (x+(X-x)*v-b*off,h,u+(U-u)*v+a*off)
                    L=j/nb+.006;H=(j+1)/nb-.006
                    return [point(L,-.13),point(L,.036),point(H,.036),point(H,-.13)]
                lot=rives if Z>69. or z<60.1 else maconnerie
                lot.anneaux([section(z+.004),section(Z-.004)],rive()if Z>69. else ton())
    # Échelle métallique sur la face en retrait, observée sur deux vues du coteau.
    def pos(z):return -42.09,z,21.582
    for i in [-1,1]:
        x=-41.923+.122*i;D=21.45-.227*i
        fer.tube((x,59.89,D),(x,64.43,D),.024,'zinc')
    for h in np.arange(60.032,64.38,.275):
        fer.tube((-42.046,h,21.677),(-41.801,h,21.223),.017,'zinc')

