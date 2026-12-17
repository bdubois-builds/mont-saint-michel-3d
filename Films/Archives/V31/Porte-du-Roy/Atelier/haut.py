"""Trois hôtelleries. Les signes sont dessinés en relief, sur deux faces, d’après les relevés."""
from ornements import *
def vieille():
    plaque(34,4.66,19.73,.77,.713,1.06,'Bordeaux',[('LA',.339,.208,.107),('VIEILLE',.161,.498,.114),('AUBERGE',-.028,.575,.106),('Hôtel',-.218,.33,.079),('Restaurant',-.335,.436,.064)],'Ivoire','Écu rouge R069',pt=.35)
    a=f(34,'Câble et flambeaux')
    for x in (2.79,6.92,11.42):
        a.bloc(a.p(x,.04,20.24),a.p(x,.608,20.24),.016,.02,'Fer')
        a.courbe([(x,.552,20.24),(x,.552,20.13)],.024)
        a.tourne(a.p(x,.552,20.14),[(.102,-.073),(.103,-.05),(.036,.005)],'Émeraude')
        a.tourne(a.p(x,.552,20.14),[(.034,-.086),(.052,-.065)],'Opale')
    a.fin()
    for x in (2.97,9.75):
        a=f(34,'Jardinière de fenêtre '+str(x));z=20.77
        a.rect(x-.48,x+.48,.105,.424,z,z+.179,'Tavelé')
        a.rect(x-.50,x+.50,.1,.44,z+.166,z+.208,'Chêne')
        for q in (-.374,0,.374):a.rect(x+q-.018,x+q+.018,.12,.453,z-.058,z+.17,'Fer')
        for j in range(8):feuillee(a,x-.394+.111*j,.319,z+.191,17,.23)
        a.fin()
def mouton():
    # R214, arcs imbriqués et porte à petits bois. L'allège compense le fruit du pavé.
    a=f(18,'Parement et arcs à claveaux');sign=f(18,'Boutique • archivolte peinte')
    for j,(x,z,w) in enumerate([(1.40,12.036,.844),(3.635,12.112,.868),(5.997,12.606,.798)]):
        a.rect(x-w-.24,x+w+.24,-.012,.146,z-.96,z+2.905,'Gris chaud')
        a.rect(x-w,x+w,.139,.167,z-.04,z+1.59,'Ombre')
        a.disc(x,z+1.59,.145,.167,w,'Ombre',42)
        for i in [-1,1]:
            p=x+i*(w+.111)
            for l in range(7):
                a.rect(p-.108,p+.108,.12,.272,z-.85+l*.349,z-.506+l*.349,choix(['Gris','Gris clair','Gris chaud','Veine']))
            a.rect(p-.135,p+.135,.126,.304,z+1.524,z+1.635,'Gris clair')
            a.rect(p-.139,p+.139,.131,.32,z+1.518,z+1.57,'Veine')
            a.rond(a.p(p-i*.078,.26,z-.51),a.p(p-i*.078,.26,z+1.52),.033,'Gris chaud',9)
        for i in range(15):
            v=i*pi/15+.003;f1=v+pi/15-.006
            pts=[(x+r*cos(b),z+1.59+r*sin(b))for r,b in [(w,v),(w,f1),(w+.226,f1),(w+.226,v)]]
            a.pr(pts,.106,u(.265,.281),choix(['Gris clair','Gris chaud','Veine','Quartz']))
        anneau(a,x,z+1.59,w+.024,.276,'Gris chaud',.031,j=0,t=pi,n=38)
        anneau(a,x,z+1.59,w+.105,.266,'Gris clair',.019,j=0,t=pi,n=38)
        seuil=z-.04
        a.rect(x-w,x+w,-.012,.361,seuil-.56,seuil+.012,'Veine')
        if j==0:
            a.rect(x-w,x+w,.088,.474,seuil-.62,seuil-.148,'Gris chaud')
            a.rect(x-w,x+w,.048,.604,seuil-.65,seuil-.30,'Gris')
        if j==1:
            for i in range(29):
                b=.19+i*(pi-.38)/29;e=.19+(i+1)*(pi-.38)/29
                sign.pr([(x+r*cos(k),z+1.59+r*sin(k))for r,k in [(w+.125,b),(w+.125,e),(w+.333,e),(w+.333,b)]],.262,.307,'Noyer')
            plaque_arc(sign,'Boutique du Mouton Blanc',x,z+1.59,w+.229,.237,pi-.237,.31,'Ivoire',.103)
        # Tympan, traverses et petits-bois
        anneau(a,x,z+1.59,w-.059,.198,'Chêne',.056,j=0,t=pi,n=38)
        a.rect(x-w,x+w,.165,.236,z+1.61,z+1.71,'Chêne')
        for i in range(-3,4):
            y=i*w/4;H=sqrt((w-.071)**2-y*y)
            a.rect(x+y-.019,x+y+.019,.173,.222,z+1.65,z+1.59+H,'Chêne')
        for i in (-1,1):
            p=x+i*w*.5;g=p-w*.495;h=p+w*.495
            a.rect(g,h,.161,.19,z,z+.84,'Noyer')
            a.cadre(g,h,.17,.237,z,z+1.68,.078,'Chêne')
            a.rect(g,h,.186,.24,z+.722,z+.834,'Chêne')
            a.cadre(g+.092,h-.092,.19,.213,z+.165,z+.647,.032,'Chêne')
            a.rect(g+.14,h-.14,.188,.212,z+.214,z+.606,'Chêne')
            for y in [1.084,1.352]:a.rect(g,h,.196,.22,z+y-.012,z+y+.012,'Chêne')
            for y in [p-.114,p+.114]:a.rect(y-.011,y+.011,.193,.216,z+.81,z+1.62,'Chêne')
            for k in range(4):
                q=g+.155+k*.174
                a.rect(q,q+.12,.168,.184,z+.85,z+u(1.05,1.26),choix(['Jade','Bronze','Or','Opale','Tavelé']))
            vitre(a,g,h,.192,z+.805,z+1.59)
            if j==1:
                a.disc(x+i*.098,z+.785,.235,.26,.045,'Or')
                a.rond(a.p(x+i*.098,.256,z+.785),a.p(x+i*.222,.268,z+.785),.016,'Or')
        if j!=1:applique(a,x,.278,z+1.67)
    # Conserver l’archivolte, y compris son inscription, sous la dernière rangée d’essentes.
    for bloc in a,sign:
        for i,p in enumerate(bloc.v):
            x1,d1,h=bloc.local(V(p))
            ht=13.175 if x1<4.8 else 13.525
            if h>ht:bloc.v[i]=tuple(bloc.p(x1,d1,ht+(h-ht)*.728))
    a.ferme(.002);sign.fin()
    cre=drapeau(18,4.693,15.207,.873,.817,.823,'Mouton ajouré R209',.454)
    a=cre(1,'Couronne ajourée');anneau(a,0,0,.431,0,'Fer',.022);anneau(a,0,0,.316,0,'Fer',.016)
    for j in range(48):
        a.pr([(r*cos(v*tau/48),r*sin(v*tau/48)) for r,v in [(.316,j),(.431,j),(.431,j+1),(.316,j+1)]],-.008,.008,'Fer')
    for i in [-1,1]:
        for j in [-1,1]:volute(a,.166*i,.153*j,.07,.093*j,0,i,r=.009)
    a.fin()
    for i in [-1,1]:
        a=cre(i,'Le Mouton Blanc • '+str(i))
        plaque_arc(a,'AU MOUTON BLANC',0,0,.373,-.19,pi+.19,.009,'Laiton clair',.083)
        plaque_arc(a,'RESTAURANT',0,0,.372,-.347,-pi+.347,.009,'Laiton clair',.07)
        # Silhouette du mouton couché et museau en relief.
        a.disc(.034,-.028,-.021,.024,.21,'Ivoire',30,.116)
        for j in range(13):
            t=j*pi/12;a.disc(.04+.16*cos(t),-.019+.08*sin(t),.016,.027,.043,'Ivoire',12)
        a.disc(-.099,.052,.02,.031,.072,'Ivoire',20,.084)
        a.disc(-.133,.064,.029,.036,.064,'Porcelaine',21,.047)
        a.disc(-.102,.08,.036,.039,.008,'Noir',10)
        a.disc(-.052,.093,.032,.038,.04,'Galet',12,.011)
        a.trait(-.106,-.097,-.217,-.115,.017,.032,.025,'Ivoire');a.fin()
    stats['Arcades en plein cintre']=3
def auberge():
    bandeau(17,.407,7.599,10.771,.488,.289,'Avoine',[('AUBERGE SAINT PIERRE',4,5.96,.249)],'Noyer','R083 • lettres découpées')
    cre=drapeau(17,1.065,11.45,.854,.592,.776,'Écu de l’auberge',.334)
    a=cre(1,'Écu de chêne');a.pr([(-.299,.373),(.299,.373),(.299,-.221),(0,-.409),(-.299,-.221)],-.036,.036,'Noyer');a.fin()
    for i in [-1,1]:
        a=cre(i,'Armoiries '+str(i))
        a.pr([(-.28,.358),(.28,.358),(.28,-.206),(0,-.39),(-.28,-.206)],.036,.041,'Avoine')
        for j in (-1,1):
            for l in (-1,1):
                a.rect(min(0,.272*j),max(0,.272*j),.042,.047,.028+min(0,.20*l),.028+max(0,.20*l),'Azur' if l*j>0 else 'Marine')
        a.texte('HÔTEL',0,.289,.382,.078,.043,'Lettre')
        a.texte('St Pierre',0,-.241,.365,.067,.043,'Lettre')
        clefs(a,.0,.02,.044,.83);a.fin()
    a=f(17,'Claies et lanternons');b=f(17,'Lierre de la lisse')
    for x in [2.32,4.85,6.77]:
        a.courbe([(x,.062,11.298),(x,.625,11.298),(x,.625,10.67)],.012)
        a.tourne(a.p(x,.625,10.575),[(.026,-.079),(.064,-.046),(.068,.01),(.045,.062),(.018,.096)],'Opale')
        for j in range(6):anneau(a,x,10.575,.071,.625,'Bronze',.004,ry=.078,j=j*pi/3,t=(j+1)*pi/3,n=6)
    for x in np.linspace(.62,7.39,70):feuillee(b,float(x),.262,11.274,4,.115)
    a.fin();b.fin()
def clefs(a,x,z,d,e=1):
    for i in (-1,1):
        anneau(a,x+i*.136*e,z+.134*e,.055*e,d+.016,'Laiton clair',.014*e,n=18)
        a.trait(x+i*.106*e,z+.099*e,x-i*.167*e,z-.162*e,d+.008,d+.029,.031*e,'Laiton clair')
        for j in range(2):
            p=(.101+j*.036)*e
            a.trait(x-i*p,z-p,x-i*(p+.044*e),z-p+.044*e,d+.008,d+.027,.024*e,'Laiton clair')
