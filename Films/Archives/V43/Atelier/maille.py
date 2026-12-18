"""Outils de maillage de la tour Boucle, PR 40, réutilisés pour le modèle de la V43."""
import bpy,bmesh,math
from mathutils import Vector
M_MOELLON, M_TAILLE = "Village  •  Moellons et joints de sable", "Village  •  Pierre taillée"
M_ARDOISE, M_MUR, M_COURONNE = "Toitures du bourg • ardoise et lichens", "Estran • Murailles", "Remparts • couronnement en granit roux"
M_BOIS, M_VITRE, M_NOIR, M_ENDUIT, M_FER = "Village  •  Bois ancien", "L’atelier • vitre", "L’atelier • noir", "L’atelier • ivoire", "L’atelier • fer"
M_CHENE, M_BLOND, M_ROUX, M_HOURDIS = "V40 • Chêne grisé", M_TAILLE, M_COURONNE, "V40 • Hourdis clair"
M_PT, M_PAVE = "Estran • Pierres de taille", "Village  •  Moellons de granit"
M_LAUZE, M_PLOMB, M_COLOMBE = "V40 • Lauzes de schiste • lichens dorés", "V40 • Plomb de noue", "V40 • Colombage gris-brun"
ECHELLE = {M_MOELLON: .541, M_TAILLE: .541, M_ARDOISE: .34, M_LAUZE: .34, M_MUR: .435, M_COURONNE: .435, M_BOIS: .541, M_PT: 1.0, M_PAVE: .435}
class Maille:
    """Accumule des faces planes à sommets propres, avec matériau et coordonnées de texture en mètres."""
    def __init__(self, nom):
        self.nom, self.v, self.f, self.uv, self.m, self.mats = nom, [], [], [], [], []

    def face(self, pts, mat, uv=None, vers=None, loin=None):
        """vers : direction que la normale doit suivre ; loin : point dont la normale doit s'écarter."""
        pts = [Vector(p) for p in pts]
        if len(pts) < 3: return
        n = Vector((0, 0, 0))
        for i in range(len(pts)):
            a, b = pts[i], pts[(i + 1) % len(pts)]
            n += Vector(((a.y - b.y) * (a.z + b.z), (a.z - b.z) * (a.x + b.x), (a.x - b.x) * (a.y + b.y)))
        if n.length < 1e-9: return
        n.normalize()
        if (vers is not None and n.dot(Vector(vers)) < 0) or (loin is not None and n.dot(sum(pts, Vector()) / len(pts) - Vector(loin)) < 0):
            pts.reverse(); n = -n
            if uv is not None: uv = list(reversed(uv))
        if uv is None:
            t = Vector((-n.y, n.x, 0))
            t = t.normalized() if t.length > 1e-4 else Vector((1, 0, 0))
            w = n.cross(t); e = ECHELLE.get(mat, .5)
            uv = [(p.dot(t) * e, p.dot(w) * e) for p in pts]
        if mat not in self.mats: self.mats.append(mat)
        k = len(self.v); self.v += [tuple(p) for p in pts]
        self.f.append(list(range(k, k + len(pts)))); self.uv += list(uv); self.m.append(self.mats.index(mat))

    def prisme(self, bas, haut, mat, fonds=True):
        """Solide entre deux polygones de même nombre de sommets (bas vu de dessus en sens trigonométrique)."""
        n = len(bas)
        c = sum((Vector(p) for p in list(bas) + list(haut)), Vector()) / (2 * n)
        for i in range(n):
            j = (i + 1) % n
            self.face([bas[i], bas[j], haut[j], haut[i]], mat, loin=c)
        if fonds:
            self.face(list(haut), mat, loin=c); self.face(list(reversed(bas)), mat, loin=c)

    def boite(self, o, e1, e2, z0, z1, mat):
        """Boîte de base o, o+e1, o+e1+e2, o+e2 (2D) entre z0 et z1 ; e1 puis e2 en sens trigonométrique."""
        b = [o, (o[0] + e1[0], o[1] + e1[1]), (o[0] + e1[0] + e2[0], o[1] + e1[1] + e2[1]), (o[0] + e2[0], o[1] + e2[1])]
        if e1[0] * e2[1] - e1[1] * e2[0] < 0: b.reverse()
        self.prisme([(x, y, z0) for x, y in b], [(x, y, z1) for x, y in b], mat)

    def objet(self, col):
        me = bpy.data.meshes.new(self.nom)
        me.from_pydata(self.v, [], self.f)
        for nom in self.mats:
            me.materials.append(bpy.data.materials[nom])
        me.polygons.foreach_set("material_index", self.m)
        couche = me.uv_layers.new(name="UVMap")
        couche.data.foreach_set("uv", [c for uv in self.uv for c in uv])
        me.update()
        ob = bpy.data.objects.new(self.nom, me); col.objects.link(ob)
        ob["source"] = "Atelier/barbacane.py"
        return ob


MASQUE = 'V43 • Emprises remplacées'
def masquer(ob, test):
    """Retirer du rendu les îles de maillage dont le centre répond au test, par un modificateur Masque."""
    me = ob.data
    if me.library: return 0
    bm = bmesh.new(); bm.from_mesh(me); bm.verts.ensure_lookup_table(); mw = ob.matrix_world
    vu, pris = set(), []
    for v in bm.verts:
        if v.index in vu: continue
        pile, comp = [v], []; vu.add(v.index)
        while pile:
            a = pile.pop(); comp.append(a)
            for e in a.link_edges:
                o = e.other_vert(a)
                if o.index not in vu: vu.add(o.index); pile.append(o)
        c = sum((mw @ a.co for a in comp), Vector()) / len(comp)
        if test(c): pris += [a.index for a in comp]
    bm.free()
    if not pris: return 0
    g = ob.vertex_groups.get(MASQUE) or ob.vertex_groups.new(name=MASQUE)
    g.add(pris, 1.0, 'REPLACE')
    m = ob.modifiers.get(MASQUE) or ob.modifiers.new(MASQUE, 'MASK')
    m.vertex_group = MASQUE; m.invert_vertex_group = True
    return len(pris)

