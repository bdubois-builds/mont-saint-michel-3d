"""Ouvrages propres à la zone `maisons` : épis de faîtage de la maison de l'Artichaut.

La maison de l'Artichaut (PA00110489) existe déjà dans la maquette (« Maison de l'Artichaut · galerie sur rue »,
essentée, au-dessus de la Grande Rue vers s = 38-44) : rien n'est reconstruit ni masqué. Le module pose seulement
les épis de faîtage en forme d'artichaut qui donnent son nom à la maison (Wikipédia, d'après Legros 2005),
aux deux extrémités du faîtage, retrouvées par rayons verticaux sur la couverture existante.
"""
import bpy
from mathutils import Vector


def _faitage(rue, scene, nom_toit, bb, pas=.15):
    sonde = rue.Sonde(scene); pts = []
    x = bb[0]
    while x <= bb[2]:
        y = bb[1]
        while y <= bb[3]:
            r = sonde.rayon(Vector((x, y, bb[4] + 3.)), Vector((0, 0, -1)), 12.)
            if r and r[2] and r[2].name == nom_toit:
                pts.append(r[0].copy())
            y += pas
        x += pas
    if not pts:
        return None
    zmax = max(p.z for p in pts)
    haut = [p for p in pts if p.z > zmax - .06]
    # Le faîtage est la ligne des points les plus hauts : on prend ses deux bouts les plus éloignés.
    a, b = max(((p, q) for p in haut for q in haut), key=lambda c: (c[0] - c[1]).length)
    return a, b, zmax, len(pts)


def construire(scene, cfg, coll, rue):
    journal = []
    gabarits = bpy.data.collections.get("Habillage • gabarits du mobilier")
    for e in cfg.get("epis", []):
        f = _faitage(rue, scene, e["toit"], e["boite"])
        if not f:
            journal.append(dict(epis=e["nom"], etat="couverture introuvable")); continue
        a, b, zmax, n = f
        if (a - b).length < .5:
            journal.append(dict(epis=e["nom"], etat="faîtage trop court", longueur=round((a - b).length, 2))); continue
        gab = rue.importer_gabarit(e["glb"], cfg["kit"][e["glb"]], gabarits)
        d = (b - a).normalized(); n_mur = Vector((-d.y, d.x, 0))
        for i, p in enumerate((a + d * e.get("retrait", .12), b - d * e.get("retrait", .12))):
            q = p.copy(); q.z -= e.get("enfoncement", .03)
            ob = rue.poser(coll, gab, f"Épi de faîtage • Artichaut • {i}", q, n_mur)
            ob["msm_source"] = "épi en artichaut attesté par le nom de la maison (Wikipédia, Legros 2005) ; forme générée, interprétée"
        journal.append(dict(epis=e["nom"], faitage=[[round(c, 2) for c in a], [round(c, 2) for c in b]],
                            longueur=round((a - b).length, 2), zmax=round(zmax, 2), impacts=n, etat="posés", nombre=2))
    return journal
