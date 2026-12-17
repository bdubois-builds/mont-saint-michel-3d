"""Jardins en surplomb. Le collet de chaque plantation se rapporte à une surface livrée."""
from pierres import *
from flore import *
appuis=[]
def racine(g,ref,p,nature):
    appuis.append([g.nom,ref,nature,*p])
    return p-Z*.016
def retombe(g,p,d,n,portee,hauteur,large,nb,automne=False):
    # Une souche, des brins passant sur le chaperon et des pousses secondaires vers le jour.
    couleurs=(['Lierre','Lierre frais','Ronce','Reflet','Lierre']if not automne else
              ['Ronce','Ronce','Bronze','Cuivré','Lierre frais','Feu de vigne'])
    for j in range(nb):
        dec=large*((j+.5)/nb-.5)
        h=hauteur*u(.52,1.1)*(1-.25*abs(dec/large))
        bout=p+n*portee+d*dec+Z*u(.101,.165)
        a=p;phase=u(0,6);k1=max(3,int(portee*12));k2=max(4,int(h/.063))
        for k in range(1,k1+k2+1):
            t=k/k1 if k<=k1 else (k-k1)/k2
            if k<=k1:b=p.lerp(bout,t)+Z*(.102*sin(t*pi))+d*.042*sin(t*2*pi)
            else:b=bout-Z*h*t+n*(.021+.062*sin(phase+4*t)+.047*sin(3*t))+d*(.09*sin(phase+t*6)+t*dec*.25)
            g.axe(a,b,.0056 if k<=k1 else .0044-.002*t,'Rameau',5)
            for s in (-1,1):
                e=b.lerp(a,u(.01,.53));axe=Z if k<=k1 else n
                f=e+d*s*u(.012,.062)+axe*u(.012,.078)
                g.axe(e,f,.0018,'Rameau',4)
                taille=u(.058,.119)
                v=(d*s*u(.24,1)+n*.56+Z*u(-.21,.63) if k<=k1 else d*s*u(.24,1)+n*.27-Z*u(.34,1.04))
                lobe(g,f,v,axe,taille,pick(couleurs),k%9==0)
                if k>k1 and rng.random()<.18:
                    c=f
                    for l in range(3):
                        m=c+d*s*.045-Z*(.03+l*.022)+n*.014
                        g.axe(c,m,.0023,'Rameau',4)
                        lobe(g,m,v+d*((-1)**l)*.71,n,taille*.83,pick(couleurs))
                        c=m
            a=b
    inventaire['retombées']+=1

def bac(g,p,d,n,b,profondeur,hauteur,facade=False):
    # p est la surface du terreau. Le fond repose sur deux consoles scellées.
    l=profondeur;t=hauteur
    def traverse(v,w,h,c):
        g.bloc(p+v-d*(b/2),p+v+d*(b/2),w,h,c)
    traverse(-Z*.095,l-.028,.19,'Terre')
    traverse(-Z*(t-.028),l,.052,'Liège' if facade else 'Roche')
    for s in (-1,1):
        if facade:
            for k in range(3):traverse(n*s*l*.5-Z*(t*k/3+.012),.028,t/3-.004,'Granit brun' if k==0 else 'Liège')
            g.bloc(p+d*(s*b/2)-n*(l/2)-Z*(t/2-.027),p+d*(s*b/2)+n*(l/2)-Z*(t/2-.027),.031,t+.04,'Liège')
        else:
            taille(g,p+n*s*l*.5+Z*.045,d,b+.02,.068,t+.045,'Gris chaud')
            taille(g,p+d*s*b*.5+Z*.045,n,l+.074,.064,t+.045,'Gris doux')
        a=p+d*(s*b*.356)-Z*(t+.019)
        k=a-n*(l/2+(.182 if facade else .11));q=a+n*(l/2+.038)
        if facade:
            g.bloc(k,q,.046,.045,'Fonte')
            g.bloc(k+n*.113-Z*.287,q-n*.068,.031,.038,'Fonte')
            g.bloc(q-Z*.012,q+Z*(t+.091),.037,.028,'Fonte')
            g.boule(q+Z*(t+.081),.025,.025,.025,'Clou')
        else:
            g.bloc(k,q,.165,.124,'Gris')
            g.bloc(k-Z*.144,q-n*.144-Z*.144,.146,.173,'Roche')
    inventaire['balconnières' if facade else 'auges sur consoles']+=1

def jardiniere(g,v,index,t,l,h,nb,teinte,automne=False):
    a,d,n,L,hauts=pose(index);z=hauts[int(t*len(hauts))]
    # Les deux consoles ont la même cote et s'appuient sur une même assise.
    assert all(hauts[int((t+s*l/L*.49)*len(hauts))]==z for s in (-1,1)),index
    p=a+d*(L*t)+Z*(z-.046)+n*(.493 if index>=13 else .461)
    bac(g,p,d,n,l,.392,.259)
    point=racine(v,g.nom,p,'lierre en auge')
    retombe(v,point,d,-n,.798 if index>=13 else .77,h,l*.91,nb,automne)
    for s in (-1,1):
        q=racine(v,g.nom,p+d*(l*.317*s),'vivace en auge')
        if s>0 and teinte:hortensia(v,q,min(l*.401,.644),teinte)
        elif teinte:erigeron(v,q,.29,23)
        else:fougere(v,q,.43,9)

def pot(g,v,p,r,h,c,forme,ref):
    # Profil de poterie tourné, ourlet, pied, paroi intérieure et terre.
    appuis.append([g.nom,ref,'pied de pot',*p])
    def rang(w,t):
        return [p+az(i*tau/28)*(w*r)+Z*(h*t) for i in range(28)]
    g.tube([rang(x,z) for x,z in [(.54,0),(.61,.044),(.61,.1),(.64,.13),(.82,.52),(.893,.79),
             (.94,.822),(.94,.851),(.977,.86),(1,.978),(.981,1),(.867,1),(.85,.966),(.822,.795)]],c,False)
    g.tube([rang(.842,.732),rang(.868,.905)],'Terre')
    g.tube([rang(.699,.28),rang(.723,.304)],'Brun cuit',False)
    q=racine(v,g.nom,p+Z*(.905*h),'potée')
    if forme==0:fougere(v,q,r*2.1,14)
    if forme==1:hortensia(v,q,r*2.32,['Rose','Fleur','Framboise'])
    if forme==2:erigeron(v,q,r*1.7,27)
    if forme==3:buis(v,q,r*4.4,r*1.51,['Ombre','If','Lierre frais','Reflet'])
    inventaire['pots']+=1

def jardins(terrain):
    # Les zones piétonnes restent libres. Les auges sont adossées à la face du jardin.
    rng.seed(3391)
    g=Lot('21 • Auges et corbeaux')
    for titre,liste in [
      ('22 • Retombées du palier',[(0,.872,.959,.88,11,['Grenat','Rose','Framboise']),(1,.63,.84,1.22,8,None),(3,.51,1.38,1.69,12,None)]),
      ('23 • Jardin de la Croix',[(5,.31,2.06,1.72,21,None),(5,.738,1.68,2.1,15,['Fleur','Crème']),(6,.389,.658,1.31,7,None)]),
      ('24 • Balcon haut',[(7,.26,1.76,2.55,18,None),(7,.50,1.4,1.42,16,['Lilas','Fleur']),(7,.7,1.42,2.02,12,None)]),
      ('25 • Suspendus du verger',[(9,.185,1.81,2.44,19,['Lin','Lavande','Lilas']),(9,.414,1.11,1.77,12,None),(9,.802,2.14,2.87,23,['Crème','Fleur']),(10,.278,.693,1.65,8,None,True),(10,.5,.728,1.04,7,None)]),
      ('26 • Retours de la sente',[(17,.085,.85,1.023,9,None),(20,.625,.59,1.41,7,['Crème','Fleur']),(12,.25,.766,1.16,8,None)]),
      ('27 • Retombées des cours',[(13,.318,.546,1.57,7,None),(13,.59,.541,1.31,6,['Rose','Grenat']),(14,.48,1.04,2.24,13,None),(15,.374,.64,1.03,7,['Lin','Lilas'])])]:
        v=Lot(titre)
        for item in liste:jardiniere(g,v,*item)
        v.fin()
    g.fin()
    for n,sites in [
      ('28 • Talus de la sente',[(90.16,22.32),(89.51,23.12),(89.1,23.75),(89.42,25.38),(89.64,26.19),(88.68,27.34),(89.77,28.25),(90.13,20.04),(90.4,21.5),(89.44,19.64)]),
      ('29 • Replis du lacet',[(86.72,33.91),(86.32,35.45),(85.65,37.12),(86,38.22),(87.99,39.34),(83.18,34.74),(83.17,35.66),(82.09,36.11),(82.55,37.17),(81.88,38.43),(81.96,39.03)]),
      ('30 • Lisières de la Croix',[(71.12,56.22),(72.01,55.39),(72.66,54.21),(73.27,52.79),(73.5,51.76),(74.54,51.41),(76.6,52.77),(69.47,59.52),(70.06,58.74),(69.77,69.23),(69.23,70.67),(68.26,70.14)])]:
        v=Lot(n)
        for k,(x,y)in enumerate(sites):
            p=racine(v,sol,terrain(x,y),'pied de talus')
            if k%4==0:buis(v,p,u(.77,1.36),u(.35,.66),['Ombre','Buis','Lierre frais','Reflet','Ronce'])
            elif k%4==3:hortensia(v,p,u(.61,.93),['Crème','Fleur','Nacre']if k==3 else None)
            else:fougere(v,p,u(.6,.93),12)
            for j in range(6):
                t=az(j*2.4)*u(.14,.55);p=racine(v,sol,terrain(x+t.x,y+t.y),'ourlet de végétation')
                if j%3==0:erigeron(v,p,u(.16,.34),11)
                else:fougere(v,p,u(.18,.47),6)
        v.fin()

def palier():
    # Nu extérieur mesuré sur les sommets de la plateforme polygonale. Le lit suit la courbe
    # à distance constante, avec un léger débord sur le fruit du mur existant.
    g=Lot('36 • Corbeille cintrée du palier')
    v=Lot('37 • Sortie du palier')
    centre=V((63.15,68.91,39.184))
    def pt(i,r,h):return centre+az(i*1.395-1.448)*r+Z*h
    def arc(a,b,r0,r1,z0,z1,c,k=4):
        g.tube([[pt(t,r1,z0),pt(t,r0,z0),pt(t,r0,z1),pt(t,r1,z1)]for t in np.linspace(a,b,k+1)],c)
    arc(0,1,1.32,1.908,-.183,.342,'Mortier',21)
    arc(0,1,1.433,1.806,.336,.48,'Terre',21)
    for j in range(3):
        coupes=part(1,.104)
        for a,b in zip(coupes,coupes[1:]):
            arc(a+.002,b-.002,1.805,1.946+u(-.008,.01),j*.14+.002,(j+1)*.14-.004,pick(roches))
            arc(a+.002,b-.002,1.26,1.443,j*.14+.002,(j+1)*.14-.004,pick(roches))
    for a,b in zip(np.arange(7)/7,np.arange(1,8)/7):
        for r in (1.356,1.89):
            arc(a+.0018,b-.0018,r-.106,r+.106,.413,.542,'Grège')
    for s in [0,1]:
        a=pt(s,1.266,.256);b=pt(s,1.954,.256)
        g.bloc(a,b,.163,.565,'Gris doux')
    for i in range(11):
        t=(i+1)/12;n=az(t*1.395-1.448)
        p=racine(v,g.nom,pt(t,1.62,.48),'massif du palier')
        if i in (2,6,9):retombe(v,p,Z.cross(n),n,.483,[.867,1.13,.694][[2,6,9].index(i)],.587,8)
        elif i in (1,7):hortensia(v,p,.48,['Rose','Crème','Framboise'])
        elif i in (0,5):buis(v,p,.46,.274,['Buis','If','Lierre frais','Ronce'])
        elif i in (3,4):erigeron(v,p,.31,20)
        else:fougere(v,p,.43,8)
    g.fin();v.fin()

def couronne(terrain):
    # Débouché suivant les vues de marche t134 et t135f.
    rng.seed(3353)
    for i in (21,22,23):
        mur(Lot('%02d • '%(i+17)+lignes[i][1]),i,terrain)
    g=Lot('41 • Bordure et têtes du dernier palier')
    for i,t,w in [(21,1,.55),(21,0,.66),(22,0,.54),(22,1,.64),(23,1,.59)]:
        a,d,n,L,h=pose(i);p=a+d*t*L
        pilier(g,p,d,h[-1 if t else 0],37.16,w)
    a,d,n,L,h=pose(23)
    # La plate-bande repose sur le noyau du soutènement, à l'intérieur du retour.
    p=a+d*1.03+n*.582+Z*39.335
    g.bloc(p-d*.842-Z*1.25,p+d*.842-Z*1.25,.818,2.389,'Roche')
    g.bloc(p-d*.858-Z*.087,p+d*.858-Z*.087,.803,.174,'Terre')
    for j in (-1,1):
        taille(g,p+d*(j*.825)+Z*.089,n,.843,.114,.254,'Gris doux')
    for k in range(3):
        taille(g,p+d*(k-1)*.536+n*.403+Z*.074,d,.53,.135,.243,'Gris')
    # Petite plaque sombre fixée sur la face extérieure, sans inscription inventée.
    t=a+d*.583-n*.267+Z*39.303
    for l,b,c,r in [(.399,.174,'Plomb',0),(.365,.139,'Fonte',.009)]:
        g.bloc(t-d*l*.5-n*r,t+d*l*.5-n*r,.051,b,c)
    for s in [-1,1]:
        for j in [-1,1]:g.boule(t+d*(.15*s)+Z*(.046*j)-n*.034,.008,.008,.008,'Clou')
    g.fin()
    v=Lot('42 • Rosettes et hampes du palier')
    for k,delta in enumerate([-.584,-.19,.17,.547]):
        pied=racine(v,g.nom,p+d*delta,'rosette en pleine terre')
        for j in range(39):
            r=az(j*2.399+k*.85)
            h=u(.57,.98)*(1 if k in [0,2]else .62)
            a1=u(.36,1.42);coords=[]
            for i in range(8):
                t=i/7
                b=pied+h*(Z*(t*cos(a1*.413)-t*t*.225*a1)+r*(.18*t+.38*a1*t*t))
                l=u(.019,.031)*(1-t**2.6)+.0006
                u1=Z.cross(r)
                coords.extend([b-u1*l,b+r*.012*sin(pi*t),b+u1*l])
            v.ajout(coords,[(3*i+j1,3*i+j1+1,3*i+j1+4,3*i+j1+3) for i in range(7)for j1 in (0,1)],pick(['If','If','Lierre','Lierre frais','Sauge','Reflet']))
        inventaire['rosettes du palier']+=1
        if k not in [0,3]:continue
        z=u(.9,1.34);a2=pied+Z*z+d*.09
        v.axe(pied,a2,.007,'Rameau',6,.003)
        for j in range(18):
            r=az(j*2.4);t=a2-Z*(.025*j);q=t+r*u(.031,.063)
            v.axe(t,q,.0021,'Rameau',5)
            fleuron(v,q,r+Z*.413,u(.026,.043),pick(['Grenat','Rose','Framboise']),6)
    for j in [-1,1]:
        q=racine(v,g.nom,p+d*(.49*j)-n*.22,'pied du massif')
        erigeron(v,q,.32,23)
    v.fin()
