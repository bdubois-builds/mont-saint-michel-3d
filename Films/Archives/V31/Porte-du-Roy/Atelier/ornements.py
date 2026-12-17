"""Ouvrages construits dans le plan tangent propre à chaque maison."""
from metiers import *
nuances.update({'Marine':(.029,.054,.087),'Azur':(.038,.127,.24),'Safran':(.603,.306,.044),'Bleu':(.21,.42,.58),
'Peinture':(.055,.208,.166),'Émeraude':(.039,.136,.099),'Jade':(.09,.235,.191),'Ficelle':(.423,.338,.224),
'Vermillon':(.466,.051,.025),'Bronze':(.271,.15,.063),'Lie':(.103,.013,.022),'Tilleul':(.364,.397,.153),'Avoine':(.54,.422,.251),
'Ambre':(1,.44,.094),'Opale':(1,.69,.32),'Laiton clair':(.805,.511,.178),'Argent':(.684,.712,.677),
'Vinyle':(.19,.28,.296),'Ciel':(.299,.44,.52),'Prune':(.139,.033,.068),'Galet':(.466,.424,.343)})
ZONES={34:'01  La Vieille Auberge',18:'02  Mouton Blanc',17:'03  Auberge Saint-Pierre',
35:'04  Les clés croisées',37:'05  La Sirène',16:'06  Les Lutins',160:'06  Les Lutins',38:'07  Face au coude',791:'08  Artichaut',792:'08  Artichaut',14:'09  Poste',62:'10  Réception',13:'11  Vers la porte du Roy'}
def f(k,n):return Face(k,ZONES[k],ZONES[k][4:]+' • '+n)
def anneau(a,x,z,r,h,m='Fer',lar=.014,ry=None,j=0,t=tau,n=36):
    a.courbe([(x+r*cos(v),h,z+(ry or r)*sin(v))for v in np.linspace(j,t,n)],lar,m)
def ligne(a,l,d,r,m='Fer'):
    a.courbe([(x,d,y)for x,y in l],r,m)
def volute(a,x,z,w,h,d,miroir=1,m='Fer',r=.013):
    T=[]
    for i in range(45):
        t=i/44.;b=t*2.84*pi
        T.append((x+miroir*w*cos(b)*(1-t*.89),d,z+h*sin(b)*(1-t*.89)))
    a.courbe(T,r,m)
def drapeau(k,x,z,dep,w,h,titre,pt=.13):
    # La première face regarde l’axe montant, la seconde la porte.
    haut=z+h*.5+.214;A=f(k,'Potence • '+titre);d=dep+w*.5+.085
    A.rect(x-.054,x+.054,-.04,pt,haut-.50,haut+.16,'Fer')
    A.clous([x],[haut-.445,haut+.11],pt,.022,'Zinc')
    A.courbe([(x,pt-.04,haut),(x,d,haut)],.023)
    A.courbe([(x,pt-.04,haut-.43),(x,pt+.48,haut)],.013)
    A.rond(A.p(x,d-.035,haut),A.p(x,d+.074,haut),.043,'Fer',10,.009)
    for i in [-1,1]:
        q=dep+i*w*.249
        A.courbe([(x,q,haut+.021),(x,q,z+.37*h)],.008)
        A.rond(A.p(x,q-.024,haut),A.p(x,q+.024,haut),.032,'Or')
    stats['Potences forgées']+=1;A.ferme(0)
    B=f(k,'Enroulements • '+titre);B.N,B.U=B.U.copy(),B.N.copy();B.O=A.p(x,0,0)
    for i in [-1,1]:
        p=dep+i*w*.249
        volute(B,p,haut+.11,.146,.112,0,i,r=.011)
        ligne(B,[(p+i*.146,haut+.11),(p+i*.155,haut)],0,.011)
    volute(B,pt+.14,haut-.159,.148,.172,0,-1)
    B.ferme(0)
    def cre(i,t):
        b=f(k,t+' • '+titre);b.O=A.p(x,dep,z);b.U=-A.N*i;b.N=A.U*i
        return b
    return cre
def plaque(k,x,z,dep,w,h,m,txt,coul,nom,mode=0,pt=.14):
    cre=drapeau(k,x,z,dep,w,h,nom,pt)
    A=cre(1,'Plateau');q=w/2;r=h/2
    points=[(-q,r-.04),(-q+.04,r),(q-.04,r),(q,r-.04),(q,-r+.09),(.57*q,-r+.09),(0,-r-.008),(-.57*q,-r+.09),(-q,-r+.09)]
    if mode:points=[(q*cos(i*tau/48),r*sin(i*tau/48))for i in range(48)]
    A.pr(points,-.032,.032,m);A.ferme(.003)
    for i in [-1,1]:
        A=cre(i,'Lettrage sur émail '+str(i))
        p=[(x*.935,z*.946)for x,z in points];ligne(A,p+p[:1],.034,.005,'Laiton clair')
        for t,y,b,h1 in txt:A.texte(t,0,y,b,h1,.033,coul)
        A.fin()
    return cre
def plaque_arc(a,txt,x,z,rayon,deb,fin,d,m,haut,larg=None):
    # Lecture de gauche à droite, en orientant chaque lettre dans la tangente.
    for i,t in enumerate(txt):
        if t==' ':continue
        v=deb+(fin-deb)*((i+.5)/len(txt));b=len(a.v)
        c=2*rayon*sin(abs(fin-deb)/(2*len(txt)))
        a.texte(t,0,0,c*(larg or (.44 if t in 'iIlt 'else .76)),haut,d,m)
        for j in range(b,len(a.v)):
            h,b1,g=a.local(V(a.v[j]));s=1 if fin>deb else -1
            a.v[j]=tuple(a.p(x+(rayon+s*g)*cos(v)+s*h*sin(v),b1,z+(rayon+s*g)*sin(v)-s*h*cos(v)))
def bandeau(k,g,h,z,H,d,m,letters,second='Laiton clair',titre='Bandeau'):
    A=f(k,titre)
    A.rect(g,h,-.012,d,z,z+H,m)
    for y,p,w in [(z-.015,.024,.043),(z+H-.033,.026,.05),(z+H+.017,.061,.025)]:
        A.rect(g-p,h+p,d-.074,d+p,y,y+w,m)
    for y in [z+.048,z+H-.065]:A.rect(g+.04,h-.04,d,d+.006,y,y+.007,second)
    A.clous([g+.045,h-.045],[z+.088,z+H-.109],d,.011,'Or')
    A.ferme(.002)
    A=f(k,'Lettres en relief • '+titre)
    for txt,x,w,ha in letters:A.texte(txt,x,z+H*.492,w,ha,d+.002,second,t=.014)
    A.fin()
def store(k,g,h,z,d,b,pente,m,texte='',dent=False):
    A=f(k,'Store, retombée et compas')
    n=max(6,int((h-g)/.21))
    A.rect(g-.015,h+.015,d-.13,d+.053,z-.055,z+.08,'Noyer')
    A.rond(A.p(g-.029,d+b,z-pente),A.p(h+.029,d+b,z-pente),.023,'Zinc',10)
    for x in (g+.04,h-.04,(g+h)*.5):
        A.courbe([(x,d-.17,z-pente-.21),(x,d+b,z-pente),(x,d-.04,z)],.017,'Fer')
        A.rond(A.p(x-.021,d+b-.02,z-pente),A.p(x+.022,d+b-.02,z-pente),.033,'Zinc')
    for i in range(n):
        a=g+(h-g)*i/n;c=g+(h-g)*(i+1)/n
        q=z-pente
        def pt(x,t):return A.p(x,d+b*t,z-pente*t-.026*sin(t*pi))
        for j in range(6):
            A.fac([pt(a,j/6),pt(c,j/6),pt(c,(j+1)/6),pt(a,(j+1)/6)],m)
        if i%4==0:A.courbe([(a,d+b*t,z+.001-pente*t-.026*sin(pi*t))for t in np.linspace(0,1,7)],.0028,'Zinc')
        pa=[(a,q),(c,q)]+[(c-(c-a)*t/8,q-.156-(.054*sin(t*pi/8)if dent else 0))for t in range(9)]
        A.pr(pa,d+b+.011,d+b+.019,m)
    A.fin()
    if texte:
        A=f(k,'Toile peinte');A.texte(texte,(h+g)/2,z-pente-.082,min(2.3,(h-g)*.68),.09,d+b+.021,'Ivoire','Serif-Italic');A.fin()
    stats['Stores à compas']+=1
def applique(a,x,y,z,t=.16):
    a.rect(x-t*.41,x+t*.41,y-.10,y,z-.134,z+.134,'Fer')
    a.rect(x-t*.33,x+t*.33,y,y+.058,z-.094,z+.094,'Ambre')
    for i in [-1,1]:
        a.rect(x+i*t*.30-.008,x+i*t*.30+.008,y,y+.066,z-.093,z+.094,'Fer')
        a.rect(x-t*.41,x+t*.41,y,y+.073,z+i*.097-.009,z+i*.097+.009,'Fer')
    stats['Appliques']+=1
def vitre(a,x,y,d,z,t):
    a.fac([a.p(x,d,z),a.p(x,d,t),a.p(y,d,t),a.p(y,d,z)],'Verre')
def panier(a,x,d,z,r,m):
    a.tourne(a.p(x,d,z),[(r*.72,0),(r,.07),(r,.084),(r*.86,.088),(r*.79,.066)],m,14)
def feuillee(a,x,d,z,n=27,h=.28):
    for i in range(n):
        v=az(u(0,tau));q=a.p(x,d,z);L=u(.06,h);p=q+v*L*.73+Z*u(.035,h*.83)
        a.rond(q,p,.003,'Laurier',4)
        for j in range(5):
            c=p+(q-p)*j*.137;w=az(u(0,tau));b=c+w*u(.05,.103)+Z*u(-.05,.065)
            e=Z.cross(w)*u(.014,.031);mid=(b+c)*.5
            a.fac([c,mid+e,b,mid-e],choix(feuilles[:4]))
        if i%5==0:
            for t in range(5):
                y=az(t*tau/5);a.fac([p,p+az(t*tau/5-.54)*.021,p+y*.033+Z*.017,p+az(t*tau/5+.54)*.021],'Rubis' if i%2 else 'Blanc')
