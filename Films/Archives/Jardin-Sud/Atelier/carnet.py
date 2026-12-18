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
c.setTitle('Mont-Saint-Michel  ·  Le jardin des quatre bancs')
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
    txt(W-34,574,'Étude sur la V39     ·     '+str(k)+' / 5',8.4,'Sans',muted,'right')
def titre(x,y,label):txt(x,y,label.upper(),9,'Demi',rust)
def point(x,y,r,color):
    c.setFillColor(col(color));c.circle(x,H-y,r,fill=1,stroke=0)
debut(1,'Le jardin des quatre bancs','La terrasse sud')
rendu('Jardin-Etude',34,102,579)
txt(34,448,'Vue depuis les hauteurs du Mont, vers la baie. L’est se trouve à gauche.',11,'It')
titre(634,111,'Avant   /   V39')
rendu('Jardin-V39',634,124,173)
titre(634,250,'Ce qui change')
para(634,274,'Quatre dégagements en sable reprennent le rythme des bancs. Les massifs suivent le mur et laissent libre le cœur de la pelouse.',171)
para(634,386,'La pente suit le relevé laser. Les matériaux, la taille des arbustes et la tonte traduisent les photographies de juin.',171)
seg(34,471,607,471)
for x,grand,petit in [(34,'486,6 m²','de surface engazonnée modélisée'),(249,'30,5 m','de muret restitué, environ'),(442,'4 bancs','sur deux appuis chacun')]:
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
para(34,451,'La ligne du mur, le toit latéral et les quatre assises situent le jardin. L’emprise de chaque petite avancée varie au fil du temps. La courbe du gazon suit ici la vue de 2019.',366,10.2,15)
para(427,451,'Trois massifs ponctuent le côté baie. Le feuillage forme un écran à l’est. Les espèces, la densité des fleurs et la couleur de l’herbe sèche restent des interprétations.',373,10.2,15)
lien(34,534,'Corpus des jardins   ·   GitHub, PR 29','https://github.com/bdubois-builds/mont-saint-michel-3d/pull/29',8.8)
txt(427,534,'Photographies entières. Titres et licences consultables par les liens.',8.7,'Sans',muted)
c.showPage()

debut(3,'La pelouse et le profil de l’allée','Plan de la restitution')
txt(34,104,'Plan extrait des maillages Blender. Même sens de lecture que la vue d’ensemble.',10,'Sans',muted)
def xy(u,v,z=0):return (413-(u-9.25)*13,158+v*13)
for key,fill,trait in [('GAZON','#CCDCB0','#668550'),('SABLE','#E5D5B5','#A08C6D'),('PASSAGE','#E9DECA','#AC9B7F'),('COURONNEMENT','#878075',paper),('BANCS',ink,ink)]:
    for poly in geom[key]:
        p=c.beginPath()
        for i,xyz in enumerate(poly):
            x,y=xy(*xyz)
            (p.moveTo if not i else p.lineTo)(x,H-y)
        p.close();c.setLineWidth(.55);c.setStrokeColor(col(trait));c.setFillColor(col(fill))
        c.drawPath(p,stroke=1,fill=1)
for i,points in enumerate(geom['BANCS']):
    x,y=xy(*points[0]);x-=12.8
    x0=sum(xy(*t)[0] for t in points)/8
    txt(x0,188,'B%d'%(i+1),8.5,'Demi',ink,'center')
for u,v in [(10.1,-1.41),(17.48,-1.27),(23.66,-1.13)]:
    x,y=xy(u,v)
    for j in range(9):point(x+cos(j*2.4)*7,y+sin(j*2.4)*5,5.6,leaf)
    point(x,y,6,leaf)
txt(407,262,'Pelouse',19,'It',leaf,'center')
txt(408,281,'486,6 m²',9.5,'Sans',leaf,'center')
txt(39,144,'BAIE',9,'Demi',muted)
txt(42,285,'E',10,'Demi',muted)
txt(793,285,'O',10,'Demi',muted)
seg(762,164,746,207,ink,1.1)
seg(746,207,746,197,ink,1.1);seg(746,207,752,199,ink,1.1)
txt(743,223,'N',10,'Demi',ink,'center')
for j in range(5):box(735+13*j,371,13,4,ink if j%2==0 else line)
txt(735,391,'0',8.7);txt(800,391,'5 m',8.7,'Sans',ink,'right')
txt(34,422,'B1 à B4   ·   Bancs numérotés depuis l’ouest. Les disques verts situent les massifs de manière indicative.',9,'Sans',muted)
seg(34,435,W-34,435)
titre(34,457,'Du gazon vers la baie')
para(34,479,'La pente centrale descend de 25 cm sur 12 m. Sur les 8 602 points de sol retenus pour l’ajustement, l’écart absolu médian est de 1,5 cm. Ce chiffre décrit l’ajustement interne du modèle.',367,9.5,14)
titre(430,457,'Mesure et interprétation')
para(430,479,'Quatre groupes de 32, 24, 28 et 18 retours aident à placer les assises. Certains dépassent leur hauteur. Les dimensions des bancs et les contours de l’allée restent estimés.',365,9.5,14)
lien(34,539,'© IGN   ·   LiDAR HD   ·   mission 25LHDEE du 4 mars 2026, édition du 20 novembre 2026','https://www.data.gouv.fr/datasets/nuages-de-points-lidar-hd',8)
lien(438,539,'Licence Ouverte 2.0','https://www.etalab.gouv.fr/licence-ouverte-open-licence/',8)
txt(807,539,'DXF local en mètres   ·   47 contours 3D',8,'Sans',muted,'right')
c.showPage()

debut(4,'L’allée dans les deux sens','Avant et après')
titre(34,106,'V39   /   extrait initial')
titre(429,106,'Étude   /   même caméra')
for i,nom in enumerate(['Allee','Bosquet']):
    y=117+213*i
    for j,v in enumerate(['V39','Etude']):rendu(nom+'-'+v,34+395*j,y,359)
txt(34,546,'En haut, de l’est vers l’ouest. En bas, le contrechamp. Trois arbres masqués libèrent les vues sur le muret et les bancs.',9.2,'Sans',muted)
c.showPage()

debut(5,'Du granite au bord de l’herbe','Matières et contrôles')
rendu('Banc-Etude',34,102,526)
titre(579,110,'V39   /   même cadrage')
rendu('Banc-V39',579,124,228)
titre(579,282,'Lecture du détail')
para(579,305,'Le muret suit les changements de direction du soutènement. Ses 694 moellons et les 40 dalles du couronnement sont des volumes aux arêtes adoucies.',223,10.1,15)
para(579,394,'Des gravillons, une lisière irrégulière et les brins courts ancrent les assises dans le sol.',218,10.1,15)
txt(34,421,'Banc B2   ·   Dalle de 1,63 × 0,48 m. Hauteur proposée de 45,5 cm.',11,'It')
seg(34,450,807,450)
titre(34,472,'Conditions de comparaison')
para(34,492,'Blender 4.5 LTS, Cycles, 1 440 × 810, 12 échantillons par pixel. Chaque paire partage caméra, exposition, éclairage et ciel. Le contexte lointain est coupé dans cet extrait.',366,9.5,14)
titre(430,472,'Portée de l’étude')
para(430,492,'La scène autonome contient les textures. Le test sur la V39 complète vérifie les masques et les doublons en mémoire. La trajectoire du film et le master restent inchangés.',365,9.5,14)
c.showPage();c.save()
