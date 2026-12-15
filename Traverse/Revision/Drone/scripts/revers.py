"""Revers du réfectoire, après refectoire.appliquer(). Vue de contrôle 18-sud."""
import bpy
import numpy as np
from cloitre_ext import Ouvrage
from refectoire import FACE, MASQUE, SUD


MARQUE = 'msm_revers_pierre_drone'


def _lire(seq, key, n=1, dtype='f4'):
    a = np.empty((len(seq),n), dtype)
    seq.foreach_get(key,a.ravel())
    return a if n>1 else a.ravel()


def _local(o, mur):
    t = np.array(mur.matrix_world.inverted() @ o.matrix_world)
    p = _lire(o.data.polygons,'center',3)
    return (p @ t[:3,:3].T + t[:3,3]).T, t


def _deplier(o, t, choix, creer=False):
    """Projection métrique de chaque face sélectionnée dans le repère de la salle."""
    me = o.data
    pts = _lire(me.vertices,'co',3) @ t[:3,:3].T + t[:3,3]
    normales = _lire(me.polygons,'normal',3) @ np.linalg.inv(t[:3,:3])
    axes = np.argmax(abs(normales), axis=1)
    index = _lire(me.loops,'vertex_index',dtype='i4')
    longueurs = _lire(me.polygons,'loop_total',dtype='i4')
    if not me.uv_layers and creer:
        me.uv_layers.new(name='Assises côté chevet', do_init=False)
    layer = next(l for l in me.uv_layers if l.active_render)
    uv = _lire(layer.data,'uv',2)
    mi = _lire(me.polygons,'material_index',dtype='i4')
    for select,mat in choix:
        if mat.name not in me.materials:
            me.materials.append(mat)
        mi[select] = me.materials.find(mat.name)
        for axe,paire in enumerate(((1,2),(0,2),(0,1))):
            vis = np.repeat(select & (axes==axe),longueurs)
            uv[vis] = pts[index[vis]][:,paire] / tuple(mat['msm_motif_metres'])
    layer.data.foreach_set('uv',uv.ravel())
    me.polygons.foreach_set('material_index',mi)
    me.update()


def _souche(scan, mur, mats):
    # La jupe de la couverture, les dégorgeoirs et la souche centrale relèvent
    # du scan. Exclure les pans d'ardoise et l'extrémité vers la tourelle.
    me = scan.data
    (x,y,z),t = _local(scan,mur)
    mi = _lire(me.polygons,'material_index',dtype='i4')
    atlas = [i for i,m in enumerate(me.materials) if m and
             m.name.startswith('Granite, ardoise et jardins')]
    visible = np.isin(mi,atlas) & ~_lire(me.attributes[MASQUE].data,'value',dtype='?')
    fut = visible & (x>33.005)&(x<34.475)&(y> -3.96)&(y< -2.25)&(z>1.86)&(z<13.65)
    larmier = (visible & ~fut & (x>21.49)&(x<50.98)&(y> -4.07)&(y< -2.68)
               & (z>5.485)&(z<7.82))
    _deplier(scan,t,((larmier,mats['mur']),(fut,mats['pierre'])))
    return {'faces de la souche':int(fut.sum()), 'faces sous la rive':int(larmier.sum())}


def _parement(mur,mats):
    # Les trumeaux sont de grands fonds de mortier plan. Les piédroits sont
    # repris jusqu'à la feuillure, sans atteindre les tableaux intérieurs.
    me = mur.data
    (x,y,z),t = _local(mur,mur)
    mi = _lire(me.polygons,'material_index',dtype='i4')
    mortier = me.materials.find('Mortier de pose à la chaux')
    granit = me.materials.find('Granit roux • lumière des embrasures')
    appareillage = me.materials.find('Parement clair du réfectoire')
    limite = (x>21.49)&(x<51.18)&(y< -3.068)&(z>.95)&(z<6.55)
    front = limite & (mi==mortier)
    tableaux = limite & np.isin(mi,[granit,appareillage])
    n = _lire(me.polygons,'normal',3)
    faces = np.flatnonzero(front & (n[:,1]<-.999)&(y< -3.216)&(abs(z-3.554)<.004))
    if len(faces)!=27:
        raise ValueError('La disposition des trumeaux du mur sud a changé')
    _deplier(mur,t,((front,mats['mur']),(tableaux,mats['pierre'])),creer=True)

    g = Ouvrage(mats)
    v = _lire(me.vertices,'co',3)
    for i in faces:
        q = v[list(me.polygons[int(i)].vertices)]
        a,prof,b = q.min(0)
        c,_,h = q.max(0)
        # Le petit ressaut matérialise les joints en éclairage rasant. Les
        # blocs s'arrêtent avant l'arête des jambages et le nu des vitres.
        for j in range(14):
            bas = b+j*(h-b)/14
            retrait = .014+.002*((int(i)+3*j)%5)
            g.bloc(a+.006,c-.006,prof-retrait,prof+.024,
                   bas+.005,bas+(h-b)/14-.005)
    # Le bandeau inférieur forme un appui sur les trumeaux. Le second suit
    # le léger biais de l'arase du relevé, environ dix centimètres sur 29 m.
    for j in range(43):
        a = 21.58+j*.682
        g.bloc(a,a+.676,-3.279,-2.804,6.385,6.527)
        y = -2.917-.085*j/42
        g.bloc(a,a+.676,y-.063,y+.187,7.431,7.545)
    nb = g.creer('Réfectoire • lits des trumeaux et corniche sud',
                 mur.matrix_world.copy(),mur.users_collection[0])
    return {'trumeaux':len(faces),'faces neuves':nb,
            'mortier habillé':int(front.sum()), 'tableaux repris':int(tableaux.sum())}


def appliquer():
    objs = bpy.context.scene.objects
    mur,scan = objs[SUD],objs['Merveille']
    if mur.get(MARQUE):
        return {}
    if MASQUE not in scan.data.attributes:
        raise ValueError('Dégager le revers avec refectoire.appliquer() en premier')
    base = objs[FACE].data.materials
    mats = {'mur':base['Village  •  Moellons de granit'],
            'pierre':base['Village  •  Pierre taillée']}
    bilan = _parement(mur,mats)
    bilan.update(_souche(scan,mur,mats))
    mur[MARQUE] = True
    return bilan
