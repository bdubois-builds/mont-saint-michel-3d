"""Carnet 3D et crédits des photographies. Le plan est extrait séparément des maillages."""
from pathlib import Path
import csv,sys,os
from reportlab.pdfgen.canvas import Canvas
from reportlab.pdfbase.pdfmetrics import registerFont,stringWidth
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.lib.colors import HexColor as C
from reportlab.lib.utils import ImageReader
from PIL import Image
from reportlab.lib.utils import simpleSplit
R=Path(__file__).resolve().parents[1]
refs=Path(sys.argv[1]);d=R/'Rendus'

fonts=Path(os.environ.get('NOTO','/usr/share/fonts/truetype/noto'))
for nom,f in [('s','Sans-Regular'),('b','Sans-Bold'),('r','Serif-Regular'),('i','Serif-Italic')]:
    registerFont(TTFont(nom,str(fonts/('Noto'+f+'.ttf'))))
W,H=1100,742
c=Canvas(str(R/'Carnet-Cellier.pdf'),pagesize=(W,H),pageCompression=1)
c.setTitle('Le Cellier • La Merveille, Mont-Saint-Michel')
c.setAuthor('Mont-Saint-Michel 3D • Atelier de restitution')
papier='#F7F5EF';noir='#162C30';gris='#4C6061';or1='#925029';brun='#522C1E';ligne='#CCC8B9';blanc='#FEFCF8'
with (R/'References.csv').open(encoding='utf-8-sig') as f:catalogue={r['Repère']:r for r in csv.DictReader(f)}
def txt(x,y,t,s=13,font='s',couleur=noir,pos='g'):
    c.setFillColor(C(couleur));c.setFont(font,s)
    width=stringWidth(t,font,s)
    if pos=='c':x-=width*.5
    if pos=='d':x-=width
    assert x>=-1 and x+width<W+1,(t,x,width)
    c.drawString(x,H-y,t)
    return width
def rect(x,y,w,h,fill):
    c.setFillColor(C(fill));c.rect(x,H-y-h,w,h,fill=1,stroke=0)
def trait(x,y,X,Y,col=ligne,ep=.72):
    c.setStrokeColor(C(col));c.setLineWidth(ep);c.line(x,H-y,X,H-Y)
def texte(x,y,w,t,s=15,dy=23,font='s',couleur=gris):
    for line in simpleSplit(t,font,s,w):
        txt(x,y,line,s,font,couleur);y+=dy
    return y
def image(f,x,y,w,h,crop=False):
    iw,ih=Image.open(f).size
    a=(max if crop else min)(w/iw,h/ih)
    c.saveState()
    p=c.beginPath();p.rect(x,H-y-h,w,h);c.clipPath(p,fill=0,stroke=0)
    c.drawImage(str(f),x+(w-iw*a)*.5,H-y-h+(h-ih*a)*.5,iw*a,ih*a)
    c.restoreState()
def vue(k):
    f=d/('Vue-%02d.jpg'%k)
    return f
def photo(n):return refs/'commons'/catalogue['P%02d'%n]['Fichier']
def lien(url,x,y,w):
    c.linkURL(url,(x,H-y-3,x+w,H-y+14),relative=0,thickness=0)
def entete(n,titre,rub):
    rect(0,0,W,H,papier)
    txt(46,42,'MONT-SAINT-MICHEL     /     CELLIER',11,'b',or1)
    txt(1054,42,'%s     /     %02d'%(rub,n),11,'b',or1,'d')
    trait(46,57,1054,57)
    txt(44,106,titre,34,'r')
def pied(t):
    trait(46,688,1054,688)
    txt(46,714,t,11,'s',gris)
    txt(1054,714,'ABBAYE     /     NIVEAU BAS',10.5,'b',or1,'d')
    c.showPage()
def titre(x,y,t):txt(x,y,t,11.4,'b',or1)
def plan(n):return refs/'plans'/catalogue['D%02d'%n]['Fichier']
def credit(ident,x,y,t):
    r=catalogue[ident]
    w=txt(x,y,t,11.3,'b',or1)
    lien(r['Source'],x,y,w)
def bloc(x,y,w,titre1,corps):
    txt(x,y,titre1,21,'r')
    return texte(x,y+32,w,corps,14.1,21)
def nav(n,txt1):entete(n,txt1,'LA MERVEILLE     /     STUDIO 16')
rect(0,0,W,H,noir)
image(vue(1),0,0,W,552,True)
txt(48,588,'MONT-SAINT-MICHEL     /     LA MERVEILLE     /     NIVEAU BAS',11,'b','#D1B595')
txt(45,657,'Le Cellier',54,'r',blanc)
txt(48,700,'Étude du volume sous la salle des Chevaliers',18,'s','#EBE5D8')
txt(1051,622,'BLENDER     /     16',12,'b','#D1B595','d')
txt(1051,663,'Trois nefs, sept travées',19,'r',blanc,'d')
txt(1051,698,'Restitution interprétée',14,'s','#EBE5D8','d')
c.showPage()
nav(2,'De la coupe au volume')
image(plan(2),46,134,322,449)
image(plan(4),387,134,322,449)
image(plan(5),726,134,328,449)
credit('D02',52,604,'01    CORROYER   /   FIG. 59')
credit('D04',395,604,'02    GOUT   /   FIG. 303')
credit('D05',736,604,'03    GOUT   /   FIG. 304')
texte(52,629,304,'Le Cellier porte la salle des Chevaliers, sous le cloître.',13.5,19)
texte(395,629,303,'Le plan après restauration montre les deux files de piles et les cinq jours.',13.5,19)
texte(736,629,307,'L’arête de chaque quartier descend directement sur le tailloir.',13.5,19)
pied('Les légendes ocre des documents renvoient aux sources. Le plan et les deux sections du modèle figurent dans le PDF joint.')
nav(3,'Au fond, la porte de l’Aumônerie')
image(photo(4),46,133,303,411)
image(vue(1),375,133,679,411)
credit('P04',46,567,'P04     /     CORNELL UNIVERSITY LIBRARY')
titre(385,567,'VUE 01     /     AXE DE LA NEF MÉDIANE')
texte(46,598,473,'Sur la photographie ancienne, le passage est décentré. Une reprise de maçonnerie sépare l’arc surbaissé de la niche à sa droite.',14.7,22)
texte(555,598,499,'La vue Blender retrouve ce décalage. La porte ouvre sur les colonnes rondes de l’Aumônerie. Les suspensions reprennent un équipement actuel.',14.7,22)
pied('Comparaison de la composition et des volumes. La focale, le point de vue et l’époque des deux vues diffèrent.')
nav(4,'Ce que la boutique laisse voir')
image(photo(1),46,135,487,305)
image(vue(2),561,135,493,305)
credit('P01',46,465,'P01    /    ALSEPPHOENIX    /    CC BY 4.0')
titre(565,465,'VUE 02    /    VERS LES JARDINS')
bloc(46,512,472,'Le badigeon','La photographie montre des surfaces claires, peu jointoyées, et une lumière plus chaude près des suspensions. La chaux du modèle garde des variations fines. Le granit affleure aux socles.')
bloc(564,512,483,'Un choix de présentation','Le décor commercial est écarté pour rendre lisibles les trois nefs. Le dallage en longues bandes reprend la disposition visible dans la photographie de René-Jacques de 1952.')
pied('Cette vue associe plusieurs états du lieu. Elle ne prétend pas restituer un état médiéval daté.')
nav(5,'Une arête sans nervure rapportée')
image(vue(7),46,140,494,309)
image(vue(8),560,140,494,309)
titre(46,475,'VUE 07    /    LA RETOMBÉE')
titre(560,475,'VUE 08    /    LES QUARTIERS')
bloc(46,520,478,'Douze piles carrées','Les deux files de six supports reprennent les axes des colonnes de l’étage. Les socles sont chanfreinés. Une assise étroite marque le haut des fûts.')
bloc(560,520,489,'Vingt et une voûtes','Les quatre quartiers de chaque voûte partent à 4,82 m du sol. Les bas-côtés étant plus étroits, leur profil devient plus aigu. La clef atteint environ 8,02 m dans le modèle.')
pied('Les cotes indiquent les dimensions de la maquette. Les archives ont guidé la forme et l’implantation.')
nav(6,'Cinq fenêtres entre les contreforts')
image(d/'Facade-Nord.jpg',46,132,1008,259,True)
image(d/'Facade-Detail.jpg',46,411,211,243)
image(vue(10),272,411,363,243)
titre(664,430,'FAÇADE NORD    /    CONTRÔLE DE LA LUMIÈRE')
texte(664,464,382,'Les anciennes fenêtres en applique ont laissé place à cinq ouvertures traversantes. Les travées 03 et 07 restent aveugles.',14.2,21)
texte(664,552,382,'Chaque losange est un volume de verre de 5 mm. Le plomb et les barres horizontales sont modelés séparément. Les lampes du studio sont invisibles dans les réflexions du verre.',14.2,21)
pied('Façade isolée du master sous un ciel de contrôle. Les vitres n’émettent pas de lumière. Leur dessin est interprété.')
nav(7,'Du Cellier à l’Aumônerie')
for i,(num,t,info) in enumerate([(72,'01    /    Au centre des piles','Une avancée dans la nef centrale met en perspective les deux files de supports carrés. Le premier plan dure six secondes.'),(192,'02    /    Les embrasures','Pendant quatre secondes, la caméra remonte vers le vitrage nord. L’appui s’incline dans l’épaisseur du mur.'),(360,'03    /    Le seuil oriental','Les cinq dernières secondes conduisent à l’arc qui encadre la nef voisine. Dans les scènes générales du Mont, les vantaux restent fermés.')]):
    y=129+181*i
    image(d/('Parcours-%03d.jpg'%num),46,y,410,169)
    txt(487,y+29,t,21,'r')
    texte(487,y+60,529,info,14.7,22)
    titre(487,y+145,'IMAGE %03d    /    360'%num)
pied('Scène animée de 15 s à 24 images par seconde. Ces extraits proviennent de Blender. Le film complet reste à calculer.')
nav(8,'Les limites de la restitution')
image(vue(11),46,130,491,308)
image(vue(5),562,130,492,308)
titre(46,464,'OUEST    /    VERS LES JARDINS')
titre(562,464,'EST    /    VERS L’AUMÔNERIE')
bloc(46,506,478,'Le degré dans le mur','Les textes situent l’escalier à droite de la grande porte. Cinq marches en donnent le départ. Le coude, la montée et la sortie chez les Chevaliers restent à documenter avant d’y faire passer la caméra.')
bloc(562,506,482,'La liaison des deux salles','Le passage est ouvert dans le studio 16. Il reprend les maillages du studio 15. Le détail de la quincaillerie, le traitement des niches et la couleur du badigeon sont des hypothèses de travail.')
pied('La notice AP76N00341 décrit un projet de restauration de la Merveille. Son image n’a pas servi au tracé.')
nav(9,'Les documents de travail')
titre(46,145,'SOURCES DU CELLIER    /    LIENS DIRECTS')
for j,(n,label) in enumerate([('D01','Édouard Corroyer (1877), figure 15. Plan général du niveau du Cellier.'),('D02','Édouard Corroyer (1877), figure 59. Coupe nord-sud de la Merveille.'),('D03','Édouard Corroyer (1877), p. 155. Description du Cellier et du degré.'),('D04','Paul Gout (1910), tome II, figure 303. Plan du Cellier après restauration.'),('D05','Paul Gout (1910), tome II, figure 304. Le Cellier au début du XXᵉ siècle.'),('P04','Cornell University Library, The Marvel, Store Room (Interior). Aucune restriction connue.'),('P01','AlSepPhoenix, Mont Saint-Michel – Abbaye – Cellier (01). Photographie sous CC BY 4.0.')]):
    y=177+j*25
    credit(n,46,y,n+'    ↗')
    txt(126,y,label,13.3)
lien(catalogue['P01']['Lien de licence'],610,327,180)
trait(46,348,1054,348)
titre(46,377,'MÉDIATHÈQUE DU PATRIMOINE ET DE LA PHOTOGRAPHIE    /    NOTICES POP MÉMOIRE')
for j,(n,t) in enumerate([('AP07R06527','Arc, reprise verticale du mur oriental et niche latérale.'),('AP54L01970','Jules Tillet, 1908. Porte des jardins et retombées des voûtes.'),('AP77LT02592','René-Jacques, 1952. Vue intérieure et disposition des dalles.')]):
    y=410+j*26
    credit(n,46,y,n+'    ↗');txt(193,y,t,13.3)
trait(46,486,1054,486)
bloc(46,526,471,'Les 21 références du Cellier','Le tableau References.csv rassemble les onze notices POP, quatre photographies et six documents graphiques ou écrits. Les images POP sont consultables depuis leurs notices.')
bloc(567,526,487,'Les 89 pistes à suivre','Pistes-POP.csv distingue les plans du logis, les coupes, les cryptes et les attributions anciennes. Les dénominations des notices restent à vérifier selon la date des travaux.')
pied('Crédits des rendus et de la maquette dans Credits-modele.md. Les sources historiques reproduites sont dans le domaine public.')
c.save()
