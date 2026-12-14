"""Dégager le parement nord de la Merveille, après cloitre.appliquer()."""
import bpy
import numpy as np

MUR='Contre-mur nord • banquettes, embrasures et pierres de taille'
BAS='Merveille • salle des Chevaliers'
MARQUE='msm_mer_360'


def _lire(seq,nom,taille=1,type_=np.float32):
    a=np.empty(len(seq)*taille,type_)
    seq.foreach_get(nom,a)
    return a.reshape(-1,taille) if taille>1 else a


def _mortier(mur):
    """Les 25 blocs partagent le plan des joints, mais ont des sommets disjoints."""
    me=mur.data
    liste=[p for p in me.polygons if p.center.y>11.41 and p.normal.y>.999
           and mur.material_slots[p.material_index].name=='Mortier de pose à la chaux']
    sommets={i for p in liste for i in p.vertices}
    if len(liste)!=25 or len(sommets)!=100:
        return 0
    # Retirer 53 cm côté mer. Le nu intérieur, les embrasures côté galerie,
    # les huit châssis et la charpente sont conservés.
    for i in sommets:
        me.vertices[i].co.y-=.53
    me.update()
    return len(sommets)


def _pierre(mur,scan,granit,vitre):
    """Reprendre le granite du niveau inférieur sans déformer le relief mesuré."""
    me=scan.data
    t=np.asarray(mur.matrix_world.inverted()@scan.matrix_world)
    def local(pts):
        return pts@t[:3,:3].T+t[:3,3]
    centres=local(_lire(me.polygons,'center',3))
    x,y,z=centres.T
    # Deux zones. La seconde exclut les pentes d'ardoise du pignon occidental.
    galerie=(x>=-11.61)&(x<14.38)&(y>10.86)&(y<13.10)&(z<6.49)
    retour=(x>=-18.28)&(x< -11.61)&(y>11.22)&(y<13.42)
    retour &= (z<4.21)|((x> -13.73)&(z<6.34)&(y>11.30))
    souche=((abs(x+8.045)<.89)|(abs(x-7.34)<.88))&(z>3.60)
    source=_lire(me.polygons,'material_index',type_=np.int32)
    atlas=[i for i,m in enumerate(me.materials) if m and
           m.name.startswith('Granite, ardoise et jardins')]
    choix=(galerie|retour)&(z>-.185)&~souche&np.isin(source,atlas)
    # Les jours et les deux lancettes sont en retrait du nu de la pierre.
    jours=galerie&(y<11.165)&(z>.91)&(z<1.94)
    lancettes=retour&(x> -16.1)&(x< -14.94)&(y<12.954)&(y>12.56)&(z>.68)&(z<2.72)
    verre=choix&(jours|lancettes)
    roche=choix&~verre
    if not roche.any():
        return {}
    # La projection par axe dominant garde les lits horizontaux sur les
    # contreforts. L'atlas photographique est conservé sur les autres faces.
    couche=next(c for c in me.uv_layers if c.active_render)
    uv=_lire(couche.data,'uv',2)
    xyz=local(_lire(me.vertices,'co',3))
    index=_lire(me.loops,'vertex_index',type_=np.int32)
    normales=_lire(me.polygons,'normal',3)@np.linalg.inv(t[:3,:3])
    axe=np.argmax(abs(normales),axis=1)
    nb=_lire(me.polygons,'loop_total',type_=np.int32)
    motif=tuple(granit['msm_motif_metres'])
    for j,pair in enumerate(((1,2),(0,2),(0,1))):
        cible=np.repeat(roche&(axe==j),nb)
        uv[cible]=xyz[index[cible]][:,pair]/motif
    couche.data.foreach_set('uv',uv.ravel())
    for inclure,m in [(roche,granit),(verre,vitre)]:
        if m.name not in me.materials:
            me.materials.append(m)
        source[inclure]=me.materials.find(m.name)
    me.polygons.foreach_set('material_index',source)
    me.update()
    return {'faces de granite':int(roche.sum()),'faces de verre':int(verre.sum()),
            'retour nord-ouest':int((choix&retour).sum())}


def _assise(mur,granit):
    """Fermer le dessous du retour nord-ouest, derrière le bord du relevé."""
    nom='Cloître • Mer • assise sous les six arcades'
    if nom in bpy.context.scene.objects:
        return 0
    points=[(x,y,z) for z in (-.52,.165) for x,y in
            ((-16.26,12.04),(-11.73,12.04),(-11.73,12.974),(-16.26,12.974))]
    faces=[(3,2,1,0),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)]
    me=bpy.data.meshes.new(nom)
    me.from_pydata(points,[],faces)
    me.materials.append(granit)
    uv=me.uv_layers.new(name='Lits de pierre')
    motif=granit['msm_motif_metres']
    for p in me.polygons:
        axes=((1,2),(0,2),(0,1))[int(np.argmax(abs(np.array(p.normal))))]
        for i in p.loop_indices:
            v=points[me.loops[i].vertex_index]
            uv.data[i].uv=tuple(v[j]/motif[k] for k,j in enumerate(axes))
    me.update()
    o=bpy.data.objects.new(nom,me)
    mur.users_collection[0].objects.link(o)
    o.parent=mur
    o[MARQUE]=True
    return len(me.polygons)


def appliquer():
    d=bpy.context.scene.objects
    if not all(n in d for n in ('Merveille',MUR,BAS)):
        return {}
    mur,scan,bas=d[MUR],d['Merveille'],d[BAS]
    if scan.get(MARQUE):
        return {}
    if 'Cloître • jours du nord • verre dépoli' not in mur.data.materials:
        raise ValueError('Les châssis du cloître doivent être posés avant la reprise du contre-mur.')
    bilan=_pierre(mur,scan,bas.material_slots['Village  •  Moellons de granit'].material,
                  bas.material_slots['L’atelier • vitre'].material)
    if bilan:
        bilan['sommets du contre-mur']=_mortier(mur)
        bilan['faces de raccord']=_assise(mur,bas.material_slots['Village  •  Moellons de granit'].material)
        scan[MARQUE]=True
    return bilan
