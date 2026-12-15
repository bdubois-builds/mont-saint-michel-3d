"""Dégagement du disque de la baie haute du bras sud, dans son repère local."""
import bpy
import bmesh
import math
from mathutils.bvhtree import BVHTree

NOM = 'Bras sud • baies en plein cintre et oculus'
Z = 13.522
R = 1.189
LIMITE = 1.28  # dans les claveaux existants, épais de 20,4 cm


def _bloc(depart):
    sommets = {depart}
    pile = [depart]
    while pile:
        for e in pile.pop().link_edges:
            for v in e.verts:
                if v not in sommets:
                    pile.append(v)
                    sommets.add(v)
    aretes = {e for v in sommets for e in v.link_edges}
    faces = {f for e in aretes for f in e.link_faces}
    return list(sommets) + list(aretes) + list(faces)


def _masques(bm):
    arbre = BVHTree.FromBMesh(bm)
    nombre = masques = 0
    for i in range(-60, 61):
        for j in range(-60, 61):
            x, h = i * .02, j * .02
            if math.hypot(x, h) >= R - .01:
                continue
            nombre += 1
            # Arrêt devant la face interne du réseau de plomb.
            p = arbre.ray_cast((x, 19.12, Z + h), (0, 1, 0), .83)[0]
            masques += int(p is not None)
    return nombre, masques


def appliquer():
    ob = bpy.context.scene.objects.get(NOM)
    if not ob or ob.get('oculus_sud_degage'):
        return {}
    bm = bmesh.new()
    try:
        bm.from_mesh(ob.data)
        chaux = {i for i, m in enumerate(ob.data.materials)
                 if m and m.name.startswith('Chaux • rejointoiement')}
        # Parement de chaux transversal descendu dans la baie lors de la
        # reprise du dessus du bras. Le sélectionner par sa géométrie.
        def obstruction(f):
            if f.material_index not in chaux or len(f.verts) != 6:
                return False
            xyz = [v.co for v in f.verts]
            return (all(abs(p.y - 19.263) < .001 for p in xyz)
                    and min(p.x for p in xyz) < -4.86 and max(p.x for p in xyz) > 4.86
                    and min(p.z for p in xyz) < Z < max(p.z for p in xyz))
        candidats = [f for f in bm.faces if obstruction(f)]
        if len(candidats) != 1:
            raise ValueError('Parement de chaux du bras sud non identifié')
        cible = candidats[0]
        mat = cible.material_index
        groupe = _bloc(cible.verts[0])
        if sum(isinstance(f, bmesh.types.BMFace) for f in groupe) != 6:
            raise ValueError('Le lit de chaux est lié à un autre volume')
        total, avant = _masques(bm)
        copie = bmesh.ops.duplicate(bm, geom=groupe)['geom']
        nb = len(bm.faces)
        for signe, partie in ((1, groupe), (-1, copie)):
            sommet = next(v for v in partie if isinstance(v, bmesh.types.BMVert)
                          and signe * v.co.x > 4.8)
            bmesh.ops.bisect_plane(bm, geom=partie, plane_co=(signe * LIMITE, 0, 0),
                                    plane_no=(signe, 0, 0), clear_inner=True, dist=.00001)
            bord = [e for e in _bloc(sommet) if isinstance(e, bmesh.types.BMEdge) and e.is_boundary]
            for f in bmesh.ops.holes_fill(bm, edges=bord, sides=0)['faces']:
                f.material_index = mat
            bloc = _bloc(sommet)
            if any(not e.is_manifold for e in bloc if isinstance(e, bmesh.types.BMEdge)):
                raise ValueError('Flanc de chaux ouvert')
            bmesh.ops.recalc_face_normals(bm, faces=[f for f in bloc if isinstance(f, bmesh.types.BMFace)])
        bm.normal_update()
        _, apres = _masques(bm)
        if apres:
            raise ValueError('Un obstacle subsiste dans la baie')
        bm.to_mesh(ob.data)
        ob.data.update()
        ob['oculus_sud_degage'] = True
        return dict(rayons=total, masques_avant=avant, masques_apres=apres,
                    marge_m=round(LIMITE - R, 3), faces_chaux=len(bm.faces)-nb+12)
    finally:
        bm.free()
