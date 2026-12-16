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
c.setTitle('Aumônerie • Plan et coupes de la maquette')
dark='#182E35';med='#536970';or1='#995B2D';fin='#C5C8C0';bleu='#287689'
c.setFillColor(cor('#FAF9F4'));c.rect(0,0,W,H,stroke=0,fill=1)
def txt(x,y,t,s=12,k='s',f=dark,center=False):
    if center:x-=stringWidth(t,k,s)/2
    c.setFont(k,s);c.setFillColor(cor(f));c.drawString(x,H-y,t)
def l(x,y,x1,y1,k=fin,e=.7):
    c.setLineWidth(e);c.setStrokeColor(cor(k));c.line(x,H-y,x1,H-y1)
def coupe(n,X,Y,s,leger=False):
    for nom,v in geos[n].items():
        k=dark if nom.startswith('AU ') else '#658582'
        if 'mortier' in nom.lower() or 'Joints' in nom:k=med
        if any(x in nom for x in ['vantaux','degré','ferrures','coussiège','plinthe']):k=or1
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
    txt(48,42,'MONT-SAINT-MICHEL     /     ABBAYE     /     LA MERVEILLE     /     AUMÔNERIE',11,'b',or1)
    txt(1010,42,'ÉTAPE 15      /      '+str(n)+'   SUR   2',11,'b',or1)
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
header('Deux nefs sous la salle des Hôtes',1,'Plan horizontal à 1,74 m au-dessus du sol')
X,Y,s=133,382,26.24
fenetre(48,128,1095,453)
coupe('sol',X,Y,s,True);coupe('plan',X,Y,s)
axes=[0.,4.987,10.017,14.981,19.927,24.934,29.73,34.4]
c.setDash(2,3)
for a,b in zip(axes,axes[1:]):
    for y in (Y,Y-4.955*s):
        l(X+a*s,y,X+b*s,y+s*4.955,'#BAAD99',.65)
        l(X+a*s,y+s*4.955,X+b*s,y,'#BAAD99',.65)
c.setDash(6,4)
l(66,Y-.043*s,X+35.1*s,Y-.043*s,bleu,.93)
l(X+19.88*s,148,X+19.88*s,560,bleu,.93)
c.setDash()
txt(61,374,'A',12,'b',bleu);txt(1066,374,'A',12,'b',bleu)
txt(661,156,'B',12,'b',bleu);txt(661,558,'B',12,'b',bleu)
for i,(a,b) in enumerate(zip(axes,axes[1:])):
    txt(X+(a+b)*s*.5,546,str(i+1).zfill(2),13,'b',med,True)
for j,b in enumerate([2.536,7.729,17.844,22.951,28.038,33.558]):
    txt(X+b*s,177,'N'+str(j+1),11,'b',bleu,True)
for j,b in enumerate([-2.445,3.375]):
    txt(X+37.94*s,Y-b*s+3,'E'+str(j+1),11,'b',bleu,True)
txt(54,293,'Degré',11,'b',or1);txt(54,332,'Cellier',11,'b',or1)
txt(1026,569,'Porche sud',11,'b',or1)
txt(X+12.53*s,227,'Contrefort plein',11,'b',or1,True)
l(87,237,87,178,med,1.05);l(87,178,81,192,med,1.05);l(87,178,93,192,med,1.05)
txt(87,164,'N',13,'b',med,True)
c.restoreState()
dim(X,607,34.4*s,'34,40 m')
temoin(953,678,s)
txt(48,650,'Lecture du plan',19,'r')
txt(48,680,'Les tirets fins suivent les arêtes au-dessus du plan de coupe. Les deux axes bleus renvoient aux coupes de la page 2.',13)
txt(48,712,'Le mur plein en travée 03 suit la façade actuelle (E12 et E22). La figure 15 de 1877 montre une autre disposition au nord.',13)
txt(48,739,'L’ouverture du Cellier se ferme par deux vantaux superposés. Neuf marches amorcent la montée dans le contrefort.',13)
pied('Relevé du modèle Blender avant biseaux. La figure 15 de Corroyer situe la salle J au niveau bas de la Merveille.')
header('La retombée des voûtes sur les piles',2,'Sections verticales dans la géométrie Blender')
txt(49,148,'A – A     /     Coupe longitudinale, vers le nord',13,'b',or1)
fenetre(48,166,1095,244)
coupe('coupe',122,388,27.95)
c.restoreState()
txt(55,432,'OUEST',10,'b',med);txt(1100,432,'EST',10,'b',med)
txt(49,479,'B – B     /     Coupe transversale, vers l’est',13,'b',or1)
fenetre(48,494,522,267)
coupe('travers',276,734,30.17)
dim(93,734,6.995*30.17,'7,00 m',True)
dim(276-4.955*30.17,754,9.91*30.17,'9,91 m')
txt(456,613,'Nord',11,'b',bleu)
c.restoreState()
txt(613,519,'Des appuis carrés aux arêtes',21,'r')
txt(613,553,'Le fût de chaque pile passe du cercle au carré sous le tailloir.',13)
txt(613,577,'Les voûtes d’arêtes partent à 3,85 m. Les surfaces se rejoignent',13)
txt(613,601,'directement, sans nervures rapportées.',13)
txt(613,647,'Le plancher des Hôtes commence à 69,18 m dans le repère du',13)
txt(613,671,'Mont. Le sol de la salle basse est à 61,79 m. La hauteur libre',13)
txt(613,695,'sous la clef est d’environ 7 m, après calage de la salle.',13)
temoin(614,738,30.17)
pied('Édouard Corroyer, 1877, figures 56 et 58. Dimensions interprétées pour la maquette, sans relevé métrique sur place.')
c.save()
