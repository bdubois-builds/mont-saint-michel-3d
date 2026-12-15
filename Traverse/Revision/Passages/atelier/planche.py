"""Trois comparaisons tirées des mêmes rendus Cycles, sans étalonnage supplémentaire."""
import livret as a
from album import DOSSIER
from reportlab.pdfgen.canvas import Canvas
from io import BytesIO
import fitz

def produire(r):
    fichier=BytesIO()
    a.H=1163
    a.c=Canvas(fichier,pagesize=(a.W,a.H))
    a.c.setTitle('Mont-Saint-Michel · Trois reprises')
    a.cadre(0,0,a.W,a.H,a.ivoire)
    a.rubrique(34,33,'La Traversée     /     Mont-Saint-Michel')
    a.txt(966,33,'BLENDER 4.5     /     CYCLES',10.4,'B',a.vert,True)
    a.ligne(34,46,932)
    a.txt(34,93,'La pierre et les passages',36,'T')
    a.rubrique(34,127,'Avant    /    Pinacles')
    a.rubrique(509,127,'Après    /    Passages')
    for k,y,t,desc in [('D1-Oculus',138,'01    Le pignon sud','L’oculus et le pignon partagent le même éclairage extérieur.'),
                        ('04-Jardin',558,'02    Le jardin','Une seule couvertine jointée sépare les deux volées.'),
                        ('D2-Porte',822,'03    L’avant-porte','L’arc retrouvé dans le relevé drone encadre les tours du Châtelet.')]:
        if k=='D2-Porte':
            # Les deux fenêtres de lecture découpent la même région du rendu.
            h=241
            for x,d in [(34,'avant'),(509,'apres')]:
                c=a.c;c.saveState()
                p=c.beginPath();p.rect(x,a.H-y-h,457,h)
                c.clipPath(p,stroke=0)
                a.img(r/d/(k+'.png'),x,y-95,457,379)
                c.restoreState()
        else:
            for x,d in [(34,'avant'),(509,'apres')]:
                h=a.img(r/d/(k+'.png'),x,y,457,384)-y
        a.txt(34,y+h+30,t,17.5,'T')
        a.txt(966,y+h+30,desc,13,'R',a.gris,True)
        a.ligne(34,y+h+49,932)
    a.txt(34,1142,'Extérieurs d’après Drones-Center pour le CMN, 2022 · CC BY 4.0   /   Relief © IGN   /   © contributeurs OpenStreetMap',10,'R',a.gris)
    a.c.showPage()
    a.c.save()
    with fitz.open(stream=fichier.getvalue(),filetype='pdf') as d:
        d[0].get_pixmap(matrix=fitz.Matrix(2,2),alpha=False).save(str(r/'Trois-vues.png'))
if __name__=='__main__':produire(DOSSIER)
