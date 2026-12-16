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
c.setTitle('Saint-Étienne • Plan et coupes de la maquette')
dark='#182E35';med='#536970';or1='#995B2D';fin='#C5C8C0';bleu='#287689'
c.setFillColor(cor('#FAF9F4'));c.rect(0,0,W,H,stroke=0,fill=1)
def txt(x,y,t,s=12,k='s',f=dark,center=False):
    if center:x-=stringWidth(t,k,s)/2
    c.setFont(k,s);c.setFillColor(cor(f));c.drawString(x,H-y,t)
def l(x,y,x1,y1,k=fin,e=.7):
    c.setLineWidth(e);c.setStrokeColor(cor(k));c.line(x,H-y,x1,H-y1)
def coupe(n,X,Y,s,leger=False):
    for nom,v in geos[n].items():
        k=dark if nom.startswith('SE ') else '#658582'
        if 'mortier' in nom.lower() or 'Joints' in nom:k=med
        if any(x in nom for x in ['autel','Porte','croix','Garde-corps','Console','Pietà','Alpha','degrés','Sept marches','Portillon','Fresque','escalier','Escalier']):k=or1
        if any(x in nom for x in ['plombs','Barlotières','Vitrages']):k=bleu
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
    txt(48,42,'MONT-SAINT-MICHEL     /     ABBAYE     /     CHAPELLE SAINT-ÉTIENNE',11,'b',or1)
    txt(1010,42,'ÉTAPE 11      /      '+str(n)+'   SUR   2',11,'b',or1)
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
header('La chapelle et le passage vers la Roue',1,'Plan horizontal à 1,74 m au-dessus du sol')
X,Y,s=117,362,44
fenetre(48,127,1095,452)
coupe('sol',X,Y,s,True);coupe('plan',X,Y,s)
for i in range(8):
    x=X+(11.237+i*.261)*s
    l(x,Y+1.023*s,x,Y+2.351*s,or1,.83)
c.setDash(4,4)
l(56,Y-.196*s,X+13*s,Y-.196*s,bleu,1)
l(X+4.487*s,160,X+4.487*s,559,bleu,1)
l(X+7.94*s,Y+1.685*s,1125,Y+1.685*s,bleu,1)
c.setDash()
for x,y,t in [(65,Y-.196*s-6,'A'),(682,Y-.196*s-6,'A'),(X+4.487*s,156,'B'),(X+4.487*s,566,'B'),(X+7.9*s,Y+1.685*s-6,'C')]:
    txt(x,y,t,12,'b',bleu,True)
dim(X,191,12.45*s,'12,45 m')
dim(75,Y+2.61*s,5.22*s,'5,22 m',True)
for u,v,t in [(3.09,1.675,'Pietà'),(6.961,.557,'Chapelle'),(10.876,1.213,'Autel'),(10.089,-1.327,'7 marches')]:
    txt(X+u*s,Y-v*s,t,12,'r',or1 if t!='Chapelle' else dark,True)
txt(X+2.05*s,Y+3.827*s,'Trémie',11,'b',or1,True)
txt(X+7.74*s,Y+3.827*s,'Quatre baies au sud',11,'b',bleu,True)
txt(431,152,'Galerie montante',11,'b',or1,True)
l(91,191,91,159,bleu,1.3);l(91,159,86,171,bleu,1.2);l(91,159,96,171,bleu,1.2);txt(91,151,'N',11,'b',bleu,True)
temoin(112,548,s)
c.restoreState()
txt(49,618,'01     /     ORIENTATION',11,'b',or1)
txt(429,618,'02     /     DEUX NIVEAUX DE LECTURE',11,'b',or1)
txt(813,618,'03     /     RACCORDEMENT',11,'b',or1)
for x,lines in [(49,['L’ouest se trouve à gauche. L’axe de la','chapelle suit celui de l’abbatiale. La salle','de la Roue est légèrement oblique.']),
(429,['Les traits pâles situent le bas des murs à','0,19 m du sol. Les traits foncés indiquent','les faces coupées à 1,74 m. Les pointillés','repèrent les coupes de la seconde planche.']),
(813,['Les sept marches rejoignent le portillon.','La géométrie de la Roue et les rayons,','en vert grisé, appartiennent au module','du treuil déjà présent dans le Mont.'])]:
    for i,t in enumerate(lines):txt(x,649+i*21,t,13,'s',med)
pied('Sources du tracé  /  Corroyer, 1877, fig. 16, repères J et C″. Gout, 1910, fig. 284. Géométrie Blender avant biseaux.')
header('Sous les croisées d’ogives',2,'Trois coupes extraites des maillages du modèle')
txt(49,145,'A     /     AXE DE LA TABLE D’AUTEL',11,'b',or1)
txt(792,145,'B     /     BAIE DE LA DEUXIÈME TRAVÉE',11,'b',or1)
fenetre(48,160,720,315)
coupe('coupe',108,437,39)
dim(108,461,39*12.45,'12,45 m')
c.restoreState()
fenetre(790,160,353,315)
coupe('travers',945,437,39)
dim(1075,437,39*5.898,'5,90 m sous clef',True)
dim(945-2.61*39,461,39*5.22,'5,22 m')
c.restoreState()
txt(49,510,'C     /     SEPT CONTREMARCHES ET RETOUR BIAIS DU PASSAGE',11,'b',or1)
fenetre(48,526,720,234)
coupe('seuil',-184,725,39)
dim(-184+10.61*39,725,1.167*39,'+1,17',True)
c.restoreState()
txt(793,554,'Le seuil oriental',19,'r')
for i,t in enumerate(['Le palier se situe à 1,17 m au-dessus des','tomettes. Le profil du passage s’adapte à','l’angle du mur ouest du treuil. Les accès','au nord et à l’ouest s’arrêtent aux premières','marches ou aux portes.']):txt(793,587+i*21,t,13,'s',med)
temoin(799,725,39)
pied('Les traits correspondent aux intersections des triangles. Les dimensions restent des estimations et ne constituent pas un relevé architectural.')
c.save()
