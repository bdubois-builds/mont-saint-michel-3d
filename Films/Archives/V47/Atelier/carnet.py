"""Carnet de restitution en planches horizontales. Lancer à la racine de l’atelier."""
import csv, json, sys
from pathlib import Path
from reportlab.pdfgen import canvas
from reportlab.lib.colors import HexColor
from reportlab.pdfbase import pdfmetrics as fonts
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.lib.utils import simpleSplit
from PIL import Image
import numpy as np
from vues import vues

W,H=960,612
fontsdir=Path('/usr/share/fonts/truetype/dejavu')
for nom,s in [('texte','Sans'),('fort','Sans-Bold'),('titre','Serif'),('ital','Serif-Italic')]:
    fonts.registerFont(TTFont(nom,str(fontsdir/('DejaVu'+s+'.ttf'))))
c=canvas.Canvas('Mont-V47.pdf',pagesize=(W,H),pageCompression=1)
c.setTitle('Du Poulain aux logis  /  Mont-Saint-Michel  —  V47')
c.setAuthor('Mont-Saint-Michel 3D')
c.setSubject('Étude des maçonneries et du relief aux abords de l’abbaye')
data=json.load(open('Mesures/bilan.json'))
fig=Path('Images')
vert='#173D35';pin='#246153';oranger='#984122';blanc='#FFFFFF';papier='#F8F6EF';regle='#C2C9BA';gris='#455955';pale='#E4EBE2'
def col(s):return HexColor(s)
def texte(x,y,s,f='texte',z=12,couleur=vert,align='left',maxi=None):
    w=fonts.stringWidth(s,f,z)
    if maxi:assert w<maxi+.1,(s,w,maxi)
    c.setFillColor(col(couleur));c.setFont(f,z)
    if align=='right':x-=w
    assert x>0 and x+w<=W and 0<y<H,(s,x,y,w)
    c.drawString(x,H-y,s)
def para(x,y,s,width=388,z=12,h=19,f='texte',couleur=gris):
    for l in simpleSplit(s,f,z,width):
        texte(x,y,l,f,z,couleur,maxi=width);y+=h
    return y
def box(x,y,w,h,fill):
    c.setFillColor(col(fill));c.rect(x,H-y-h,w,h,fill=1,stroke=0)
def line(x,y,X,Y,color=regle,k=.8):
    c.setStrokeColor(col(color));c.setLineWidth(k);c.line(x,H-y,X,H-Y)
def point(x,y,r,fill):
    c.setFillColor(col(fill));c.circle(x,H-y,r,fill=1,stroke=0)
def photo(version,cle,x,y,l,h):
    path=fig/(version+'-'+cle+'.jpg')
    assert path.is_file(),path
    with Image.open(path) as im:a,b=im.size
    assert abs(l/h-a/b)<.012,(cle,l,h)
    c.drawImage(str(path),x,H-y-h,l,h)
def page(i,theme,titre,soustitre=''):
    c.bookmarkPage('p'+str(i));c.addOutlineEntry(titre,'p'+str(i),0)
    box(0,0,W,H,papier)
    texte(38,32,'MONT-SAINT-MICHEL     /     RESTITUTION  3D','fort',9,pin)
    texte(922,32,'V47     /     '+theme.upper(),'fort',9,oranger,'right')
    line(38,44,922,44)
    texte(37,91,titre,'titre',31,maxi=885)
    if soustitre:texte(39,118,soustitre,'texte',12,gris,maxi=881)
    line(38,573,922,573)
    texte(38,592,'ATELIER DU RELIEF      •      MONT-SAINT-MICHEL      /      ÉTUDE EN COURS','fort',8,gris)
    texte(922,592,'%02d   /   10'%i,'fort',9,vert,'right')
def label(x,y,s):texte(x,y,s.upper(),'fort',9,oranger)
def fin():c.showPage()
def mesure(x,y,v,t,l=250):
    texte(x,y,v,'titre',26,pin,maxi=l)
    texte(x,y+21,t,'texte',10.5,gris,maxi=l)
page(1,'Carnet de chantier','Du Poulain aux logis','Deux terrasses de l’abbaye, étudiées depuis la baie et au niveau des marches.')
photo('V47','Jardin',38,143,655,393)
box(693,143,229,393,vert)
texte(713,178,'LE JARDIN DES LOGIS','fort',10,'#E1CBA4')
para(713,217,'Le mur tourne à la rencontre des marches. Une interruption de la main courante ménage l’accès à la terrasse.',186,16,24,'titre',blanc)
line(713,403,894,403,'#6F8E80')
para(713,430,'Le relevé aérien donne les niveaux. Les photos guident le dessin du mur, la place de l’arbre et les raccords visibles.',183,11,17,'texte','#D4E3DB')
texte(39,555,'Rendu Cycles  ·  Jardin des logis, vue rapprochée  ·  V47','ital',10,gris)
fin()
page(2,'Repérage','Où reste la texture photographique ?','Vue depuis le sud. Le bleu désigne les tribunes et les bâtiments monastiques. Le rose désigne le Châtelet et les logis.')
for x,tag,nom in [(38,'V46','01   /   Avant la reprise'),(490,'V47','02   /   Après la reprise')]:
    photo(tag,'Atlas-5',x,136,432,392.4)
    texte(x,550,nom+'     ·     '+tag,'fort',11,vert)
fin()
sections=[
('Sud','Deux niveaux au-dessus du talus','La galerie s’appuie sur un mur en retrait. Plus bas, le glacis incliné rejoint les maçonneries du versant.',
 'Les dalles du glacis ont une pente et des arêtes biseautées. Quatre raidisseurs rythment la partie supérieure du mur. Les exutoires dépassent du parement.',
 'Les contreforts de la pente et la voie du traîneau ont conservé leur tracé. Les façades supérieures et leurs baies restent en partie issues du relevé photographique.'),
('Arcades','Le sol sous les arcades','Au premier plan, la rive du palier. Au fond, les deux arcs déjà présents dans la V46.',
 'Les dalles s’arrêtent contre la galerie. Le relief a été abaissé localement sous le sol et des joues maçonnées portent les départs des arcs.',
 'La paroi claire au fond de l’arc de gauche et le petit jour à droite restent à documenter. Les profondeurs derrière les arcs sont proposées.'),
('Roue','Au pied du Poulain','Le couloir du traîneau sert de repère pour les deux flancs du rocher.',
 'Les déplacements du terrain sont limités à deux zones de forte pente. Des blocs de granite, des arbustes et des feuilles en relief reprennent les cassures du versant.',
 'Le calage utilise les points classés comme sol. La roche sous les feuillages et la position précise des arbustes restent interprétées.'),
('Jardin','La terrasse des logis','Le changement de direction du soubassement se lit dans les assises et dans la couvertine.',
 'Le nouvel angle ferme la rive du jardin. Des chaperons taillés en onglet épousent le pli du mur. Une plate-bande borde les logis et un anneau de pierres entoure le tronc.',
 'Les clichés 040 et 060 guident la position de l’arbre. Les essences, le détail de la fosse et les trois évacuations sont des hypothèses.'),
('Volée','Du jardin au palier bas','La main courante s’interrompt au droit de l’accès latéral. Les trois dernières marches prolongent la descente.',
 'Depuis le seuil, la première volée descend jusqu’à 61,326 m. La seconde rejoint un repos à 58,172 m. Les trois marches terminales mènent à 57,731 m.',
 'La forme générale suit les échos bas du laser. Les hauteurs et le nombre de marches sont les choix de cette restitution. La coupe de la page 9 permet de les vérifier.'),
('Seuil','Le débouché supérieur','La vue remonte vers les logis, entre le mur et le jardin.',
 'Des piédroits appareillés encadrent le vantail. Le linteau, les planches et les ferrures sont distincts. Le mur du fond est reculé au droit du seuil pour libérer le passage.',
 'Le modèle représente une porte fermée. Son dessin et le parement proche sont interprétés. Les irrégularités du mur haut, à gauche, restent visibles.')]
for i,(cle,titre,intro,a,b) in enumerate(sections,3):
    page(i,'Sud-ouest' if i<=5 else 'Est',titre,intro)
    photo('V47',cle,38,146,580,348)
    photo('V46',cle,644,146,278,166.8)
    label(645,333,'V46   /   même point de vue')
    label(39,515,'V47   /   restitution')
    y=para(39,537,a,576,11.4,16)
    assert y<=582,(y,cle)
    label(645,383,'Limites de lecture')
    assert para(645,408,b,274,11.7,18)<553
    texte(645,554,'Cycles    /    '+str(vues[cle][2])+' mm    /    image 398','ital',10,gris)
    fin()
page(9,'Coupe mesurée','Les niveaux de l’escalier','Le profil de la V47 est tracé entre le seuil supérieur et le palier bas, en mètres NGF-IGN69.')
box(38,141,587,320,'#EBEEE4')
X=lambda x:81+54.8*x
Y=lambda h:428-33*(h-57)
for h in range(58,66):
    line(81,Y(h),591,Y(h),'#CBD3C4',.6);texte(69,Y(h)+3,str(h),'texte',9,gris,'right')
for u in range(10):
    texte(X(u)-2,441,str(u),'texte',9,gris)
ligne=np.loadtxt('Mesures/ligne.csv',delimiter=',',skiprows=1)
for u,d,h in ligne:
    if 57.05<=h<65.4:point(X(u),Y(h),1.52,'#9EAFA2')
v=np.genfromtxt('Mesures/volées-V47.csv',delimiter=',',skip_header=1,usecols=(0,2,5));v=v[v[:,0]==4]
p=c.beginPath();p.moveTo(X(v[0,1]),H-Y(v[0,2]))
for _,u,h in v[1:]:p.lineTo(X(u),H-Y(h))
c.setStrokeColor(col(pin));c.setLineWidth(1.8);c.drawPath(p)
for u,d,h,*rest in np.loadtxt('Mesures/coupe.csv',delimiter=',',skiprows=1):point(X(u),Y(h),2.85,oranger)
texte(81,160,'Altitude (m)','fort',9,gris)
texte(595,453,'Distance depuis le seuil (m)','texte',9,gris,'right')
line(40,481,63,481,pin,2);texte(70,485,'Profil Blender','texte',10,gris)
point(188,481,2.8,oranger);texte(199,485,'Écho le plus bas par tranche','texte',10,gris)
point(389,481,2,'#9EAFA2');texte(400,485,'Autres retours dans la fenêtre','texte',10,gris)
para(39,517,'Bande de 1,04 m de large, découpée en 19 tranches de 50 cm, dont une dernière plus courte. Le laser a aussi rencontré des murs et du feuillage. Les échos au-dessus de la fenêtre du graphique figurent dans le fichier ligne.csv.',580,11.2,16)
mesure(650,178,'12,5 cm','Écart absolu médian sur les 19 échos bas')
mesure(650,251,'56,2 cm','Écart maximal à 0,93 m du départ')
line(650,292,920,292)
label(650,320,'Contrôle dans la scène rouverte')
para(650,344,'Les 5 922 rayons lancés sur neuf lignes rencontrent les marches ou les paliers prévus. Le ressaut maximal atteint 17,2 cm.',264,12,18)
para(650,439,'Le nuage a servi au calage. Ce contrôle renseigne sur la cohérence de la coupe. Il ne détermine pas la forme exacte de chaque marche.',264,12,18)
fin()
page(10,'Sources et vérifications','Reprendre l’étude','Le ZIP réunit les rendus, les mesures, un comparateur hors ligne, le modèle autonome et les scripts de construction.')
for x,v,t in [(38,'16','nouveaux objets texturés'),(336,'441 067','faces dans les nouveaux objets'),(634,'2 304','positions de caméra vérifiées')]:mesure(x,164,v,t)
line(38,204,922,204)
label(38,230,'Visibilité dans les deux emprises')
para(38,254,'Dans neuf projections, les pixels visibles de l’ancienne texture passent de 91 687 à 8 874 pour les zones étudiées. Un même point peut être visible plusieurs fois. Cet indice inclut les effets de masquage par les arbres.',406,11.5,17)
label(38,351,'Lire les fichiers')
para(38,375,'Ouvrir Comparer.html depuis le ZIP extrait pour parcourir les six paires et les neuf cartes. Terrasses-V47.blend réunit les seuls ajouts. Pour replacer les bâtiments dans le Mont, utiliser le script telecharger.py et conserver la bibliothèque Tournage.',405,11.5,17)
label(38,491,'Prochain contrôle')
para(38,514,'Au fond des arcades et sur les parties hautes des logis, croiser les vues obliques avec le relief avant de corriger les parements.',408,11.5,17)
label(493,230,'Photographies de référence   /   liens actifs')
refs=sorted(csv.DictReader(open('Mesures/photographies.csv')),key=lambda x:x['library_path'][-7:])
for i,row in enumerate(refs):
    y=255+25*i
    nom=row['library_path'][-7:-4]+'   '+row['author']
    texte(494,y,nom,'texte',10.8,pin,maxi=273)
    texte(922,y,row['license'],'texte',10,gris,'right')
    c.linkURL(row['page_url'],(492,H-y-4,921,H-y+12),relative=0,thickness=0)
    line(494,y+7,922,y+7)
para(494,388,'Wikimedia Commons. Les vues originales ont été consultées pour l’étude et restent accessibles chez leurs auteurs.',425,10.9,16)
label(494,443,'Altimétrie   /   IGN')
para(494,466,'© IGN, LiDAR HD, dalle 0367-6847. Acquisition du 4 mars 2026, édition du 20 novembre 2026, Licence Ouverte 2.0. Origine du repère local en Lambert-93, E 367 760 et N 6 846 810 m. Crédits et conditions des autres éléments dans le dossier Droits.',420,11.1,16)
fin();c.save()

