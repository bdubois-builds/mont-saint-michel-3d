"""Composer la planche avec les pixels des six rendus de contrôle."""
from io import BytesIO

import fitz
import livret as l
from livret import R, tx, rect, crop, im, trait, ink, bg, gold, slate, terr


def planche():
    l.W, l.H = 1040, 1012
    flux = BytesIO()
    l.c = l.canvas.Canvas(flux, pagesize=(l.W, l.H))
    rect(0, 0, l.W, l.H, bg)
    rect(0, 0, l.W, 89, ink)
    tx(30, 28, 'MONT-SAINT-MICHEL     /     LA TRAVERSÉE', 11, 'b', gold)
    tx(29, 66, 'Les baies et les arcades de l’abbaye', 34, 'r', bg)
    tx(1010, 62, 'BLENDER 4.5     /     CYCLES', 11, 'b', gold, 'd')
    for x, titre, nom in [(30, 'Avant', 'Traverse-Textures.blend'), (526, 'Après', 'Traverse-Facades.blend')]:
        tx(x, 124, titre, 23, 'r')
        tx(x+484, 123, nom, 12, 's', slate, 'd')
    vues = [
        (37, (62, 45, 860, 423), 'Salle des Chevaliers',
         'Les deux oculi et les deux rangs de petits arcs de part et d’autre du mur plein'),
        (40, (26, 80, 925, 455), 'Salle des Hôtes',
         'Les lancettes sous le grand arc et la baie haute au-dessus du glacis'),
        (4, (160, 62, 594, 292), 'Terrasse ouest',
         'Les appuis des petits jours et les dalles qui remontent à droite')]
    for i, (n, zone, titre, leg) in enumerate(vues):
        y = 140 + 283*i
        for x, d in zip((30, 526), ('avant', 'apres')):
            crop(im(n, d), x, y, 484, 238, zone)
        tx(30, y+262, '%02d    /    '%n + titre.upper(), 11, 'b', terr)
        tx(251, y+263, leg, 14, 's', ink, lim=757)
    trait(30, 984, 980)
    tx(30, 1002, 'Détails des rendus à caméra, exposition et éclairage identiques dans chaque paire.', 11, 's', slate)
    tx(1010, 1002, '12 VUES DANS COMPARER.HTML', 10, 'b', slate, 'd')
    l.c.showPage()
    l.c.save()
    with fitz.open(stream=flux.getvalue(), filetype='pdf') as doc:
        doc[0].get_pixmap(matrix=fitz.Matrix(1.8, 1.8)).save(str(R/'Avant-apres.png'))


if __name__ == '__main__':
    planche()
