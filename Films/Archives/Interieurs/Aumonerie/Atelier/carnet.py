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
refs=Path(sys.argv[1]);mer=Path(sys.argv[2]);d=R/'Rendus'

fonts=Path(os.environ.get('NOTO','/usr/share/fonts/truetype/noto'))
for nom,f in [('s','Sans-Regular'),('b','Sans-Bold'),('r','Serif-Regular'),('i','Serif-Italic')]:
    registerFont(TTFont(nom,str(fonts/('Noto'+f+'.ttf'))))
W,H=1100,742
c=Canvas(str(R/'Carnet-Aumonerie.pdf'),pagesize=(W,H),pageCompression=1)
c.setTitle('L’Aumônerie • La Merveille, Mont-Saint-Michel')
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
    txt(46,42,'MONT-SAINT-MICHEL     /     AUMÔNERIE',11,'b',or1)
    txt(1054,42,'%s     /     %02d'%(rub,n),11,'b',or1,'d')
    trait(46,57,1054,57)
    txt(44,106,titre,34,'r')
def pied(t):
    trait(46,688,1054,688)
    txt(46,714,t,11,'s',gris)
    txt(1054,714,'ABBAYE     /     NIVEAU BAS',10.5,'b',or1,'d')
    c.showPage()
def titre(x,y,t):txt(x,y,t,11.4,'b',or1)
def doc(n):
    r=catalogue[n];return (mer/'commons' if n.startswith('E') else refs/'plans')/r['Fichier']
def origine(n,x,y):
    r=catalogue[n]
    nom=r['Auteur'].split(' from ')[0]
    if n.startswith('D'):nom='É. Corroyer et L. Gaucherel, 1877'
    w=txt(x,y,n+'    /    '+nom,10.9,'s',gris)
    lien(r['Source'],x,y,w)
    credit=r['Licence ou droits à consulter']
    if credit.startswith('Domaine'):credit='Domaine public'
    if credit.startswith('No restrictions'):credit='Sans restrictions connues'
    u=txt(x+w+13,y,credit,10.9,'b',or1)
    if r['Lien de licence']:lien(r['Lien de licence'],x+w+13,y,u)
def comparaison(n,titre1,code,num,vue_id,haut,bas,info):
    entete(n,titre1,code)
    titre(46,145,'PHOTOGRAPHIE     /     P%02d'%num);titre(560,145,'BLENDER CYCLES     /     VUE %02d'%vue_id)
    image(photo(num),46,158,494,327)
    image(vue(vue_id),560,158,494,327)
    origine('P%02d'%num,46,505)
    txt(560,505,'Restitution de la maquette     ·     Cadre voisin de la prise de vue',11,'s',gris)
    trait(46,528,1054,528)
    texte(46,561,478,haut,15.2,24)
    texte(560,561,478,bas,15.2,24)
    pied(info)
# Couverture
rect(0,0,W,H,noir)
image(vue(1),0,0,W,527,True)
txt(47,573,'MONT-SAINT-MICHEL     /     LA MERVEILLE     /     NIVEAU BAS',12,'b','#D9BC93')
txt(45,645,'L’Aumônerie',51,'r',blanc)
txt(48,700,'Étude de restitution     •     Lumière et géométrie des deux nefs',15,'s','#E4E6DE')
txt(1049,591,'07',27,'r',blanc,'d');txt(1049,613,'TRAVÉES',10,'b','#D9BC93','d')
txt(1049,675,'08',27,'r',blanc,'d');txt(1049,697,'BAIES',10,'b','#D9BC93','d')
c.showPage()
comparaison(2,'Vers le Cellier','L’AXE DE LA SALLE',26,2,
    'Sur la vue ancienne ND 138, le mur sud porte un cordon horizontal. La lumière entre à droite. Au fond, quelques marches s’élèvent à côté du passage qui mène au Cellier.',
    'La vue de contrôle reprend la perspective de la nef nord. La porte à deux vantaux est fermée ici. La pente de l’escalier et le détail de la serrurerie sont interprétés.',
    'Collection Cornell University Library. Les mentions de source et de licence sont cliquables.')
comparaison(3,'Le jour sur les chapiteaux','L’AXE INVERSE',2,1,
    'Sur le cliché de 2017, la lumière indirecte souligne la naissance des voûtes. La limite entre le fût circulaire et le chapiteau carré reste lisible malgré le badigeon.',
    'La ligne des appuis guide le regard vers la fenêtre du pignon. Les comptoirs et les cloisons temporaires sont omis. Le décor associe une salle dégagée à un éclairage contemporain.',
    'Vues comparées à hauteur de regard. La position de la caméra est estimée.')
# Supports
entete(4,'Du tambour au tailloir','PIERRE ET ENDUIT')
titre(46,145,'FIG. 56     /     AUMÔNERIE')
# Extrait de la moitié gauche de la planche, reproduit dans sa teinte d’origine.
def detail(f,x,y,w,h,a,b,large,haut):
    iw,ih=Image.open(f).size
    k=min(w/large,h/haut)
    c.saveState()
    path=c.beginPath();path.rect(x,H-y-h,w,h);c.clipPath(path,fill=0,stroke=0)
    c.drawImage(str(f),x-a*k+(w-large*k)/2,H-y+b*k-ih*k-(h-haut*k)/2,iw*k,ih*k)
    c.restoreState()
detail(doc('D04'),46,162,246,453,241,456,442,918)
origine('D04',46,641)
image(vue(7),322,138,392,254)
image(vue(8),728,138,326,254)
titre(322,419,'07     /     LA CORBEILLE');titre(728,419,'08     /     LES ARÊTES')
trait(322,438,1054,438)
texte(322,475,710,'Le socle superpose une plinthe, un chanfrein et des moulures circulaires. Au-dessus des six tambours, le diamètre s’élargit et la corbeille passe du cercle au carré.',15.5,25)
texte(322,575,710,'Chaque travée reçoit deux voûtes d’arêtes. Les quatre quartiers se rencontrent sur les diagonales. Leurs départs s’appuient sur la largeur du tailloir et sur les consoles du mur.',15.5,25)
pied('Édouard Corroyer, Description de l’abbaye du Mont-Saint-Michel et de ses abords, 1877, fig. 56, détail.')
# Verre
entete(5,'L’épaisseur du mur','LA LUMIÈRE DES BAIES')
image(photo(23),46,133,539,361)
origine('P23',46,517)
image(vue(9),607,132,447,272)
titre(607,429,'09     /     LE BANC DE PIERRE')
image(vue(10),607,452,447,203,True)
texte(46,554,515,'Un linteau en pierre sépare le châssis de bois du jour haut. Les octogones et les petits losanges reprennent le rythme du réseau visible sur la photo. Leur dessin est interprété.',15,24)
txt(607,676,'10     /     Détail du linteau, des plombs et du verre',11,'b',or1)
pied('Les deux parties vitrées transmettent le jour. Les sources d’appoint sont exclues des réflexions et de la transmission.')
# Façade
entete(6,'Six fenêtres au nord','LE RACCORDEMENT AU MONT')
image(doc('E12'),46,127,417,266)
origine('E12',46,414)
image(doc('E22'),485,127,417,266)
origine('E22',485,414)
txt(1052,171,'N',36,'r',or1,'d')
txt(1052,198,'VUE',11,'b',gris,'d')
txt(1052,215,'DEPUIS',11,'b',gris,'d')
txt(1052,232,'LA BAIE',11,'b',gris,'d')
trait(46,434,1054,434)
image(d/'Facade-Nord.jpg',46,446,562,202)
titre(46,667,'MAQUETTE     /     NIVEAU BAS ISOLÉ POUR CONTRÔLE')
texte(637,472,412,'La figure 15 montre un mur plein en bout de salle. Les vues de la façade actuelle montrent le massif plein plus à l’ouest, sous les baies géminées.',14.5,22)
texte(637,591,412,'Le modèle conserve la troisième travée aveugle en partant de l’ouest. Sur cette vue extérieure, l’ouest est à droite.',14.5,22)
pied('Étude de façade sous un ciel uniforme. Les éclairages du studio intérieur sont coupés.')
# Test comparatif, même cadrage du pignon.
entete(7,'Pourquoi les fenêtres paraissaient blanches','LE PIGNON EST')
titre(46,146,'ESSAI     /     APPOINTS INTÉRIEURS ACTIFS')
titre(560,146,'VERSION RETENUE     /     LUMIÈRE EXTÉRIEURE')
image(R/'Comparaison/Pignon-avec-appoints.jpg',46,162,494,342)
image(d/'Facade-Est.jpg',560,162,494,342)
trait(46,528,1054,528)
texte(46,561,478,'Les lampes destinées aux plans intérieurs éclairaient les parois derrière les fenêtres. Vues depuis la baie, celles-ci prenaient l’aspect de panneaux blancs.',15,24)
texte(560,561,478,'Seules les deux scènes de la salle utilisent désormais ces lampes. Le verre et les plombs sont identiques dans les deux rendus. La luminosité du mur central reste stable.',15,24)
pied('Même ciel de contrôle et même caméra. Les relevés sur les deux images figurent dans Controle-facades.txt.')
# Portes
entete(8,'Les seuils de l’Aumônerie','CIRCULATION')
image(vue(5),46,130,615,388)
titre(46,542,'05     /     LE PASSAGE À L’OUEST ET LES MARCHES')
image(vue(6),681,130,373,230)
image(vue(12),681,378,373,230)
txt(681,638,'06   Les deux vantaux       /       12   Le porche sud',12,'b',or1)
texte(46,587,581,'Corroyer décrit deux vantaux superposés, chacun retenu par une barre. Le départ de l’escalier est visible à droite de la porte. Le Cellier reste à construire derrière ce seuil.',15,24)
pied('Description de l’abbaye, pages 153 et 154. La cour et la montée complète du degré ne sont pas restituées dans ce module.')
# Séquence
entete(9,'Trois mouvements de caméra','PARCOURS     /     15 SECONDES')
for n,(frame,h,t,k) in enumerate([(72,'00 – 06 s','Sous les voûtes','Un travelling vers l’est suit les supports et découvre la lumière du pignon.'),
                                 (192,'06 – 10 s','Le jour haut','La caméra remonte du châssis à la partie haute de la baie. La mise au point accompagne le mouvement.'),
                                 (300,'10 – 15 s','Le passage occidental','Le dernier mouvement revient vers le Cellier et les premières marches du degré.')]):
    y=130+183*n
    image(d/('Parcours-%03d.jpg'%frame),46,y,411,172)
    titre(493,y+28,h+'     /     IMAGE '+str(frame))
    txt(492,y+66,t,23,'r')
    texte(493,y+101,517,k,14.7,22)
pied('Photogrammes issus du master. La scène 15 contient les 360 positions à 24 images par seconde. Aucun export vidéo dans ce dossier.')
# Plan et échelle
entete(10,'Les trois niveaux de la Merveille','SOURCES ET COTES')
detail(doc('D02'),46,135,329,460,366,301,681,1463)
origine('D02',46,622)
titre(427,160,'LA SALLE J     /     FIGURES 15, 56 ET 58')
texte(427,204,594,'Le niveau bas repose sous la salle des Hôtes. Le Réfectoire actuel forme le dernier niveau. Les noms des étages supérieurs ont changé depuis la publication du dessin de Corroyer.',15,24)
for i,(a,b) in enumerate([('Longueur intérieure','34,40 m'),('Largeur des deux nefs','9,91 m'),('Hauteur libre à la clef','environ 7 m'),('Altitude du dallage dans la maquette','61,79 m')]):
    y=309+i*39;trait(427,y-22,1054,y-22)
    txt(427,y+3,a,14,'s',gris);txt(1054,y+3,b,14,'b',noir,'d')
trait(427,442,1054,442)
texte(427,481,607,'Les dimensions sont ajustées à la maquette. Le profil des bases, le motif des verres, les teintes et l’éclairage sont des choix de restitution. Les plans cotés du modèle figurent dans Plan-et-coupes.pdf.',15,24)
u=txt(427,621,'Consulter l’ouvrage numérisé d’Édouard Corroyer',14,'b',or1)
lien(catalogue['D01']['Source'],427,621,u)
pied('Le registre References.csv distingue les documents utilisés des clichés de l’Aquilon et de la citerne écartés au tri.')
c.save()
