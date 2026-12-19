"""Trois lancettes en retrait et deux baies grillées. Le dessin du verre est interprété."""
from taille import *
# centre du jour, demi-largeur de l'embrasure, appui, naissance, flèche, type
jours=[(-41.975,.571,70.568,73.949,.809,'lancette'),
       (-39.261,.602,70.568,73.94,.82,'lancette'),
       (-36.535,.614,70.568,73.94,.86,'lancette'),
       (-32.494,.602,71.31,74.025,.758,'grande grille'),
       (-39.779,.442,65.316,66.929,.536,'jour bas')]
def reserve(j):
    x,r,a,b,h,n=j
    e=.208 if r>.5 else .198
    return x-r-e,x+r+e,a-.206,b+h+e+.056

def vitres(verre,fer,menu,x,w,a,b,h,d,genre):
    x0,x1=x-w,x+w
    derriere=decal(d,-.102)
    verre.panneau(panneau(x,w+.016,a-.02,b,h+.021),decal(d,-.158),derriere,'ombre')
    verre.panneau(panneau(x,w,a,b,h),decal(d,-.115),d,'vitra'+str(R.randrange(3)))
    for X in (x0,x1):
        fer.bloc(X-.016,X+.016,a,b+.01,decal(d,-.015),decal(d,.042),'fer',.003)
    cintre(fer,x,w-.017,b,h,.025,d,.061,lambda:'came',nb=8,debord=.019)
    if genre=='lancette':
        # Châssis vitré et plombs en losanges limités au rectangle sous la tête.
        for j in range(8):
            z=a+j*(b-a)/8
            verre.bloc(x0+.011,x1-.011,z,z+(b-a)/8,decal(d,-.044),decal(d,.004),'vitra'+str(R.choices([0,1,2],[3,4,2])[0]))
        for s in [-1,1]:
            for y in np.arange(a-w*2.,b+w*2,.25):
                u=max(-w,a-y);v=min(w,b-y)
                if v-u>.018:
                    def pos(i):return (x+s*i,y+i,d(x+s*i,y+i)+.012)
                    fer.tube(pos(u),pos(v),.0046,'came',5)
        for y in np.linspace(a,b,6):
            fer.bloc(x0,x1,y-.015,y+.015,decal(d,.005),decal(d,.039),'fer',.004)
        for y in [a+.092,a+(b-a)*.408,b-.076]:
            menu.bloc(x0,x1,y-.028,y+.028,decal(d,-.014),decal(d,.071),'chene',.006)
    else:
        for s in np.linspace(-w+.065,w-.065,7 if w>.47 else 5):
            top=b+h*max(0.,1.-(s/w)**2)**.57
            fer.tube((x+s,a,d(x+s,a)+.193),(x+s,top,d(x+s,top)+.193),.014,'fer')
        for y in np.linspace(a+.103,b-.055,max(4,round((b-a)/.29))):
            fer.bloc(x0-.012,x1+.012,y-.018,y+.018,decal(d,.16),decal(d,.208),'fer',.004)
        for y in (a+.026,a+(b-a)*.54,b-.032):
            menu.bloc(x0,x1,y-.035,y+.035,d,decal(d,.058),'chene',.005)
        for xx in (x-.034,x0,x1-.051):
            menu.bloc(xx,xx+.051,a,b,decal(d,.013),decal(d,.061),'chene',.004)
def baie(taille,biais,verre,fer,menu,j):
    x,r,a,b,h,genre=j
    L,H,A,B=reserve(j)
    e=x-r-L
    d=peau;pr=.865
    taille.bloc(L,H,A,a,decal(d,-1.032),decal(d,-.02),'mortier')
    for i,k in coupe(L,H,.54):pierre(taille,i,k,A,a,decal(d,-.78),decal(d,.047),rive(),.004)
    for u,v in ((L,x-r),(x+r,H)):
        taille.bloc(u,v,a,b,decal(d,-pr),decal(d,-.019),'mortier')
        for l,f in assises(a,b,.286):
            pierre(taille,u,v,l,f,decal(d,-pr+.015),decal(d,.007),rive())
    cintre(taille,x,r,b,h,e,d,pr,haut=B)
    if genre=='lancette':
        # Ebrasement taillé dans le mur, jusqu'à l'étroite lumière.
        w=.145
        t=decal(d,-.643)
        r0=r+.025
        for side in [-1,1]:
            for c,g in assises(a,b,.277):
                def niveau(z):
                    return [(x+side*w,z,d(x,z)-.755),(x+side*r0,z,d(x,z)-.755),
                            (x+side*r0,z,d(x,z)-.153),(x+side*w,z,t(x,z)+.061)]
                b1,b2=niveau(c),niveau(g)
                # Contours en (x,d), perpendiculaires à z.
                biais.anneaux([(p[::-1] if side>0 else p)for p in (b1,b2)],ton())
        # Voûte rayonnante, passage progressif du grand arc à la petite tête.
        def section(i):
            y,z=arc(x,r+.025,b,h+.025,i*pi/14)
            u,v=arc(x,w,b,.226,i*pi/14)
            return [(y,z,d(y,z)-.152),(y,z,d(y,z)-.755),(u,v,d(u,v)-.755),(u,v,t(u,v)+.061)]
        for i in range(14):biais.anneaux([section(i),section(i+1)],ton())
        for i in [-1,1]:
            xx=x+i*w
            biais.bloc(xx-.036,xx+.036,a,b,decal(t,-.116),decal(t,.072),rive(),.006)
        cintre(biais,x,w-.036,b,.176,.092,t,.136,nb=6,debord=.082)
        biais.bloc(x-r-.018,x+r+.018,a,a+.094,decal(d,-.791),decal(d,-.075),rive(),.012)
        vitres(verre,fer,menu,x,w-.018,a+.084,b,.2,t,genre)
    else:
        vitres(verre,fer,menu,x,r-.002,a,b,h,decal(d,-.716 if r>.5 else -.442),genre)

def elevation(fond,taille,biais,verre,fer,menu,bandeau):
    x0=-44.982;x1=-31.51
    limites=sorted(set([58.04,69.147,75.324,76.21]+[val for j in jours for val in reserve(j)[2:]]))
    for a,b in zip(limites,limites[1:]):
        if b-a<.004:continue
        r=sorted((x,X)for x,X,A,B in map(reserve,jours)if a<B-.001 and b>A+.001)
        x=x0
        for l,h in r+[(x1,x1)]:
            assert l>x,(l,x)
            mur(fond,x,l,a,b,peau,.343 if a>69 else .246,.538 if a>69 else .436,1.25,ton if a>66 else nuance_pied)
            x=h
    for j in jours:baie(taille,biais,verre,fer,menu,j)
    for z,Z,deb in [(75.33,75.417,.087),(75.417,75.548,.135),(75.548,75.652,.052)]:
        for x,X in coupe(x0,x1,.687):pierre(bandeau,x,X,z,Z,decal(peau,-.168),decal(peau,deb),rive(),.003)
    # Retour droit sous la souche existante de la V51.
    def saillie(x,z):return 19.693+.005*(x+35)-.005*(z-71.)
    mur(fond,-35.726,-33.278,70.414,76.18,saillie,.304,.56,.532)
    for u,v in coupe(-35.766,-33.242,.592):
        pierre(bandeau,u,v,75.369,75.557,decal(saillie,-.112),decal(saillie,.065),rive())
    # La descente reprend l'axe et le diamètre de l'élément déjà présent plus haut.
    fer.tube((-41.318,76.231,19.421),(-41.318,75.667,19.421),.066,'zinc',12)
    fer.tube((-41.318,75.667,19.421),(-41.318,75.421,19.651),.066,'zinc',12)
    fer.tube((-41.318,75.421,19.651),(-41.318,62.09,19.725),.065,'zinc',12)
    for z in np.arange(62.37,75.46,1.27):
        d=19.651+(75.421-z)*.074/13.33
        fer.tube((-41.318,z,d),(-41.318,z+.042,d),.08,'fer',10)
        fer.bloc(-41.347,-41.289,z,z+.031,peau(-41.3,z)-.04,d,'fer')

