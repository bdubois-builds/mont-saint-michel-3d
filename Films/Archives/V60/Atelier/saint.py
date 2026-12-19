"""Saint-Pierre. Un seul chemin depuis la Grande Rue, dans l’enveloppe du bourg.
Repère et ressauts mesurés dans Passage-Saint-Pierre/Etudes (V23). Le gros œuvre,
les deux volées, leurs nez V29, les vantaux ouverts et les tableaux sont conservés.
La nef et le chevet suivent les photos P362, P371, P374, P378 et P380 (V59).
Dimensions intérieures et décor interprétés.
"""
import random
import bpy
import numpy as np
from mathutils import Matrix
import eglise
from tailler import partage

# Le plan de l’église est tourné par rapport à celui de la maquette. U vers le
# chevet, V vers la rue. La nef V59 est dessinée, elle, avec +Y vers le chevet.
T = Matrix(((.99371, .112, 0, 95.112), (-.112, .99371, 0, -4.635),
            (0, 0, 1, 0), (0, 0, 0, 1)))
NEF = T @ Matrix(((0,1,0,6.46),(-1,0,0,8.93),(0,0,1,23.81),(0,0,0,1)))


def uv(u,v,z):
    return (95.112+.99371*u+.112*v,-4.635-.112*u+.99371*v,z)


def _lateral(me, xyz, lot):
    """Repérer chaque pierre ou moulure à partir de ses arêtes. Raccourcir les
    quatre travées du collatéral ensemble, sans déformer l’arc triomphal."""
    if lot not in ('02','13','18'):
        return np.zeros(len(xyz),bool)
    edges=np.empty(2*len(me.edges),np.int32)
    me.edges.foreach_get('vertices',edges)
    e=edges.reshape(-1,2)
    last=np.arange(len(xyz))
    np.maximum.at(last,e.min(1),e.max(1))
    end=np.flatnonzero(np.maximum.accumulate(last)==np.arange(len(xyz)))+1
    start=np.r_[0,end[:-1]]
    x,y,z=np.minimum.reduceat(xyz,start,axis=0).T
    X,Y,Z=np.maximum.reduceat(xyz,start,axis=0).T
    # Ne pas entraîner les caissons de la nef ni la traverse de la tribune.
    if lot=='13':
        lateral=(x>3.32)&(Z<6.25)
    elif lot=='18':
        lateral=x>3.27
    else:
        lateral=((x>3.28)&(z<6.39)) | ((x>2.8)&(X>4.4))
    return np.repeat(lateral & (Y<.001),end-start)


def _caler(xyz, lateral):
    """Les gouttereaux restent sous les versants et la croupe du bas-côté.
    Le retour ouest est décalé de 2,63 m par rapport au pignon de la nef.
    Les pans coupés orientaux reprennent le resserrement de parcours.py (V23).
    """
    x,y,z=xyz.T
    clip=lambda t: np.clip(t,0,1)
    X=x-.221*np.maximum(x-5.35,0)
    Y=np.where(y>0,y*(.868-.619*clip((x-3.31)/3.65)),y)
    # Le pignon ne commence qu’à U = -8,23. Épargner 3 cm de parement.
    Y=np.where(lateral,y*.787,Y+.91*np.maximum(-14.59-y,0))
    Z=z-np.maximum(z-4.32,0)*(.092+.157*clip((x-3.28)/2.3)+.096*clip(y/.63))
    # Les anciens murs de 11 m étaient destinés au berceau V23. Le plafond
    # plat à caissons V59 est plus bas. Arrêter les enduits au-dessus des bois.
    Z=np.where((y<.4)&(z>8.4),np.minimum(Z,7.17),Z)
    # Le versant extérieur descend à 28,68 m à V = 1,81. Le mur du bas-
    # côté doit rester sous la couverture, y compris au revers du clocher.
    Z=np.where(lateral,np.minimum(Z,4.8+.83*(7.12-X)),Z)
    Z=np.where((y>0)&(y<.4)&(z>8.4),np.minimum(Z,np.maximum(5.04,6.71-.51*np.abs(X))),Z)
    X=np.where((y<-14.5)&~lateral,np.clip(X,-4.03,3.91),X)
    return np.stack([X,Y,Z],axis=1).astype('f')


def _prisme(buf, contour, bas, haut, mat=0):
    pts,fs,ms=buf
    n=len(contour)
    if n<3:return
    j=len(pts)
    pts.extend((float(x),float(y),float(z)) for z in (bas,haut) for x,y in contour)
    fs.extend([tuple(range(j+n-1,j-1,-1)),tuple(range(j+n,j+2*n))])
    for i in range(n):
        k=(i+1)%n
        fs.append((j+i,j+k,j+n+k,j+n+i))
    ms.extend([mat]*(n+2))


def _finir(o, buf):
    p,f,m=buf
    o.data.clear_geometry()
    o.data.from_pydata(p,[],f)
    o.data.polygons.foreach_set('material_index',m)
    o.data.update()


def _dallage(sous, sol):
    """Lits de mortier et dallage à la même empreinte. La base V23 était
    rectangulaire, traversait le chevet et laissait des joints ouverts du côté
    du clocher. 6 mm de retrait nominal du joint au lieu de 4 cm."""
    base=([],[],[])
    dalles=([],[],[])
    rng=random.Random(60023)
    # Deux polygones convexes contigus dans la nef et un chevet à pans.
    secteurs=[
        ([(-3.78,-14.64),(3.64,-14.64),(3.64,-11.81),(-3.78,-11.81)],0.),
        ([(-3.78,-11.81),(6.51,-11.81),(6.51,.148),(-3.78,.148)],0.),
        ([(-3.34,.148),(6.51,.148),(6.51,1.54),(3.39,4.735),
          (1.86,5.315),(-1.86,5.315),(-3.34,3.56)],.16)]
    # Le mortier de la nef est d’un seul tenant, même derrière la tribune.
    _prisme(base,[(-3.78,-14.64),(3.64,-14.64),(3.64,-11.81),(6.51,-11.81),
                  (6.51,.148),(-3.78,.148)],-.17,-.006)
    _prisme(base,secteurs[-1][0],-.01,.154)
    for contour,h in secteurs:
        p=np.array(contour)
        limites=[]
        for u,v in zip(p,np.roll(p,-1,axis=0)):
            dx,dy=v-u
            n=np.array([dy,-dx])/np.hypot(dx,dy)
            limites.append((n,u@n-.003))
        xmin,y=p.min(0);xmax,ymax=p.max(0)
        while y<ymax-.01:
            y1=min(y+rng.uniform(.515,.712),ymax)
            if ymax-y1<.24:y1=ymax
            x=xmin
            while x<xmax-.01:
                x1=min(x+rng.uniform(.584,1.061),xmax)
                if xmax-x1<.25:x1=xmax
                q=list(np.array([(x+.003,y+.003),(x1-.003,y+.003),
                                 (x1-.003,y1-.003),(x+.003,y1-.003)]))
                for n,d in limites:
                    _,q=partage(q,n,d)
                    if not q:break
                if len(q)>=3:
                    _prisme(dalles,q,h-.067,h+rng.uniform(-.0015,.0015),
                            rng.randrange(len(sol.data.materials)))
                x=x1
            y=y1
    _finir(sous,base)
    _finir(sol,dalles)


def _seuil(o,xyz):
    # Coordonnées prises au portail. Le ressaut extérieur en place se termine
    # à V = 15,474. Le seuil de 106 mm recouvrait ce granite et le premier rang.
    # La pierre s’arrête avant le ressaut et prend la place du nez des dalles.
    x,y,z=xyz.T
    if len(x)>8:
        x[x<-6.53]=-6.433
        x[x>-3.80]=-3.785
    elif z.max()<-.03:
        z[z>-.04]=-.006
        x[x<-6.5]=-6.544
        x[x>-3.8]=-3.78
    else:
        x[:]=np.where(x<-6.57,-6.543,-6.438)
        y[:]=np.where(y<-2.11,-2.868,-1.352)
        z[z>-.03]=-.002
    return xyz


def _fermer_retour(coll, chaux):
    # Le décrochement entre le dernier arc du collatéral et le mur ouest
    # doit aussi être fermé côté tribune, sans doubler le mur longitudinal.
    m=bpy.data.meshes.new('Saint-Pierre • Retour de la tribune')
    m.materials.append(chaux)
    o=bpy.data.objects.new(m.name,m)
    coll.objects.link(o)
    buf=([],[],[])
    _prisme(buf,[(3.525,-14.61),(3.92,-14.61),(3.92,-11.58),(3.525,-11.58)],-.01,6.98)
    _finir(o,buf)
    o.matrix_world=NEF


def _rives_ouest(a,c):
    # Le percement rectangulaire V23 avait enlevé deux petits retours, entre
    # les arases de 23,74 m et de 28,62 m, au revers de la tribune. Réutiliser
    # le parement et poursuivre les coordonnées UV des deux assises existantes.
    nef=a.obj('Saint-Pierre • Nef, bas-côtés et portail')
    m=bpy.data.meshes.new('Saint-Pierre • Raccord du mur occidental')
    m.materials.append(nef.data.materials[5])
    coin=(-7.02553,4.73)
    p=[uv(*q,z) for z in (23.74,28.62)
                for q in ((-8.19,4.73),coin,(-7.03,4.66),(-7.0784,3.903))]
    m.from_pydata(p,[],[(0,1,5,4),(1,2,6,5),(2,3,7,6)])
    tex=m.uv_layers.new(name='UVMap')
    for pol in m.polygons:
        for k in pol.loop_indices:
            j=m.loops[k].vertex_index
            u=((-8.19/2.3,coin[0]/2.3) if not pol.index else
               (0.,-1.8574,-1.8269,-1.4971))[j%4]
            tex.data[k].uv=(u,p[j][2]/2.3)
    m.update()
    c.objects.link(bpy.data.objects.new(m.name,m))


def _greffe(a):
    vieux=next(c for c in a.s.collection.children_recursive
               if c.name.startswith('V23   /   Saint-Pierre et accès'))
    # Un seul jeu de bancs, de piédroits et de vantaux. Les éléments V23
    # correspondants reçoivent les accessoires du modèle V59.
    gardes=('08','11','12','13')
    anciens=[o.name for o in vieux.all_objects
             if o.type=='LIGHT' or (o.type=='MESH' and o.name[:2] not in gardes)]
    assert len(anciens)>40
    for nom in anciens:a.retirer(nom)
    # Affleurer le dos des tableaux à la maçonnerie. La face V23, prévue
    # pour une traversée intérieure seule, dépassait du rampant au nord.
    retour=a.local('11  /  Tableaux • ébrasement et arc surbaissé')
    for v in retour.data.vertices:
        x,y,z=v.co
        if y<-14.65:v.co.y=-14.65
        if x> -4.34 and x<-4.16:
            v.co.x=-4.11
        if x<-4.36 and y< -3.81:v.co.y=-3.81
        if x<-4.36 and y>-.41:v.co.y=-.41
        if y>0 and z>5.4:v.co.z=5.4
        # Garder le parement extérieur du bourg devant les joints du porche.
        if x< -6.539:v.co.x=-6.534
    retour.data.update()
    pieds=a.local('11  /  Tableaux • ébrasement et arc surbaissé.001')
    for v in pieds.data.vertices:
        if v.co.x< -6.538:v.co.x=-6.533
    pieds.data.update()
    c=bpy.data.collections.new('V60 • Saint-Pierre • Intérieur ajusté')
    a.coll.children.link(c)
    eglise.construire(a.s,c)
    sous=sol=chaux=None
    for o in list(c.objects):
        if o.type=='LIGHT':
            p=np.array([o.location],dtype='f')
            o.location=_caler(p,np.array([p[0,0]>4 and p[0,1]<0]))[0]
            o.visible_camera=o.visible_glossy=o.visible_transmission=False
            o.matrix_world=NEF @ o.matrix_basis
            continue
        nom=o.name.split('Saint-Pierre • ',1)[1]
        lot=nom[:2]
        if lot in ('08','11','12') or nom.startswith('13  /  Plinthes'):
            bpy.data.objects.remove(o,do_unlink=True)
            continue
        me=o.data
        if lot=='01':
            if len(me.vertices)==16 and me.materials[0].name.startswith('St-Pierre • Mortier'):
                sous=o
            elif len(me.vertices)>1000:
                sol=o
        if lot=='02' and chaux is None:
            chaux=next((m for m in me.materials if m.name.startswith('St-Pierre • Chaux')),None)
        xyz=np.empty((len(me.vertices),3),'f')
        me.vertices.foreach_get('co',xyz.ravel())
        if lot=='10':
            xyz=_seuil(o,xyz)
        elif o!=sous and o!=sol:
            cote=_lateral(me,xyz,lot)
            depart=xyz
            xyz=_caler(xyz,cote)
            if lot=='13':
                # Plan de référence unique pour les 50 panneaux et leurs filets.
                plat=(~cote)&(depart[:,2]>6.4)
                h=depart[plat,2]
                xyz[plat,2]=h-.092*(h-4.32)
        me.vertices.foreach_set('co',xyz.ravel())
        me.update()
        o.matrix_world=NEF
    assert sous and sol and chaux
    _dallage(sous,sol)
    _fermer_retour(c,chaux)
    _rives_ouest(a,c)
    c['État']='Croix du chœur selon P374 et P386, verrières et mobilier interprétés. Le tableau V23 est déposé.'
    c['Raccord']='Bancs, piédroits et vantaux du bourg. Dallage retaillé à la forme du chevet et du collatéral.'
    c['Éléments déposés']=len(anciens)
    return c


def construire(a):
    # V23 a percé le mur du collatéral à U = 6,18. Sa patine en relief
    # (objet distinct) fermait encore le passage vers la chapelle. Recouper
    # seulement cette bande, du nu du jambage jusqu’au dessous du linteau.
    a.couper('Moellons • Saint-Pierre • Nef, bas-côtés et portail',
             uv(6.18,3.415,26.19),(.99371,-.112),(.112,.99371),(.087,2.69,4.92))
    c=_greffe(a)
    # Degrés de la rue et du perron. Points au milieu de chaque giron. Le
    # changement de direction sur le parvis ne coupe pas l’angle des marches.
    rue=[(6.06,23.39,21.515),(6.06,22.93,21.482),(6.06,22.73,21.454),
         (6.06,22.48,21.617),(6.06,22.16,21.773),(6.06,21.85,21.925),
         (6.06,21.55,22.079),(6.06,21.26,22.232),(6.06,20.95,22.383),
         (6.06,20.65,22.540),(6.06,20.34,22.694),(6.06,20.05,22.78),
         (5.91,19.72,22.797),(5.36,19.17,22.817),(4.61,18.55,22.847),
         (4.43,18.27,22.852),(4.36,17.91,22.865)]
    rue.extend((4.35,17.565-.245*i,22.994+.161*i) for i in range(6))
    rue.extend([(4.35,16.05,23.795),(4.35,15.69,23.795),(4.35,15.53,23.808),
                (4.35,13.13,23.808),(4.36,11.35,23.81),(4.39,10.04,23.81),
                (4.49,9.48,23.81),(4.70,9.19,23.81),(5.03,9.00,23.81),
                (5.48,8.93,23.81),(5.91,8.93,23.81)])
    a.trajet('SP1',[uv(*p) for p in rue],largeur=.68)
    nef=[(-5.45,8.93,23.81),(.0,8.93,23.81),(4.5,8.93,23.81),
         (4.96,8.88,23.81),(5.26,8.72,23.81),(5.43,8.43,23.81),
         (5.51,8.1,23.81),(5.51,4.61,23.81),(5.59,4.22,23.81),
         (5.85,4.,23.81),(6.34,3.91,23.81),(6.495,3.91,23.81),
         (6.70,3.91,23.97),(7.01,3.91,23.97),(7.47,3.91,23.97)]
    a.trajet('SP2',[uv(*p) for p in nef],largeur=.62)
    # Même perspective de franchissement que les études V23, puis regard
    # sous les voussoirs en direction du maître-autel.
    a.vue('SP1','Le porche de Saint-Pierre depuis le parvis',
          uv(5.72,19.48,24.37),uv(4.48,15.04,25.39),17,.51,.005,'nacre')
    a.vue('SP2','Les vantaux ouverts sur les verrières',
          uv(4.36,15.915,25.35),uv(4.33,8.47,25.49),17,.23,.01,'nacre')
    a.vue('SP3','Du passage latéral au chœur',
          uv(4.04,12.01,25.37),uv(7.81,8.54,26.22),17,.08,.042,'nacre')
    a.vue('SP4','Les lustres sous les caissons de la nef',
          uv(-5.08,8.93,25.36),uv(7.92,8.93,27.39),23,-.03,.035,'nacre')
    return dict(seuil=uv(4.35,15.53,23.808),largeur_tableaux=1.52,
                sol_nef=23.81,sol_sanctuaire=23.97,
                anciens_retires=c['Éléments déposés'],
                etat=c['État'],raccord=c['Raccord'],
                sources=['P362','P371','P374','P378','P380','P386','R339','R341'],
                limites='Dimensions de maquette. Vitraux, lustres, décor et mobilier interprétés.')
