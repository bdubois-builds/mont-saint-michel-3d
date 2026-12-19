"""Carnet de restitution des éperons du couchant. Lancer depuis le dossier de l’étude, après les rendus et mesures."""
from pathlib import Path
import csv,json,os,math
from reportlab.pdfgen import canvas
from reportlab.pdfbase import pdfmetrics as fm
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.lib.utils import simpleSplit,ImageReader
from reportlab.lib.colors import HexColor
F=Path(os.environ.get("DOSSIER_POLICES","/usr/share/fonts/truetype"))
for n,z in zip(['R','B','S','I'],['dejavu/DejaVuSans','dejavu/DejaVuSans-Bold','liberation/LiberationSerif-Regular','liberation/LiberationSerif-Italic']):
    fm.registerFont(TTFont(n,str(F/(z+'.ttf'))))
W,H=872,600
c=canvas.Canvas('Mont-V54.pdf',pagesize=(W,H),pageCompression=1)
c.setTitle('Mont-Saint-Michel · Les éperons du couchant')
c.setAuthor('Mont-Saint-Michel 3D')
papier='#f9f7ef';cuivre='#26574e';ocre='#984524';encre='#143934';gris='#455e5a';dore='#e2b570';pale='#c2d7ce'
def txt(x,y,s,size=11,f='R',col=encre,ag='left'):
    c.setFillColor(HexColor(col));c.setFont(f,size)
    assert fm.stringWidth(s,f,size)<W-12
    getattr(c,{'left':'drawString','right':'drawRightString','c':'drawCentredString'}[ag])(x,H-y,s)
def para(x,y,s,w,sz=11.4,ls=17,col=gris,f='R',lim=552):
    lines=simpleSplit(s,f,sz,w)
    for u in lines:
        assert y<lim,(page,u,y)
        txt(x,y,u,sz,f,col);y+=ls
    return y
def rect(x,y,w,h,col):
    c.setFillColor(HexColor(col));c.rect(x,H-y-h,w,h,fill=1,stroke=0)
def trait(x,y,X,Y,col=pale,width=.65):
    c.setStrokeColor(HexColor(col));c.setLineWidth(width);c.line(x,H-y,X,H-Y)
def img(n,x,y,w,h,ag=.5):
    p=n if n.endswith('jpg')else 'Images/'+n+'.jpg'
    a,b=ImageReader(p).getSize();t=min(w/a,h/b)
    x+=(w-t*a)*ag;y+=(h-t*b)*.5
    c.drawImage(p,x,H-y-t*b,t*a,t*b)
    return x,y,t*a,t*b
page=0
def ouvrir(s='',k='',fam='RESTITUTION',fond=papier):
    global page
    if page:c.showPage()
    page+=1
    rect(0,0,W,H,fond)
    inv=fond==encre
    base=pale if inv else cuivre
    marq=dore if inv else ocre
    txt(34,32,'MONT-SAINT-MICHEL     /     FRONT OUEST',9.2,'B',base)
    txt(838,32,'V54     /     '+fam,9.2,'B',base,'right')
    trait(34,46,838,46,base,.5)
    if s:txt(34,91,s,33,'S',encre)
    if k:txt(838,89,k,10,'B',marq,'right')
    trait(34,561,838,561,base,.5)
    txt(34,582,'Atelier de restitution    /    Les éperons du couchant',9,'R',base)
    txt(838,582,f'{page:02d}',10,'B',marq,'right')
def titre(x,y,s):
    txt(x,y,s,10,'B',ocre)
def mesure(x,y,n,k):
    txt(x,y,n,25,'S',cuivre);txt(x,y+19,k,9,'B',ocre)
def paire(nom,titre_pg,loc,question,suite):
    ouvrir(titre_pg,loc)
    for j,(ver,leg) in enumerate([('V53','Modèle de départ'),('V54','Nouvelle géométrie')]):
        x=34+j*408
        txt(x,122,ver+'    /    '+leg,10,'B',cuivre)
        rect(x,134,396,303,'#e4e9e4')
        img(ver+'-'+nom,x,134,396,303)
    txt(34,476,question,21,'I',encre)
    para(34,505,suite,789,11.8,17,gris)
def lire(n):
    return json.loads(Path('Mesures/'+n+'.json').read_text())
import numpy as np
from reportlab.pdfbase.pdfmetrics import stringWidth
q=lire('comparaison');t=lire('controle');construction=lire('construction')
nv=sum(s[-1]for s in construction['objets_ajoutes'])
a=q["batiment"]['Ensemble'];points=np.loadtxt('Mesures/lidar.csv',skiprows=1,delimiter=',')
assert len(points)==1893 and len(points[points[:,4]==6])==693 and nv==16065
def nombre(x):return format(x,',').replace(',',' ')
def cm(x):return ('%.1f'%(x*100)).replace('.',',')
def lien(x,y,leg,url):
    txt(x,y,leg,11,'B',cuivre)
    w=stringWidth(leg,'B',11)
    trait(x,y+3,x+w,y+3,cuivre,.6)
    c.linkURL(url,(x,H-y-5,x+w,H-y+13),relative=0,thickness=0)
def cercle(x,y,r,teinte):
    c.setFillColor(HexColor(teinte));c.circle(x,H-y,r,fill=1,stroke=0)
def duo(k,g,d,l,r,leg,comment):
    ouvrir(k,'RÉFÉRENCES')
    for i,(im,texte)in enumerate([(g,l),(d,r)]):
        x=34+408*i
        txt(x,125,texte,10,'B',cuivre)
        img(im,x,139,396,282)
    txt(34,467,leg,21,'I')
    para(34,497,comment,790,11.6,17)
ouvrir(fam='CARNET DE RESTITUTION',fond=encre)
img('Grand-Eperon',284,62,554,479)
txt(34,114,'TERRASSE OCCIDENTALE',10,'B',dore)
for j,ligne in enumerate(['Les éperons','du couchant']):txt(34,179+49*j,ligne,42,'S',papier)
para(35,290,'Les appuis vus de la baie, les six ouvertures du mur et le raccord avec la galerie sud.',214,13.3,20,pale)
txt(35,463,'ÉTUDE 54',10,'B',dore)
txt(35,487,'Mont-Saint-Michel 3D',13,'I',papier)
txt(35,509,'Scène, relevés et survol',10.3,'R',pale)
ouvrir('Du rocher au belvédère','LECTURE DES VOLUMES')
img('Axo-Ouest',32,110,258,422);img('Axo-Mur',285,110,252,422)
titre(559,137,'UN MUR ENTRE DEUX APPUIS')
y=para(559,167,'Le grand contrefort au sud change de pente à plusieurs reprises. Au nord, un appui plus étroit encadre les baies. Les maçonneries en retrait prennent le relais sur le flanc droit.',271,11.16,17)
titre(559,y+30,'LES OUVRAGES ISOLÉS')
y=para(559,y+57,'Les deux projections isolent les ajouts. Les façades et les soubassements voisins sont masqués ici. La tablette bleue couvre le palier du retour.',270,11.16,17)
mesure(559,470,'19','OBJETS')
mesure(692,470,nombre(nv),'PIÈCES FERMÉES')
duo('Les témoins du front ouest','DC-Front','DC-Arcades','01    /    Vue depuis la baie','02    /    Dans l’axe de la galerie',
    'Le front est percé à trois hauteurs différentes.',
    'Sur les projections, les deux baies hautes se détachent clairement. Plus bas, deux petits jours superposés sont presque au contact de la végétation. Les profils des bois et des fers sont moins lisibles. Projections du relevé Drones-Center pour le CMN, 2022, CC BY 4.0.')
paire('Eperon','Le grand contrefort','SUD-OUEST','Un retour bleuté et un pic de terrain disparaissent.',
    'Le volume en pente est rebâti en assises, avec deux ressauts et une nervure plus étroite. Le terrain qui remontait devant la maçonnerie est abaissé localement. Le parapet supérieur garde sa position.')
paire('Courtine','Le mur entre les éperons','OUEST','Les baies s’ouvrent dans l’épaisseur de la courtine.',
    'Le parement continu de la V53 masquait les percements. L’ancien appareil est réservé par pièces complètes. Le nouveau mur contourne les ouvertures et se referme contre les deux appuis.')
paire('Verrieres','Les deux croisées','DÉTAIL','Le verre passe derrière la traverse et les petits bois.',
    'Les claveaux suivent un arc surbaissé. Les vitrages, les montants et les tableaux sont distincts. Le relevé donne la position des baies. Le détail de la menuiserie reste une interprétation.')
paire('Tuyaux','Le rejet des eaux','AU SOMMET','Les trois pierres en saillie portent une ombre sur le mur.',
    'Le bandeau de couronnement passe sous le parapet. Les débords sont modélisés individuellement. La restitution se limite à la partie visible depuis l’extérieur.')
paire('Raccord','La galerie au retour du mur','CÔTÉ SUD','Retrouver la grille et sa voisine au fond du palier.',
    'Le pan oblique et la fermeture latérale remplacent deux grandes faces planes. La baie grillée antérieure est conservée. Les dalles se terminent au retour de la maçonnerie du palier.')
paire('Volet','Le seuil sous les arcades','PALIER','Le petit volet sort de l’ombre au-dessus de la couverture.',
    'Le ressaut du massif V47 masquait la fermeture basse. La reprise s’arrête sous le métal bleuté. Les joints debout, les agrafes et la nature de cette couverture sont proposés d’après la trace de teinte et de pente.')
paire('Fruit','Au pied du mur','SOUBASSEMENT','La pente n’efface plus la partie basse de l’ouvrage.',
    'Dix-huit échos de sol conservent le même écart médian de 4,5 cm. Le feuillage figuré sur le mur ne restitue pas encore toute la végétation buissonnante visible entre les contreforts.')
ouvrir('Où le relevé reste-t-il visible ?','CINQ PROJECTIONS','CONTRÔLE')
img('Grand-Courtine',34,116,462,356)
titre(521,143,'DEUX EMPRISES DE CONTRÔLE')
y=para(521,174,'Le contrôle compte les pixels du matériau photographique des Tribunes dans le secteur repris. Chaque vue peut observer la même pierre.',302,11,16)
for k,x in enumerate(['Front ouest','Retour sud']):
    v=['front','retour'][k]
    txt(522,272+48*k,x,11,'B')
    txt(697,272+48*k,nombre(lire('ouest')['V53'][v]['total']),12,'R',gris,'right')
    txt(812,272+48*k,'0',12,'B',cuivre,'right')
    trait(522,284+48*k,815,284+48*k)
txt(697,245,'V53',9,'B',ocre,'right');txt(812,245,'V54',9,'B',ocre,'right')
para(522,377,'Le test porte sur une famille de matériaux et des angles précis. Il ne garantit pas une reconstruction complète du reste du Mont.',301,11,16)
para(34,498,'Sur les neuf projections générales du Mont, le même matériau des Tribunes passe de 32 213 à 25 732 pixels. Les emprises locales et les vues générales utilisent des résolutions différentes.',780,11.6,17)
ouvrir('Les contrôles du LiDAR','693 POINTS DU BÂTIMENT','MESURES')
titre(34,134,'DISTANCE MÉDIANE À LA SURFACE, EN CENTIMÈTRES')
txt(664,134,'V53',10,'B',ocre);txt(757,134,'V54',10,'B',cuivre)
for i,(n,r) in enumerate(q['batiment'].items()):
    y=172+i*46
    txt(34,y,n,11.7,'B' if i==0 else 'R')
    txt(234,y,nombre(r['V54']['points'])+' pts',10,'R',gris,'right')
    for j,(key,clr)in enumerate([('V53',ocre),('V54',cuivre)]):
        m=r[key]['mediane_m'];rect(258,y-12+j*10,m*4030,6,clr)
        txt(689+j*92,y,cm(m),12.6,'B',clr,'right')
    trait(34,y+19,838,y+19)
para(34,417,'Sur les 693 premiers retours classés bâtiment, le 90ᵉ centile passe de 23,7 à 8,5 cm. Les 17 distances de plus de 50 cm disparaissent. Aucun point de classe 6 n’est disponible sur le petit renfort dans la sélection.',785,11.6,17)
para(34,486,'Ces distances non signées vont au triangle le plus proche. Les points ont servi au réglage du modèle. Cette comparaison interne ne mesure donc pas une précision absolue de chantier.',785,11.6,17)
ouvrir('La végétation au pied de la courtine','CLASSE 1','MESURES')
p=points[points[:,4]==1]
from taille import repere
u,v,z=repere(p[:,:3]).T
assert len(p)==1200
rouge=p[:,-1]>.50
assert rouge.sum()==11
rect(34,128,386,362,'#e5ece3')
for i in [60,65,70,75,80]:
    y=475-(i-48.)*10.6
    trait(67,y,403,y,'#b8cec4');txt(61,y+3,str(i),9,'R',gris,'right')
for k in np.argsort(rouge):
    x=65+(v[k]+14.)*28.4
    y=475-(z[k]-48.)*10.6
    if 67<x<411 and 130<y<480:cercle(x,y,2.35 if rouge[k]else 1.07,ocre if rouge[k]else cuivre)
txt(34,514,'Altitude NGF en mètres   /   Axe du front, du sud au nord',9.5,'R',gris)
titre(451,142,'ÉCHOS NON CLASSÉS')
para(451,176,'Sur les 1 200 premiers retours de classe 1, le nombre d’écarts supérieurs à 50 cm passe de 80 à 11. Les onze écarts restants, en rouille, se groupent entre 59 et 60 m d’altitude.',369,11.4,17)
para(451,293,'On les retrouve dans les deux bandes de vol. Leur position correspond à une zone feuillue du relevé. La présence de végétation basse et haute invite à garder ces observations à part.',368,11.4,17)
para(451,405,'Pour suivre cette piste, examiner le volume de la végétation avant de déplacer la pierre. Le feuillage est exclu des distances à la maçonnerie.',369,11.4,17)
ouvrir('Les raccords vus depuis la baie','RAYONS HORIZONTAUX','CONTRÔLE')
img('V54-Archeres',34,124,402,318);img('V54-Glacis',450,124,388,318)
mesure(36,458,'32 028','RAYONS SUR LA COURTINE')
mesure(344,458,'288 / 288','CIBLES SUR LES SIX BAIES')
mesure(645,458,'30 / 48','CIBLES SUR LE VOLET')
para(34,515,'Six rayons traversaient le mur en V53. Aucun ne le traverse sur la grille de la V54. Les dix-huit visées basses du volet butent sur le métal du palier. Le test échantillonné ne détecte pas les doublons internes.',800,10.8,15.6)
ouvrir('Deux mouvements en six secondes','24 IMAGES PAR SECONDE','SURVOL')
for j,k in enumerate(['Survol','Survol2']):
    x=34+408*j
    txt(x,125,['01    /    Autour du grand éperon','02    /    Descente le long des croisées'][j],10,'B',cuivre)
    img(k,x,145,396,223)
vol=np.loadtxt('Mesures/vol.csv',delimiter=',',skiprows=1)
assert len(vol)==144
mesure(34,418,'704 × 396','APERÇU VIDÉO')
mesure(284,418,'144','IMAGES CALCULÉES')
mesure(540,418,('%.2f m'%vol[:,-1].min()).replace('.',','),'MARGE MINIMALE AU DÉCOR')
para(34,488,'Le film est calculé en 3D dans Cycles. Pour lire le détail des pierres, utiliser les vues fixes. Les 2 304 positions de la caméra d’origine restent à au moins 3,79 m des ajouts. Deux parcours de quinze secondes sont disponibles dans l’extrait Blender.',792,11.25,16)
ouvrir('Reprendre l’étude','SOURCES ET LIVRABLES')
titre(34,131,'TÉMOINS')
lien(34,169,'Drones-Center pour le CMN, 2022','https://sketchfab.com/3d-models/le-mont-saint-michel-1ee28153b0954635999a2c897c0fad59')
para(34,199,'Le Mont-Saint-Michel, CC BY 4.0. Recalage, recadrage et projections du relevé sur les deux faces du mur. Les images DC sont identifiées dans le dossier Images.',372,11.15,16)
lien(34,296,'IGN   /   LiDAR HD · 0367-6847','https://geoservices.ign.fr/lidarhd')
para(34,327,'Mission 25LHDEE, acquisition du 4 mars 2026. Les observations et les résultats avant et après intervention figurent dans les tableaux du dossier Mesures.',372,11.15,16)
para(34,430,'Les photographies de John Samuel, AlSepPhoenix et Kamel15 éclairent la crête du parvis. Les crédits et les liens vers les originaux figurent dans Droits/Terrasse.md.',372,11.15,16)
titre(454,131,'OUVRIR LES FICHIERS')
base='https://github.com/bdubois-builds/mont-saint-michel-3d/tree/etude/eperons-v54/Films/Archives/V54'
lien(454,169,'Dossier de la V54',base)
para(454,199,'Décompresser le ZIP et ouvrir Comparer.html. Les quatorze paires de vues se consultent hors connexion. Le fichier Terrasse-V54.blend s’ouvre de façon autonome dans Blender 4.5.',368,11.15,16)
lien(454,296,'Notice de l’atelier','https://github.com/bdubois-builds/mont-saint-michel-3d/blob/etude/eperons-v54/Films/Archives/V54/Atelier/NOTICE.md')
para(454,327,'Pour charger le Mont complet, exécuter telecharger.py. Ce programme vérifie les fichiers et maintient le lien vers la bibliothèque Tournage. La V53 reste accessible séparément.',370,11.15,16)
para(454,430,'Le détail du volet et du métal, les joints et les végétaux restent des propositions. Le contrôle des points et des vues ne vaut pas certification architecturale.',367,11.15,16)
txt(454,535,'Mont-Saint-Michel 3D    /    Étude de travail',11,'I',gris)
assert page==16,page
c.save()
print(page,'pages')
