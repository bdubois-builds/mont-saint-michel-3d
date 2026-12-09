"""Poulain (rampe du monte-charge de l'ancien ossuaire, versant sud) : compléments d'après photos.
Appelé par rue.py (clé "modules" de rue-poulain.json).

Ce que la maquette v1.0.0 porte déjà (relevé par sonde_poulain.py, rendus c1 à c4) : la rampe existe, sans nom.
- Partie basse : deux murets parallèles (objet « Murets, terrasses et garde-corps »), 0,3 m d'épaisseur, 0,8 à 1,4 m
  au-dessus du rocher, à 1,6 m d'axe en axe, de y = -53 (34,7 m NGF) à y = -39 (52 m). Entre eux : le rocher nu.
- Partie haute : un glacis bombé, maçonné, pris dans « Tribunes et bâtiments monastiques », de y = -38 (56,9 m)
  à la porte de l'ossuaire (y = -31, 70 m), pente 60°.
- Entre les deux, la tête basse du glacis haut pend 4,5 m au-dessus du rocher : on voit le ciel dessous depuis le pied.
Les photos (Commons, voir RAPPORT.md) montrent une rampe continue, maçonnée, bordée de deux rampants, avec une voie
de bois au milieu pour le traîneau. Ce module ajoute donc, sans rien masquer ni supprimer :
1. un massif continu du pied à la porte : glacis entre deux rampants à chaperon, qui comble la lacune et recouvre
   le rocher nu de la partie basse ; dans la partie haute, il suit la crête du glacis existant ;
2. la voie du traîneau : deux longrines de chêne sur traverses, du pied à la porte.
Implantation, pentes et raccords : mesurés sur la maquette (rayons). Largeurs, hauteurs, voie : interprétées.
"""
import bpy, bmesh, math
from mathutils import Vector


SOLIDES = ("Versants et grève", "Murets", "Tribunes", "Pavés", "Moellons", "Marches", "Pierres", "Placettes",
           "Dalles de passage", "Talus", "Assise")


def _bas(scene, dg, x, y, z0, d=40.):
    """Premier sol maçonné ou rocheux sous (x, y) : on traverse feuillages, herbes et lierre."""
    z = z0
    for _ in range(12):
        h, loc, n, idx, ob, _ = scene.ray_cast(dg, Vector((x, y, z)), Vector((0, 0, -1)), distance=d)
        if not h: return None, None
        if ob.name.startswith(SOLIDES): return loc.z, ob.name
        d -= z - loc.z - .02; z = loc.z - .02
        if d <= 0: return None, None
    return None, None


def _objet(coll, nom, bm, mats):
    me = bpy.data.meshes.new(nom); bm.to_mesh(me); bm.free()
    for m in mats: me.materials.append(m)
    for p in me.polygons: p.use_smooth = False
    ob = bpy.data.objects.new(nom, me); coll.objects.link(ob); return ob


def construire(scene, cfg, coll, rue):
    c = cfg["poulain"]; dg = bpy.context.evaluated_depsgraph_get(); j = []
    (xa, ya), (xb, yb) = c["pied"], c["tete"]                     # axe en plan, du pied à la porte
    yj = c["y_jonction"]                                           # bas du glacis existant
    gl, ep, hr, ch = c["demi_glacis"], c["epaisseur_rampant"], c["hauteur_rampant"], c["chaperon"]
    def cx(y): return xa + (xb - xa) * (y - ya) / (yb - ya)
    # 1. Crête du glacis existant : relevée par rayons, puis droite ajustée (moindres carrés) prolongée vers le bas.
    cre = []
    for k in range(int((yb - .4 - yj) / .5) + 1):
        y = yj + .3 + k * .5; zs = [z for z, o in (_bas(scene, dg, cx(y) + dx, y, 90.) for dx in (-.35, 0., .35)) if z]
        if zs: cre.append((y, max(zs)))
    n = len(cre); my = sum(y for y, _ in cre) / n; mz = sum(z for _, z in cre) / n
    pente = sum((y - my) * (z - mz) for y, z in cre) / sum((y - my) ** 2 for y, _ in cre)
    def ligne(y): return mz + pente * (y - my)
    j.append(dict(ouvrage="crête du glacis existant", points=n, pente_m_par_m=round(pente, 3), angle=round(math.degrees(math.atan(pente)), 1),
                  z_jonction=round(ligne(yj), 2), etat="relevé"))
    # 2. Stations le long de l'axe : sol du chenal (médiane de 5 rayons), glacis = max(sol + 0,15 ; droite de la crête).
    st = []; y = ya; pas = c.get("pas", .5); supports = {}
    while y <= yb + 1e-6:
        x = cx(y); top = 90. if y > yj else ligne(y) + 6.
        sols = sorted(z for z, o in (_bas(scene, dg, x + dx, y, top) for dx in (-.5, -.25, 0., .25, .5)) if z)
        bords = [z for z, o in (_bas(scene, dg, x + dx, y, top + 3.) for dx in (-gl - ep, gl + ep)) if z]
        sol = sols[len(sols) // 2] if sols else ligne(y)
        _, o = _bas(scene, dg, x, y, top); supports[o] = supports.get(o, 0) + 1
        if y <= yj:
            g = max(sol + c["recouvrement"], ligne(y))
        else:
            g = (sols[-1] if sols else ligne(y)) + .03                 # on épouse la crête existante
        zb = min([sol] + bords) - c["ancrage"]
        st.append((x, y, g, zb, sol)); y += pas
    # 3. Massif : une section à huit sommets par station, lissée le long de l'axe.
    mat_mur = rue.variante(c["mat_mur"], "Poulain • rampants", c["teinte_mur"], c["part_teinte"])
    mat_gl = rue.variante(c["mat_glacis"], "Poulain • glacis", c["teinte_glacis"], c["part_teinte"])
    mat_ch = rue.variante(c["mat_chaperon"], "Poulain • chaperon", c["teinte_chaperon"], c["part_teinte"])
    bm = bmesh.new(); uv = bm.loops.layers.uv.new("UVMap"); anneaux = []; s_cum = 0.; prev = None
    for x, y, g, zb, sol in st:
        if prev: s_cum += math.hypot(y - prev[1], g - prev[2])
        prev = (x, y, g)
        sec = [(-gl - ep, zb), (-gl - ep, g + hr), (-gl, g + hr), (-gl, g), (gl, g), (gl, g + hr), (gl + ep, g + hr), (gl + ep, zb)]
        anneaux.append(([bm.verts.new((x + u, y, z)) for u, z in sec], sec, s_cum))
    mats_face = [0, 2, 0, 1, 0, 2, 0, 0]                          # mur, chaperon, mur, glacis, mur, chaperon, mur, dessous
    for (va, sa, s0), (vb, sb, s1) in zip(anneaux, anneaux[1:]):
        for k in range(8):
            q = (va[k], va[(k + 1) % 8], vb[(k + 1) % 8], vb[k]); f = bm.faces.new(q); f.material_index = mats_face[k]
            for lp, (sec, s, kk) in zip(f.loops, ((sa, s0, k), (sa, s0, (k + 1) % 8), (sb, s1, (k + 1) % 8), (sb, s1, k))):
                u, z = sec[kk]; lp[uv].uv = (s / 1.2, (u + z) / 1.2)
    for v, sec, _ in (anneaux[0], anneaux[-1]):                   # bouts : pied contre le chemin de ronde, tête contre la porte
        f = bm.faces.new(v if v is anneaux[-1][0] else list(reversed(v))); f.material_index = 0
        for lp, (u, z) in zip(f.loops, sec if v is anneaux[-1][0] else list(reversed(sec))): lp[uv].uv = (u / 1.2, z / 1.2)
    # Joues de jonction : de part et d'autre des rampants, elles ferment le vide sous les bords de la tête basse du
    # glacis existant (on voyait le ciel dessous depuis le pied). Leur tête reste sous le bord relevé par rayon.
    joues = []
    for sx in (-1, 1):
        xm = cx(yj) + sx * (gl + ep + c["joue"] / 2)
        zt, o = _bas(scene, dg, xm, yj + .8, 90.)
        zr = [z for z, o in (_bas(scene, dg, xm, yy, ligne(yj) + 2.) for yy in (yj - .8, yj - .2)) if z]
        if not zt or not zr: joues.append("bord introuvable"); continue
        x0, x1 = sorted((cx(yj) + sx * (gl + ep - .05), cx(yj) + sx * (gl + ep + c["joue"])))
        cs = [(x, y, z) for z in (min(zr) - c["ancrage"], zt - .05) for x, y in ((x0, yj - .8), (x1, yj - .8), (x1, yj + .8), (x0, yj + .8))]
        vs = [bm.verts.new(p) for p in cs]
        for q in ((0, 1, 2, 3), (4, 7, 6, 5), (0, 4, 5, 1), (1, 5, 6, 2), (2, 6, 7, 3), (3, 7, 4, 0)):
            f = bm.faces.new([vs[i] for i in q]); f.material_index = 0
            for lp, i in zip(f.loops, q): lp[uv].uv = ((cs[i][0] + cs[i][1]) / 1.2, cs[i][2] / 1.2)
        joues.append(dict(cote="ouest" if sx < 0 else "est", tete=round(zt - .05, 2), pied=round(min(zr) - c["ancrage"], 2), sous=o))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:])
    ob = _objet(coll, "Poulain • glacis et rampants", bm, [mat_mur, mat_gl, mat_ch])
    haut = max(s[2] - s[4] for s in st if s[1] <= yj)
    j.append(dict(ouvrage="glacis et rampants", pied=[round(st[0][0], 2), round(st[0][1], 2), round(st[0][2], 2)],
                  tete=[round(st[-1][0], 2), round(st[-1][1], 2), round(st[-1][2], 2)], longueur_en_pente=round(s_cum, 2),
                  largeur=round(2 * (gl + ep), 2), glacis=round(2 * gl, 2), surelevation_max=round(haut, 2),
                  supports={k: v for k, v in supports.items()}, joues=joues, triangles=sum(len(p.vertices) - 2 for p in ob.data.polygons), etat="construit"))
    # 4. Voie du traîneau : deux longrines sur traverses, posées sur le glacis.
    bois = rue.variante(c["mat_bois"], "Poulain • chêne de la voie", c["teinte_bois"], .5)
    bm = bmesh.new(); uv = bm.loops.layers.uv.new("UVMap"); nt = 0
    def boite(p0, p1, demi_l, h):
        d = (p1 - p0).normalized(); lat = Vector((1, 0, 0)); nz = d.cross(lat).normalized()
        if nz.z < 0: nz = -nz
        vs = [bm.verts.new(p + lat * sx * demi_l + nz * hz) for p in (p0, p1) for sx in (-1, 1) for hz in (0., h)]
        for q in ((0, 1, 3, 2), (4, 6, 7, 5), (0, 4, 5, 1), (2, 3, 7, 6), (0, 2, 6, 4), (1, 5, 7, 3)):
            f = bm.faces.new([vs[i] for i in q])
            for lp, i in zip(f.loops, q): lp[uv].uv = ((i // 4) * (p1 - p0).length / .8, (i % 4) * .2)
    pts = [Vector((x, y, g + .005)) for x, y, g, zb, sol in st]
    for e in (-c["ecart_rails"], c["ecart_rails"]):
        for p0, p1 in zip(pts, pts[1:]): boite(p0 + Vector((e, 0, .06)), p1 + Vector((e, 0, .06)), .05, .08)
    s = 0.; prochaine = .25
    for p0, p1 in zip(pts, pts[1:]):
        L = (p1 - p0).length
        while prochaine <= s + L:
            t = (prochaine - s) / L; p = p0.lerp(p1, t); d = (p1 - p0).normalized()
            boite(p - d * .07, p + d * .07, c["ecart_rails"] + .16, .06); nt += 1; prochaine += c["pas_traverses"]
        s += L
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:])
    ob = _objet(coll, "Poulain • voie du traîneau", bm, [bois])
    j.append(dict(ouvrage="voie du traîneau", longrines=2, traverses=nt, ecartement=round(2 * c["ecart_rails"], 2),
                  triangles=sum(len(p.vertices) - 2 for p in ob.data.polygons), etat="construit"))
    j += degager(scene, dg, c, cx, ya, yb)
    return j


def degager(scene, dg, c, cx, ya, yb):
    """Masque, par un modificateur Geometry Nodes ajouté en fin de pile (rien n'est supprimé de la maquette), les
    instances semées dont le centre tombe dans l'emprise du poulain : pierres, buissons et herbes qui perceraient
    le glacis. Les arbres voisins dont le pied est hors de l'emprise restent."""
    dmax = c["demi_degagement"]; par = {}
    for inst in dg.object_instances:
        if not inst.is_instance or not inst.parent: continue
        p = inst.matrix_world.translation
        if ya - .6 <= p.y <= yb + .3 and abs(p.x - cx(p.y)) < dmax:
            nom = inst.parent.original.name; par.setdefault(nom, []).append(inst.object.original.name)
    j = []
    for nom, objs in sorted(par.items()):
        ob = bpy.data.objects.get(nom)
        if not ob: continue
        M = ob.matrix_world
        if (M.to_translation().length > 1e-3) or abs(M.to_scale().x - 1) > 1e-3 or abs(M.to_euler().z) > 1e-4:
            p = M.to_translation()
            if ya - .6 <= p.y <= yb + .3 and abs(p.x - cx(p.y)) < dmax:      # objet isolé planté dans l'emprise : masqué
                ob.hide_render = True; ob.hide_viewport = True
                j.append(dict(degagement=nom, pos=[round(p.x, 2), round(p.y, 2), round(p.z, 2)], etat="objet masqué (hide_render, hide_viewport), rien supprimé"))
            else:
                j.append(dict(degagement=nom, etat="hors emprise, laissé")); 
            continue
        g = bpy.data.node_groups.new("Poulain • dégagement de l’emprise", "GeometryNodeTree")
        g.interface.new_socket("Geometry", in_out="INPUT", socket_type="NodeSocketGeometry")
        g.interface.new_socket("Geometry", in_out="OUTPUT", socket_type="NodeSocketGeometry")
        N = g.nodes; L = g.links
        gi = N.new("NodeGroupInput"); go = N.new("NodeGroupOutput"); de = N.new("GeometryNodeDeleteGeometry"); de.domain = "INSTANCE"
        pos = N.new("GeometryNodeInputPosition"); sep = N.new("ShaderNodeSeparateXYZ"); L.new(pos.outputs[0], sep.inputs[0])
        def m(op, a, b=None, v=None):
            n = N.new("ShaderNodeMath"); n.operation = op
            for k, x in enumerate((a, b)):
                if x is None: continue
                if isinstance(x, (int, float)): n.inputs[k].default_value = x
                else: L.new(x, n.inputs[k])
            return n.outputs[0]
        pente = (c["tete"][0] - c["pied"][0]) / (c["tete"][1] - c["pied"][1])
        axe = m("ADD", m("MULTIPLY", m("SUBTRACT", sep.outputs[1], ya), pente), c["pied"][0])
        dx = m("ABSOLUTE", m("SUBTRACT", sep.outputs[0], axe))
        sel = m("MULTIPLY", m("MULTIPLY", m("LESS_THAN", dx, dmax), m("GREATER_THAN", sep.outputs[1], ya - .6)), m("LESS_THAN", sep.outputs[1], yb + .3))
        L.new(gi.outputs[0], de.inputs[0]); L.new(sel, de.inputs["Selection"]); L.new(de.outputs[0], go.inputs[0])
        mod = ob.modifiers.new("Poulain • dégagement", "NODES"); mod.node_group = g
        j.append(dict(degagement=nom, instances=len(objs), modeles=sorted(set(objs)), etat="masquées par modificateur (rien supprimé)"))
    return j
