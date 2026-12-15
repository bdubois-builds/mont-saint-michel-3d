"""Deux files de fenêtres du logis des Fanils, côté cour intérieure uniquement.

Référence : Georges Seguin (Okki), « Le Mont-Saint-Michel 20171015 87.jpg »,
CC BY-SA 4.0, https://commons.wikimedia.org/wiki/File:Le_Mont-Saint-Michel_20171015_87.jpg
La cour est vue vers le sud-est. Les deux rangées de trois baies surmontent
les trois arcs. Le pan de gauche au-delà de l'arcade reste aveugle.
"""
import bmesh
import bpy
from mathutils import Vector

NOM = "Fanils • fenêtres du logis sur cour"
MAISON = "107   Maison"
BAIES = "Baies   ·   Maison.053"
VITRES = "Vitrage et détails · " + BAIES
# Repère du mur sur cour, mesuré sur le 107 (nu extérieur, largeur 11,878 m).
ORIGINE = Vector((-67.512802, -75.936218, 0))
TANGENTE = Vector((-.7042405, -.7099615, 0)).normalized()
NORMALE = Vector((TANGENTE.y, -TANGENTE.x, 0))
# Abscisses des axes des arcs gauche et central, relevées sur le maillage d'arcade.
AXES = (4.649, 7.799)


def _copier(source, nom, effectif):
    """Isoler les deux étages de la file de droite. Conserver les UV et les matériaux."""
    bm = bmesh.new()
    try:
        bm.from_mesh(source.data)
        bm.transform(source.matrix_world)
        def retenu(v):
            p = v.co - ORIGINE
            return (10.05 < p.dot(TANGENTE) < 11.70 and -.02 < p.dot(NORMALE) < .27
                    and 15.85 < p.z < 20.83)
        selection = {v for v in bm.verts if retenu(v)}
        if len(selection) != effectif or any((a in selection) != (b in selection)
                                              for a, b in (e.verts for e in bm.edges)):
            raise ValueError("Géométrie des deux baies du 107 à vérifier dans " + source.name)
        bmesh.ops.delete(bm, geom=[v for v in bm.verts if v not in selection], context='VERTS')
        abscisses = [(v.co - ORIGINE).dot(TANGENTE) for v in bm.verts]
        centre = .5 * (min(abscisses) + max(abscisses))
        double = bmesh.ops.duplicate(bm, geom=list(bm.verts) + list(bm.edges) + list(bm.faces))
        copie = [v for v in double['geom'] if isinstance(v, bmesh.types.BMVert)]
        for axe, verts in zip(AXES, (selection, copie)):
            bmesh.ops.translate(bm, verts=list(verts), vec=(axe-centre)*TANGENTE)
        mesh = bpy.data.meshes.new(nom)
        for mat in source.data.materials:
            mesh.materials.append(mat)
        bm.to_mesh(mesh)
        mesh.update()
        return mesh
    finally:
        bm.free()


def appliquer():
    scene = bpy.context.scene
    objets = scene.objects
    if objets.get(NOM) or not objets.get("Logis des Fanils • arcades et berceau du passage"):
        return {}
    maison, baies, vitres = (objets.get(n) for n in (MAISON, BAIES, VITRES))
    if not (maison and baies and vitres and baies.parent == maison and vitres.parent == baies):
        return {}
    # Vérifier qu'aucune baie n'est déjà placée sur les deux axes à compléter.
    for v in vitres.data.vertices:
        r = vitres.matrix_world @ v.co - ORIGINE
        if (abs(r.dot(NORMALE)) < .3 and 15.85 < r.z < 20.83
                and any(abs(r.dot(TANGENTE)-x) < .90 for x in AXES)):
            return {}
    cadres = _copier(baies, NOM, 280)
    verres = _copier(vitres, NOM + " • vitrage", 8)
    collection = objets["Logis des Fanils • arcades et berceau du passage"].users_collection[0]
    for mesh in (cadres, verres):
        ajout = bpy.data.objects.new(mesh.name, mesh)
        collection.objects.link(ajout)
        ajout.parent = maison
        ajout.matrix_parent_inverse = maison.matrix_world.inverted()
        ajout["msm_source"] = "Cour des Fanils, Georges Seguin (Okki), 2017. Baies reprises du 107."
    bpy.context.view_layer.update()
    return dict(baies_ajoutees=4, rangs=2, axes_m=list(AXES),
                faces_cadres=len(cadres.polygons), faces_vitrage=len(verres.polygons))
