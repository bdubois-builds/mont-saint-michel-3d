"""Parements, départs des arcs et éclairage du degré. Cotes du modèle des Hôtes, en mètres."""
from appareil import Corps,mur
from tailleur import *
from matieres import fabriquer
def borne(t,g,c,z):
    for w,h,d,e,m in [(.082,.084,-.027,.035,'fer'),(.056,.042,-.036,-.021,'balise'),(.088,.021,-.083,-.025,'clou')]:
        t.extrusion(rect(c-w,z-h+(.057 if m=='clou' else 0),c+w,z+h+(.057 if m=='clou' else 0)),g,d,e,m)

def volées(b):
    seuil=b.lot('Rampants et plinthes des deux volées','01 • Degré',.003)
    fer=b.lot('Balises à grille et montures','01 • Degré',.0018)
    for x in [20.4,23.11]:
        for sg in [-1,1]:
            mp=murx(x+sg*.708,sg)
            def z(y):return (.438-y)*2.44/5.14
            # Le rampant suit les nez existants. Les profilés laissent libre la main courante.
            for y,Y in zip(progression(-4.88,-1.839,5),progression(-4.88,-1.839,5)[1:]):
                seuil.prisme([[mp(t,z(t)+h,d) for h,d in
                    [(-.12,-.04),(.136,-.04),(.163,-.027),(.163,.081),(-.12,.081)]]
                    for t in (y+.003,Y-.003)],'base')
            for y,c in [(-2.217,1),(-3.166,-1),(-4.283,1)]:
                if sg!=c:continue
                h=z(y)+.362
                borne(fer,lambda u,v,d:mp(u,v,d-.024),y,h)
                for k in (-1,1):
                    for j in (-1,1):fer.barre(mp(y+.069*k,h+.068*j,-.055),mp(y+.069*k,h+.068*j,-.046),.006,'clou',8)
                    fer.barre(mp(y-.057,h+k*.014,-.064),mp(y+.057,h+k*.014,-.064),.004,'fer',8)
            # Retombées taillées à l'arrivée sur le palier.
            for z0,z1 in zip(progression(2.4,5.39,9),progression(2.4,5.39,9)[1:]):
                seuil.extrusion(rect(-4.899,z0+.004,-4.691,z1-.004),mp,-.046,.097,'granit')
    # Joues d'assise des cinq marches visibles dans la salle.
    for x in [20.40,23.11,25.50]:
        for sg in [-1,1]:
            mp=murx(x+.754*sg,-sg)
            for j in range(1,5):
                hauteur=.174*j
                seuil.extrusion(rect(-1.382,hauteur-.174,.26-j*.367,hauteur-.009),mp,.002,.129,'base')
    # Contremarches et seuil de l'arc formant la sortie du palier.
    for k in range(3):
        seuil.bloc(19.502+.6*k,20.094+.6*k,-8.88,-8.422,2.32,2.454,'granit')
    # Piédroits du palier, avec lit saillant à la naissance.
    for sg in [-1,1]:
        mp=murx(20.4+sg*.912,sg)
        for h,H,d in [(2.432,2.569,-.073),(2.572,2.642,-.046),(4.245,4.31,-.043),(4.315,4.39,-.078)]:
            seuil.extrusion(rect(-8.916,h,-8.387,H),mp,d,.327,'arc')

def passage(b):
    # Deux arcs du master, au huitième de chaque extrémité. La première ligne
    # de naissance est orientée comme les Hôtes et la dernière comme le chevet.
    v=b.lot('Berceau biais entre les deux doubleaux','02 • Passage voûté',.0011)
    f=b.lot('Assises des piédroits et tailloirs','02 • Passage voûté',.003)
    p=b.lot('Lits bas du passage de la Merveille','02 • Passage voûté',.0021)
    a=V((19.226,-8.84));b0=V((21.574,-8.84))
    c=V((20.216397,-13.526355));d=V((22.506021,-13.152157))
    def pt(t):return a.lerp(c,t),b0.lerp(d,t)
    def dans(t,u,z):
        l,r=pt(t)
        return (*l.lerp(r,u),z)
    def arc(t,theta,h):
        l,r=pt(t)
        x=sin(theta)*(.5-.031/(r-l).length+h/(r-l).length)
        return dans(t,.5+x,4.453+(1.158+h)*cos(theta))
    # Des claveaux en rangs décalés suivent l'obliquité de la travée.
    def bande(i,j,t,T,r,R,mat,n):
        v.prisme([[arc(q,o,h) for q,h in [(t,r),(T,r),(T,R),(t,R)]] for o in progression(i,j,n)],mat)
    bande(-pi/2,pi/2,.002,.992,.054,.151,'joint',64)
    angles=pas(-pi/2,pi/2,.168,.13)
    for i,j in zip(angles,angles[1:]):
        ts=pas(.002,.995,uni(.102,.156),.23)
        for t,T in zip(ts,ts[1:]):
            bande(i+.003,j-.003,t+.0009,T-.0009,uni(.022,.039),.097,
                  'voute' if uni(0,1)>.095 else 'arc',3)
    for sg in [-1,1]:
        for t in [.12,.88]:
            l,r=pt(t);u=(r-l).normalized()*sg
            n=V((-u.y,u.x))*sg
            o=r if sg>0 else l
            def section(z,g,y):
                return [(*tuple(o+n*i+u*j),z) for i,j in [(-y,-g),(-y,.15),(y,.15),(y,-g)]]
            hs=pas(2.442,4.293,.298)
            for z,Z in zip(hs,hs[1:]):
                w=uni(.072,.086)
                f.prisme([section(k,w,.146) for k in [z+.004,Z-.004]],'granit')
            for bas,haut,w,Y in [(2.427,2.585,.144,.204),(2.59,2.663,.101,.176),
                   (4.291,4.342,.113,.166),(4.347,4.451,.152,.192)]:
                f.prisme([section(bas,w*.82,Y-.015),section(bas+.021,w,Y),section(haut-.009,w,Y),
                          section(haut,w-.005,Y-.005)],'arc')
        for i in range(9):
            p.prisme([[dans(t,.5+sg*(.5+w/2.33),z) for w,z in
                    [(-.052,2.43),(-.052,2.617),(-.038,2.647),(.061,2.647),(.061,2.43)]]
                    for t in [i/9+.0007,(i+1)/9-.0007]],'base')
def realiser(rac,rep):
    b=Corps();volées(b);passage(b);baie_est(b)
    mats=fabriquer();cols={}
    for p,nom,bev in b.liste:
        if nom not in cols:
            c=bpy.data.collections.new('HT • '+nom);rac.children.link(c);cols[nom]=c
        obj=p.finir(cols[nom],mats,rep,bev)
        print(p.nom,p.nb,len(obj.data.polygons))
    return cols


def baie_est(b):
    """Volée secondaire bornée au retour visible. Références photographiques H017, H031."""
    groupe='03 • Trois portes'
    t=b.lot('Degré oriental et son palier',groupe,.004)
    a=b.lot('Tableaux et retour du troisième degré',groupe)
    p=b.lot('Éperon de pierre et chaperon',groupe,.0036)
    g=b.lot('Petites appliques du refend',groupe,.0014)
    # Conserver les cinq premières marches. Girons et hauteurs reprennent le rythme du modèle.
    for i in range(4):
        z=.87+(i+1)*.174
        y=-1.576-.34*i
        t.prisme([[(x,y+l,z+dz) for l,dz in [(0,-.21),(0,-.053),(.013,-.024),(.01,-.007),(-.011,0),(-.343,0),(-.343,-.21)]]
                  for x in (24.763,25.025,25.465,25.987,26.242)],'granit')
    t.bloc(24.775,26.229,-2.928,-1.566,-.16,.854,'joint')
    t.bloc(24.73,27.41,-4.12,-2.916,1.386,1.566,'pave')
    # Le départ tourne hors vue. Pas de connexion supplémentaire présumée.
    for x,s,y in [(24.8,-1,-4.14),(26.2,1,-2.904),(27.39,1,-4.122)]:
        mur(a,murx(x,s),rect(y,.66,-1.797 if x<27 else -2.884,4.67),.252,.419)
    mur(a,mury(-4.096,-1),rect(24.792,1.389,27.41,4.67),.287,.431)
    mur(a,mury(-2.921,1),rect(26.193,1.54,27.412,4.67),.263,.445)
    t.bloc(24.76,27.42,-4.14,-1.8,4.564,4.711,'joint')
    # La tranche libre du refend s'affine vers la tête.
    x=24.309
    p.bloc(x-.142,x+.142,-1.39,.324,.002,4.669,'joint')
    zs=pas(.009,4.667,.293,.12)
    for j,(z,Z) in enumerate(zip(zs,zs[1:])):
        D=.208 if j<2 else .166
        ys=[-1.424,-.715,-.171,.362] if j%2 else [-1.424,-.962,-.49,.125,.362]
        for u,v in zip(ys,ys[1:]):
            p.bloc(x-D,x+D,u+.003,v-.003,z+.003,Z-.003,'arc')
    p.bloc(x-.205,x+.205,-1.39,.39,4.668,4.775,'granit')
    p.bloc(x-.187,x+.187,-1.39,.367,4.777,4.825,'arc')
    for sg in (-1,1):
        mp=murx(x+sg*.165,sg)
        g.extrusion(rect(-.48,3.559,-.305,3.814),mp,-.034,.108,'fer')
        g.extrusion(rect(-.469,3.558,-.316,3.567),mp,.012,.096,'balise')
    # Obturations des interstices arrière invisibles depuis la salle.
    t.bloc(24.681,26.35,-1.889,-1.607,3.288,4.615,'joint')

def pivoter_porte(o,M):
    """Rotation solidaire du battant, des deux ferrures et de ses anneaux autour du gond ouest."""
    bm=bmesh.new();bm.from_mesh(o.data);bm.transform(M)
    # Les deux premiers battants ont les mêmes dimensions. Échanger leurs
    # côtés d'ouverture sans miroir pour ne pas inverser le fil du bois.
    depart=[v.co.copy() for v in bm.verts]
    for x,sg in [(20.4,-1),(23.11,1)]:
        ensemble={v for v,q in zip(bm.verts,depart) if .458<(q.x-x)*sg<1.006 and -1.54<q.y<.26 and .856<q.z<3.23}
        assert len(ensemble)==808 and all(e.other_vert(v) in ensemble for v in ensemble for e in v.link_edges)
        for v in ensemble:v.co.x-=2.71*sg
    # Les composants du vantail sont disjoints de l'escalier et de ses lampes.
    sommets={v for v in bm.verts if 24.76<v.co.x<26.242 and -1.74<v.co.y<-1.31 and .85<v.co.z<3.43}
    assert len(sommets)>200 and all(e.other_vert(v) in sommets for v in sommets for e in v.link_edges)
    print('Troisième vantail',len(sommets),'sommets')
    # Son arête haute dépasse le sommet du cintre dans l'objet fermé. La ramener
    # sous l'intrados pour que la menuiserie puisse se loger dans le tableau.
    from mathutils import Matrix
    gond=V((24.866,-1.323,.887));R=Matrix.Rotation(math.radians(95),3,'Z')
    for v in sommets:
        q=v.co-V((24.816,-1.523,.887))
        q.z*=.902
        v.co=gond+R@q
    bm.transform(M.inverted());bm.normal_update();bm.to_mesh(o.data);bm.free();o.data.update()
