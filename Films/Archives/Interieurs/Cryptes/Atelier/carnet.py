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
c=Canvas(str(R/'Carnet-Cryptes.pdf'),pagesize=(W,H),pageCompression=1)
c.setTitle('Des Gros Piliers à la Roue • Mont-Saint-Michel')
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
    txt(44,36,'MONT-SAINT-MICHEL     /     L’ABBAYE     /     LES CRYPTES',11,'b',or1)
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
import points as P
def plan():
    titre('Les deux liaisons sous le transept sud',2,'Lecture de droite à gauche. Les points numérotés correspondent aux six étapes du parcours.')
    def mapper(x,y):return (108+x*1.32,H-145-y*1.32)
    def trac(points,teinte,trait=1,ferme=False):
        f=c.beginPath()
        f.moveTo(*mapper(*points[0]))
        for u in points[1:]:f.lineTo(*mapper(*u))
        if ferme:f.close()
        c.setStrokeColor(C(teinte));c.setLineWidth(trait);c.drawPath(f,stroke=1)
    c.setLineJoin(1);c.setLineCap(1)
    f=c.beginPath()
    for ring in P.contours:
        f.moveTo(*mapper(*P.point(*ring[0])))
        for x in ring[1:]:f.lineTo(*mapper(*P.point(*x)))
        f.close()
    c.setFillColor(C('#526865'));c.setStrokeColor(C('#4b5e5b'));c.setLineWidth(.67);c.drawPath(f,fill=1,stroke=1,fillMode=0)
    trac(P.ligne(1,1825),blanc,8)
    for a,b,k in P.pieces:trac(P.ligne(a,b),k,4.15)
    for j,n in enumerate([1,454,846,1193,1408,1736],1):
        x,y=mapper(*P.point(*P.camera[n-1]))
        c.setFillColor(C(vert));c.setStrokeColor(C(blanc));c.setLineWidth(1.6)
        c.circle(x,y,10.7,fill=1,stroke=1)
        c.setFont('b',10.5);c.setFillColor(C(blanc));c.drawCentredString(x,y-3.9,str(j))
    for j,nom in enumerate(P.noms,1):
        dx=68+((j-1)//3)*197
        dy=198+(j-1)%3*34
        txt(dx,dy,str(j).zfill(2),11,'b',or1);txt(dx+26,dy,nom,14,'s')
    for y,lab,cl in [(320,'Dans les salles','#116760'),(347,'Liaisons retravaillées','#b25225')]:
        ligne(69,y-4.5,97,y-4.5,cl,3.6);txt(109,y,lab,12,'s')
    ligne(68,385,200,385,vert,1.1)
    for u in (68,134,200):ligne(u,380,u,390,vert,1.1)
    txt(66,406,'0',10);txt(131,406,'5',10);txt(190,406,'10 m',10)
    txt(596,593,'Comment lire cette coupe',17,'r')
    para(597,622,442,'La coupe suit les sols à environ 1,22 m de hauteur. Les traits reprennent les maillages Blender, y compris les jambages et certains éléments de mobilier. L’échelle est celle de la maquette.',12.4,19)
    fin('Les repères montrent la trajectoire de la caméra. Ce document ne constitue pas un plan de circulation du monument.')
def historique():
    titre('Les seuils sur les plans anciens',3,'Le chevet de Saint-Martin est à droite chez Corroyer et en haut chez Gout. Les échelles diffèrent.')
    for x,fic,t,desc,ref in [(44,'Corroyer-1877.jpg','1877    /    Édouard Corroyer, fig. 16','Suivre le coude entre le bas-chœur et Saint-Martin (B′), puis le retour vers la Roue (C″). Le grand escalier extérieur (T) reste distinct du trajet restitué.','C16'),
        (570,'Gout-1910.jpg','1910    /    Paul Gout, tome II','Le plan après restauration montre le passage coudé au nord du chevet de Saint-Martin (3′), la chambre 30′ à l’ouest et le retour vers la Roue (6′).','G392')]:
        pic(refs/fic,x,154,501,361,'fit')
        txt(x,544,t,13,'b',or1);para(x,575,482,desc,13,20)
        txt(x,671,'Ouvrir le volume numérisé',11,'b',vert)
        lien(x,646,230,40,catalogue[ref]['Notice'])
    fin('Domaine public. Extraits et références bibliographiques dans le dossier Sources et le fichier References.csv.')

def photo(n,x,y,w,h):
    fic=P.image(n)
    pic(fic,x,y,w,h)
def cover():
    c.setFillColor(C(paper));c.rect(0,0,W,H,fill=1,stroke=0)
    txt(44,36,'MONT-SAINT-MICHEL     /     L’ABBAYE     /     LES CRYPTES',11,'b',or1)
    txt(942,36,'SCÈNE     /     24',11,'b',or1)
    photo(136,44,59,1028,463)
    txt(41,589,'Des Gros Piliers à la Roue',46,'r')
    para(45,635,716,'La traversée de Saint-Martin prolonge la visite de 76 secondes. Le regard suit les voûtes, revient vers le chevet, puis descend jusqu’au grand treuil. La même caméra poursuit son chemin vers la Merveille.',14.6,22)
    ligne(812,564,812,685)
    txt(843,581,'VISITE COMPLÈTE',11,'b',or1)
    txt(843,632,'4 min 48 s',31,'r')
    txt(843,667,'266 m dans la maquette',13,'s',teinte)
    fin('Carnet de restitution    /    Les deux passages sous le transept sud    /    Images fixes calculées dans Cycles')
def cle(n,x,y):
    txt(x,y,'IMAGE  '+str(n)+'     /     '+P.temps(n),10,'b',or1)
def album(num,nom,sous,grande,petites,t1,texte,leg):
    titre(nom,num,sous)
    photo(grande,44,151,664,373.5)
    cle(grande,44,553);txt(44,588,t1,21,'r')
    para(44,619,641,texte,13.5,20)
    for j,n in enumerate(petites):
        x=735;y=151+285*j
        photo(n,x,y,337,189.56)
        cle(n,x,y+210)
        para(x,y+232,335,leg[j],12,16)
    fin('Le compteur indique les minutes, les secondes et le numéro d’image dans la seconde à 24 images par seconde.')
def finroue():
    titre('Au revers de la Roue',7,'Le trajet longe la fosse, rejoint le bas-côté ouest et se poursuit vers la chapelle Saint-Étienne.')
    for i,n in enumerate([1600,1675,1736]):
        x=44+i*347
        photo(n,x,151,334,188);cle(n,x,365)
        txt(x,393,P.photos[n][1],16,'r')
        para(x,420,326,P.photos[n][2],12.1,18)
    ligne(44,483,1072,483)
    photo(1825,44,504,352,198)
    txt(423,527,'Le passage près du treuil',19,'r')
    para(424,558,612,'Un platelage de chêne prolonge localement la dalle. Le portillon est reculé de 41 cm côté corde. La grille coulisse pour dégager le bas-côté. Ces trois adaptations concernent la visite 3D et restent à vérifier sur le monument.',13,19)
    cle(1825,424,647)
    para(424,672,612,'Le mouvement rejoint la première image du parcours de la Merveille. Les 5 088 positions suivantes, l’exposition et l’intensité du ciel sont conservées.',13,19)
    fin('La scène 23 permet toujours de retrouver le départ initial et l’état antérieur des grilles.')
def profil():
    titre('Du chevet à la porte basse',8,'Profil de la caméra sur les 76 secondes ajoutées. Altitudes relatives à la maquette, en mètres.')
    def X(i):return 101+944*(i-1)/1824
    def Y(z):return 391-69*z
    for z in (0,1,2,3):
        y=Y(z)
        ligne(101,y,1045,y);txt(48,y+4,('%d'%z)+' m',11,'s',teinte)
    for i in [0,10,20,30,40,50,60,70,76]:
        x=X(1+24*i)
        txt(x-7,415,str(i)+' s',10,'s',teinte)
    for a,b,col in P.pieces:
        t=c.beginPath();t.moveTo(X(a),H-Y(P.camera[a-1][2]))
        for i in range(a+1,b+1):t.lineTo(X(i),H-Y(P.camera[i-1][2]))
        c.setStrokeColor(C(col));c.setLineWidth(2.7);c.drawPath(t,stroke=1)
    for i,v in [(136,'Gros Piliers'),(846,'Saint-Martin'),(1193,'Palier haut'),(1736,'Roue')]:
        x=X(i);y=Y(P.camera[i-1][2])
        c.setFillColor(C(vert));c.circle(x,H-y,3.65,fill=1,stroke=0)
        txt(x-31,y-14,v,11,'b')
    txt(100,451,'Le zéro correspond au sol de Saint-Martin, à 71,05 m dans la maquette. La courbe suit l’objectif, au-dessus des marches.',12,'s',teinte)
    ligne(44,479,1072,479)
    for j,(lib,titr,detail) in enumerate([
        ('POSITION DE LA CAMÉRA','6 912 images','Contrôle dans la scène 24, le Mont complet et le fichier autonome après réouverture. La dernière partie reprend à l’identique la caméra de la scène 23.'),
        ('PASSAGE LE PLUS BAS','2,04 m','Hauteur libre mesurée au droit de la porte nord de la Roue sur le tronçon ajouté. Le test porte sur l’axe et les deux lignes latérales, à 26,2 cm de chaque côté.'),
        ('DÉGAGEMENT RADIAL','29,8 cm','Distance minimale depuis l’axe sur le tronçon ajouté. Sondage dans seize directions à quatre hauteurs. Le point le plus proche est le socle d’une pile au départ.')]):
        x=44+347*j
        txt(x,523,lib,10.5,'b',or1);txt(x,571,titr,26,'r');para(x,607,310,detail,12.5,19)
    fin('Les vérifications géométriques concernent le modèle. Les ouvertures et les volées intermédiaires demandent un relevé sur place.')
cover();plan();historique()
album(4,'La porte des Gros Piliers','Du déambulatoire à la nef, le passage tourne deux fois pour contourner le massif.',391,[305,454],
      'Le seuil du déambulatoire',
      'La caméra quitte les piles et se décale vers une porte en plein cintre. Une lumière froide souligne les claveaux. Plus loin, l’éclairage du coude se réfléchit sur les assises de pierre. Le détail de cette baie est une proposition de restitution.',
      ['La porte se découvre à droite du banc, entre deux piles.','Le passage tourne à gauche sous le chevet, puis revient vers la nef.'])
album(5,'Dans Saint-Martin','Les cinq marches du chevet permettent de descendre de 76 cm vers la nef.',846,[638,1021],
      'Le regard revient vers l’abside',
      'Un mouvement latéral dégage l’autel et la baie axiale. L’arc triomphal et la voûte restent lisibles autour du verre. Pour rejoindre la Roue, la caméra reprend la direction de l’ouest et gagne la porte méridionale.',
      ['À l’arrivée, deux ouvertures se distinguent sur le mur opposé.','Le vantail laisse libre la montée vers le palier haut.'])
album(6,'Une descente sous la pierre','Le palier se décale vers le nord et rejoint le massif de la Roue par une volée en pente.',1322,[1193,1521],
      'Quinze hauteurs restituées',
      'Le palier est à 1,225 m au-dessus de la nef. Le sol de la Roue se trouve 1,14 m plus bas que celle-ci. Pour absorber cet écart de 2,365 m, la maquette propose quinze hauteurs de 15,8 cm et des girons de 30 cm. Le nombre des marches reste à confirmer.',
      ['Devant le vantail fermé, la visite bifurque à droite.','La nouvelle arcade cadre la porte nord et le jour du pignon opposé.'])
finroue();profil()
c.save()

