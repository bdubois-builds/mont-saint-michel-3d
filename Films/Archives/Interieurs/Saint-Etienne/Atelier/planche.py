"""Planche de contact des douze cadrages fixes."""
from pathlib import Path
from reportlab.pdfgen.canvas import Canvas
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.pdfbase.pdfmetrics import registerFont
from reportlab.lib.colors import HexColor
import os,sys
R=Path(__file__).resolve().parents[1]
F=Path(os.environ.get('NOTO','/usr/share/fonts/truetype/noto'))
registerFont(TTFont('N',str(F/'NotoSans-Regular.ttf')))
registerFont(TTFont('T',str(F/'NotoSerif-Regular.ttf')))
registerFont(TTFont('B',str(F/'NotoSans-Bold.ttf')))
H=1454;W=1440
c=Canvas(sys.argv[1],pagesize=(W,H))
c.setTitle('Chapelle Saint-Étienne / Les douze points de vue')
def fill(h):c.setFillColor(HexColor(h))
def texte(x,y,t,k='N',s=17,co='#193034'):
    fill(co);c.setFont(k,s);c.drawString(x,H-y,t)
fill('#F4F1E9');c.rect(0,0,W,H,stroke=0,fill=1)
texte(45,47,'MONT-SAINT-MICHEL     /     ABBAYE     /     NIVEAU INTERMÉDIAIRE','B',14,'#8F532B')
texte(43,105,'Chapelle Saint-Étienne','T',47)
texte(1115,100,'DOUZE VUES     /     BLENDER CYCLES','B',14,'#8F532B')
noms=['Les quatre travées','La croix et les sept marches','Vers la porte occidentale','Le mur du midi','Depuis le palier du treuil','La Pietà','La table d’autel','Les ogives et leurs clefs','La peinture murale','La Roue à travers l’arc','La niche et les jours hauts','Plombs et barlotières']
for n,nom in enumerate(noms):
    x=45+n%3*456;y=140+n//3*315
    c.drawImage(str(R/'Rendus'/('Vue-%02d.jpg'%(n+1))),x,H-y-273.75,438,273.75)
    texte(x,y+298,'%02d'%(n+1),'B',15,'#8F532B');texte(x+33,y+298,nom,'N',16)
c.setStrokeColor(HexColor('#C9BDAA'));c.line(45,52,W-45,52)
texte(45,H-24,'Mont-Saint-Michel 3D     /     Restitution à partir des photographies et des plans de Corroyer et Gout','N',13,'#4A5B58')
texte(901,H-24,'Peinture murale     /     AlSepPhoenix, Wikimedia Commons, CC BY 4.0','N',13,'#4A5B58')
c.save()
