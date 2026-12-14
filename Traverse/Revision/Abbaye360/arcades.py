"""Arcades du chœur gothique et joints des piédroits de la nef romane."""
import bpy
import numpy as np


def _table(seq, champ, largeur=1, dtype=np.int32):
    t = np.empty(len(seq) * largeur, dtype)
    seq.foreach_get(champ, t)
    return t.reshape(-1, largeur) if largeur != 1 else t


def _composantes(me):
    """Numéroter les groupes de sommets reliés sans souder les pierres adjacentes."""
    aretes = _table(me.edges, 'vertices', 2)
    racine = np.arange(len(me.vertices), dtype=np.int32)
    while True:
        a, b = racine[aretes].T
        sel = a != b
        if not sel.any():
            break
        np.minimum.at(racine, np.maximum(a[sel], b[sel]), np.minimum(a[sel], b[sel]))
        racine = racine[racine]
    _, groupe = np.unique(racine, return_inverse=True)
    return groupe.ravel(), aretes


def _retours(me):
    """Ne retenir que les enveloppes fermées avec un sens de parcours cohérent."""
    groupe, aretes = _composantes(me)
    taille = int(groupe.max()) + 1
    debut = _table(me.polygons, 'loop_start')
    arete = _table(me.loops, 'edge_index')
    sommet = _table(me.loops, 'vertex_index')
    suivant = np.roll(sommet, -1)
    suivant[np.roll(debut, -1) - 1] = sommet[debut]
    # Deux faces par arête, parcourue une fois dans chaque sens.
    deux = np.bincount(arete, minlength=len(aretes)) == 2
    retour = np.bincount(arete, sommet < suivant, minlength=len(aretes)) == 1
    ouverts = groupe[aretes[~(deux & retour), 0]]
    fermes = np.bincount(ouverts, minlength=taille) == 0

    # Somme des volumes signés des tétraèdres, sur la triangulation de Blender.
    # Le verre en panneaux simples est exclu par le test de fermeture.
    me.calc_loop_triangles()
    co = _table(me.vertices, 'co', 3, np.float32).astype(np.float64)
    triangles = _table(me.loop_triangles, 'vertices', 3)
    a, b, c = co[triangles].transpose(1, 0, 2)
    termes = np.einsum('ij,ij->i', a, np.cross(b, c)) / 6.
    volumes = np.bincount(groupe[triangles[:, 0]], termes, minlength=taille)
    inverses = fermes & (volumes < -1.e-10)
    faces = np.flatnonzero(inverses[groupe[sommet[debut]]])
    return int(inverses.sum()), faces


def _joints(me):
    """Fermer la fente de 2 mm au bord extérieur de la chaux, derrière la pierre."""
    # Seuls les coffres de mortier des piédroits sont concernés. Les cotes sont
    # locales à la travée et indépendantes de son orientation nord ou sud.
    co = _table(me.vertices, 'co', 3, np.float32)
    x, y, z = co.T
    materiaux = _table(me.polygons, 'material_index')
    chaux = np.array([bool(m and m.name.startswith('Chaux • rejointoiement'))
                      for m in me.materials])
    par_coin = np.repeat(chaux[materiaux], _table(me.polygons, 'loop_total'))
    autres = np.zeros(len(x), bool)
    autres[_table(me.loops, 'vertex_index')[~par_coin]] = True
    cible = np.zeros(len(x), bool)
    for bord, face, fond, bas, haut in ((2.558, 4.411, 5.580, 0., 4.75),
                                        (1.021, 4.449, 5.476, 11.39, 14.791)):
        sel = ((np.abs(np.abs(x) - bord) < .00005) & ~autres &
               ((np.abs(y - face) < .00005) | (np.abs(y - fond) < .00005)) &
               ((np.abs(z - bas) < .00005) | (np.abs(z - haut) < .00005)))
        if sel.sum() == 8:
            cible |= sel
    if cible.any():
        # La chaux entre d'un millimètre dans le lit de la maçonnerie voisine.
        x[cible] += .003 * np.sign(x[cible])
        me.vertices.foreach_set('co', co.ravel())
        me.update()
    return int(cible.sum())


def appliquer():
    """Réorienter les arcs gothiques et reprendre les joints des arcades romanes."""
    bilan = {}
    for ob in bpy.context.scene.objects:
        if ob.type == 'MESH' and ob.name.startswith('Tripartition • arcade, tribune et fenêtre haute'):
            n = _joints(ob.data)
            if n:
                bilan[ob.name] = {'sommets_chaux': n}
            continue
        if not (ob.type == 'MESH' and ob.name.startswith('Élévation ')
                and 'grande arcade, triforium et verrière' in ob.name):
            continue
        me = ob.data
        nombre, faces = _retours(me)
        if not nombre:
            continue
        if me.users > 1:
            ob.data = me = me.copy()
        for i in faces:
            me.polygons[int(i)].flip()
        me.update()
        if _retours(me)[0]:
            raise ValueError('Orientation incomplète dans ' + ob.name)
        bilan[ob.name] = {'solides': nombre, 'faces': len(faces)}
    return bilan
