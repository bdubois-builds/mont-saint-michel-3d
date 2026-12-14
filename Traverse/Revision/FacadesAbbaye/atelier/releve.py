"""Mesurer la façade nord de la Merveille dans le relevé Drones-Center.

Exemple d'appel avec le fichier recalage_Drones.json à côté du modèle

    python releve.py /dossier/Drones-Center.glb --sortie inspection

NumPy est nécessaire. Pillow sert uniquement aux vues de contrôle. L'option
--sans-images calcule les coupes sans lire les atlas. Aucun appel à Blender.

Le CSV est en mètres dans le repère du projet. X augmente vers l'est et Z
est l'altitude IGN69. P est la saillie vers la mer par rapport au nu du mur
du script historique Marche/scripts/merveille.py. Une valeur négative mesure
un retrait. Les axes sont lus sur le relevé, de l'est vers l'ouest dans
chaque salle, avec une numérotation à partir de zéro. Les colonnes latérales
sont à 40 cm de l'axe. L'abscisse des paires basses peut différer de celle
de la verrière supérieure. La mesure est une médiane locale de la première
surface visible depuis le nord et peut donc tomber sur une barre ou un meneau.
Le pas de la grille ne donne pas la précision du relevé. Les vues issues
des atlas servent à l'inspection du modèle et ne sont pas des photos autonomes.
"""
import argparse
import csv
from io import BytesIO
import json
from pathlib import Path
import struct

import numpy as np


PX = 40
X_MAX, Z_MAX = 40., 82.5
W, H = 75 * PX, 15 * PX
PENTE = .104
NORMALE = np.hypot(1., PENTE)
# Abscisses X monde mesurées sur les textures, indépendamment des axes
# théoriques du script de modélisation. Chaque paire donne le bas et le haut.
AXES = {
    "Chevaliers": (39.98, [(-2.35, -2.35), (-5.48, -5.91), (-10.15, -9.77),
                           (-13.72, -13.50), (-17.57, -17.28), (-21.30, -21.11),
                           (-25.43, -25.00)]),
    "Hôtes": (38.86, [(x, x) for x in (33.40, 28.50, 23.50, 18.55, 13.50, 8.55, 3.50)]),
}


class Releve:
    """Lecture des primitives triangulaires du GLB d'origine.

    Le calage fourni par recaler_drones.py s'applique aux positions brutes,
    avant toute transformation des nœuds de la scène Sketchfab.
    """
    def __init__(self, chemin, calage):
        self.chemin = chemin
        self.t = np.asarray(json.loads(calage.read_text(encoding="utf-8"))["raw_to_local"])
        with chemin.open("rb") as fichier:
            magic, version, _, n, nature = struct.unpack("<4sIII4s", fichier.read(20))
            if (magic, version, nature) != (b"glTF", 2, b"JSON"):
                raise ValueError("Le fichier attendu est le GLB Drones-Center d'origine.")
            self.meta = json.loads(fichier.read(n))
            if struct.unpack("<I4s", fichier.read(8))[1] != b"BIN\x00":
                raise ValueError("Le tampon binaire incorporé est absent.")
            self.debut = fichier.tell()

    def tableau(self, indice):
        a = self.meta["accessors"][indice]
        b = self.meta["bufferViews"][a["bufferView"]]
        adresse = self.debut + b.get("byteOffset", 0) + a.get("byteOffset", 0)
        dtype = np.dtype({5126: "<f4", 5125: "<u4", 5123: "<u2"}[a["componentType"]])
        dim = {"VEC3": 3, "VEC2": 2, "SCALAR": 1}[a["type"]]
        pas = b.get("byteStride", dim*dtype.itemsize)
        taille = (a["count"]-1)*pas + dim*dtype.itemsize
        bloc = np.memmap(self.chemin, mode="r", dtype="u1", offset=adresse, shape=(taille,))
        return np.ndarray((a["count"], dim), dtype=dtype, buffer=bloc,
                          strides=(pas, dtype.itemsize))

    def atlas(self, indice):
        from PIL import Image
        source = self.meta["textures"][indice]["source"]
        b = self.meta["bufferViews"][self.meta["images"][source]["bufferView"]]
        with self.chemin.open("rb") as fichier:
            fichier.seek(self.debut + b.get("byteOffset", 0))
            with Image.open(BytesIO(fichier.read(b["byteLength"]))) as im:
                im.draft("RGB", (3800, 3800))
                return np.array(im.convert("RGB"))

    def facades(self):
        par_atlas = {}
        for mesh in self.meta["meshes"]:
            for prim in mesh["primitives"]:
                attrs = prim["attributes"]
                xyz = self.tableau(attrs["POSITION"]) @ self.t[:3, :3].T + self.t[:3, 3]
                x, y, z = xyz.T
                garder = ((x > -34) & (x < 39.5) & (z >= 67.5) & (z <= Z_MAX)
                          & (np.abs(y-PENTE*x-40) < 3.55))
                if not garder.any():
                    continue
                faces = self.tableau(prim["indices"]).reshape(-1, 3)
                faces = faces[garder[faces].any(1)]
                uv = self.tableau(attrs["TEXCOORD_0"])
                mat = self.meta["materials"][prim["material"]]
                tex = mat["pbrMetallicRoughness"]["baseColorTexture"]["index"]
                par_atlas.setdefault(tex, []).append(np.concatenate((xyz[faces], uv[faces]), axis=2))
        if not par_atlas:
            raise ValueError("Aucune primitive dans le cadre, vérifier le recalage et le GLB.")
        return par_atlas


def projeter(triangles, profondeur, vue, atlas):
    """Interpolation barycentrique des positions et UV, avec test de profondeur."""
    u = (X_MAX-triangles[:, :, 0])*PX
    v = (Z_MAX-triangles[:, :, 2])*PX
    x0 = np.floor(u.min(1)).astype(int).clip(0, W-1)
    x1 = np.ceil(u.max(1)).astype(int).clip(0, W-1)
    y0 = np.floor(v.min(1)).astype(int).clip(0, H-1)
    y1 = np.ceil(v.max(1)).astype(int).clip(0, H-1)
    nx = x1-x0+1
    effectifs = nx*(y1-y0+1)
    ids = np.repeat(np.arange(len(effectifs)), effectifs)
    indices = np.arange(len(ids))-(np.cumsum(effectifs)-effectifs)[ids]
    px, py = x0[ids]+indices%nx[ids], y0[ids]+indices//nx[ids]
    a,b,c = u[ids].T
    d,e,f = v[ids].T
    den = (e-f)*(a-c)+(c-b)*(d-f)
    den[np.abs(den) < 1.e-12] = np.nan
    w0 = ((e-f)*(px-c)+(c-b)*(py-f))/den
    w1 = ((f-d)*(px-c)+(a-c)*(py-f))/den
    w2 = 1.-w0-w1
    bon = (w0 >= -1.e-9) & (w1 >= -1.e-9) & (w2 >= -1.e-9)
    poids = np.stack((w0[bon], w1[bon], w2[bon]), axis=1)
    points = np.einsum("ij,ijk->ik", poids, triangles[ids[bon]])
    px, py = px[bon], py[bon]
    avant = points[:, 1] - PENTE*points[:, 0]
    np.maximum.at(profondeur, (py, px), avant)
    if vue is not None:
        visibles = avant == profondeur[py, px]
        uu, vv = points[visibles, 3:5].T
        haut, large = atlas.shape[:2]
        vue[py[visibles], px[visibles]] = atlas[(vv*haut).astype(int)%haut, (uu*large).astype(int)%large]


def coupes(profondeur, chemin):
    def lire(x, z, origine):
        i, j = round((Z_MAX-z)*PX), round((X_MAX-x)*PX)
        fenetre = profondeur[i-1:i+2, j-4:j+5]
        echantillon = fenetre[np.isfinite(fenetre)]
        if not len(echantillon):
            return ""
        return round(float((np.median(echantillon)-origine)/NORMALE), 3)

    with chemin.open("w", encoding="utf-8", newline="") as fichier:
        table = csv.writer(fichier, lineterminator='\n')
        table.writerow(("salle","travee","z","x","p_axe","p_x_moins_0_40","p_x_plus_0_40"))
        for salle, (origine, axes) in AXES.items():
            for j, (bas, haut) in enumerate(axes):
                for z in np.arange(68., 78.251, .125):
                    x = bas if z < 74.5 else haut
                    table.writerow((salle, j, z, x, *(lire(x+dx, z, origine) for dx in (0., -.4, .4))))


def images(vue, sortie):
    from PIL import Image, ImageDraw
    fac = Image.fromarray(vue)
    fac.save(sortie/"mur.jpg", quality=94)
    for j in (0, 1):
        page = fac.crop((j*37*PX, 0, (j+1)*37*PX, H))
        d = ImageDraw.Draw(page)
        for x in range(37):
            d.text((x*PX, 4), str(int(X_MAX)-j*37-x), fill="white", stroke_fill="black", stroke_width=1)
            d.line((x*PX, 20, x*PX, 27), fill="white")
        for z in range(68, 83):
            y = (Z_MAX-z)*PX
            d.text((2, y-6), str(z), fill="white", stroke_fill="black", stroke_width=1)
            d.line((18, y, 28, y), fill="white")
        page.save(sortie/f"zone{j}.jpg", quality=92)


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("glb", type=Path)
    parser.add_argument("--recalage", type=Path, help="Par défaut, recalage_Drones.json à côté du GLB.")
    parser.add_argument("--sortie", type=Path, default=Path.cwd())
    parser.add_argument("--sans-images", action="store_true")
    args = parser.parse_args()
    source = Releve(args.glb, args.recalage or args.glb.with_name("recalage_Drones.json"))
    profondeur = np.full((H, W), -np.inf)
    vue = None if args.sans_images else np.zeros((H, W, 3), dtype="u1")
    for indice, lots in source.facades().items():
        atlas = source.atlas(indice) if vue is not None else None
        for lot in lots:
            for i in range(0, len(lot), 600):
                projeter(lot[i:i+600], profondeur, vue, atlas)
        del atlas
    args.sortie.mkdir(exist_ok=True, parents=True)
    coupes(profondeur, args.sortie/"coupes.csv")
    if vue is not None:
        images(vue, args.sortie)


if __name__ == "__main__":
    main()
