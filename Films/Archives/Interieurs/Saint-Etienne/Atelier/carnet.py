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
c=Canvas(str(R/'Carnet-Saint-Etienne.pdf'),pagesize=(W,H),pageCompression=1)
c.setTitle('Saint-Étienne • Chapelle du Mont-Saint-Michel')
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
def nom(n):return catalogue['P%02d'%n]['Auteur'].split(' from ')[0]
def lien(url,x,y,w):
    c.linkURL(url,(x,H-y-3,x+w,H-y+14),relative=0,thickness=0)
def attribution(n,x,y):
    r=catalogue['P%02d'%n]
    w=txt(x,y,'P%02d   /   %s   ·   Wikimedia Commons'%(n,nom(n)),11,'s',gris)
    lien(r['Source'],x,y,w)
    z=x+w+14
    u=txt(z,y,r['Licence ou droits à consulter'],11,'b',or1)
    lien(r['Lien de licence'],z,y,u)
def entete(n,titre,rub):
    rect(0,0,W,H,papier)
    txt(46,42,'MONT-SAINT-MICHEL     /     SAINT-ÉTIENNE',11,'b',or1)
    txt(1054,42,'%s     /     %02d'%(rub,n),11,'b',or1,'d')
    trait(46,57,1054,57)
    txt(44,106,titre,34,'r')
def pied(t):
    trait(46,688,1054,688)
    txt(46,714,t,11,'s',gris)
    txt(1054,714,'ABBAYE     /     NIVEAU INTERMÉDIAIRE',10.5,'b',or1,'d')
    c.showPage()
def duo(n,titre,k,f,rub,l1,l2,legende):
    entete(n,titre,rub)
    txt(47,147,'PHOTOGRAPHIE',11,'b',or1)
    txt(562,147,'BLENDER     /     VUE %02d'%k,11,'b',or1)
    image(photo(f),46,162,493,333)
    image(vue(k),562,162,493,333)
    attribution(f,46,520)
    txt(562,520,legende,11,'s',gris)
    trait(46,541,1054,541)
    for i,(a,b) in enumerate([l1,l2]):
        x=[46,562][i]
        txt(x,579,a,19.3,'r')
        y=texte(x,608,483,b,14,20)
        assert y<704,(n,y)
    pied('Les points de vue sont rapprochés à l’œil. Les liens sous les photographies donnent accès aux sources et aux licences.')
rect(0,0,W,H,noir)
image(vue(1),0,0,W,526,True)
txt(48,570,'MONT-SAINT-MICHEL     /     RESTITUTION 3D     /     ÉTAPE 11',11,'b','#EAB982')
txt(45,644,'Chapelle Saint-Étienne',50,'r',blanc)
txt(48,693,'De la niche de la Pietà aux sept marches de la salle de la Roue',19,'s','#E2DED3')
txt(1052,689,'CARNET DE VISITE',11,'b','#EAB982','d')
c.showPage()
duo(2,'Le mur du fond et les deux accès',2,1,'LE CHŒUR',
    ('Le décalage de l’autel','La table laisse libre le départ de l’escalier à droite. Une seconde porte s’ouvre à gauche, sous un arc surbaissé. Le chevet présente des moellons plus saillants que ceux des murs latéraux.'),
    ('Le contraste des matières','Les blocs du fond sont formés un à un. La croix en chêne se détache sur la pierre. L’alpha et l’oméga sont posés en relief sur la face de l’autel, comme sur la photographie de détail P13.'),
    'Vers l’est, depuis la deuxième travée.')
duo(3,'Le contrechamp depuis le palier',5,9,'LA CIRCULATION',
    ('L’arc et la descente','À travers l’ouverture, on retrouve la porte occidentale, la trémie avec sa balustrade et la perspective du pavement. Le dessin géométrique des tomettes est reconstitué à partir des vues P09 et P13.'),
    ('Le raccord avec la Roue','Le mur ouest du treuil comportait un pan plein. Sa nouvelle ouverture suit l’angle des deux salles. Un portillon ferme le palier, comme dans les références. La caméra peut passer au-dessus.'),
    'Vers l’ouest, depuis le départ du passage.')
duo(4,'La porte ouest et le fragment peint',9,10,'LE REVERS',
    ('Au-dessus de la porte','L’arc de décharge, le cintre de la porte et les marches sont distincts. Le panneau peint épouse le côté droit du voûtain. La clôture en chêne protège la descente au sud-ouest.'),
    ('Une texture localisée','Le cliché P20 d’AlSepPhoenix est projeté sur la forme du panneau. Le châssis, ses fixations et les chants sont construits en volume. La lumière du cliché reste perceptible dans les pigments.'),
    'Le panneau porte la texture P20, sous licence CC BY 4.0.')
duo(5,'L’autel, les lettres et la première marche',7,13,'LE MOBILIER',
    ('Une table sur un socle étroit','Le petit appareil du support contraste avec la dalle claire, chanfreinée sous sa face supérieure. La marche devant la table porte des joints décalés.'),
    ('Interprétation des détails','Les proportions et la patine s’appuient sur des vues prises sous des éclairages différents. Les sections de bois et le métal des deux lettres sont des choix de restitution.'),
    'Vue basse, de trois quarts, depuis le côté sud.')
duo(6,'La Pietà dans sa niche',6,5,'LE CALCAIRE',
    ('Lecture de la sculpture','Le voile et les plis du manteau encadrent la figure portée. La console, les coupelles et les deux cierges reprennent la disposition visible sur cette photographie.'),
    ('Limites du modèle','Le groupe est façonné en volumes subdivisés à partir de P05 et P12. Le visage, les mains et les plis restent interprétés. Un relevé rapproché permettrait de préciser la sculpture.'),
    'Reconstitution sculptée, sans projection photographique sur les figures.')
entete(7,'Quatre croisées et quatre jours au sud','LUMIÈRE')
image(vue(8),46,138,629,393);image(vue(12),690,138,364,226)
image(vue(4),690,380,364,220)
txt(46,562,'08    /    Les clefs vues depuis la nef de la chapelle',12,'b',or1)
texte(46,597,607,'Les nervures suivent les retombées des seize voûtains. Les quatre baies vitrées reçoivent une lumière froide, équilibrée par des rebonds plus chauds sur la chaux et près du panneau peint.',15,22)
txt(690,627,'12 et 04    /    Plombs, barlotières et embrasures',12,'b',or1)
texte(690,652,355,'Le verre réfracte le ciel. Les lampes de travail sont invisibles dans les reflets et la transmission.',11.7,17)
pied('Calcul Cycles sous Blender 4.5 LTS. Les douze vues fixes ont été calculées à un échantillonnage de contrôle.')
entete(8,'Le débouché sur le treuil','LA ROUE')
image(vue(10),45,142,650,406)
image(photo(11),726,141,326,407)
txt(46,576,'10   /   La galerie et les rayons du treuil à travers l’arc',12,'b',or1)
attribution(11,733,576)
texte(46,614,978,'Le passage est construit jusqu’au parement ouest de la salle de la Roue. Le treuil visible entre les piles est le maillage de la salle voisine. Le portillon, l’angle du raccord et la hauteur des marches restent des estimations tirées des vues et des contraintes du master.',15,22)
pied('Le passage rejoint un second décor modélisé. Les autres couloirs restent limités aux départs.')
entete(9,'Repères pour la suite de la visite','LE PROJET')
image(vue(3),46,137,482,301)
image(vue(11),571,137,482,301)
txt(46,465,'03    /    Retour vers la porte occidentale',12,'b',or1)
txt(571,465,'11    /    Niche, jours hauts et départ de la galerie',12,'b',or1)
txt(46,516,'Lecture historique',21,'r')
texte(46,550,483,'Le plan de Corroyer (1877, fig. 16, J) situe la chapelle. Les figures 284 et 285 de Gout (1910) précisent les quatre travées et la coupe. Sa figure 449 documente un état plus ancien. L’aménagement actuel est repris des photos, en excluant l’écran de visite et les panneaux temporaires.',13.6,20)
txt(571,516,'Prises de vues Blender',21,'r')
texte(571,550,480,'La scène 14 du master partage la chapelle avec la scène principale. Les trois mouvements durent ensemble 15 secondes à 24 images par seconde. Ils parcourent les travées, cadrent la Pietà puis se rapprochent du treuil. Le son et le montage du film existant restent inchangés.',13.6,20)
pied('33 références répertoriées dans References.csv. Le plan et les trois coupes figurent dans Plan-et-coupes.pdf.')

entete(10,'Trois mouvements dans la chapelle','PARCOURS DE 15 S')
for i,(n,indice,foc,duree,titre,note) in enumerate([
    (72,'001 – 144','22 mm','6 s','Franchir les travées','La caméra avance depuis le revers ouest. Le regard quitte les nervures et descend progressivement vers la croix.'),
    (192,'145 – 240','39 mm','4 s','S’arrêter devant la Pietà','Le mouvement latéral découvre le calcaire et la console. La distance de mise au point suit le groupe sculpté.'),
    (300,'241 – 360','28 mm','5 s','Rejoindre le treuil','Le regard passe de la table à l’escalier. Dans l’ouverture, les rayons de la Roue apparaissent entre les piles.')]):
    y=130+i*185
    image(d/('Parcours-%03d.jpg'%n),46,y,417,174.62)
    txt(493,y+26,'PLAN  %02d     /     %s     /     %s     /     %s'%(i+1,indice,duree,foc),11.5,'b',or1)
    txt(493,y+65,titre,21,'r')
    texte(493,y+99,525,note,14,21)
    txt(493,y+156,'Photogramme %03d    ·    Cycles'%n,11,'s',gris)
pied('Scène 14 du master lié. La vue finale est également enregistrée dans Rendus/Parcours-360.jpg.')
c.save()
