"""Une feuille A4 de coupes appariées à six altitudes, en coordonnées monde."""
import argparse
from pathlib import Path

import numpy as np
from reportlab.lib import colors
from reportlab.lib.pagesizes import A4, landscape
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.pdfgen.canvas import Canvas

from mesurer import triangles
from profils import LIMITES, N, bilan, coupe, famille, rayons, sommets, sous_ensemble


# Un niveau du premier ensemble de sondes pour chaque détail. La même
# échelle sert à l'avant et l'après. Elle peut changer entre deux détails.
COUPES = [
    ("E03", 107.40, "Stair tower · spire"),
    ("E03", 105.70, "Stair tower · gables"),
    ("E05", 103.60, "Outer buttress"),
    ("M10", 104.30, "Intermediate pier"),
    ("I05", 108.35, "Clerestory"),
    ("R06", 94.45, "Chapel terrace"),
]
MULTIPLE = 15
THETA = np.arange(N*MULTIPLE)*2*np.pi/(N*MULTIPLE)
DIRECTIONS = np.stack([np.cos(THETA), np.sin(THETA)], axis=1)


def echantillons(axes, tri):
    mini, maxi = tri.min(axis=1), tri.max(axis=1)
    valeurs = []
    for ident, z, _ in COUPES:
        bas, limite = LIMITES[famille(ident)]
        local, zmin, zmax = sous_ensemble(tri, mini, maxi, axes[ident], limite, bas)
        seg = coupe(local[(zmin <= z) & (zmax > z)], z)
        valeurs.append(rayons(seg, DIRECTIONS, limite))
    return valeurs


def dessiner(dest, data):
    fontes = Path("/usr/share/fonts/truetype/liberation")
    for nom, suffixe in (("R", "Sans-Regular"), ("B", "Sans-Bold"), ("T", "Serif-Regular")):
        pdfmetrics.registerFont(TTFont(nom, str(fontes/f"Liberation{suffixe}.ttf")))
    w, h = landscape(A4)
    fond, encre, gris = "#FCFBF7", "#142F36", "#4B6268"
    ref, bord, cuivre, vert = "#E2E5E1", "#43525C", "#B0481A", "#007468"
    ligne = "#D3DAD6"
    c = Canvas(str(dest), pagesize=(w, h), pageCompression=1)
    c.setTitle("Pinnacles of the choir | Mont-Saint-Michel")
    c.setAuthor("La Traversée du Mont-Saint-Michel")
    c.setLineJoin(1)
    c.setLineCap(1)

    def ecrire(x, y, txt, taille=9, police="R", couleur=encre, align="g"):
        c.setFont(police, taille)
        c.setFillColor(colors.HexColor(couleur))
        fonction = {"g": c.drawString, "d": c.drawRightString, "m": c.drawCentredString}[align]
        fonction(x, y, txt)

    def trait(x, y, x2, y2, couleur, largeur=.6):
        c.setLineWidth(largeur)
        c.setStrokeColor(colors.HexColor(couleur))
        c.line(x, y, x2, y2)

    def rectangle(x, y, a, b, couleur):
        c.setFillColor(colors.HexColor(couleur))
        c.rect(x, y, a, b, fill=1, stroke=0)

    def tracer(x, y, echelle, valeurs, couleur, largeur, aplat=False):
        # Le contour extérieur peut comporter des sauts aux saillies des
        # crochets. Un blanc signale un angle sans intersection avec la pierre.
        pts = DIRECTIONS * valeurs[:, None] * echelle + (x, y)
        p = c.beginPath()
        continu = np.isfinite(valeurs).all()
        depart = True
        for a, b in pts:
            if not np.isfinite(a):
                depart = True
                continue
            if depart:
                p.moveTo(a, b)
                depart = False
            else:
                p.lineTo(a, b)
        if continu:
            p.close()
        c.setFillColor(colors.HexColor(ref))
        c.setLineWidth(largeur)
        c.setStrokeColor(colors.HexColor(couleur))
        c.drawPath(p, stroke=1, fill=int(aplat and continu))

    marge, espace = 32, 21
    rectangle(0, 0, w, h, fond)
    rectangle(0, h-84, w, 84, encre)
    ecrire(marge, h-24, "MONT-SAINT-MICHEL    /    ABBEY CHURCH    /    HORIZONTAL SECTIONS",
           8, "B", "#D9C196")
    ecrire(marge, h-60, "Pinnacles of the choir", 30, "T", fond)
    x = w-353
    for i, (color, txt) in enumerate(((ref, "Drone survey"), ("#FFAF87", "Before"), ("#73DECB", "Revised"))):
        x0 = x + 113*i
        if i:
            trait(x0, h-32, x0+18, h-32, color, 2)
        else:
            rectangle(x0, h-36, 18, 8, color)
        ecrire(x0+26, h-35, txt, 9.5, "B", fond)
    ecrire(x, h-59, "Looking down. Each pair shares a scale and a fixed centre.", 9.7, "R", fond)

    cell = (w-2*marge-2*espace)/3
    for j, ((nom, z, titre), r) in enumerate(zip(COUPES, data)):
        gauche = marge+(j % 3)*(cell+espace)
        haut = h-109-(j//3)*211
        droite = gauche+cell
        cx, cy = gauche+cell/2, haut-85
        ecrire(gauche, haut-1, nom, 9, "B", vert)
        ecrire(gauche+27, haut-2, titre, 13.2, "T")
        ecrire(droite, haut-1, f"{z:.2f} m", 8.8, "B", gris, "d")
        trait(gauche, haut-10, droite, haut-10, ligne)
        echelle = (cell*.222)/np.nanmax(r)
        valeurs = bilan(r[::MULTIPLE])
        for k, (x, teinte, mot, cle) in enumerate(((gauche+cell*.24, cuivre, "Before", "avant"),
                                                  (gauche+cell*.76, vert, "Revised", "apres")), 1):
            tracer(x, cy, echelle, r[:, 0], bord, .9, True)
            tracer(x, cy, echelle, r[:, k], teinte, 1.45)
            trait(x-2, cy, x+2, cy, gris)
            trait(x, cy-2, x, cy+2, gris)
            ecart = valeurs[cle+"_mediane_m"]*100
            ecrire(x, haut-164, f"{mot}    {ecart:.1f} cm", 9.7, "B", teinte, "m")
        unite = next(u for u in (1., .5, .25, .10, .05) if u*echelle <= 34)
        l = unite*echelle/2
        yy = haut-162
        trait(cx-l, yy, cx+l, yy, gris, 1.)
        for xx in (cx-l, cx, cx+l):
            trait(xx, yy-1, xx, yy+2, gris, .8)
        ecrire(cx, yy-10, f"{unite:g} m", 7.8, "R", gris, "m")
        if j % 3 != 2:
            trait(droite+espace/2, haut, droite+espace/2, haut-170, ligne)
    trait(marge, 46, w-marge, 46, ligne)
    ecrire(marge, 31, "Values show the median absolute difference in radius over up to 48 common directions per cut. The outlines use 720 directions. Elevations are in project metres.", 8.7)
    ecrire(marge, 16, "Drones-Center, 2022 · Centre des monuments nationaux · CC BY 4.0. These sections compare the model with its fitting source. Fine carving may be softened in the scan.", 8.3, "R", gris)
    c.linkURL("https://sketchfab.com/3d-models/le-mont-saint-michel-1ee28153b0954635999a2c897c0fad59", (marge,12,marge+202,27))
    c.linkURL("https://creativecommons.org/licenses/by/4.0/", (marge+202,12,marge+248,27))
    c.showPage()
    c.save()


def main():
    p = argparse.ArgumentParser(description=__doc__)
    for k in ("glb", "recalage", "axes", "avant", "apres", "sortie"):
        p.add_argument(k, type=Path)
    args = p.parse_args()
    axes = sommets(args.axes)
    vues = [echantillons(axes, triangles(args.glb, args.recalage))]
    for fichier in (args.avant, args.apres):
        with np.load(fichier, allow_pickle=False) as archive:
            vues.append(echantillons(axes, archive["triangles"]))
    dessiner(args.sortie, np.stack(vues, axis=-1))


if __name__ == "__main__":
    main()
