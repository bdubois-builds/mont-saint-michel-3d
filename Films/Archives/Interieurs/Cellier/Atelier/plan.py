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
c.setTitle('Cellier • Plan et coupes de la maquette')
dark='#182E35';med='#536970';or1='#995B2D';fin='#C5C8C0';bleu='#287689'
c.setFillColor(cor('#FAF9F4'));c.rect(0,0,W,H,stroke=0,fill=1)
def txt(x,y,t,s=12,k='s',f=dark,center=False):
    if center:x-=stringWidth(t,k,s)/2
    c.setFont(k,s);c.setFillColor(cor(f));c.drawString(x,H-y,t)
def l(x,y,x1,y1,k=fin,e=.7):
    c.setLineWidth(e);c.setStrokeColor(cor(k));c.line(x,H-y,x1,H-y1)
def coupe(n,X,Y,s,leger=False):
    for nom,v in geos[n].items():
        k=dark if nom.startswith('CL ') else '#658582'
        if 'mortier' in nom.lower() or 'Joints' in nom:k=med
        if any(x in nom for x in ['vantaux','degré','pentures','coussiège','plinthe']):k=or1
        if any(x in nom for x in ['Plombs','Vitrages']):k=bleu
        c.setStrokeColor(cor('#B0B7B3' if leger else k));c.setLineWidth(.34 if leger else (.74 if n=='plan' else .41))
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
def header(titre,n,sous):
    c.setFillColor(cor('#FAF9F4'));c.rect(0,0,W,H,stroke=0,fill=1)
    txt(48,42,'MONT-SAINT-MICHEL     /     ABBAYE     /     LA MERVEILLE     /     CELLIER',11,'b',or1)
    txt(1010,42,'ÉTAPE 16      /      '+str(n)+'   SUR   2',11,'b',or1)
    l(48,57,W-48,57)
    txt(47,102,titre,32,'r')
    txt(747,96,sous,13,'s',med)
def pied(t):
    l(48,779,W-48,779)
    txt(48,804,t,11,'s',med)
    txt(937,804,'Cotes du modèle, en mètres',11,'b',or1)
    c.showPage()
def fenetre(x,y,w,h):
    c.saveState();c.setStrokeColor(cor(fin));c.setLineWidth(.5)
    p=c.beginPath();p.rect(x,H-y-h,w,h);c.clipPath(p,stroke=1,fill=0)
def temoin(x,y,s):
    for n in range(4):
        c.setFillColor(cor(dark if not n%2 else '#FFFDF8'))
        c.setStrokeColor(cor(dark));c.rect(x+n*s,H-y,s,5,fill=1,stroke=1)
    for t in [0,2,4]:txt(x+s*t,y+16,str(t)+(' m' if t==4 else ''),10,'s',dark,True)
header('Trois nefs sous la salle des Chevaliers',1,'Plan horizontal à 1,74 m au-dessus du sol')
from math import hypot
axes=[-x*hypot(1,.104) for x in (27.02,23.21,19.39,15.56,11.72,7.9,4.06)]+[-1.424]
rangs=[-13.91,-11.36,-5.67,-2.137]
X,Y,s=1039,137,30.5
fenetre(48,128,1095,478)
coupe('sol',X,Y,s,True);coupe('plan',X,Y,s)
c.setDash(2,3)
for a,b in zip(axes,axes[1:]):
    for r,t in zip(rangs,rangs[1:]):
        l(X+a*s,Y-r*s,X+b*s,Y-t*s,'#BAAD99',.65)
        l(X+a*s,Y-t*s,X+b*s,Y-r*s,'#BAAD99',.65)
c.setDash(6,4)
l(165,Y+5.655*s,X-6,Y+5.655*s,bleu,.93)
B=X+(axes[2]+.05)*s
l(B,151,B,574,bleu,.93)
c.setDash()
txt(146,314,'A',12,'b',bleu);txt(1040,314,'A',12,'b',bleu)
txt(B-15,159,'B',12,'b',bleu);txt(B-15,591,'B',12,'b',bleu)
for i,(a,b) in enumerate(zip(axes,axes[1:])):
    txt(X+(a+b)*s*.5,589,str(i+1).zfill(2),13,'b',med,True)
for j,i in enumerate([0,1,3,4,5]):
    txt(X+(axes[i]+axes[i+1])*s*.5,161,'N'+str(j+1),11,'b',bleu,True)
txt(58,251,'Degré',11,'b',or1);txt(58,405,'Jardins',11,'b',or1)
txt(1023,349,'Aumônerie',11,'b',or1)
txt(X+(axes[2]+axes[3])*s*.5,161,'Placards',11,'b',or1,True)
l(87,218,87,172,med,1.05);l(87,172,81,186,med,1.05);l(87,172,93,186,med,1.05)
txt(87,158,'N',13,'b',med,True)
c.restoreState()
dim(X+axes[0]*s,630,(axes[-1]-axes[0])*s,'25,74 m')
temoin(959,679,s)
txt(48,667,'Lecture du plan',19,'r')
txt(48,693,'En tirets fins, la projection des arêtes. Les axes bleus renvoient aux deux sections de la page suivante.',13)
txt(48,719,'Les cinq lancettes percent la façade nord. La travée 03 accueille deux retraits, la travée 07 reste aveugle.',13)
txt(48,745,'Le degré dans le mur ouest est représenté sur cinq marches. Le passage oriental rejoint l’Aumônerie de plain-pied.',13)
pied('Sections du modèle Blender avant biseaux. Voir Corroyer, fig. 15 et 59, et Gout, fig. 303 et 304.')
header('Les piles carrées et les voûtes d’arêtes',2,'Sections verticales du Cellier')
txt(49,148,'A – A     /     Coupe longitudinale au droit de la file nord',13,'b',or1)
fenetre(48,166,1095,264)
coupe('coupe',1018,415,28.2)
c.restoreState()
txt(55,450,'OUEST',10,'b',med);txt(1100,450,'EST',10,'b',med)
txt(49,479,'B – B     /     Coupe transversale au droit de la deuxième paire de piles',13,'b',or1)
fenetre(48,494,522,267)
coupe('travers',490,733,26.5)
dim(84,733,8.024*26.5,'8,02 m',True)
dim(490-13.91*26.5,754,11.773*26.5,'11,77 m')
txt(455,626,'Nord',11,'b',bleu)
c.restoreState()
txt(613,519,'Deux files de six piles',21,'r')
txt(613,553,'Les axes des douze supports reprennent ceux des colonnes',13)
txt(613,577,'de la salle des Chevaliers. Les voûtes partent à 4,82 m.',13)
txt(613,601,'Quatre quartiers jointifs composent chaque voûte.',13)
txt(613,647,'Le sol se trouve à 61,79 m dans le repère du Mont. La clef',13)
txt(613,671,'culmine à 8,02 m au-dessus du dallage. Les deux bas-côtés',13)
txt(613,695,'ont des portées différentes, avec des arcs plus aigus.',13)
temoin(614,738,26.5)
pied('Les hauteurs sont des hypothèses de restitution ajustées aux niveaux du master. Elles restent à confirmer sur place.')
c.save()
