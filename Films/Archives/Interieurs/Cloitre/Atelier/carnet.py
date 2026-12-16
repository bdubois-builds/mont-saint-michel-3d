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
c=Canvas(str(R/'Carnet-Cloitre.pdf'),pagesize=(W,H),pageCompression=1)
c.setTitle('Du cloître à l’Aumônerie • Mont-Saint-Michel')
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
import points as P
def photo(n,x,y,w,h):
    fic=P.image(n)
    pic(fic,x,y,w,h)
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
def pastille(x,y,n,r=10):
    c.setStrokeColor(C(paper));c.setLineWidth(1.5);c.setFillColor(C(or1));c.circle(x,H-y,r,stroke=1,fill=1)
    txt(x-stringWidth(str(n),'b',r)*.5,y+r*.344,str(n),r,'b',blanc)
base='https://github.com/bdubois-builds/mont-saint-michel-3d/tree/main/Films/Archives/Interieurs/Cloitre/'
visite='https://bdubois-builds.github.io/mont-saint-michel-3d/visite-cloitre.html'
def bouton(x,y,texte,url):
    w=stringWidth(texte,'b',12)
    txt(x,y,texte,12,'b',or1);ligne(x,y+5,x+w,y+5,or1,.7)
    lien(x,y-20,w,28,url)
def credit(r,x,y):
    a=catalogue[r]
    txt(x,y,r+'    /    '+a['Auteur']+'    /    '+a['Droits'],10,'b',or1)
    lien(x,y-14,340,19,a['Notice']);bouton(x+385,y,'Licence',a['Licence'])
c.setFillColor(C(paper));c.rect(0,0,W,H,fill=1,stroke=0)
photo(217,0,0,W,497)
txt(44,540,'MONT-SAINT-MICHEL      /      LA MERVEILLE      /      CARNET DE RESTITUTION     27',12,'b',or1)
txt(42,608,'Du cloître au réfectoire',46,'r')
para(46,650,660,'La galerie longe le jardin. Au milieu des arcatures, une porte basse ouvre sur toute la longueur du réfectoire. En quarante mètres, la lumière change deux fois de direction.',15,23)
bouton(823,593,'Ouvrir la visite commentée',visite)
bouton(823,631,'Mesurer le portail',visite+'#portail')
bouton(823,669,'Télécharger les dessins DXF',base+'Plans')
fin('V05–06    /    Galerie orientale et pignon ouest    •    Vue de couverture, image 217 du parcours Blender')
album(2,'Le préau entre deux rangs de colonnettes','Galerie orientale   /   Les trois vues sont prises à moins de sept secondes d’intervalle.',65,[1,145],
      'Une profondeur donnée par le décalage',
      'Le premier rang de fûts se déplace plus vite dans le cadre que celui du jardin. Au fil de la marche, les chapiteaux se dissocient, puis se recouvrent. Un retour de lumière sous le couvert permet de lire leur face intérieure.',
      ['La caméra part de la galerie, à hauteur de regard.','Le jour rasant détache les reliefs des écoinçons.'])
def comparaison(n,titre_p,st,frames,refs_id,titres,notes):
    titre(titre_p,n,st)
    for k,(x,ref) in enumerate(zip([44,571],refs_id)):
        c.setFillColor(C('#E9E6DD'));c.rect(x,H-388,500,237,fill=1,stroke=0)
        pic(refs/(ref+'.jpg'),x,151,500,237,'contain');credit(ref,x,411)
        pic(P.image(frames[k]),x,435,500,148,dy=0 if frames[k]==145 else .5);cle(frames[k],x,605)
        txt(x,635,titres[k],18,'r')
        para(x,660,494,notes[k],12.3,18)
    fin('En haut, photographies de référence sur Wikimedia Commons. Cliquer sur le crédit pour ouvrir la notice. En bas, extraits des rendus Cycles.')
comparaison(3,'Lire le côté ouvert et le côté plein','Les angles de prise de vue diffèrent. Ces rapprochements servent à lire les formes et les contrastes.',[217,145],['C040','C043'],
             ['Le berceau et le mur du fond','Les retombées sur les chapiteaux'],
             ['Le bois sombre réunit les deux parois. La succession des arcs aveugles, à droite dans le rendu, donne l’échelle du chemin couvert.',
              'Le jour traverse les deux rangs. La position des appuis vient de la galerie du modèle général. Le décor sculpté reste une interprétation.'])
album(4,'Le passage dans le pignon ouest','L’axe de la galerie et celui de la grande salle se croisent sous le couvert.',397,[313,481],
      'La porte cadre déjà le mur de la croix',
      'La caméra tourne vers le réfectoire et s’aligne entre les deux piédroits. Les assises latérales portent les claveaux de l’intrados. Les dalles traversent le mur sans marche ajoutée. La première bande du pavement guide le regard au fond de la salle.',
      ['À la sortie du tournant, la porte quitte le bord du cadre.','Au milieu de la traversée, le mur masque les fenêtres latérales.'])
titre('Le gabarit du portail',5,'Coupe transversale B–B    /    X = 15,45 m dans le repère des Hôtes    /    Dimensions du modèle en mètres')
don=json.loads((R/'Releve-HT.json').read_text())
bb=don['lignes']['travers']
def xy(y,z):return 285+157*(y-3.49),643-157*(z-9)
c.saveState();p=c.beginPath();p.rect(44,H-686,498,544);c.clipPath(p,stroke=0)
for dz in [0,1.2,1.8,2.4,2.784]:
    u,v=xy(3.49,9+dz)
    ligne(80,v,505,v,raye,.6)
    txt(45,v+4,('%.2f'%dz).replace('.',','),10,'s',teinte)
for row in bb:
    for e,f in zip(row,row[1:]):ligne(*xy(*e),*xy(*f),vert,1.1)
u,v=xy(3.49,10.2)
for j in [-1,1]:
    a=u+j*.769*157
    ligne(a,v-7,a,v+7,or1,1.5);ligne(a,v,u,v,or1,1.5)
txt(u-23,v-13,'1,54 m',14,'b',or1)
c.restoreState()
txt(47,704,'Coupe du maillage avant adoucissement des arêtes',11,'s',teinte)
for j,(ind,t,app) in enumerate([
('01','1,54 m entre parements','À 1,20 m du sol, le vide est un peu plus étroit que l’ouverture brute de 1,56 m. Une mesure prise plus haut donnerait encore une autre valeur à cause de la courbure de l’arc.'),
('02','2,78 m dans l’axe','La hauteur au centre de la coupe est supérieure au minimum de 2,67 m trouvé sur les trois lignes de contrôle qui accompagnent le déplacement de la caméra.'),
('03','Un sol continu','Le sol est à +9,00 m dans le repère des Hôtes. Le plus grand ressaut échantillonné sur le trajet ajouté atteint environ 6 mm. Ces valeurs décrivent la géométrie virtuelle.')]):
    y=193+j*146;txt(585,y,ind,12,'b',or1);txt(621,y,t,20,'r');para(622,y+28,437,app,13,19)
bouton(621,657,'Déplacer la ligne de mesure dans le lecteur',visite+'#portail')
fin('Pour une impression à l’échelle, utiliser la deuxième feuille de Plan-et-coupes.pdf sur papier A3 à 100 %.')
album(6,'Le volume se déploie au-delà du seuil','De la pierre au pavement à motifs    /    L’axe se prolonge sous la charpente.',529,[625,769],
      'Du contre-jour à la lumière latérale',
      'En sortant de la porte, le regard passe de deux baies frontales aux deux files de fenêtres. Les embrasures font varier la lumière sur les murs. L’alignement des bancs conduit ensuite la caméra vers le centre du réfectoire.',
      ['Le rythme des entraits devient visible au-dessus de l’allée.','Le regard se tourne vers les fenêtres et le mobilier.'])
comparaison(7,'La salle à hauteur de regard','Le mobilier et le sol permettent de retrouver la direction du mouvement.',[889,1069],['R028','R029'],
             ['La lumière entre les trumeaux','Le bord des tables'],
             ['Une légère rotation suffit à faire apparaître les baies étroites. La profondeur des tableaux commande leur ouverture apparente.',
              'Les motifs du sol changent à proximité des tables centrales. Le retour de la caméra se fait dans la largeur libre de l’allée.'])
album(8,'Retrouver le chemin des Hôtes','Le travelling ajouté s’achève avant la descente du degré.',1297,[1153,1213],
      'À 54 secondes, la prise précédente reprend',
      'Les 10 704 positions et orientations qui suivent le raccord reprennent celles de la scène 26. Les lumières animées retrouvent le même temps de lecture. Le mouvement continue vers les Hôtes, les cryptes, le promenoir et la Merveille.',
      ['Les baies se distinguent au cours du demi-tour.','Le point de reprise se rapproche, le long du banc.'])
titre('Ce que les coupes permettront de vérifier',9,'Préparation du rapprochement avec les fonds historiques    /    État des connaissances avant superposition')
for j,(cap,corps) in enumerate([
('Choisir le même état de l’abbaye','Pour chaque feuille, relever sa date, sa légende et sa cote d’archive. Distinguer le relevé de l’existant, le projet d’un architecte et la restitution d’un état disparu. Comparer ensuite des coupes de même niveau.'),
('Caler sans déformer','Utiliser l’échelle graphique et plusieurs points répartis entre les galeries et les murs du réfectoire. Conserver des points indépendants pour mesurer l’écart après calage. Documenter l’épaisseur des traits et les déformations du papier.'),
('Vérifier les espaces et les accès','Suivre les deux faces de chaque mur, puis les seuils, niveaux de sol et départs d’escalier. Une zone vide peut aussi correspondre à un changement de niveau ou à un vide sous toiture. Relever les pièces réellement absentes après cette lecture.'),
('Conserver les incertitudes','Redessiner les traits confirmés dans un calque distinct des hypothèses. Pour chaque écart, conserver la feuille, les points témoins et l’incertitude. Un tracé vectoriel améliore la lisibilité. Sa précision dépend des mesures de départ.')]):
    y=183+j*130;pastille(60,y-6,j+1,13)
    txt(95,y,cap,19,'r');para(95,y+30,936,corps,13.5,20)
bouton(95,692,'Consulter les trois dessins et les 22 mesures',base+'Plans')
bouton(634,692,'Retrouver les sources et le registre des passages',base)
fin('Les données du chantier sont dans le repère local HT. L’altitude de référence de la maquette reste à vérifier sur un relevé coté.')
c.save()
