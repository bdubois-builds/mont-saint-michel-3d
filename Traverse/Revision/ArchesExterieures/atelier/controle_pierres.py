"""Audit hors scène des nouveaux objets du fichier livré. Exécuter avec Blender ou bpy."""
import hashlib
import json
import os
from pathlib import Path

os.environ.setdefault("OMP_NUM_THREADS", "1")
os.environ.setdefault("OPENBLAS_NUM_THREADS", "1")
import bpy
import numpy as np

RACINE = Path(__file__).resolve().parents[1]
EXCLUS = {"Logis abbatiaux • front méridional", "Tribunes et bâtiments monastiques"}
SEUILS = dict(volume_m3=1e-12, longueur_m=1e-8, aire_m2=1e-12, aire_uv=1e-11)


def lire(elements, attribut, n=1, type_="i4"):
    a = np.empty((len(elements), n), type_)
    elements.foreach_get(attribut, a.ravel())
    return a if n > 1 else a.ravel()


def composantes(taille, aretes):
    """Regrouper les sommets des pièces d'après les arêtes, sans soudure par proximité."""
    groupe = np.arange(taille, dtype=np.int32)
    while True:
        a, b = groupe[aretes].T
        if np.array_equal(a, b):
            break
        np.minimum.at(groupe, np.maximum(a, b), np.minimum(a, b))
        groupe = groupe[groupe]
    return np.unique(groupe, return_inverse=True)


def mesurer(objet):
    m = objet.data
    xyz = lire(m.vertices, "co", 3, "f4").astype(float)
    xyz = xyz @ np.asarray(objet.matrix_world)[:3, :3].T
    aretes = lire(m.edges, "vertices", 2)
    racines, pieces = composantes(len(xyz), aretes)
    # L'origine locale de chaque pièce évite les soustractions de grands volumes
    # quand la moulure mesure quelques mm mais se trouve à plus de 100 m du sol.
    xyz -= xyz[racines[pieces]]
    sommets = lire(m.loops, "vertex_index")
    indices = lire(m.loops, "edge_index")
    debut = lire(m.polygons, "loop_start")
    suivant = np.arange(1, len(sommets)+1)
    suivant[np.r_[debut[1:], len(sommets)]-1] = debut
    pieces_aretes = pieces[aretes[:, 0]]
    pieces_faces = pieces[sommets[debut]]
    triangles = lire(m.loop_triangles, "vertices", 3)
    groupestri = pieces[triangles[:, 0]]
    a, b, c = xyz[triangles].transpose(1, 0, 2)
    produits = np.einsum("ij,ij->i", a, np.cross(b, c))
    volumes = np.bincount(groupestri, produits / 6, minlength=len(racines))
    longueurs = np.linalg.norm(xyz[aretes[:, 1]] - xyz[aretes[:, 0]], axis=1)
    aires_tri = .5 * np.linalg.norm(np.cross(b-a, c-a), axis=1)
    aires = np.bincount(lire(m.loop_triangles, "polygon_index"), aires_tri, minlength=len(debut))
    usages = np.bincount(indices, minlength=len(aretes))
    sens = np.where(aretes[indices, 0] == sommets, 1, -1)
    somme_sens = np.bincount(indices, sens, minlength=len(aretes))
    anomalies = {}
    def verifier(nom, masque, groupes):
        if masque.any():
            idx = np.flatnonzero(masque)
            anomalies[nom] = dict(nombre=len(idx), exemples=idx[:10].tolist(),
                                  premiers_sommets_des_pieces=racines[np.unique(groupes[idx])].tolist())

    verifier("sommets_non_finis", ~np.isfinite(xyz).all(axis=1), pieces)
    verifier("volumes_negatifs", volumes < -SEUILS["volume_m3"], np.arange(len(racines)))
    verifier("volumes_nuls_ou_non_finis", ~np.isfinite(volumes) | (abs(volumes) <= SEUILS["volume_m3"]),
             np.arange(len(racines)))
    verifier("aretes_de_longueur_nulle", longueurs <= SEUILS["longueur_m"], pieces_aretes)
    verifier("aretes_libres", usages == 0, pieces_aretes)
    verifier("bords_ouverts", usages == 1, pieces_aretes)
    verifier("aretes_plus_de_deux_faces", usages > 2, pieces_aretes)
    verifier("orientations_incoherentes", (usages == 2) & (somme_sens != 0), pieces_aretes)
    verifier("faces_degenerees", ~np.isfinite(aires) | (aires <= SEUILS["aire_m2"]), pieces_faces)
    verifier("triangles_degeneres", aires_tri <= SEUILS["aire_m2"], groupestri)
    verifier("faces_sans_materiau", lire(m.polygons, "material_index") >= len(m.materials), pieces_faces)
    couches = {}
    if not m.uv_layers:
        anomalies["uv_absents"] = dict(nombre=len(debut))
    for couche in m.uv_layers:
        u, v = lire(couche.data, "uv", 2, "f4").astype(float).T
        aire_uv = .5 * np.abs(np.add.reduceat(u*v[suivant] - v*u[suivant], debut))
        verifier("uv_aplatis_ou_non_finis_" + couche.name,
                 ~np.isfinite(aire_uv) | (aire_uv <= SEUILS["aire_uv"]), pieces_faces)
        couches[couche.name] = dict(faces=len(aire_uv), aire_uv_min=float(aire_uv.min()))
    return dict(pieces=len(racines), sommets=len(xyz), aretes=len(aretes), faces=len(debut),
                triangles=len(triangles), volumes_positifs=int((volumes > SEUILS["volume_m3"]).sum()),
                volume_min_m3=float(volumes.min()), volume_max_m3=float(volumes.max()),
                aire_min_m2=float(aires.min()), longueur_min_m=float(longueurs.min()),
                uv=couches, anomalies=anomalies)


def controler():
    dossier = RACINE / "mesures"
    journal = json.loads((dossier / "operations.json").read_text(encoding="utf-8"))
    cible = RACINE / journal["fichier"]
    with cible.open("rb") as flux:
        sha = hashlib.file_digest(flux, "sha256").hexdigest()
    if sha != journal["sha256"]:
        raise ValueError("Le fichier diffère de celui décrit dans operations.json")
    noms = sorted(set(journal["zones"]) - EXCLUS)
    if not noms:
        raise ValueError("Aucun objet à contrôler")
    with bpy.data.libraries.load(str(cible)) as (src, dst):
        dst.objects = noms.copy()
    details = {}
    for nom, obj in zip(noms, dst.objects):
        if not obj or obj.type != "MESH":
            raise ValueError("Maillage absent pour " + nom)
        details[nom] = mesurer(obj)
    totaux = {k: sum(o[k] for o in details.values()) for k in
              ("pieces", "volumes_positifs", "sommets", "aretes", "faces", "triangles")}
    alertes = [nom for nom, o in details.items() if o["anomalies"]]
    bilan = dict(fichier=cible.name, sha256=sha, version_bpy=list(bpy.app.version),
                 methode="Pièces connexes par les arêtes du maillage enregistré. Volume signé par "
                         "triangulation de chaque pièce. Aire UV par polygone et par couche. "
                         "Les contacts entre pièces et les auto-intersections ne sont pas évalués.",
                 exclus=sorted(EXCLUS), seuils=SEUILS, objets=len(details), totaux=totaux,
                 alertes=alertes, par_objet=details)
    (dossier / "pierres.json").write_text(json.dumps(bilan, ensure_ascii=False, indent=2,
                                                    allow_nan=False) + "\n", encoding="utf-8")
    print(totaux, alertes)
    if alertes:
        raise RuntimeError("Contrôler les anomalies dans mesures/pierres.json")


if __name__ == "__main__":
    controler()
