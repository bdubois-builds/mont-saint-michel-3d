"""Traverse, Blender 4.5. Dégager la lancette droite du réfectoire.

Sur une copie ouverte dans Blender, appeler appliquer(). La clé de forme à 0
rend au relevé sa géométrie d'origine. annuler() supprime les clés créées.
Aucune opération de sauvegarde, de rendu ou d'ouverture de fichier.
"""
import bpy
import numpy as np

RELEVE = 'Merveille'
MUR = 'Mur de la croix'
BASE = 'Base du relevé'
CLE = 'Réfectoire • dégagement de la lancette est'
MARQUE = 'msm_lancette_est_044_v1'


def _lire(collection, nom, taille=3, dtype='f4'):
    a = np.empty((len(collection), taille), dtype)
    collection.foreach_get(nom, a.ravel())
    return a


def _triangles(maillage):
    maillage.calc_loop_triangles()
    return _lire(maillage.loop_triangles, 'vertices', dtype='i4')


def _points(objet, mur):
    # Repère réel du Mur de la croix. Le local X pointe vers le dehors.
    m = np.linalg.inv(np.array(mur.matrix_world)) @ np.array(objet.matrix_world)
    co = _lire(objet.data.vertices, 'co')
    return co @ m[:3, :3].T + m[:3, 3], m


def _bilan(p, q, tri):
    touches = np.any(np.linalg.norm(q-p, axis=1)[tri] > 1.e-6, axis=1)
    def normales(points):
        a, b, c = points[tri[touches]].transpose(1, 0, 2)
        n = np.cross(b-a, c-a)
        aire = np.linalg.norm(n, axis=1)
        if aire.min() < 1.e-9:
            raise ValueError('Face dégénérée dans la zone de correction')
        return n/aire[:, None], aire
    n0, a0 = normales(p)
    n1, a1 = normales(q)
    cos_min = (n0*n1).sum(axis=1).min()
    rapport = a1/a0
    if cos_min < .93 or rapport.min() < .60 or rapport.max() > 1.10:
        raise ValueError('La déformation sortirait des tolérances vérifiées')
    # Borne inférieure conservatrice. Même les sommets des triangles qui
    # effleurent la boîte du vitrage doivent rester derrière le verre.
    voisinage = q[tri]
    fenetre = np.all((voisinage.min(1) < [52.45, .914, 8.219]) &
                     (voisinage.max(1) > [50.91, .036, 2.178]), axis=1)
    jeu = voisinage[fenetre, :, 0].min() - 51.829
    if jeu < .0079:
        raise ValueError('Le dégagement de la lancette serait insuffisant')
    return dict(triangles_touches=int(touches.sum()), cos_min=float(cos_min),
                rapport_aires_min=float(rapport.min()), rapport_aires_max=float(rapport.max()),
                marge_min_m=float(jeu))


def _projet(o, mur):
    if o.mode != 'OBJECT' or o.data.users != 1 or o.data.shape_keys:
        raise ValueError('Le relevé doit être en mode objet, non partagé et sans clés existantes')
    if (len(o.data.vertices), len(o.data.polygons)) != (103519, 192797):
        raise ValueError('Topologie de Merveille différente de Traverse')
    p, m = _points(o, mur)
    # Trois sommets non évalués de la face en cause. Les modificateurs
    # changent les indices entre le maillage source et le maillage évalué.
    reference = [[51.778177, 1.069874, 2.993920],
                 [51.768088, .589337, 3.324982],
                 [51.775793, .607359, 2.945504]]
    if not np.allclose(p[[58832, 58921, 57695]], reference, atol=4.e-5, rtol=0.):
        raise ValueError('Le relevé ou son repère a changé')
    vitres = [f for f in mur.data.polygons if
              mur.data.materials[f.material_index].name.startswith('Grisaille et verre clair')]
    if len(vitres) != 2 or any(abs(f.center.x - 51.829) > .0001 for f in vitres):
        raise ValueError('Vitrages du pignon oriental non reconnus')

    # Les deux bosses du revers sont séparées par les maçonneries de la
    # traverse. Le relief est comprimé uniquement selon X, sans aplatir les faces.
    x, y, z = p.T
    rampe = lambda v: np.clip(v, 0., 1.)
    bas = (x > 51.60) & (y > .42) & (y < 1.395) & (z > 2.38) & (z < 4.22)
    haut = (x > 51.60) & (y > .24) & (y < 1.30) & (z > 5.) & (z < 7.58)
    dx = .069 * bas * rampe((51.98-x)/.212) * rampe((z-2.35)/.29) * rampe((4.22-z)/.58)
    dx += haut * .83 * np.maximum(0., 51.839-x)
    ids = np.flatnonzero(dx > 1.e-6)
    if len(ids) != 52 or dx.max() > .06901:
        raise ValueError('Emprise du relevé inattendue')
    q = p.copy()
    q[:, 0] += dx
    bilan = _bilan(p, q, _triangles(o.data))
    bilan.update(sommets=len(ids), recul_max_m=float(dx.max()), cle=CLE)
    inv = np.linalg.inv(m)
    return ids, q[ids] @ inv[:3, :3].T + inv[:3, 3], bilan


def appliquer():
    """Créer une clé de forme réversible. Une nouvelle application est sans effet."""
    scene = bpy.context.scene
    o = scene.objects[RELEVE]
    if o.get(MARQUE):
        if o.data.shape_keys and CLE in o.data.shape_keys.key_blocks:
            return {}
        raise ValueError('Clé absente malgré le repère de correction')
    mur = scene.objects[MUR]
    bpy.context.view_layer.update()
    ids, positions, bilan = _projet(o, mur)
    try:
        o.shape_key_add(name=BASE, from_mix=False)
        cle = o.shape_key_add(name=CLE, from_mix=False)
        for i, point in zip(ids, positions):
            cle.data[int(i)].co = point
        cle.value = 1.
        o.data.update()
        bpy.context.view_layer.update()
        o[MARQUE] = True
    except Exception:
        if o.data.shape_keys:
            o.shape_key_clear()
        raise
    return bilan


def annuler():
    """Supprimer seulement les clés créées par cette correction."""
    o = bpy.context.scene.objects[RELEVE]
    if not o.get(MARQUE):
        return False
    cles = o.data.shape_keys
    if not cles or list(cles.key_blocks.keys()) != [BASE, CLE] or cles.animation_data:
        raise ValueError('Les clés ont été éditées. Mettre la clé de la lancette à zéro.')
    o.shape_key_clear()
    del o[MARQUE]
    o.data.update()
    bpy.context.view_layer.update()
    return True
