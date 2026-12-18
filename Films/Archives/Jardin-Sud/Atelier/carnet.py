"""Carnet A4 avec images Cycles et photographies originales Commons de la PR 29."""
import json,sys,hashlib
from pathlib import Path
from math import cos,sin,pi
from reportlab.pdfgen.canvas import Canvas
from reportlab.pdfbase import pdfmetrics as fm
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.lib.colors import HexColor
from reportlab.lib.pagesizes import A4,landscape
from reportlab.lib.utils import simpleSplit
from PIL import Image
D=Path(__file__).resolve().parents[1]
R=Path(sys.argv[1])
def lire(n):return json.loads((D/'Mesures'/(n+'.json')).read_text())
sources=lire('photos')['photos']
geom=lire('contours_uvz')
survey=lire('releve')
W,H=landscape(A4)
for k,name in [('Sans','open-sans/OpenSans-Regular'),('Demi','open-sans/OpenSans-Semibold'),
               ('Serif','liberation/LiberationSerif-Regular'),('It','liberation/LiberationSerif-Italic')]:
    font=Path('/usr/share/fonts/truetype/'+name+'.ttf')
    if not font.exists():font=Path(str(font).replace('Semibold','SemiBold'))
    fm.registerFont(TTFont(k,str(font)))
ink='#183831';muted='#3E5A52';paper='#FAF8F1';rust='#97461D';line='#BBC8BD';leaf='#336144'
c=Canvas(str(D/'Jardin-Sud.pdf'),pagesize=(W,H),pageCompression=1)
c.setTitle('Mont-Saint-Michel  ·  Les murets et le jardin clos')
c.setAuthor('Mont-Saint-Michel 3D  /  Étude du jardin sud')
def col(v):return HexColor(v)
def txt(x,y,t,sz=10,f='Sans',couleur=ink,align='left'):
    c.setFillColor(col(couleur));c.setFont(f,sz)
    w=fm.stringWidth(t,f,sz)
    if align=='right':x-=w
    if align=='center':x-=w*.5
    assert 0<x and x+w<W,(t,x,w)
    c.drawString(x,H-y,t)
    return w
def para(x,y,t,w=192,sz=10.4,inter=15,couleur=muted):
    for l in simpleSplit(t,'Sans',sz,w):
        txt(x,y,l,sz,'Sans',couleur)
        y+=inter
    return y
def seg(x,y,x2,y2,color=line,l=.65):
    c.setStrokeColor(col(color));c.setLineWidth(l);c.line(x,H-y,x2,H-y2)
def box(x,y,w,h,color):
    c.setFillColor(col(color));c.rect(x,H-y-h,w,h,fill=1,stroke=0)
def pic(p,x,y,w):
    with Image.open(p) as img:h=w*img.height/img.width
    c.drawImage(str(p),x,H-y-h,width=w,height=h)
    return y+h
def rendu(n,x,y,w):return pic(D/'Images'/(n+'.jpg'),x,y,w)
def lien(x,y,t,u,sz=8):
    w=txt(x,y,t,sz,'Demi',leaf)
    c.linkURL(u,(x,H-y-2,x+w,H-y+sz),relative=0,thickness=0)
    seg(x,y+2,x+w,y+2,leaf,.42)
def debut(k,t,rub):
    box(0,0,W,H,paper)
    txt(34,31,'MONT-SAINT-MICHEL   /   JARDIN SUD',9.1,'Demi',leaf)
    txt(W-34,31,rub.upper()+'     /     0'+str(k),9.1,'Demi',rust,'right')
    seg(34,43,W-34,43)
    txt(33,80,t,31,'Serif')
    seg(34,555,W-34,555)
    txt(34,574,'MONT-SAINT-MICHEL 3D      /      RESTITUTION DU BOURG',8,'Demi',muted)
    txt(W-34,574,'Étude sur la V39     ·     '+str(k)+' / 6',8.4,'Sans',muted,'right')
def titre(x,y,label):txt(x,y,label.upper(),9,'Demi',rust)
def point(x,y,r,color):
    c.setFillColor(col(color));c.circle(x,H-y,r,fill=1,stroke=0)

debut(1,'Les murets et le jardin clos','Le versant sud')
rendu('Jardin-Corrige',34,102,579)
txt(34,448,'Vue depuis les hauteurs du Mont, vers la baie. La maison est à gauche.',11,'It')
titre(634,111,'Avant la correction')
rendu('Jardin-Initial',634,124,173)
titre(634,250,'Le palier')
para(634,274,'Le couronnement suit le coude de la montée. Le mur médian conserve la séparation entre la volée de marches et le passage supérieur.',171)
titre(634,375,'La maison')
para(634,397,'Le mur latéral ferme le petit jardin. Une allée de pierre dessert les plates-bandes et les deux assises.',171)
seg(34,471,607,471)
for x,grand,petit in [(34,'215','dalles de couronnement ajoutées'),(249,'207','jonctions contrôlées'),(442,'882','pavés dans le petit jardin')]:
    txt(x,506,grand,23,'Serif',leaf)
    txt(x,526,petit,9,'Sans',muted)
c.showPage()
debut(2,'Un même jardin à dix ans d’intervalle','Références photographiques')
for n,x,lab in [(13,34,'2009   /   L’IMPLANTATION'),(7,427,'JUIN 2019   /   LA VÉGÉTATION')]:
    r=sources[n-1]
    f=R/('%02d.jpg'%n)
    assert hashlib.sha256(f.read_bytes()).hexdigest()==r['sha256']
    titre(x,108,lab)
    pic(f,x,122,380)
    lien(x,400,r['title'],r['page_url'],8.5)
    txt(x,418,r['author']+'   ·   Wikimedia Commons',8.4,'Sans',muted)
    lien(x+242,418,r['license'],r['license_url'],8.3)
para(34,451,'Au premier plan, un seul mur suit le bord du pré. Un autre sépare l’escalier de la rampe. En bas de l’image, le parapet forme un belvédère semi-circulaire.',366,10.2,15)
para(427,451,'À gauche de la pelouse, un mur de pierre rejoint la maison. La vue montre un petit jardin pavé, des plantations et deux assises adossées au mur côté baie.',373,10.2,15)
lien(34,534,'Corpus des jardins   ·   GitHub, PR 29','https://github.com/bdubois-builds/mont-saint-michel-3d/pull/29',8.8)
txt(427,534,'Photographies entières. Titres et licences consultables par les liens.',8.7,'Sans',muted)
c.showPage()


debut(3,'Un seul couronnement à chaque rive','Le chemin et le palier')
titre(34,106,'Première étude')
titre(429,106,'Reprise   /   même caméra')
for i,nom in enumerate(['Muret','Palier']):
    y=117+213*i
    for j,v in enumerate(['Initial','Corrige']):rendu(nom+'-'+v,34+395*j,y,359)
txt(34,546,'En haut, le coude de la montée. En bas, le mur médian et le palier. Le lit de pose se prolonge sous les joints.',9.2,'Sans',muted)
c.showPage()

debut(4,'Le jardin de la maison de gauche','Le clos')
rendu('Clos-Corrige',34,102,562)
titre(615,109,'Première étude')
rendu('Clos-Initial',615,123,192)
titre(615,265,'Le mur de clôture')
para(615,287,'Le mur du pignon descend vers le mur côté baie. À l’autre extrémité, deux piliers encadrent un portillon de bois.',188)
titre(615,389,'Les plantations')
para(615,412,'Cinq plates-bandes en pierre structurent la cour. Le passage longe les bancs, puis revient vers la façade.',185)
txt(34,440,'Le grand pré est à droite. En bas, le toit de la maison.',11,'It')
seg(34,466,595,466)
titre(34,489,'Ce que permet la photographie')
para(34,511,'La forme générale du clos et les bancs s’appuient sur la vue de 2019. La distribution des parterres, les espèces et le détail du portillon sont proposés pour les parties peu visibles.',550,9.8,14)
c.showPage()

debut(5,'Du chemin au mur de la maison','Plan des maillages')
txt(34,103,'Même orientation que la vue d’ensemble. En brun, les chaperons de la reprise. En vert foncé, les parterres.',10,'Sans',muted)
def xy(u,v,z=0):return (410-(u-17.65)*11.7,154+v*11.7)
def dessiner(poly,fill,trait,ep):
    p=c.beginPath()
    for i,xyz in enumerate(poly):
        x,y=xy(*xyz)
        (p.moveTo if not i else p.lineTo)(x,H-y)
    p.close();c.setLineWidth(ep);c.setStrokeColor(col(trait));c.setFillColor(col(fill))
    c.drawPath(p,stroke=1,fill=1)
for key,fill,trait in [('GAZON','#CCDCB0','#759057'),('SABLE','#E5D5B5','#A08C6D'),('PASSAGE','#ECE4D4','#B7A88C'),
        ('COURONNEMENT','#716C61',paper),('BANCS',ink,ink),('CLOS','#E5D9C2','#9D947F'),('PARTERRES','#50805A',leaf),('DESSUS','#9F5736','#F6F1E7')]:
    for poly in geom[key]:dessiner(poly,fill,trait,.33)
txt(396,235,'Le pré des quatre bancs',17,'It',leaf,'center')
txt(396,252,'486,6 m²',10,'Sans',muted,'center')
txt(208,297,'Jardin clos',12,'It',ink,'center')
seg(207,284,207,269,ink)
txt(335,334,'Allée basse',10,'It',ink,'center')
txt(660,311,'Escalier',11,'It',ink,'center')
seg(660,317,660,356,muted)
txt(624,453,'Belvédère',10,'It',ink,'center')
seg(630,439,633,423,muted)
seg(771,160,755,203,ink,1.1)
seg(755,203,755,193,ink,1.1);seg(755,203,761,195,ink,1.1)
txt(752,219,'N',10,'Demi',ink,'center')
for j in range(5):box(40+11.7*j,417,11.7,4,ink if j%2==0 else line)
txt(40,433,'0',8.7);txt(98.5,433,'5 m',8.7,'Sans',ink,'right')
seg(34,468,W-34,468)
titre(34,488,'Plan DXF')
para(34,507,'Les 268 contours 3D reprennent le gazon, les cheminements, les assises du pré, les couronnements, le clos et ses parterres. Coordonnées locales du film en mètres.',365,9.3,13)
titre(430,488,'Profil du pré')
para(430,507,'L’ajustement sur 8 602 points de sol donne une pente de 25 cm sur 12 m. Les dimensions du mur et son appareil sont interprétés, sans relevé pierre à pierre.',365,9.3,13)
c.showPage()

debut(6,'Le long de la façade','Contrôles et limites')
rendu('Retour-Corrige',34,102,524)
titre(579,113,'Les dalles')
para(579,137,'Le contrôle sur le fichier rouvert compare les huit sommets de chaque coupe. Les 207 jonctions successives des huit tracés coïncident à la tolérance de 0,1 mm du test numérique.',220,10,14)
titre(579,254,'Les pavés')
para(579,278,'Un rayon vertical a vérifié le support au centre de chacun des 882 pavés. Les joints restent visibles. Le lit de pose se prolonge sous les pierres.',218,10,14)
txt(34,420,'Les couleurs des fleurs et la hauteur des plantations sont des choix de restitution.',10.7,'It')
seg(34,448,W-34,448)
titre(34,470,'Conditions de comparaison')
para(34,491,'Blender 4.5 LTS, Cycles, 1 440 × 810 et 12 échantillons par pixel. Chaque paire conserve la caméra, la lumière et l’exposition du premier état.',364,9.5,13)
titre(430,470,'Données et périmètre')
para(430,491,'Étude sur un secteur de la V39. Le film et le master restent inchangés. Les dimensions des pierres et la position exacte des végétaux ne sont pas documentées.',365,9.5,13)
lien(34,542,'© IGN   ·   LiDAR HD   ·   mission 25LHDEE du 4 mars 2026, édition du 20 novembre 2026','https://www.data.gouv.fr/datasets/nuages-de-points-lidar-hd',8)
lien(438,542,'Licence Ouverte 2.0','https://www.etalab.gouv.fr/licence-ouverte-open-licence/',8)
c.showPage();c.save()
