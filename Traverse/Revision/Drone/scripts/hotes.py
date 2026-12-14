"""Salle des Hôtes, relecture des photographies de contrôle 052 et 053."""
import random
import bpy
from mathutils import Vector


ATRES = 'Âtres jumelés, hottes et plates-bandes'
SUD = 'Les trois portes du mur sud'
MARQUE = 'msm_hotes_052_053'


def _hottes(atres):
    """Maçonnerie continue des deux foyers, sur la pente des hottes existantes."""
    pts, faces, indices, patine = [], [], [], []
    tirage = random.Random(52053)

    def bloc(avant, arriere, mat, teinte):
        # Ordre du contour vu depuis la salle (+X).
        i = len(pts)
        pts.extend(avant + arriere)
        patine.extend([teinte] * 8)
        faces.extend(((i,i+1,i+2,i+3), (i+7,i+6,i+5,i+4)))
        for j in range(4):
            a,b = i+j, i+(j+1)%4
            faces.append((b,a,a+4,b+4))
        indices.extend([mat]*6)

    def pente(z):
        return (z-2.608)/(7.992-2.608)

    def cote(z):
        return .373+1.337*pente(z)

    def nu(z):
        return 18.108-.856*pente(z)

    # Remplissage du V, entre les deux noyaux existants. La sortie des deux
    # foyers et la retombée des nervures sur le massif restent distinctes.
    profil = [(3.47+s*(cote(z)+.015),z) for s,z in
              ((-1,2.61),(1,2.61),(1,7.98),(-1,7.98))]
    bloc([(nu(z)+.003,y,z) for y,z in profil],
         [(17.094,y,z) for y,z in profil], 0, .45)
    # Lit de pose commun légèrement avancé. Les écarts au nu de l'ancienne
    # pierre restent inférieurs à 4 cm.
    def point(z,t,d):
        largeur = 9.68-2*cote(z)
        return nu(z)+d, 3.47+(t-.5)*largeur, z
    carre = [(2.608,0),(2.608,1),(7.989,1),(7.989,0)]
    bloc([point(z,t,.021) for z,t in carre],
         [point(z,t,-.034) for z,t in carre],0,.42)

    def rangee(z0,z1):
        largeur = 9.68-2*cote(z0)
        position = .0
        while position < .9999:
            fin = min(1.,position+tirage.uniform(.433,.832)/largeur)
            if 1-fin < .30/largeur:
                fin = 1.
            haut = tirage.uniform(.035,.043)
            t0,t1 = position+.007/largeur,fin-.007/largeur
            carres = [(z0+.006,t0),(z0+.006,t1),(z1-.006,t1),(z1-.006,t0)]
            bloc([point(z,t,haut) for z,t in carres],
                 [point(z,t,.013) for z,t in carres],1,tirage.uniform(.24,.84))
            position = fin

    for i in range(17):
        rangee(2.61+5.373*i/17,2.61+5.373*(i+1)/17)

    nom = 'Salle des Hôtes • assises communes au-dessus des foyers'
    me = bpy.data.meshes.new(nom)
    me.from_pydata(pts,[],faces)
    # Ces matériaux du chantier initial sont procéduraux, en unités locales.
    for k in ('Joints • chaux et sable','Pierre blonde • grain fin'):
        me.materials.append(atres.data.materials[k])
    me.polygons.foreach_set('material_index',indices)
    me.attributes.new('Patine','FLOAT','POINT').data.foreach_set('value',patine)
    me.update()
    ob = bpy.data.objects.new(nom,me)
    atres.users_collection[0].objects.link(ob)
    ob.matrix_world = atres.matrix_world
    ob[MARQUE] = True
    return len(pts)//8-2


def _verriere(mur):
    """Avancer les deux panneaux de verre avec leurs plombs et leurs sources."""
    me = mur.data
    verre = me.materials.find('Vitrail émeraude')
    fer = me.materials.find('Fer patiné')
    if min(verre,fer)<0:
        raise ValueError('Matériaux d’origine de la salle des Hôtes introuvables')
    selection = {v for p in me.polygons if p.material_index in (verre,fer)
                 and 42.7<p.center.x<44.16 and -1.86<p.center.y< -1.74
                 for v in p.vertices}
    if not selection or any(v in selection for p in me.polygons
                            if p.material_index not in (verre,fer) for v in p.vertices):
        raise ValueError('Le vitrage n’est plus indépendant du mur sud')
    sources = []
    cadre = mur.matrix_world
    for o in bpy.context.scene.objects:
        if o.type!='LIGHT' or not o.name.startswith('Lueur émeraude'):
            continue
        p = cadre.inverted() @ o.matrix_world.translation
        if 42.7<p.x<44.16 and abs(p.y+1.73)<.01:
            sources.append(o)
    # La photo oblique laisse voir les deux réseaux. Un retrait de 45 cm
    # masquait presque tout derrière les piédroits. Conserver une feuillure
    # de 14 cm et la position relative du fer et des sources déjà présentes.
    decalage = .312
    for i in selection:
        me.vertices[i].co.y += decalage
    for o in sources:
        mat = o.matrix_world.copy()
        mat.translation += cadre.to_3x3() @ Vector((0,decalage,0))
        o.matrix_world = mat
    me.update()
    # Les deux luminaires existants conservent le flux dirigé vers la salle.
    # Le vert reste lisible dans les contre-jours sans brûler les losanges.
    nouvelle = me.materials[verre].copy()
    nouvelle.name = 'Salle des Hôtes • verre émeraude côté midi'
    bs = next(n for n in nouvelle.node_tree.nodes if n.type=='BSDF_PRINCIPLED')
    bs.inputs['Emission Strength'].default_value = .245
    bs.inputs['Emission Color'].default_value = (.098,.361,.273,1)
    bs.inputs['Metallic'].default_value = .12
    me.materials[verre] = nouvelle
    return {'sommets du verre et des plombs':len(selection),
            'sources déjà présentes déplacées':len(sources),
            'retrait final en mètres':round(.452-decalage,3)}


def appliquer():
    d = bpy.context.scene.objects
    atres,mur = d[ATRES],d[SUD]
    if atres.get(MARQUE):
        return {}
    resultat = _verriere(mur)
    resultat['pierres du parement commun'] = _hottes(atres)
    atres[MARQUE] = True
    return resultat
