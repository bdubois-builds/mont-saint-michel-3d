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
c.setTitle('Aquilon et Promenoir • Plan et coupes de la maquette')
dark='#182E35';med='#536970';or1='#995B2D';fin='#C5C8C0';bleu='#287689'
c.setFillColor(cor('#FAF9F4'));c.rect(0,0,W,H,stroke=0,fill=1)
def txt(x,y,t,s=12,k='s',f=dark,center=False):
    if center:x-=stringWidth(t,k,s)/2
    c.setFont(k,s);c.setFillColor(cor(f));c.drawString(x,H-y,t)
def l(x,y,x1,y1,k=fin,e=.7):
    c.setLineWidth(e);c.setStrokeColor(cor(k));c.line(x,H-y,x1,H-y1)
def coupe(n,X,Y,s,leger=False):
    for nom,v in geos[n].items():
        k=dark if nom.startswith('AQ ') else '#658582'
        if 'mortier' in nom.lower() or 'Joints' in nom:k=med
        if any(x in nom for x in ['Volée','menuiserie','Bancs','Quatorze','Neuf hauteurs','Main courante']):k=or1
        if any(x in nom for x in ['Verre nord']):k=bleu
        c.setStrokeColor(cor('#B0B7B3' if leger else k));c.setLineWidth(.34 if leger else (.74 if n=='plan' else .41))
        p=c.beginPath();debut=True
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
    txt(48,42,'MONT-SAINT-MICHEL     /     ABBAYE     /     L’AQUILON ET LE PROMENOIR',11,'b',or1)
    txt(1010,42,'ÉTAPE 18      /      '+str(n)+'   SUR   2',11,'b',or1)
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
def trajet(x0,y0,s,mode):
    # Les coordonnées sont celles de la courbe enregistrée depuis la caméra.
    tab=json.loads(Path(sys.argv[1]).with_name('camera.json').read_text())
    c.saveState();c.setLineCap(1)
    for k,color in [(3.7,'#FAF9F4'),(1.92,'#BB4F25')]:
        c.setStrokeColor(cor(color));c.setLineWidth(k)
        p=c.beginPath();debut=True
        for j,(x,y,z) in enumerate(tab):
            if x>24.3:continue
            pos=x0+s*x,H-y0+s*(y if mode=='XY' else z)
            if debut:p.moveTo(*pos);debut=False
            else:p.lineTo(*pos)
        c.drawPath(p)
    for i in [95,224,361,466,651,744]:
        x,y,z=tab[i-1]
        c.setFillColor(cor(or1));c.setStrokeColor(cor('#FFFFFF'))
        c.circle(x0+s*x,H-y0+s*(y if mode=='XY' else z),3.7,fill=1,stroke=1)
    c.restoreState()
header('L’Aquilon sous le promenoir',1,'Plan horizontal à 1,58 m au-dessus du dallage bas')
s=36;X=254;Y=345
fenetre(46,140,W-92,397)
coupe('sol',X,Y,s,True);coupe('plan',X,Y,s);trajet(X,Y,s,'XY')
c.restoreState()
dim(X,155,16.35*s,'16,35 m  •  longueur intérieure retenue')
dim(52,Y+3.19*s,6.38*s,'6,38 m',True)
for x in [2.4,7.15,11.7]:
    l(X+x*s,465,X+x*s,515)
    txt(X+x*s,530,('%.2f'%x).replace('.',',')+' m',11,'b',med,True)
txt(80,182,'OUEST',11,'b',med);txt(1079,182,'EST',11,'b',med)
txt(478,184,'NORD   /   ANCIENNES ARCADES DE L’ANNEXE',10,'b',med)
txt(886,258,'Vers le promenoir, à l’étage',14,'r',or1)
txt(888,280,'Le tracé ocre passe au-dessus',11,'s',med)
txt(888,297,'du plan de coupe à droite.',11,'s',med)
txt(79,516,'Galerie 7',11,'b',or1)
l(48,559,W-48,559)
for xx,t,ns in [(48,'Un couloir à l’ouest',['Les neuf hauteurs relient la nef sud à un tronçon','de galerie reconstitué, 1,53 m plus bas. Sa suite','et ses murs d’arrêt restent hypothétiques.']),
 (420,'Deux nefs, trois appuis',['Les trois cotes en pied de plan donnent les axes','des colonnes depuis le pignon ouest. Le retour','du petit jour sud reste fermé vers Notre-Dame.']),
 (797,'Une remontée à l’est',['Les paliers et les 36 hauteurs sont adaptés à la','trémie du promenoir. Les points du tracé repèrent','six positions de caméra, projetées sur le plan.'])]:
    txt(xx,595,t,18,'r')
    for j,n in enumerate(ns):txt(xx,625+19*j,n,12,'s',med)
temoin(51,728,s)
txt(424,728,'En gris clair, section à 0,18 m. En bleu, les verres coupés par le plan.',12,'s',med)
pied('Gout, planches XV, XVI et XVIII. Le dessin associe des états de plusieurs périodes pour contrôler les raccords.')
header('De la porte basse au promenoir',2,'Coupe longitudinale à 1,96 m au sud de l’axe')
s=33.55;X=225;Y=535
fenetre(45,123,W-90,488)
coupe('seuil',X,Y,s);trajet(X,Y,s,'XZ')
c.restoreState()
dim(1142,Y,s*6.36,'6,36 m entre sols',True)
txt(58,194,'PROMENOIR',11,'b',med)
txt(57,406,'AQUILON',11,'b',med)
txt(64,633,'Palier bas   −1,53',12,'b',or1);txt(317,633,'Dallage   ±0,00',12,'b',or1)
txt(596,633,'Repos   +2,27',12,'b',or1);txt(799,633,'Repos   +3,84',12,'b',or1)
txt(995,633,'Étage   +6,36',12,'b',or1)
l(47,653,W-48,653)
temoin(52,712,s)
txt(270,694,'Le trait ocre suit l’œil de la caméra. Les hauteurs des paliers sont arrondies au centimètre.',13,'s',med)
txt(270,717,'Lecture d’après la coupe de Corroyer, fig. 31, et la photographie de l’escalier publiée par Gout, p. 627.',13,'s',med)
txt(270,740,'Les marches sont une proposition de raccord pour le film. Le dessin ne constitue pas un relevé métrique.',13,'s',med)
pied('Sections extraites des triangles Blender avant chanfreins. Les deux extrémités de l’édifice sont recadrées.')
c.save()
