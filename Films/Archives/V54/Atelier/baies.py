"""Courtine du couchant, six ouvertures, niche et retour du palier sud."""
from taille import *

def nu(z):
    return 63.816+.0695*min(11.,max(68.3-z,0.))-.017*max(60.1-z,0.)
# Centre, largeur claire, appui, naissance, montée de la tête, nature de la fermeture.
# La forme et la position relèvent du relevé. Les profils de menuiserie sont interprétés.
jours=[(-4.804,.611,73.696,74.961,.146,'croisée'),
       (-7.168,.623,73.696,74.961,.146,'croisée'),
       (-5.141,.368,70.503,71.605,.049,'grille'),
       (-7.769,.306,70.381,71.209,.035,'grille'),
       (-5.087,.203,66.048,66.866,.025,'fente'),
       (-5.086,.174,64.504,65.202,.018,'fente')]
def panneaux(mur,baies,v0,v1,z0,z1,d,profondeur=.92):
    limites=sorted(set([z0,z1]+[z for _,_,a,b,h,_ in baies for z in (a-.154,b+h+.243)]))
    for a,b in zip(limites,limites[1:]):
        reserves=sorted((x-w*.5-.19,x+w*.5+.19) for x,w,l,r,h,n in baies if l-.154<b-.001 and r+h+.243>a+.001)
        p=v0
        for x,y in reserves+[(v1,v1)]:
            assert p<x,(a,b,p,x)
            for z,Z in rythme(a,b,.226 if b<71 else .211):
                face=lambda q,w:d(w)
                mur.bloc(p,x,z,Z,decal(face,-profondeur),decal(face,-.0225),'mortier')
                for t,u in coupe(p,x,.406 if z<70.2 else .386):
                    mur.moellon(t,u,z,Z,decal(face,-.102),face,mat_parement(z),.0068)
            p=y

def cadre(appui,verre,bois,fer,d,x,w,a,b,h,n):
    r=w/2;o=r+.19;cp=x-r;cm=x+r
    facade=lambda q,z:d(z)
    def f(ec):return decal(facade,ec)
    def bloc(lot,u,v,z,Z,i,j,m,c=0.,e=0.):
        lot.bloc(u,v,z,Z,f(i),f(j),m,c,e)
    # La pierre traverse toute la feuillure.
    bloc(appui,x-o,x+o,a-.154,a,-.729,.063,'ter3',.009,.009)
    for z,Z in rythme(a,b,.298):
        for l,L in [(x-o,cp),(cm,x+o)]:
            bloc(appui,l,L,z,Z,-.675,-.024,'mortier')
            bloc(appui,l+.002,L-.002,z+.004,Z-.004,-.598,R.uniform(.009,.022),ton(),.006,.011)
    def uv(i,outer):
        t=i*pi/count
        return (x+(o if outer else r)*cos(t),b+(h+(.177 if outer else 0))*sin(t))
    count=9 if w>.45 else 5
    for k in range(count):
        # Deux polygones complémentaires par claveau ferment l'écoinçon.
        p,q=uv(k,True),uv(k+1,True)
        appui.panneau([uv(k,False),p,q,uv(k+1,False)],f(-.67),f(-.023),'mortier')
        appui.panneau([uv(k+.025,False),uv(k+.016,True),uv(k+.984,True),uv(k+.975,False)],
                      f(-.53),f(.037 if k==count//2 else .019),ton(),.005,.007)
        appui.panneau([p,q,(q[0],b+h+.243),(p[0],b+h+.243)],f(-.65),f(-.004),mat_parement(b),.003)
    def fond(lot,i,j,m,off=0):
        q=[(x-r-off,a-off),(x+r+off,a-off)]
        q.extend((x+(r+off)*cos(k*pi/12),b+(h+off)*sin(k*pi/12))for k in range(13))
        lot.panneau(q,f(i),f(j),m)
    fond(bois,-.761,-.621,'ombre',.032)
    if n=='bouché':
        fond(bois,-.496,-.454,'chene')
        for j in range(7):
            u=cp+w*j/7;l=u+w/7
            bloc(bois,u+.002,l-.002,a,b+h*sqrt(max(0.,1.-((j-3)/3.5)**2)),-.48,-.421,'chene',.003)
        for z in (a+.19,b-.17):bloc(fer,cp+.012,cm-.012,z,z+.04,-.439,-.399,'fer',.004)
        return
    if n=='fente':
        fond(verre,-.422,-.396,'ombre')
        for j in [-1,1]:bloc(fer,x+j*.038-.008,x+j*.038+.008,a,b+.009,-.18,-.161,'fer')
        return
    fond(verre,-.358,-.341,'verre')
    # Traverse, meneaux et petits bois des châssis.
    if n=='croisée':
        mid=a+(b-a+h)*.47
        for X in (cp,x,cm):bloc(bois,X-.034,X+.034,a,b+(h if X==x else .041),-.38,-.168,'peinture',.005)
        for z in (a+.026,mid,b+.022):bloc(bois,cp,cm,z-.033,z+.033,-.339,-.154,'peinture',.005)
        for j in (1,3):bloc(bois,cp+w*j/4-.01,cp+w*j/4+.01,a,b+.065,-.36,-.291,'peinture')
        for z in np.linspace(a+.12,b-.066,7):bloc(bois,cp,cm,z-.011,z+.011,-.36,-.286,'peinture')
        for k in range(count):
            p,q=uv(k,False),uv(k+1,False)
            bois.tube((*p,d(p[1])-.255),(*q,d(q[1])-.255),.027,'peinture',7)
        for X in np.linspace(cp+.068,cm-.068,4):
            fer.tube((X,a,d(a)-.122),(X,b+.083,d(b)-.122),.0085,'fer')
    else:
        for X in (cp,x,cm):bloc(bois,X-.019,X+.019,a,b+.032,-.36,-.28,'peinture',.003)
        for z in (a+.019,.5*(a+b),b-.025):bloc(bois,cp,cm,z-.021,z+.021,-.36,-.273,'peinture',.003)
        for X in np.linspace(cp+.058,cm-.058,3):
            fer.tube((X,a,d(a)-.149),(X,b+.027,d(b)-.149),.011,'fer')
        for z in np.linspace(a+.096,b-.095,5):
            fer.tube((cp,z,d(z)-.139),(cm,z,d(z)-.139),.009,'fer')

def mur_ouest(mur,appui,verre,bois,fer,table):
    for lot in (mur,appui,verre,bois,fer,table):lot.vise('ouest')
    panneaux(mur,jours,-10.82,-3.10,53.4,78.427,nu,1.275)
    for j in jours:cadre(appui,verre,bois,fer,nu,*j)
    # Bandeau en débord sous le parapet, avec rejet vers la mer.
    for z,Z,s,t in [(78.427,78.571,63.799,63.876),(78.571,78.773,63.876,63.506),(78.773,78.856,63.506,63.366)]:
        face=lambda x,h:s+(h-z)*(t-s)/(Z-z)
        table.bloc(-10.9,-2.19,z,Z,62.74,decal(face,-.029),'mortier')
        table.rang(-10.9,-2.19,z,Z,63.016,face,.606,rive)
    # La tête du jour médian est murée au-dessus du petit châssis.
    for j in range(13):
        def at(u,k):
            a=u*pi/13
            return -4.948+(.399+.139*k)*cos(a),72.53+(.395+.146*k)*sin(a)
        appui.panneau([at(j+.03,0),at(j+.018,1),at(j+.982,1),at(j+.97,0)],63.755,63.857,ton(),.005,.008)
    for z,Z in rythme(71.919,72.53,.184):
        for x in [-5.429,-4.468]:appui.moellon(x-.069,x+.069,z,Z,63.731,63.846)
    # Trois becs à rigole avec sous-face taillée en console.
    for x,deb in [(-4.32,1.07),(-6.52,1.12),(-8.62,1.02)]:
        q=table.vise('plan')
        for k in range(3):
            z=77.897+k*.133
            q.bloc(63.712,63.985+.135*k,x-.148,x+.148,z,z+.127,rive(),.009,.01)
        q.vise('nord')
        for j,(v,V) in enumerate([(x-.16,x-.086),(x-.086,x+.086),(x+.086,x+.16)]):
            h=78.537 if j!=1 else 78.414
            q.panneau([(63.57,78.267),(63.816+deb,78.196),(63.816+deb,h-.063),(63.57,h)],v,V,rive(),.006,.006)
        for j in (-1,1):
            q.vise('ouest').bloc(x+.151*j-.017,x+.151*j+.017,78.255,78.56,63.765,63.965,'fer',.003)
    # Percement de l'angle inférieur côté sud. La baie voisine déjà grillée est conservée.
    for lot in (appui,bois,verre,fer):lot.vise('sud',sud)

def retour(mur,table,appui,verre,bois,fer):
    # Le mur bas est oblique de 1,6° par rapport à la baie haute.
    def bas(x,y,z):return sud(x,y-.0275*x,z)
    for lot in (mur,table,appui,verre,bois,fer):lot.vise('sud',bas)
    j=(-.982,.727,63.357,64.611,.323,'bouché')
    panneaux(mur,[j],-5.157,.48,62.49,70.84,lambda z:-2.672,1.492)
    cadre(appui,verre,bois,fer,lambda z:-2.672,*j)
    # Table inclinée qui rejoint le rejet de la première arcade.
    table.vise('plan',bas)
    def pente(x,g):return 71.556+.091*x+.637*(g-2.54)
    table.bloc(-5.17,.45,2.687,4.18,70.83,lambda x,g:pente(x,g)-.075,'mortier')
    for x,y in coupe(-5.17,.45,.50):
        table.bloc(x+.004,y-.004,2.529,3.34,lambda t,g:pente(t,g)-.156,pente,rive(),.007,.01)
    # Embrasure réservée pour le châssis existant et ses claveaux.
    mur.vise('sud',sud)
    def panneau(a,b,z,Z):
        panneaux(mur,[],a,b,z,Z,lambda p:-2.927,1.78)
    panneau(-3.956,1.36,71.37,72.239)
    panneau(-3.956,-2.929,72.239,74.289)
    j=(-.145,.402,72.445,73.978,.204,'bouché')
    panneaux(mur,[j],-1.823,1.36,72.239,74.485,lambda z:-2.927,1.78)
    cadre(appui,verre,bois,fer,lambda z:-2.927,*j)
    panneau(-3.956,-1.823,74.289,74.485)
    panneau(-3.956,1.36,74.485,75.411)
    panneau(-2.64,1.36,75.411,76.384)
    table.vise('plan',sud)
    for x,y in coupe(-3.964,-2.63,.49):
        table.bloc(x,y-.008,2.814,4.849,75.359,lambda t,g:75.511+(g-2.81)*.165+.20*(t+3.96),rive(),.006,.008)
    for x,y in coupe(-2.74,1.48,.542):
        table.bloc(x,y-.008,2.796,4.92,76.342,lambda t,g:76.45+(g-2.79)*.068,rive(),.009,.008)
    # Appareil des deux joues, jusqu'au nu du mur en retrait.
    mur.vise('est',sud)
    for z,Z in rythme(71.245,75.421,.237):
        mur.bloc(2.928,4.884,z,Z,3.66,3.937,'mortier')
        mur.rang(2.93,4.902,z,Z,3.80,3.955)
    for z,Z in rythme(75.41,76.344,.233):
        mur.bloc(2.943,4.87,z,Z,2.506,2.619,'mortier')
        mur.rang(2.935,4.87,z,Z,2.511,2.641)
    mur.vise('sud',sud)
    panneaux(mur,[],-4.88,2.18,75.179,78.891,lambda z:-4.536,1.527)
    for x,y in coupe(-4.83,1.321,.65):
        table.vise('sud',sud)
        table.panneau([(x,77.527+.102*x),(y-.007,77.527+.102*y),(y-.007,77.79+.102*y),(x,77.79+.102*x)],-4.681,-4.228,rive(),.008,.01)
    # Le retour possède un lit rampant plein derrière le raccord du berceau.
    mur.bloc(-5.28,-3.87,70.39,75.463,-5.91,-4.762,'mortier')
    for z,Z in rythme(71.40,75.56,.228):mur.rang(-5.19,-3.91,z,Z,-4.913,-4.689)
    table.vise('plan',sud)
    table.bloc(-5.21,-3.867,4.286,5.86,71.613,71.866,'ter6',.006)
    table.bloc(-4.295,-3.844,3.04,4.96,71.289,lambda u,v:71.79+.39*(v-3.04),'rive2',.006)
    # Chaînage terminal, complètement en retrait du passage.
    for z,Z in rythme(70.35,71.414,.227):
        mur.rang(-5.11,-3.82,z,Z,-4.984,-3.337)
        mur.bloc(-5.11,-3.89,z,Z,-4.96,-3.36,'mortier')
    table.vise('plan',sud)
    table.bloc(-5.15,-3.89,3.021,5.48,71.313,lambda a,b:71.451+.215*(b-3.021), 'rive2',.006,.007)

