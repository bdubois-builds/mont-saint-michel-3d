"""Planche vectorielle, format A3. Les lignes correspondent aux triangles du modèle sans biseaux."""
from pathlib import Path
import json,sys
from reportlab.pdfgen.canvas import Canvas
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.pdfbase.pdfmetrics import registerFont,stringWidth
from reportlab.lib.pagesizes import A3,landscape
from reportlab.lib.colors import HexColor as cor
R=Path(__file__).resolve().parents[1]
geos=json.loads(Path(sys.argv[1]).read_text())
fonts=Path(sys.argv[2]) if len(sys.argv)>2 else Path('/usr/share/fonts/truetype/noto')
for k,t in {'s':'Sans-Regular','b':'Sans-Bold','r':'Serif-Regular'}.items():
    registerFont(TTFont(k,str(fonts/('Noto'+t+'.ttf'))))
W,H=landscape(A3)
c=Canvas(str(R/'Plan-et-coupes.pdf'),pagesize=(W,H))
c.setTitle('Saint-Martin • Plan et coupes de la maquette')
dark='#182E35';med='#536970';or1='#995B2D';fin='#C5C8C0';bleu='#287689'
c.setFillColor(cor('#FAF9F4'));c.rect(0,0,W,H,stroke=0,fill=1)
def txt(x,y,t,s=12,k='s',f=dark,center=False):
    if center:x-=stringWidth(t,k,s)/2
    c.setFont(k,s);c.setFillColor(cor(f));c.drawString(x,H-y,t)
def l(x,y,x1,y1,k=fin,e=.7):
    c.setLineWidth(e);c.setStrokeColor(cor(k));c.line(x,H-y,x1,H-y1)
def coupe(n,X,Y,s,leger=False):
    for nom,v in geos[n].items():
        k=dark
        if 'mortier' in nom.lower() or 'Joints' in nom:k=med
        if any(x in nom for x in ['Autel','Bancs','Menuiseries','bronze','Garde-corps','Croix']):k=or1
        if any(x in nom for x in ['Plombs','Grisaille']):k=bleu
        c.setStrokeColor(cor('#B0B7B3' if leger else k));c.setLineWidth(.34 if leger else (.6 if n=='plan' else .42))
        p=c.beginPath()
        for x,y,x2,y2 in v:p.moveTo(X+x*s,H-Y+y*s);p.lineTo(X+x2*s,H-Y+y2*s)
        c.drawPath(p)
def dim(x,y,d,t,vertical=False):
    c.saveState();c.translate(x,H-y)
    if vertical:c.rotate(90)
    c.setStrokeColor(cor(or1));c.setLineWidth(.7)
    c.line(0,0,d,0)
    for a in (0,d):c.line(a-4,-4,a+4,4);c.line(a,-6,a,6)
    c.setFont('b',12);c.setFillColor(cor(or1));c.drawCentredString(d/2,7,t);c.restoreState()
txt(45,43,'MONT-SAINT-MICHEL     /     RESTITUTION 3D',11,'b',or1)
txt(995,43,'ABBAYE     /     ÉTAPE 09',11,'b',or1)
l(45,60,1146,60)
txt(44,107,'Crypte Saint-Martin',35,'r')
txt(789,103,'Plan et coupes extraits de la géométrie Blender',14,'s',med)
l(45,127,1146,127);l(690,146,690,706);l(715,418,1146,418)
txt(45,161,'01     /     PLAN À 0,89 M DU SOL',12,'b',or1)
txt(716,161,'02     /     COUPE A    .    DANS L’AXE DE L’AUTEL',12,'b',or1)
txt(716,451,'03     /     COUPE B    .    SOUS LE BERCEAU',12,'b',or1)
s=34;X=366;Y=408
coupe('sol',X,Y,s,True);coupe('plan',X,Y,s)
for i in range(5):l(X+(2.565+i*.26)*s,Y-3.70*s,X+(2.565+i*.26)*s,Y-2.43*s,med,.6)
c.setDash(4,4)
l(177,Y+.32*s,653,Y+.32*s,bleu,.65)
l(X-1.128*s,212,X-1.128*s,590,bleu,.65)
c.setDash()
for x in (168,662):txt(x,Y+.32*s+4,'A',12,'b',bleu,True)
for y in (203,606):txt(X-1.128*s,y,'B',12,'b',bleu,True)
txt(380,368,'Salle',13,'r',med,True);txt(532,392,'Abside',11,'s',med,True)
txt(205,505,'Ouest',11,'s',med,True);txt(75,571,'Cour',10,'s',med,True)
txt(460,277,'1',11,'b',or1,True)
l(468,286,468,262,or1)
txt(587,390,'2',11,'b',or1,True)
l(578,392,558,407,or1)
dim(X-4.36*s,631,7.78*s,'7,78 m')
dim(158,Y+4.29*s,8.58*s,'8,58 m',True)
l(X-4.36*s,577,X-4.36*s,624);l(X+3.42*s,579,X+3.42*s,624)
for i in range(5):
    c.setFillColor(cor(dark if not i%2 else fin));c.rect(46+i*s,H-693,s,6,stroke=0,fill=1)
for i in (0,1,5):txt(46+i*s,680,str(i)+(' m' if i==5 else ''),10,'s',med,True)
txt(295,690,'1    Départ du passage',11,'b',or1)
txt(489,690,'2    Autel',11,'b',or1)
coupe('coupe',942,379,22.5)
txt(741,401,'OUEST',9,'b',med);txt(1091,401,'EST',9,'b',med)
coupe('travers',926,684,26.5)
dim(1086,684,7.86*26.5,'7,86 m',True)
l(936,684,1078,684);l(950,684-7.86*26.5,1078,684-7.86*26.5)
txt(772,701,'SUD',9,'b',med);txt(1031,701,'NORD',9,'b',med)
l(45,722,1146,722)
txt(45,751,'LECTURE',11,'b',or1)
txt(45,776,'Les traits fins du plan proviennent d’une coupe à 0,40 m. Les marches sont projetées.',12,'s',med)
txt(45,795,'La barre d’échelle concerne le plan. Les deux coupes sont représentées à des échelles différentes.',12,'s',med)
txt(714,751,'SOURCES',11,'b',or1)
txt(714,776,'É. Corroyer, 1877, fig. 16   /   P. Gout, 1910, fig. 54 et 244',12,'s',med)
txt(714,795,'Cotes de la restitution. Les passages sont partiels.',12,'s',med)
c.showPage();c.save()
