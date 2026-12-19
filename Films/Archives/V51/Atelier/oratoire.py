"""Oratoire au-dessus du Grand Degré. Face courte à l'ouest, face longue au sud."""
from blocs import *
# Points de l'axe du bandeau. Origine au nord, dévers vers la tourelle.
A=(-14.918,15.231); B=(-14.618,19.997); C=(-7.833,19.942)
def axe(a,b):
    dx,dd=b[0]-a[0],b[1]-a[1];l=math.hypot(dx,dd)
    def at(x,z,d):return (a[0]+(dx*x-dd*d)/l,z,a[1]+(dd*x+dx*d)/l)
    return l,at

def moulure(m,x,z,r,profil,mat):
    # Dans le plan horizontal de cet atelier, z est en deuxième position.
    m.anneaux([[(x+q*cos(i*pi/8),z+h,r-q*sin(i*pi/8)) for i in range(16)]for h,q in profil],mat)
def fût(m,x):
    moulure(m,x,80.224,.014,[(0,.151),(.089,.151),(.125,.132),(.141,.104),(.162,.102),(.183,.115),(.219,.115),(.25,.086)],rive())
    moulure(m,x,80.465,.014,[(0,.091),(.25,.087),(1.2,.079),(1.232,.091)],ton())
    moulure(m,x,81.669,.014,[(0,.096),(.042,.107),(.065,.093),(.12,.129),(.18,.135),(.197,.145)],ton())
    m.bloc(x-.143,x+.143,81.86,81.935,-.14,.167,ton(),.006,.003)
    for i in range(6):
        u,v=cos(i*pi/3),sin(i*pi/3)
        m.tube((x+.091*u,81.735,.014+.091*v),(x+.14*u,81.836,.014+.14*v),.021,ton(),6)
def trefle(m,c,r):
    # Trois lobes et deux redents. Les filets d'archivolte suivent le bord taillé.
    h=81.922
    profil=[]
    for pts in [[(-1,0),(-.99,.163),(-.69,.338),(-.47,.231)],
                [(-.47,.231),(-.612,.448),(-.291,.638),(0,.694)],
                [(0,.694),(.291,.638),(.612,.448),(.47,.231)],
                [(.47,.231),(.69,.338),(.99,.163),(1,0)]]:
        a,b,d,e=np.asarray(pts)
        for t in np.arange(8)/8:
            u=a*(1-t)**3+3*b*t*(1-t)**2+3*d*t*t*(1-t)+e*t**3
            profil.append((c+r*u[0],h+u[1]))
    profil.append((c+r,h))
    # Cœurs et redents restent d'une seule pièce pour préserver la contre-dépouille.
    m.panneau(profil+[(c+r+.066,82.69),(c+r+.07,82.727),(c-r-.07,82.727),(c-r-.066,82.69)],-.157,.144,ton())
    for x,y in zip(profil,profil[1:]):
        m.tube((x[0],x[1]+.012,.145),(y[0],y[1]+.012,.145),.021,'ter3',7)
    for s in (-1.,1.):
        def pt(t):return (c+s*(r+.018)*(1-t*t),h+.739*(1.41*t-.41*t*t),.144)
        for j in range(12):m.tube(pt(j/12),pt((j+1)/12),.024,'ter1',7)

def travees(m,col,face1,face2,n):
    l,at=axe(face1,face2)
    deb=len(m.v);dc=len(col.v)
    def bande(z,Z,profondeur,largeur,mat=ton):
        m.bloc(-.061,l+.061,z+.001,Z-.001,-.343,profondeur-.022,'mortier')
        m.rang(-.064,l+.064,z,Z,-.356,profondeur,largeur,mat,.0043)
    for j in range(4):bande(78.694+j*.248,78.694+(j+1)*.248,.173,.488)
    bande(79.68,79.826,.284,.69,rive);bande(79.82,79.939,.315,.79,rive)
    bande(79.934,80.184,.188,.552,rive);bande(80.178,80.269,.205,.632,rive)
    # Pierre de taille aux angles, soubassement plein entre les petites bases.
    e=.439 if n==4 else .402
    for i in (0,1):
        a,b=(-.117,e) if i==0 else (l-e,l+.127)
        m.bloc(a,b,80.245,82.782,-.313,.117,'mortier')
        for j in range(9):
            z=80.24+j*.278
            m.moellon(a-.009,b+.009,z,z+.278,-.333,.143,ton(),.004)
    pas=(l-2*e)/n
    for j in range(n+1):fût(col,e+pas*j)
    for j in range(n):trefle(col,e+(j+.5)*pas,pas*.5-.058)
    for j in range(1,n):
        dx=e+j*pas
        col.bloc(dx-.059,dx+.059,81.912,82.725,-.156,.14,'ter4',.002)
    for j in range(3):bande(82.716+j*.316,83.032+j*.316,.158,.712)
    bande(83.652,83.763,.188,.901)
    bande(83.757,83.965,.26,.83,rive)
    bande(83.959,84.014,.274,.944,rive)
    # Joint d'onglet. Les plans de coupe convergent sur la bissectrice de l'angle B.
    tangentes=[(np.array(q)-p)/np.linalg.norm(np.array(q)-p) for p,q in ((A,B),(B,C))]
    tang=math.tan(math.acos(np.dot(*tangentes))/2)
    for i in range(deb,len(m.v)):
        x,z,d=m.v[i]
        if n==4:
            x=x+min(1.,max(0.,1-(l-x)/1.22))*(d*tang-.064)
        else:
            x=x-min(1.,max(0.,1-x/1.22))*(d*tang-.064)
        m.v[i]=(x,z,d)
    for obj,k in ((m,deb),(col,dc)):
        obj.v[k:]=[at(*p)for p in obj.v[k:]]
    return l,at,e,pas
def oratoire(m,col,membrane,retour):
    travees(m,col,A,B,4);travees(m,col,B,C,6)
    # Massifs conservés sous l'oratoire entre la rue et la cour.
    m.bloc(-14.72,-7.798,72.483,78.776,19.62,20.011,'mortier')
    m.anneaux([[(-14.996,75.49,15.63),(-14.62,75.49,15.63),(-14.375,75.49,20.),(-14.725,75.49,20.)],
               [(-14.996,78.747,15.63),(-14.62,78.747,15.63),(-14.375,78.747,20.),(-14.725,78.747,20.)]][::-1],'mortier')
    # Dalles du plancher, plafond en retrait et deux murs de fond de la galerie.
    m.bloc(-14.62,-7.87,78.852,80.073,15.157,19.973,'mortier')
    for i in range(10):
        a=15.23+.47*i
        for x,u in coupe(-14.651,-7.854,.736):
            m.bloc(x+.003,u-.003,80.064,80.114,a+.003,a+.466,ton(),.004)
    m.bloc(-14.741,-7.958,82.934,83.44,15.13,19.915,'ter8')
    m.bloc(-14.819,-7.832,78.745,83.824,15.122,15.464,'mortier')
    m.bloc(-8.388,-7.801,78.746,83.604,15.28,19.925,'mortier')
    for i in range(21):
        z=78.775+i*.244
        m.rang(-14.748,-7.837,z,z+.244,15.401,15.483,.46)
        m.rang(-14.874,-7.827,z,z+.244,15.1,15.147,.478)
    # Les nervures et les doubleaux restent visibles au travers des baies.
    for j in range(7):
        x=-14.236+j*.998
        m.bloc(x-.083,x+.083,82.771,82.961,15.319,19.938,'ter4',.008)
    # Petit couvrement de métal, sur une pente transversale à deux eaux.
    def ztoit(x,d):return 83.543+.016*abs(d-17.55)-.014*(x+10.)
    membrane.bloc(-14.726,-7.862,83.389,83.529,15.198,19.914,'solin')
    for i in range(13):
        x=-14.665+i*.511
        for a,b in ((15.21,17.563),(17.55,19.945)):
            ring=[(x,b),(x+.512,b),(x+.512,a),(x,a)]
            membrane.anneaux([[(u,ztoit(u,v)+p,v)for u,v in ring]for p in (-.108,.01)],'zinc' if i in (2,5,8)else 'solin')
            membrane.tube((x,ztoit(x,a)+.019,a),(x,ztoit(x,b)+.019,b),.019,'zinc',6)
    for d in (15.231,19.63):membrane.bloc(-14.69,-8.07,83.498,83.694,d,d+.117,'solin',.009)
    for x in (-14.592,-8.207):membrane.bloc(x,x+.138,83.43,83.711,15.222,19.822,'solin',.013)
    # Retour vers la tourelle et larmier étroit sur la face ouest du transept.
    retour.bloc(-8.519,-8.164,78.493,83.46,11.83,15.389,'mortier')
    retour.bloc(-8.359,-6.347,79.15,83.425,15.038,16.12,'mortier')
    for j in range(17):
        z=79.179+j*.253
        retour.rang(-8.299,-6.298,z,z+.253,15.785,16.164,.486)
    for j in range(5):
        a=11.844+j*.674
        retour.bloc(-8.589,-8.071,83.38,83.67,a+.005,a+.67,rive(),.014,.013)
    for x,u in coupe(-8.331,-6.302,.636):
        retour.bloc(x+.004,u-.004,83.407,83.54,14.929,16.252,rive(),.012,.009)

