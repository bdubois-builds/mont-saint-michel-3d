"""Degrés du couloir transversal 8' et de la galerie 7'. Les nez sont légèrement creusés au centre."""
from appareil import *
from niveaux import *
M='01 • Sols et volées'
AP='02 • Appareils'
VOUTE='03 • Berceaux et reprises'
CH='04 • Baies et ferrures'
VIS='05 • Lampes et verrières'
def dallage(p,x,X,y,Y,z,ma='pave',long=1.21,large=.87):
    p.bloc(x-.021,X+.021,y-.021,Y+.021,z-.228,z-.016,'sable')
    a=pas(y,Y,large,.17)
    for j,(l,r) in enumerate(zip(a,a[1:])):
        u=pas(x,X,long*uni(.8,1.21),.24)
        for h,k in zip(u,u[1:]):
            p.bloc(h+.003,k-.003,l+.003,r-.003,z-.083,z+uni(-.002,.001),ma)
def degres(p,a,b,n,c,d,z,h,tourne=False):
    def m(x,y,k):return (y,x,k) if tourne else (x,y,k)
    def pierre(x,X,y,Y,k,H,mat):
        p.prisme([[m(l,r,w) for l,r in [(x,y),(X,y),(X,Y),(x,Y)]] for w in [k,H]],mat)
    for i in range(n):
        y=a+(b-a)*i/n;Y=y+(b-a)/n;k=z+i*h
        # Lits de joint placés derrière le nu du granit.
        pierre(c-.012,d+.012,y+.012,Y+.039,k-.34,k+h-.023,'sable')
        bord=(d-c)*(.61 if i%2 else .36)+c+uni(-.118,.112)
        lignes=[c,bord,d] if i%3 or tourne else [c,c+.742+uni(-.125,.125),d-.781+uni(-.095,.121),d]
        for l,r in zip(lignes,lignes[1:]):
            def section(x):
                usure=.011*(1-((x-(c+d)/2)/((d-c)/2))**2)
                return [m(x,y+u,k+w) for u,w in [(0,-.051),(.0001,h-.024-usure),(-.005,h-.016-usure),(.009,h-.003-usure),(.048,h-usure*.77),((Y-y)*.77,h-.001),(Y-y+.018,h-.0018),(Y-y+.018,-.04)]]
            p.prisme([section(x) for x in progression(l+.0028,r-.0028,5)],'marche',nuances('pave'))
def sols(b):
    p=b.lot('Paliers sud, nord et repos',M,.003)
    y=S;z=BAS
    for i,(a,u,n) in enumerate(GROUPES):
        dallage(p,O,E,y,a,z,large=1.26)
        q=b.lot(['Trois premiers degrés','Quatre marches du palier','Volée centrale','Arrivée au grand jour'][i],M,.0024)
        degres(q,a,u,n,O-.035,E+.024,z,-BAS/24)
        z+=n*(-BAS/24);y=u
    dallage(p,O,E,y,-3.29,0.)
    dallage(p,O,-3.534,-3.29,N,0.)
    q=b.lot('Douze degrés latéraux • hypothèse 8ʹ',M,.0025)
    degres(q,X0,X1,12,J-D-.025,J+D+.025,BAS,(SEUIL-BAS)/12,True)
    dallage(p,E-.009,X0,J-D,J+D,BAS)
    dallage(p,X1,6.597,J-D,J+D,SEUIL,large=.545)
    dallage(p,3.643,5.103,-25.081,J-D+.008,SEUIL,large=.19)
    p.bloc(3.637,5.151,-25.153,-24.971,SEUIL-.21,SEUIL-.003,'granit')
def plaques(p,g,x,X,z,Z,mat='granit',w=.501,h=.282,prof=.224):
    if X-x<.006 or Z-z<.005:return
    p.extrusion(rect(x,z,X,Z),g,.017,prof,'joint')
    zs=pas(z,Z,h,.15)
    for i,(l,t) in enumerate(zip(zs,zs[1:])):
        us=pas(x,X,w*uni(.87,1.15),.29)
        for a,b in zip(us,us[1:]):
            p.extrusion(rect(a+.003,l+.004,b-.003,t-.004),g,uni(-.009,.008),.047,mat,nuances('granit'))
def mortier(p,mp,poly,ma='lait',cap=.022):
    p.extrusion(poly,mp,0,cap,ma)
def feuillure(p,g,c,h,r,d,l,bord):
    for s in [-1,1]:
        plaques(p,lambda a,z,n:g(c+s*(r+n),z,a),-.028,d,bord,h,'arc',.414,.297)
    p.prisme([[g(c+(r+l0)*cos(t),h+(r+l0)*sin(t),w) for w,l0 in [(-.01,.006),(d,.006),(d,.08),(-.01,.08)]]
               for t in progression(0,pi,34)],'joint')
    claveaux(p,g,c,h,r-.008,l,-.033,d,13,'arc',pieds=bord)
def trous(p,mp,coord,dim=.126):
    for u,v in coord:
        w=dim*uni(.87,1.13)/2;h=dim*uni(.83,1.14)/2
        p.extrusion(rect(u-w,v-h,u+w,v+h),mp,-.018,.014,'creux')
        p.extrusion(rect(u-w-.016,v-h-.023,u+w+.014,v-h+.004),mp,-.035,.052,'granit')
        p.extrusion(rect(u-w-.017,v-h,u-w+.002,v+h),mp,-.029,.05,'arc')
def cotes(b):
    p=b.lot('Moellons, trous de boulin et vestige ouest',AP)
    t=b.lot('Assises et seuils des niches',AP,.0031)
    n=b.lot('Arcs du mur oriental',AP,.0022)
    f=b.lot('Enduit des reins et pierres affleurantes',VOUTE)
    for x,s in [(O,-1),(E,1)]:
        g=murx(x,s);fin=N if s<0 else -3.244
        zbas=[(S,BAS-.147)]
        for a,v,k in GROUPES:
            z=zbas[-1][1]
            zbas.extend([(a+.044,z),(v+.044,z-BAS*k/24)])
        zbas.append((fin,-.147))
        poly=Polygon(zbas+[(u,voute(u)+.056) for u in progression(fin,S,32)])
        baies=[]
        if s>0:
            # Deux arcs dans le flanc est, puis un jour étroit. La porte vers la chapelle basse reste condamnée.
            baies=[(-21.52,-1.24,.506,BAS,.358),(-17.431,-.512,.644,BAS*21/24,.064),(-11.51,.992,.425,-.982,.064)]
            poly-=cintre(J,petite(E),D,BAS-.249)
            for c,z,r,fond,L in baies:poly-=cintre(c,z,r,fond-.043)
        # Appareil réglé au bas du parement, sous un enduit ancien irrégulier.
        key=[(S,-.964),(-20.52,-.81),(-20.512,-.321),(-18.91,-.27),(-17.614,-.188),(-16.52,-.19),(-16.50,.126),(-14.84,.122),(-14.835,.45),(-12.91,.48),(-12.903,.692),(-11.,.681),(-10.984,1.019),(-9.18,1.02),(-9.16,1.238),(-7.13,1.237),(-7.11,1.494),(-4.1,1.487),(N,1.695)]
        pro=Polygon([(S-.2,-4),(N+.17,-4)]+list(reversed(key)))
        base=shp.intersection(poly,pro)
        sommet=shp.difference(poly,pro)
        # Pas de fuite de jour à la transition.
        p.extrusion(poly,g,.041,.106,'joint')
        for poly2 in composants(base):
            z0,z1,Z0,Z1=poly2.bounds
            for a1,b1 in [(-27,-19.81),(-19.81,-10.36),(-10.36,5)]:
                q=poly2.intersection(rect(a1,-4,b1,4))
                if q.is_empty:continue
                if s<0 and a1>-21:
                    champ(t,g,q,.237,.474,'granit',-.002)
                else:mur(p,g,q,.225,.429,'moellon',.003,.069,.011,.009)
        mortier(f,g,sommet,'lait',.088)
        # Zones de vieux moellons sur les reprises hautes, à fleur de chaux.
        for a,z,w,h0 in [(-24.,.514,2.13,.658),(-18.61,1.09,1.038,.74),(-16.18,.675,1.51,.55),(-12.84,1.439,.932,.383),(-6.69,1.418,2.3,.345),(-1.18,1.542,2.86,.874)]:
            q=Polygon([(a+w*uni(.61,1.08)*cos(u),z+h0*uni(.67,1.14)*sin(u)) for u in progression(0,2*pi,32)[:-1]])
            zone=sommet.intersection(q.buffer(0))
            if not zone.is_empty:mur(p,g,zone,.182,.348,'moellon',.004,.036,.013,.019)
        if s>0:
            # Retour de la petite voûte en travers de la galerie.
            feuillure(n,g,J,petite(E),D,.246,.143,BAS-.028)
            for i,(c,z,r,bord,L) in enumerate(baies):
                # Une arcade en retrait et sa dalle à chaque seuil.
                feuillure(n,g,c,z,r,L,.139,bord)
                mur(p,g,cintre(c,z,r+.011,bord-.053),.237,.431,'brut',L,.116)
                if i==1:
                    for k in range(10):
                        u=c-r+(2*r/10)*k
                        t.bloc(E+.014,E+.048,u+.003,u+2*r/10-.003,bord+.01,z+sqrt(max(0,r*r-(u-c+(r/10))**2))-.046,'bois')
                    for k in (bord+.275,z-.175):t.bloc(E+.004,E+.031,c-r,c+r,k,k+.039,'fer')
                t.bloc(E-.04,E+L+.012,c-r-.044,c+r+.044,bord-.136,bord+.024,'arc')
            trous(p,g,[(-22.25,.485),(-20.62,.711),(-18.555,1.343),(-15.106,1.293),(-12.74,1.816),(-8.319,1.768),(-5.321,1.817)],.109)
        else:
            trous(p,g,[(u,1.074+.05*sin(u*1.16)) for u in progression(-22.871,-14.312,7)]+[(-13.853+i*.55,.528+.147*i) for i in range(9)]+[(-8.416,1.853),(-6.215,1.843)],.123)
            # Mur rompu à l'ouest, comme au pied des marches sur les vues 035, 039 et 216.
            g2=murx(O+.394,-1)
            mur(p,g2,rect(-23.92,BAS-.045,-19.891,-.858),.165,.282,'moellon',t=.49,bosse=.009)
            for j in [-23.912,-19.9]:
                plaques(t,mury(j,1 if j<-22 else -1),O-.023,O+.415,BAS,-.857,'arc',.4,.292)
            for u,v in zip(progression(-23.912,-19.904,9),progression(-23.912,-19.904,9)[1:]):
                p.bloc(O-.005,O+uni(.371,.418),u,v,-.894,uni(-.856,-.786),'brut')
        if s>0:
            t.bloc(E-.029,-1.111,-3.422,N+.028,2.521,2.764,'joint')
            t.bloc(E-.012,-1.133,-3.47,-3.245,-.199,2.675,'arc')
            t.bloc(E-.014,-1.135,3.242,N+.16,-.196,2.612,'arc')
            plaques(t,murx(-1.196,1),-3.295,N-.09,2.388,2.718,'granit')
def laterale(b):
    p=b.lot('8ʹ • Retour du palier et voûte rampante',AP,.0021)
    q=b.lot('Petite galerie • moellons dans les reins',AP)
    for s in [-1,1]:
        y=J+s*D;g=mury(y,s)
        pol=Polygon([(E-.01,BAS-.12),(X0+.046,BAS-.12),(X1+.058,SEUIL-.16),(6.78,SEUIL-.16)]+[(u,petite(u)+.048) for u in progression(6.78,E-.01,26)])
        if s<0:pol-=rect(3.679,SEUIL-.194,5.093,1.67)
        mur(q,g,pol,.189,.377,'moellon',.005,.194)
    for x,s in [(3.665,-1),(5.103,1)]:plaques(p,murx(x,s),-25.101,-24.878,SEUIL,1.24,'arc',.28,.312)
    p.bloc(3.596,5.184,-25.238,-24.937,1.173,1.617,'joint')
    plaques(p,murx(6.517,1),J-D-.023,J+D+.023,SEUIL,2.11,'moellon',.373,.224)
    def couvre(g,u,v,prof,ray,co,z,n,mat):
        for a,b0 in zip(progression(u,v,n),progression(u,v,n)[1:]):
            g.prisme([[prof(x,co+cos(t)*r,z(x)+sin(t)*r) for t,r in [(i*pi/34,ray) for i in range(35)]+[(i*pi/34,ray+.126) for i in range(34,-1,-1)]] for x in [a,b0]],mat)
    couvre(q,E-.034,6.63,lambda x,y,z:(x,y,z),D+.003,J,petite,25,'voile')
    for u in [-.267,3.237,5.944]:
        for i in range(11):
            p.prisme([[(x,J+cos(t)*(D+v),petite(x)+sin(t)*(D+v)) for x,v in [(u,-.063),(u,.032),(u+.161,.032),(u+.161,-.063)]] for t in progression(i*pi/11+.003,(i+1)*pi/11-.003,4)],'granit')
def berceau(b):
    p=b.lot('Grand berceau • lait de chaux érodé',VOUTE)
    def q(y,t,r=0):
        # Très légère déformation du cintre, fixe dans l'espace.
        k=(.012*sin(4.5*y+.4)+.017*cos(8.62*t+.78*y)+.009*sin(16*t-2*y))*sin(t)
        return C+cos(t)*(R+r+k),y,voute(y)+sin(t)*(R+r+k)
    # Parement continu, sans joints lumineux le long des fuseaux.
    ny=95;nt=48
    vs=[q(y,t) for y in progression(S-.15,N+.17,ny) for t in progression(0,pi,nt)]
    fs=[(j,j+1,j+nt+2,j+nt+1) for j in (i*(nt+1)+k for i in range(ny) for k in range(nt))]
    p.piece(vs,fs,'voile',(1.,1.,1.,1.))
    # Retombées des arcs de décharge d'extrémité.
    p=b.lot('Doubleaux aux deux jours',VOUTE,.003)
    for u in (S+.683,N-.821):
        claveaux(p,mury(u),C,voute(u),R-.121,.234,-.011,.311,17,'arc')
        for s in [-1,1]:
            x=C+s*R
            p.bloc(x-.084,x+.084,u-.025,u+.364,voute(u)-.071,voute(u)+.082,'arc')

