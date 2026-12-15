"""Contrôle non destructif du plan-séquence et des postes fixes de l’album.

À exécuter avant toute suppression des animations. Le relief est évalué à l'image
courante. Les positions de caméra sont lues dans les F-curves, sans frame_set.
"""
from pathlib import Path
import json

import bpy
import numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree


FILM = 'Traversée • plan-séquence'
REF = ('Mur nord • réfectoire', 'Mur sud et chaire • réfectoire',
       'Porte du cloître', 'Mur de la croix', 'Merveille • logis et contreforts à l’est',
       'Merveille • réfectoire et salle des Hôtes',
       'Réfectoire • lits des trumeaux et corniche sud',
       'Pignon du réfectoire • oculus, tourelle et cheminées')
OUVRAGES = (
    'Merveille', 'Abbatiale', 'Châtelet et logis', 'Tribunes et bâtiments monastiques',
    'Contre-mur nord • banquettes, embrasures et pierres de taille',
    'Portail sud de l’abbatiale • trumeau et archivoltes',
    'Âtres jumelés, hottes et plates-bandes', 'Les trois portes du mur sud',
    'Salle des Hôtes • assises communes', 'Murs nord • chapelles, transept et escalier',
    'Pont fortifié • mâchicoulis et culées', 'Flèche et clocher',
    'Tour de la croisée • ', 'Croisée • embrasures', 'Chevet • cadres', 'Rond-point • meneaux', 'Transept sud • ',
    'Cloître • ', 'Bras nord • quatre lancettes', 'Bras du transept • couvertures',
    'Courtines et mâchicoulis', 'Tours, échauguettes et clochetons', '097   Bastion de la Tour Boucle',
    'Saint-Pierre • Nef, bas-côtés et portail', 'Couverture · Saint-Pierre • Nef',
    'Saint-Pierre • Parvis et fenêtres jumelles', 'Murets, terrasses et garde-corps',
    'Transept nord • ', 'Reprise • ', 'Jardins • ', 'Écoinçon sculpté • ')


def _positions(cam):
    a = cam.animation_data
    if not a or not a.action or cam.constraints or cam.parent or a.drivers or a.nla_tracks:
        raise ValueError(f'Animation de {cam.name} non prise en charge')
    courbes = {f.array_index:f for f in a.action.fcurves if f.data_path=='location' and not f.mute}
    if len(courbes)!=3 or cam.delta_location.length or a.action_influence!=1.:
        raise ValueError('La trajectoire doit être portée par les trois courbes de position')
    premier,dernier = map(int,a.action.frame_range)
    points = np.array([[courbes[i].evaluate(t) for i in range(3)]
                       for t in range(premier,dernier+1)])
    return premier,points


def _fixes(scene):
    noms = []
    pts = []
    for o in scene.objects:
        if o.type=='CAMERA' and o.name.startswith(('Plan ', 'Drone • ')):
            if o.animation_data and o.animation_data.action:
                raise ValueError(f'La caméra {o.name} est maintenant animée')
            noms.append(o.name)
            pts.append(tuple(o.matrix_world.translation))
    # Si l’album n’a pas été ajouté à cette copie, prendre ses postes sur disque.
    chemin = Path(__file__).with_name('prises.json')
    if chemin.exists() and not any(n.startswith('Drone • ') for n in noms):
        for nom,pose in json.loads(chemin.read_text(encoding='utf8')).items():
            noms.append('Poste • '+nom)
            pts.append(pose['eye'])
    return noms,pts


def _index(o,dg):
    """Le BVH local suffit pour les similitudes. Sinon mesurer dans le repère monde."""
    m = o.matrix_world
    axes = np.array(m.to_3x3())
    s = np.linalg.norm(axes[:,0])
    if s>0 and np.allclose(axes.T@axes,np.eye(3)*s*s,atol=1.e-6,rtol=1.e-6):
        return BVHTree.FromObject(o.original,dg),m.inverted(),s
    mesh = o.data
    v = np.empty(3*len(mesh.vertices),np.float32)
    mesh.vertices.foreach_get('co',v)
    p = v.reshape(-1,3)@axes.T + np.array(m.translation)
    tri = np.empty(3*len(mesh.loop_triangles),np.int32)
    mesh.loop_triangles.foreach_get('vertices',tri)
    return BVHTree.FromPolygons(p,tri.reshape(-1,3),all_triangles=True),None,1.


def _sondes(points,nom_ouvrages,dg):
    # Filtre par boîte englobante, puis calcul de la distance à la surface.
    d = np.full(len(points), np.inf)
    noms = ['']*len(points)
    controles = []
    for objet in nom_ouvrages:
        o = objet.evaluated_get(dg)
        if not len(o.data.polygons):
            continue
        controles.append(o.name)
        box = np.array([tuple(o.matrix_world@Vector(p)) for p in o.bound_box])
        ecart = np.linalg.norm(points-np.clip(points,box.min(0),box.max(0)),axis=1)
        ids = np.flatnonzero(ecart<d+.0001)
        if not len(ids):
            continue
        arbre,inv,k = _index(o,dg)
        for i in ids:
            p = Vector(points[i])
            _,_,_,v = arbre.find_nearest(inv@p if inv is not None else p)
            if v is not None and v*k < d[i]:
                d[i],noms[i] = v*k,o.name
        del arbre
    if not np.isfinite(d).all():
        raise ValueError('Aucune surface disponible')
    return d,noms,controles


def _toit(sc,dg,points,noms,depart,n):
    """Garde à la couverture seule, sans inclure l'oculus et les cheminées."""
    o = sc.objects[REF[-1]].evaluated_get(dg)
    mesh = o.data
    ardoises = {i for i,m in enumerate(mesh.materials)
                if m and m.name.startswith(('Réfectoire • ardoises','Ardoise bleue du clocher'))}
    plomb = {i for i,m in enumerate(mesh.materials)
             if m and m.name.startswith('Noues de plomb oxydées')}
    p = [tuple(o.matrix_world@v.co) for v in mesh.vertices]
    faces = [list(f.vertices) for f in mesh.polygons
             if f.material_index in ardoises or
             (f.material_index in plomb and f.center.z>14.8)]
    if not faces:
        raise ValueError('Matériau de couverture introuvable')
    arbre = BVHTree.FromPolygons(p,faces)
    d = np.array([arbre.find_nearest(Vector(pt))[3] for pt in points])
    i = int(np.argmin(d[:n]))
    sommet = max(p[j][2] for f in faces for j in f)
    projections = []
    for j,nom in enumerate(noms,n):
        x,y,z = points[j]
        hit = arbre.ray_cast(Vector((x,y,sommet+1)),Vector((0,0,-1)))[0]
        if hit is not None:
            projections.append({'nom':nom,'garde_verticale_signee_m':round(float(z-hit.z),5),
                                'distance_oblique_min_m':round(float(d[j]),5)})
    return {'faces':len(faces),'minimum_film_m':round(float(d[i]),5),
            'image':depart+i,'postes_aplomb':projections,
            'postes_proches':sorted([{'nom':nom,'distance_m':round(float(d[j]),5)}
                                     for j,nom in enumerate(noms,n)],
                                    key=lambda a:a['distance_m'])[:8]}


def verifier():
    """Renvoie des valeurs JSON en mètres. N'insère ni caméra ni clé d'animation."""
    sc = bpy.context.scene
    dg = bpy.context.evaluated_depsgraph_get()
    depart,positions = _positions(sc.objects[FILM])
    noms,fixes = _fixes(sc)
    n = len(positions)
    points = np.array(positions.tolist()+fixes)
    inclus = [o for o in sc.objects if o.type=='MESH' and not o.hide_render and
              (o.name in REF or o.name.startswith(OUVRAGES))]
    ref = [o for o in inclus if o.name in REF]
    dr,nr,controleref = _sondes(points,ref,dg)
    autres = [o for o in inclus if o.name not in REF]
    if autres:
        da,na,controle = _sondes(points,autres,dg)
        d = np.minimum(da,dr)
        cible = [na[i] if da[i]<dr[i] else nr[i] for i in range(len(d))]
    else:
        d,cible,controle = dr,nr,[]
    # À tout point du segment AB, la somme des distances à A et B vaut |AB|.
    # L’inégalité triangulaire donne ainsi une garde sur tout le segment.
    pas = np.linalg.norm(np.diff(positions,axis=0),axis=1)
    def resultat(dist,objets):
        i = int(np.argmin(dist[:n]))
        bornes = (dist[:n-1]+dist[1:n]-pas)*.5
        return {'minimum_echantillonne_m':round(float(dist[i]),5),
                'image':depart+i,'objet':objets[i],
                'garde_minimale_segments_m':round(max(0.,float(bornes.min())),5),
                'segments_a_revoir':(depart+np.flatnonzero(bornes<.15)).tolist()}
    postes = [{'nom':nom,'garde_m':round(float(d[i]),5),'objet':cible[i],
               'garde_refectoire_m':round(float(dr[i]),5),'objet_refectoire':nr[i]}
              for i,nom in enumerate(noms,n)]
    return {'camera':FILM, 'image_geometrie':int(sc.frame_current),
            'premiere_image':depart, 'derniere_image':depart+n-1, 'nb_images':n,
            'seuil_alerte_m':.15,'pas_max_m':round(float(pas.max()),5),
            'ouvrages':controleref+controle, 'refectoire':controleref,
            'film':resultat(d,cible), 'film_refectoire':resultat(dr,nr),
            'couverture':_toit(sc,dg,points,noms,depart,n),
            'autres_cameras_animees':[o.name for o in sc.objects if o.type=='CAMERA' and
                                      o.name!=FILM and o.animation_data and o.animation_data.action],
            'postes_a_revoir':[p['nom'] for p in postes if p['garde_m']<.15],
            'postes':sorted(postes,key=lambda p:p['garde_m'])}
