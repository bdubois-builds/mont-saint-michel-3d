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
c.setTitle('Notre-Dame-sous-Terre / Les douze points de vue')
def fill(h):c.setFillColor(HexColor(h))
def texte(x,y,t,k='N',s=17,co='#193034'):
    fill(co);c.setFont(k,s);c.drawString(x,H-y,t)
fill('#F4F1E9');c.rect(0,0,W,H,stroke=0,fill=1)
texte(45,47,'MONT-SAINT-MICHEL     /     ABBAYE     /     SOUS LE PARVIS OCCIDENTAL','B',14,'#8F532B')
texte(43,105,'Notre-Dame-sous-Terre','T',47)
texte(1115,100,'DOUZE VUES     /     BLENDER CYCLES','B',14,'#8F532B')
noms=['La nef sud','Les deux chœurs','Les arcades de brique','Le rocher apparent','La nef nord et les tribunes','Le panneau peint','Les bancs et le revers ouest','Le passage nord','La porte occidentale','Les voûtes en berceau','Les lits de schiste','La pile du chevet']
for n,nom in enumerate(noms):
    x=45+n%3*456;y=140+n//3*315
    c.drawImage(str(R/'Rendus'/('Vue-%02d.jpg'%(n+1))),x,H-y-273.75,438,273.75)
    texte(x,y+298,'%02d'%(n+1),'B',15,'#8F532B');texte(x+33,y+298,nom,'N',16)
c.setStrokeColor(HexColor('#C9BDAA'));c.line(45,52,W-45,52)
texte(45,H-24,'Mont-Saint-Michel 3D     /     Plan CEM (2025), Corroyer, Gout, photographies et archives POP','N',13,'#4A5B58')
texte(892,H-24,'Notre-Dame-sous-Terre     /     Scènes 17     /     Restitution interprétée','N',13,'#4A5B58')
c.save()
