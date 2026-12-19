"""Ligne d'eau entre le pavillon et l'escalier de la tour Gabriel."""
from taille import *
from atelier_fanils import pos
A=np.array([-104.351,-55.096])
B=np.array([-95.514,-68.034])
U=(B-A)/np.linalg.norm(B-A);V=np.array([U[1],-U[0]])
def plan(q):
    x,z,d=q.T
    p=A+x[:,None]*U+d[:,None]*V
    return np.c_[p,z]
def station(v):
    w=v[:,:2]-A
    return w@U,w@V
def teinte():return R.choice(['ter1','ter3','ter4','ter5','ter6','ter7','rive1','rive2'])
def profil(x,z):
    return -.852*max(0.,min(1.,1.-(x-1.32)/1.81))+.032*max(0,min(9.,13.7-z))+.059*math.sin(x*.72)
def garde(lots):
    L=np.linalg.norm(B-A)
    mur=Lot();coiffe=Lot();retour=Lot();chemin=Lot()
    def h(x):return 15.498-.0354*x
    def pla(x,z):return profil(x,z)-.031
    # Le talus est conservé à l’intérieur du massif. Une seule face de maçonnerie côté grève.
    def point(x,z,d):return (x,z,d)
    for a,b in zip([1.29,2.,3.13,5.4,7.5,9.3,11.14,13.2],[2.,3.13,5.4,7.5,9.3,11.14,13.2,L+.027]):
        q=[(a,3.77),(b,3.77),(b,h(b)-.12),(a,h(a)-.12)]
        mur.panneau(q,-1.347,pla,'mortier')
    for k in range(45):
        # Assises plus importantes au pied. Dévers vers la grève.
        def ht(x,t):
            return 3.77+(h(x)-.112-3.77)*(1.22*t-.22*t*t)
        te=teinte if k>9 else lambda:R.choice(['ter6','ter8','bas','bas','rive2','rive1'])
        for a,b in coupe(1.305,L,.455 if k>13 else .597):
            a+=.005;b-=.005
            q=[(a,ht(a,k/45)+.005),(b,ht(b,k/45)+.005),(b,ht(b,(k+1)/45)-.006),(a,ht(a,(k+1)/45)-.006)]
            r=R.uniform(-.012,.008)
            mur.panneau(q,decal(profil,-.088),decal(profil,r),te(),.007,.013)
    for a,b in coupe(1.295,L+.023,.521):
        a+=.004;b-=.004
        coiffe.panneau([(a,h(a)-.163),(b,h(b)-.163),(b,h(b)),(a,h(a))],-1.358,decal(profil,.037),rive(),.012,.005)
    # Le bandeau arrière rattrape le départ de la volée existante.
    for j,(a,b)in enumerate([(1.318,4.61),(4.61,9.98),(9.98,13.9),(13.9,L)]):
        def z(x,d):return 14.671-.034*x
        chemin.bloc(a,b,1.291,2.46,13.76,z,'mortier')
    for k in range(5):
        for a,b in coupe(1.4,L-.36,.56):
            x=1.29+.234*k
            chemin.bloc(a+.004,b-.004,x,x+.228,13.727,decal(z,R.uniform(-.015,.005)),rive(),.008,.006)
    # Raccord côté est. Le sens longitudinal change sur le retour.
    for a,b in coupe(1.3,L,.66):
        retour.panneau([(a+.004,h(a)-.77),(b-.004,h(b)-.77),(b-.004,h(b)-.155),(a+.004,h(a)-.155)],-1.37,-1.311,teinte(),.006)
    for n,o in [('Fruit et pied de la courtine',mur),('Couvrement de la courtine',coiffe),('Revers et tableaux',retour),('Chemin de ronde',chemin)]:
        lots.ajouter('Gabriel • '+n,o,plan if o!=chemin else lambda q:plan(np.c_[q[:,0],q[:,2],-q[:,1]]))
def enclos(lots):
    # Au lieu de deux murs disjoints, un soutènement à chaperon incliné.
    mur=Lot();riveaux=Lot()
    x0,x1=-24.553,-17.533
    def h(x):return 15.063+min((x-x0)/1.284,1)*1.184-.071*(x+23.13)
    def app(q):return pos(np.c_[q[:,0],17.51-q[:,2],q[:,1]])
    for a,b in [(x0,-23.147),(-23.147,x1)]:
        mur.panneau([(a,11.24),(b,11.24),(b,h(b)-.105),(a,h(a)-.105)],-.551,-.021,'mortier')
        for k in range(13):
            def hauteur(x,j):return 12.743+(h(x)-.106-12.743)*j/13
            for c,d in coupe(a,b,.424):
                c+=.004;d-=.004
                mur.panneau([(c,hauteur(c,k)+.005),(d,hauteur(d,k)+.005),(d,hauteur(d,k+1)-.004),(c,hauteur(c,k+1)-.004)],-.043,R.uniform(-.007,.008),teinte(),.007,.012)
        for c,d in coupe(a,b,.515):
            c+=.003;d-=.003
            riveaux.panneau([(c,h(c)-.138),(d,h(d)-.138),(d,h(d)),(c,h(c))],-.588,.045,rive(),.012,.009)
    for u in range(10):
        mur.bloc(x1-.04,x1+.006,13.18+u*.26,13.433+u*.26,-.547,-.005,teinte(),.006)
    lots.ajouter('Enclos • Soutènement unique',mur,app)
    lots.ajouter('Enclos • Dalles de couronnement',riveaux,app)

