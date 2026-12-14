"""Accords du granite du beffroi sur Traverse-Exterieurs. Aucune écriture de fichier."""
from collections import defaultdict
import bpy

TOUR = "Tour de la croisée • "
TRIPLETS = "Beffroi • voussures et chapiteaux des triplets"
INTERIEUR = "Croisée • embrasures, plancher et abat-son"
TAILLE = "Croisée • granite et lichen gris"
SOCLE = "Croisée • granite gris brun et lichens"
MUR = "Beffroi • parements et joints"
PIERRES = {
    "Beffroi • granite gris": (1.14, 1.15, 1.15),
    "Beffroi • granite clair": (1.43, 1.396, 1.335),
    "Beffroi • granite patiné": (.89, .898, .853),
}
CLE = "accord_beffroi_source"


def _assises(nt, creer, uv):
    """Décaler horizontalement les lits en conservant leur hauteur et leur aplomb."""
    lien = nt.links.new
    appareil = next(n for n in nt.nodes if n.label == "Assises de la tour")
    p = appareil.inputs
    p["Color1"].default_value = (.779, .802, .82, 1.)
    p["Color2"].default_value = (1.573, 1.521, 1.445, 1.)
    p["Mortar"].default_value = (.379, .37, .352, 1.)
    p["Mortar Size"].default_value = .006
    # Un panneau par objet et cinq polygones par panneau. La phase de
    # l'appareil est commune aux cinq et indépendante des UV des images.
    entree = p["Vector"].links[0].from_socket
    xyz = creer("SeparateXYZ", "Ordonnée du parement", -2480, -1080)
    lien(entree, xyz.inputs[0])
    div = creer("Math", "Nombre d’assises", -2280, -1080)
    div.operation = 'DIVIDE'
    lien(xyz.outputs['Y'], div.inputs[0])
    div.inputs[1].default_value = p["Row Height"].default_value
    lit = creer("Math", "Lit entier", -2080, -1080)
    lit.operation = 'FLOOR'
    lien(div.outputs[0], lit.inputs[0])
    obj = creer("ObjectInfo", "Variante de façade", -2480, -1390)
    phase = creer("Math", "Rang propre à cette face", -1880, -1100)
    phase.operation = 'MULTIPLY_ADD'
    lien(obj.outputs["Random"], phase.inputs[0])
    phase.inputs[1].default_value = 163.
    lien(lit.outputs[0], phase.inputs[2])
    grain = creer("TexWhiteNoise", "Écart par lit", -1680, -1090)
    grain.noise_dimensions = '1D'
    lien(phase.outputs[0], grain.inputs['W'])
    pas = creer("Math", "Décalage des joints montants", -1480, -1090)
    pas.operation = 'MULTIPLY_ADD'
    lien(grain.outputs["Value"], pas.inputs[0])
    pas.inputs[1].default_value = .16
    lien(obj.outputs["Random"], pas.inputs[2])
    u = creer("CombineXYZ", "Départ du lit", -1280, -1070)
    lien(pas.outputs[0], u.inputs["X"])
    motif = creer("VectorMath", "Assises à niveau", -1060, -1050)
    motif.operation = 'ADD'
    lien(entree, motif.inputs[0])
    lien(u.outputs[0], motif.inputs[1])
    lien(motif.outputs[0], p["Vector"])
    # Même translation des trois cartes, constante sur chaque pan.
    sel = creer("VectorMath", "Origine du granite par pan", -2180, -1420)
    sel.operation = 'SCALE'
    sel.inputs[0].default_value = (.923, .581, 0.)
    lien(obj.outputs["Random"], sel.inputs["Scale"])
    depart = creer("VectorMath", "UV des images à échelle constante", -1940, -1440)
    depart.operation = 'ADD'
    lien(uv.outputs[0], depart.inputs[0])
    lien(sel.outputs[0], depart.inputs[1])
    for n in nt.nodes:
        if n.type == 'TEX_IMAGE':
            lien(depart.outputs[0], n.inputs["Vector"])


def _nuancer(m, source):
    nt = m.node_tree
    bs = next(n for n in nt.nodes if n.type == 'BSDF_PRINCIPLED')
    def creer(kind, nom, u, v):
        n = nt.nodes.new("ShaderNode" + kind)
        n.label = nom
        n.location = bs.location.x + u, bs.location.y + v
        return n
    def trouver(label, typ=None):
        return next(n for n in nt.nodes if n.label == label and (typ is None or n.type == typ))
    def rampe(label, teintes):
        elements = trouver(label).color_ramp.elements
        assert len(elements) == len(teintes)
        for e, rgb in zip(elements, teintes):
            e.color = (*rgb, 1.)
    # Patine commune en coordonnées spatiales. Elle ne redémarre plus à
    # chaque dépliage de claveau, contrairement au grain fin de la pierre.
    veines = trouver("Veines et dépôts")
    nt.links.new(trouver("Position sur le Mont").outputs["Position"], veines.inputs["Vector"])
    veines.inputs["Scale"].default_value = 2.37
    rampe("Gris et ocres du parement", [
        (.615, .621, .636), (.816, .821, .839), (.929, .924, .911),
        (.899, .875, .802), (.752, .695, .586)])
    rampe("Patine irrégulière", [
        (.41, .409, .405), (.607, .612, .61), (.743, .735, .687), (.89, .854, .8)])
    rampe("Zones sombres sous la pluie", [
        (.531, .547, .524), (.708, .72, .685), (.932, .936, .927), (1.051, 1.05, 1.03)])
    basse = source == SOCLE
    trouver("Humidité du parement", 'MIX_RGB').inputs[0].default_value = .696 if basse else .578
    trouver("Colonies de lichens").inputs["Scale"].default_value = 9.73
    for label, debut, fin, part in (("Lichen clair", .587, .639, .465),
                                    ("Lichen ocre", .392, .342, .259)):
        p = trouver(label).inputs
        p["From Min"].default_value = debut
        p["From Max"].default_value = fin
        p["To Max"].default_value = part
    trouver("Éclaircies").inputs[2].default_value = (.475, .489, .453, 1.)
    trouver("Ocres").inputs[2].default_value = (.384, .265, .131, 1.)
    # Atténuer la dominante du fond avant la variation de bloc et les lichens.
    grain = trouver("Couleur de la surface").inputs[0]
    c = creer("HueSaturation", "Granite brut du beffroi", -2440, 620)
    c.inputs["Saturation"].default_value = .7
    nt.links.new(grain.links[0].from_socket, c.inputs["Color"])
    nt.links.new(c.outputs["Color"], grain)
    if source == MUR:
        _assises(nt, creer, nt.nodes["MSM_UV"])
    elif source in PIERRES:
        trouver("Nuance de la taille").inputs[2].default_value = (*PIERRES[source], 1.)
    m[CLE] = source


def appliquer():
    cibles = {TOUR + face: [TAILLE, MUR] for face in ("Nord", "Sud", "Est", "Ouest")}
    cibles.update({TOUR + "registre inférieur": [SOCLE], INTERIEUR: [TAILLE],
                   TRIPLETS: list(PIERRES)})
    usages = defaultdict(list)
    for nom, attendus in cibles.items():
        mesh = bpy.data.objects[nom].data
        if mesh.users != 1:
            raise ValueError("Maillage du beffroi partagé " + nom)
        for source in attendus:
            i, = [i for i, m in enumerate(mesh.materials) if m and m.get(CLE, m.name) == source]
            usages[source].append((mesh.materials, i))
    variantes = {}
    for source, emplacements in usages.items():
        originaux = {slots[i] for slots, i in emplacements}
        m, = originaux
        if CLE not in m:
            if m.users > len(emplacements) or m.library:
                m = m.copy()
                m.name = "Beffroi • " + source.split(" • ")[-1] + " (accord)"
            _nuancer(m, source)
            for slots, i in emplacements:
                if slots[i] != m:
                    slots[i] = m
        variantes[source] = m.name
    import onglets
    o=bpy.data.objects[TRIPLETS]
    if 'accord_onglets' not in o:
        o['accord_onglets']=onglets.appliquer(o.data)
    return {"onglets":o['accord_onglets'].to_dict(),"objets": len(cibles), "materiaux": variantes,
            "affectations": sum(map(len, usages.values())), "hauteur_assise_m": .325,
            "decalage_par_lit_m": .16, "joint_m": .012}
