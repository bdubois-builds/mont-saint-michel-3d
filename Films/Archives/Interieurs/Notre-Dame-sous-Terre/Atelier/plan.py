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
c.setTitle('Notre-Dame-sous-Terre • Plan et coupes de la maquette')
dark='#182E35';med='#536970';or1='#995B2D';fin='#C5C8C0';bleu='#287689'
c.setFillColor(cor('#FAF9F4'));c.rect(0,0,W,H,stroke=0,fill=1)
def txt(x,y,t,s=12,k='s',f=dark,center=False):
    if center:x-=stringWidth(t,k,s)/2
    c.setFont(k,s);c.setFillColor(cor(f));c.drawString(x,H-y,t)
def l(x,y,x1,y1,k=fin,e=.7):
    c.setLineWidth(e);c.setStrokeColor(cor(k));c.line(x,H-y,x1,H-y1)
def coupe(n,X,Y,s,leger=False):
    for nom,v in geos[n].items():
        k=dark if nom.startswith('ND ') else '#658582'
        if 'mortier' in nom.lower() or 'Joints' in nom:k=med
        if any(x in nom for x in ['Autel','menuiserie','Bancs','Banquette','arcades de briques','Image peinte']):k=or1
        if any(x in nom for x in ['Jour ']):k=bleu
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
    txt(48,42,'MONT-SAINT-MICHEL     /     ABBAYE     /     NOTRE-DAME-SOUS-TERRE',11,'b',or1)
    txt(1010,42,'ÉTAPE 17      /      '+str(n)+'   SUR   2',11,'b',or1)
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
header('Deux nefs derrière le massif occidental',1,'Plan à 1,58 m avec structures basses en gris clair')
s=46;X=154;Y=389
coupe('sol',X,Y,s,True)
coupe('plan',X,Y,s)
dim(X,139,18.536*s,'18,54 m   •   jusqu’au fond de la chapelle sud')
dim(78,Y+4.438*s,8.754*s,'8,75 m',True)
dim(1096,Y+3.882*s,7.806*s,'7,81 m',True)
txt(163,208,'OUEST',10,'b',or1)
txt(994,190,'EST',10,'b',or1,True)
for x,y,t in [(3.003,3.264,'Couloir'),(3.105,-1.60,'Entrée'),(10.383,2.208,'Nef nord'),(10.631,-1.714,'Nef sud')]:
    txt(X+x*s,Y-y*s,t,14,'r',med,True)
for t,v,w in [('A',.057,0),('C',-2.34,0),('B',11.991,1)]:
    if w:a,b,U,V=X+v*s,173,X+v*s,638
    else:a,b,U,V=110,Y-v*s,1053,Y-v*s
    c.setDash([6,4,1,4])
    l(a,b,U,V,bleu,.82);c.setDash([])
    txt(a-(12 if not w else 0),b+(4 if not w else -6),t,11,'b',bleu,True)
    txt(U+(12 if not w else 0),V+(4 if not w else 15),t+'′',11,'b',bleu,True)
for y,t in [(2.39,'Peinture'),(-2.42,'Rocher')]:
    txt(1035,Y-y*s-8,t,10,'b',or1)
dim(X+8.721*s,671,(11.437-8.721)*s,'2,72 m')
dim(X+12.961*s,671,(15.61-12.961)*s,'2,65 m')
temoin(64,724,s)
txt(336,723,'A    Mur médian',12,'b',bleu)
txt(516,723,'B    Coupe sur pile',12,'b',bleu)
txt(712,723,'C    Nef sud',12,'b',bleu)
txt(947,723,'Mobilier et briques',12,'b',or1)
txt(336,748,'Les deux dernières cotes indiquent les portées libres des arcades à leur naissance.',11,'s',med)
pied('Plan extrait du modèle. Le nord de l’église est en haut. L’orientation géographique diffère de celle de la feuille.')
header('Le profil des berceaux',2,'Trois sections du même modèle, à la même échelle')
s=32
txt(56,159,'A — A′     /     Coupe dans le mur médian',14,'b',bleu)
txt(763,159,'B — B′     /     De la nef sud à la nef nord',14,'b',bleu)
coupe('coupe',95,420,s)
coupe('travers',925,420,s)
dim(715,420,4.062*s,'4,06 m',True)
dim(1124,420,7.12*s,'7,12 m',True)
l(50,459,1140,459)
txt(56,497,'C — C′     /     De la porte aux assises de l’autel sud',14,'b',bleu)
coupe('seuil',95,753,s)
dim(715,753,7.056*s,'7,06 m',True)
txt(789,530,'Comment lire ces traits',21,'r')
for j,t in enumerate(['Les lignes suivent les intersections des triangles','avec les plans de coupe, avant les petits biseaux.','Les deux berceaux sont presque égaux. La nef','nord commence plus loin que la nef sud.','','Les hauteurs proposées restent estimatives.','Les cotes ne valent pas relevé sur site.']):
    txt(790,564+j*20,t,13,'s',med)
temoin(793,731,s)
pied('Le niveau de référence correspond au pavement. Les hauteurs indiquées sont lues à l’intrados.')
c.save()
