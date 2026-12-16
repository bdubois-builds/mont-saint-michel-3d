"""Carnet PDF de comparaison, à partir des rendus Cycles et des sources référencées."""
import csv,sys,json,os
from pathlib import Path
from reportlab.pdfgen.canvas import Canvas
from reportlab.pdfbase.pdfmetrics import registerFont,stringWidth
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.lib.colors import HexColor as C
from reportlab.lib.utils import ImageReader,simpleSplit
from PIL import Image
R=Path(__file__).resolve().parents[1]
with (R/'References.csv').open(encoding='utf-8-sig') as f:catalogue={r['Repère']:r for r in csv.DictReader(f)}
refs=R/'Sources'
d=R/'Rendus'
fonts=Path(os.environ.get('NOTO','/usr/share/fonts/truetype/noto'))
for nom,f in [('s','Sans-Regular'),('b','Sans-Bold'),('r','Serif-Regular'),('i','Serif-Italic')]:registerFont(TTFont(nom,str(fonts/('Noto'+f+'.ttf'))))
W,H=1116,776
c=Canvas(str(R/'Carnet-Merveille.pdf'),pagesize=(W,H),pageCompression=1)
c.setTitle('La traversée de la Merveille • Mont-Saint-Michel')
c.setAuthor('Mont-Saint-Michel 3D • Atelier de restitution')
paper='#F8F6F0';vert='#183739';teinte='#536767';or1='#994D28';raye='#CCC8B9';blanc='#FFFDF8'
def txt(x,y,t,s=13,font='s',color=vert):
    assert x+stringWidth(t,font,s)<W-17,(x,t)
    c.setFillColor(C(color));c.setFont(font,s);c.drawString(x,H-y,t)
def para(x,y,w,t,s=13,dy=20,color=teinte):
    for v in simpleSplit(t,'s',s,w):txt(x,y,v,s,'s',color);y+=dy
    return y
def ligne(x,y,u,v,z=raye,a=.8):
    c.setStrokeColor(C(z));c.setLineWidth(a);c.line(x,H-y,u,H-v)
def titre(nom,num,sous):
    c.setFillColor(C(paper));c.rect(0,0,W,H,fill=1,stroke=0)
    txt(44,36,'MONT-SAINT-MICHEL     /     L’ABBAYE     /     LA MERVEILLE',11,'b',or1)
    txt(933,36,'RESTITUTION     /     0'+str(num),11,'b',or1)
    ligne(44,52,W-44,52);txt(43,98,nom,31,'r')
    if sous:txt(45,127,sous,13,'s',teinte)
def fin(lib):
    ligne(44,726,W-44,726)
    txt(44,750,lib,11,'s',teinte);txt(944,750,'BLENDER    /    4.5 LTS',10,'b',or1);c.showPage()
def lien(x,y,w,h,url):
    c.linkURL(url,(x,H-y-h,x+w,H-y),relative=0,thickness=0)
def pic(f,x,y,w,h,fit='cover',dx=.5,dy=.5):
    if type(f)==int:f=d/('Vue-%02d.jpg'%f)
    if isinstance(f,str):f=d/(f+'.jpg')
    with Image.open(f) as im:iw,ih=im.size
    k=(max if fit=='cover' else min)(w/iw,h/ih)
    c.saveState();p=c.beginPath();p.rect(x,H-y-h,w,h);c.clipPath(p,stroke=0)
    c.drawImage(str(f),x+dx*(w-iw*k),H-y-ih*k-(h-ih*k)*dy,width=iw*k,height=ih*k)
    c.restoreState()
from lecteur import poses,photos
from math import dist
longueur=sum(dist(a[:3],b[:3]) for a,b in zip(poses,poses[1:]))
def photo(i,x,y,w,h=None):
    if not h:h=w*9/16
    pic('Film-23-'+str(i),x,y,w,h)
def leg(i,x,y,nom=None):
    m,s=divmod((i-1)//24,60)
    txt(x,y,'%02d min %02d s    /    %d'%(m,s,i),10,'b',or1)
    txt(x,y+25,nom or photos[i][0],16,'r')
def bande(a,y,legendes=None):
    for j,i in enumerate(a):
        x=44+j*348
        photo(i,x,y,332)
        leg(i,x,y+209,legendes and legendes[j])
def bloc(x,y,w,n,d):
    txt(x,y,n,17,'r',vert)
    return para(x,y+24,w,d,12.7,18)
def pastille(x,y,a):
    c.setStrokeColor(C(paper));c.setLineWidth(1.5);c.setFillColor(C(or1));c.circle(x,H-y,11,fill=1,stroke=1)
    txt(x-3.3,y+4,str(a),11,'b',blanc)
def planche(x,y,w,h,nom):
    pic(refs/nom,x,y,w,h,'contain',dx=0,dy=0)
def notice(k,x,y,w):
    r=catalogue[k];txt(x,y,k+'   /   '+r['Fonds'],10,'b',or1);lien(x,y-12,w,17,r['Notice'])
titre('La traversée de la Merveille',1,'De la salle de la Roue à l’Aumônerie     /     Reconnaissance des passages intérieurs     /     Scène 23')
photo(2032,44,151,1028,440)
for x,s,t,u in [(44,'3 min 32 s','Une caméra continue','5 088 positions à 24 images par seconde.'),(392,('%.2f m'%longueur).replace('.',','),'Longueur du trajet','Du treuil aux travées de la salle basse.'),(740,'8,56 m','Entre les deux dallages','Des Chevaliers au Cellier, par la vis ouest.')]:
    txt(x,635,s,27,'r');txt(x,661,t,13,'b',or1);para(x,684,324,u,12,17)
fin('Image 2 032    /    La galerie sud et la salle des Chevaliers apparaissent au-dessus de la montée.')
titre('Deux plans pour retrouver les passages',2,'Paul Gout, Le Mont-Saint-Michel, tome II, 1910. Extraits des plans après restauration, orientés ici avec le nord vers le haut.')
planche(44,158,497,380,'haut.jpg')
planche(565,158,507,379,'bas.jpg')
for x,y,n in [(580,646,1),(632,491,2),(504,110,3)]:pastille(44+x*497/1115,158+y*497/1115,n)
pastille(565+307*507/735,158+161*507/735,3)
notice('G392',44,555,180);notice('G388',565,555,180)
bloc(44,585,491,'1 – 2     Du promenoir aux Chevaliers','Le passage se lit au bout du promenoir. Le tracé contourne le mur puis rejoint la galerie qui longe les voûtes. Les volées et leur repos reprennent les niveaux du projet. Le nombre de marches reste à mesurer sur place.')
bloc(565,585,498,'3     Le massif nord-ouest','Le Cellier occupe le niveau inférieur. La branche oblique aboutit à une vis dans le massif d’angle. Corroyer décrit un escalier dans l’épaisseur du mur qui conduit aux Chevaliers. La figure 303 de Gout en précise l’amorce.')
notice('C155',565,701,161);notice('G303',751,701,141)
fin('Le même repère 3 apparaît aux deux étages. Les références en ocre ouvrent les notices des ouvrages du domaine public.')
titre('La sortie du promenoir',3,'Au lieu de descendre à l’Aquilon, la caméra passe dans la nef nord. Elle continue vers l’est et prend à gauche avant la porte de bois.')
bande([1532,1882,1962],150)
ligne(44,411,1072,411)
bande([2123,2181,2283],437,['La sortie du berceau','Le palier de la galerie','Le retour sur dix marches'])
fin('La galerie est à 1,86 m au-dessus du sol de la salle. Deux volées restituées, de quatre et six hauteurs, rejoignent le palier.')
titre('La porte ouest des Chevaliers',4,'L’arrivée depuis la galerie conserve les quatre vaisseaux, les cheminées et les baies de la salle déjà modélisée.')
photo(2528,44,151,687)
leg(2528,44,562,'La percée vers la cheminée et le mur nord')
para(44,617,647,'Le passage quitte la salle près de la fenêtre latérale. Le vantail est rabattu et l’embrasure se prolonge par un couloir biais. Le regard s’abaisse progressivement à l’approche de l’escalier.',13.4,21)
for y,i,n in [(151,2770,'Entre la porte et la baie'),(429,2875,'Le noyau derrière l’arc')]:
    photo(i,754,y,318);leg(i,754,y+202,n)
fin('Les scènes de référence restent accessibles. Les ouvertures du parcours appartiennent aux copies intégrées dans le master.')
titre('La descente dans le massif',5,'Le pas, le rayon et le sens de la vis relèvent de la restitution. Le passage entre les deux salles est documenté.')
photo(3088,44,151,635,343)
photo(3257,697,151,375,167);photo(3667,697,328,375,166)
for j,(a,b) in enumerate([('45 hauteurs','Les marches rayonnent autour d’un noyau de 38 cm de diamètre. Leur hauteur de 17,4 cm absorbe 7,815 m entre les paliers.'),('5 marches existantes','Les cinq marches du Cellier prolongent la descente de 74,5 cm. Un petit berceau en rampe couvre le dernier passage.'),('3 jours proposés','Les petites baies, la main courante et le balisage sont des choix de visite. Leur implantation historique reste à confirmer.')]):
    bloc(44+348*j,540,316,a,b)
fin('Images 3 088, 3 257 et 3 667    /    Le regard anticipe le virage pour conserver le noyau et les marches dans le champ.')
titre('Les salles basses',6,'La descente débouche dans le Cellier. La caméra tourne entre les piles puis rejoint la porte déjà ouverte dans la scène 19.')
bande([3880,3975,4152],150,['Le retour inférieur','Les piles du Cellier','La nef centrale'])
ligne(44,411,1072,411)
bande([4471,4810,5077],437,['Le passage entre les salles','Les colonnes de l’Aumônerie','La fin du mouvement'])
fin('L’accès aux salles basses passe par le Cellier. Le projet ne suppose aucune porte directe des Chevaliers vers l’Aumônerie.')
titre('Le parcours en hauteur',7,'Profil de l’objectif sur les 5 088 poses de la caméra. Les altitudes sont exprimées dans le repère du projet.')
def X(t):return 108+t*4.46
def Y(z):return 218+(74-z)*16.
for alt in (74,72,70,68,66,64,62):
    y=Y(alt)
    txt(48,y+3,str(alt)+' m',11,'s',teinte);ligne(94,y,1071,y)
for t,nom in [(0,'Roue'),(19,'Degré'),(55,'Promenoir'),(89,'Galerie'),(122,'Vis'),(165,'Cellier'),(190,'Aumônerie')]:
    x=X(t);ligne(x,202,x,421,'#BDBDAE',.64)
    txt(x,188,nom,11,'b',or1);txt(x-4,442,str(t)+' s',11,'s',teinte)
for a,b,col in [(0,122*24,vert),(122*24,165*24,or1),(165*24,len(poses)-1,vert)]:
    path=c.beginPath()
    for i in range(a,b+1):
        pt=X(i/24),H-Y(70.35+poses[i][2])
        if i==a:path.moveTo(*pt)
        else:path.lineTo(*pt)
    c.setStrokeColor(C(col));c.setLineWidth(2.9);c.drawPath(path,stroke=1,fill=0)
ligne(44,480,1072,480)
for j,(n,v) in enumerate([('Le contrôle géométrique','À chaque image, le sol et la couverture ont été sondés au centre et à 26,2 cm de chaque côté. La plus faible hauteur libre est de 2,04 m aux portes du promenoir.'),('Les deux itinéraires','Le master conserve la scène 22 qui descend à l’Aquilon. La scène 23 poursuit le trajet vers la Merveille. Elle existe en fichier autonome avec une seule caméra animée.'),('La portée des mesures','Les tests vérifient la trajectoire contre les maillages. Ils ne constituent ni un relevé du monument ni une validation du circuit public. Les images présentées sont des épreuves Cycles.')]):
    bloc(44+348*j,523,315,n,v)
ligne(44,674,1072,674)
txt(44,702,'Photogrammes et géométrie    /    Projet Mont-Saint-Michel 3D, bdubois-builds     •     Sources et droits dans le dossier technique.',11,'s',teinte)
fin('Fichiers de contrôle    /    Trajectoire.csv, Controle-master.txt et Controle-visite.txt')
c.save()
