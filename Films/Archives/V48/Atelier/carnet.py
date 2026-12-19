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
c=canvas.Canvas('Mont-V48.pdf',pagesize=(W,H),pageCompression=1)
c.setTitle('Les façades hautes de l’abbaye  /  Mont-Saint-Michel  —  V48')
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
    texte(922,32,'V48     /     '+theme.upper(),'fort',9,oranger,'right')
    line(38,44,922,44)
    texte(37,91,titre,'titre',31,maxi=885)
    if soustitre:texte(39,118,soustitre,'texte',12,gris,maxi=881)
    line(38,573,922,573)
    texte(38,592,'ATELIER DU RELIEF      •      MONT-SAINT-MICHEL      /      ÉTUDE EN COURS','fort',8,gris)
    texte(922,592,'%02d   /   13'%i,'fort',9,vert,'right')
def label(x,y,s):texte(x,y,s.upper(),'fort',9,oranger)
def fin():c.showPage()
def mesure(x,y,v,t,l=250):
    texte(x,y,v,'titre',26,pin,maxi=l)
    texte(x,y+21,t,'texte',10.5,gris,maxi=l)
a=json.load(open('Mesures/controle.json'))
r=data['seuils']
def nb(v):return f'{v:,}'.replace(',',' ')
def fr(v):return str(v).replace('.',',')
page(1,'Carnet de chantier','Les façades hautes de l’abbaye','De la terrasse occidentale au jardin des logis, par le seuil du Poulain.')
photo('V48','Galerie',38,146,553,331.8)
label(616,160,'Au niveau du parvis')
y=para(616,192,'La galerie prend de la profondeur sous les deux arcs conservés. Les pierres de voûte reviennent derrière les claveaux. Au fond, la porte en bois marque l’emplacement supposé d’un passage.',300,12,19)
line(616,y+6,922,y+6)
label(616,y+37,'Lire cette étude')
para(616,y+66,'Les sept vues suivantes comparent les mêmes cadrages sous une lumière fixe. Les études techniques confrontent le modèle aux retours laser et situent les reprises à venir.',300,11.5,18)
mesure(38,522,nb(data['faces']),'faces ajoutées sur 17 objets')
mesure(340,522,nb(data['lidar']['Ensemble']['apparies']),'retours confrontés aux deux versions')
mesure(648,522,nb(a['positions']),'positions de caméra vérifiées')
fin()
paires=[
('Galerie','Terrasse occidentale','Sous les deux grands arcs',
 'Les deux berceaux reprennent les rayons et les niveaux des anciennes archivoltes.',
 'Profondeur et sol','La première travée est plus large. Sous les deux arcs, les dalles rejoignent la terrasse en tenant compte du soubassement à 63,20 m. Aux 330 emplacements testés, le sol reçoit bien le premier impact vers le bas.',
 'Hauteur de passage','Le minimum mesuré sur les lignes de contrôle atteint 2,80 m. Ces lignes évitent les piédroits. Les gonds et le dessin de la porte relèvent de la restitution.'),
('GalerieHaute','Terrasse occidentale','Deux registres au-dessus de la baie',
 'Les vues lointaines B059, B086 et B196 permettent de situer les grandes ouvertures.',
 'Niveau inférieur','Les quatre appuis provisoires cèdent la place à une maçonnerie percée. Chaque voûte suit le contour du claveau extérieur et se prolonge jusqu’au mur de fond.',
 'Niveau supérieur','Les jours hauts sont munis de fermetures en retrait. La forme du mur ancien reste perceptible au-dessus des deux arcs. Ces parties demandent des observations plus rapprochées.'),
('Poulain','Saut-Gaultier','Le mur sous les trois arcs',
 'Les vues D027, D064 et D070 restituent le rapport entre le versant, la voie et les maçonneries.',
 'Fond des arcs','Les arcs sculptés de la campagne précédente sont conservés. Le nouveau mur suit leurs retraits, avec de petites baies et deux fentes étroites à tableaux profonds.',
 'Inclinaison du pied','Le nu avance de 1,68 m vers la baie en descendant de 70,53 m à 65,32 m. Le talus se raccorde au parement supérieur et masque la coupure du relevé sur le flanc ouest.'),
('Traîneau','Voie du Poulain','Au seuil du monte-charge',
 'Deux rails franchissent l’intervalle de 1,87 m en projection horizontale entre la voie ancienne et le seuil.',
 'Jonction géométrique','Les deux bords de chaque rail rejoignent le modèle conservé à la coupe Y = −31,40 m. L’écart numérique maximal aux quatre sommets est inférieur à 0,01 mm. Ce test porte sur le fichier.',
 'Hypothèse de travail','Traverses, patins, caisse et ferrures rendent lisible le fonctionnement de la voie. La longueur du câble et les assemblages en bois sont proposés pour la restitution extérieure.'),
('Logis','Front du jardin','Les neuf baies des logis',
 'Les vues D040 et D060 complètent les percements et le bandeau déjà présents dans la V35.',
 'Maçonnerie','La nouvelle paroi est découpée autour des neuf embrasures conservées. Les 27 rayons de contrôle atteignent les cadres ou les traverses. Le contrefort central reçoit deux jours supplémentaires.',
 'Retour du palier','La rive du mur a été reculée au contact de la première marche. Sur neuf lignes et 5 922 points, le premier obstacle rencontré est toujours l’escalier V47. Le plus grand ressaut est de 17,2 cm.'),
('Corniche','Front du jardin','Le retour du glacis',
 'Le profil brisé laisse la baie centrale en retrait derrière le premier pan de pierre.',
 'Sous le bandeau','Les consoles et les 31 petites arcatures déjà présentes restent en place. Le mur se termine sous leurs appuis. Les chaînes d’angle et les appuis marquent la saillie du contrefort.',
 'Portée du relevé','Les contrôles laser portent sur les nus extérieurs. Le détail des joints, la profondeur des tableaux et la ferronnerie ne peuvent pas être établis avec certitude à cette distance.'),
('Toiture','Couverture des logis','Les ardoises et la souche',
 'Les deux versants rejoignent le faîtage au droit de la cheminée.',
 'Couverture','Les rangs de schiste sont décalés d’une demi-ardoise. Six variantes de matière et un léger relief différencient les faces à la lumière. La pente est calée sur les retours du versant extérieur.',
 'Souche','La mitre à deux ouvertures monte à 85,04 m dans le repère du projet. L’épaulement, les solins et la division de la bouche sont des restitutions. Le sommet observé dans le nuage est proche de 85 m.')]
for i,(cle,lieu,titre,accroche,t1,p1,t2,p2)in enumerate(paires,2):
    page(i,lieu,titre,accroche)
    for version,x,msg in [('V47',38,'Avant'),('V48',488,'Après')]:
        label(x,151,version+'   /   '+msg)
        photo(version,cle,x,163,434,260.4)
    for x,t,p in [(38,t1,p1),(488,t2,p2)]:
        texte(x,456,t,'fort',12,pin)
        y=para(x,480,p,426,11.35,16.2)
        assert y-16<568,(i,y)
    fin()
page(9,'Contrôle géométrique','Les écarts avec le LiDAR',
 'Sur chaque ligne, les deux modèles sont comparés aux mêmes retours IGN. Les distances absolues sont en centimètres.')
def ligne(y,s,p,head=False,alt=False):
    if head or alt:box(38,y-18,884,27,pin if head else pale)
    f='fort'if head or s=='Ensemble'else 'texte'
    co=blanc if head else vert
    texte(50,y,s,f,11,co)
    for x,k in zip([386,507,633,771,901],p):texte(x,y,k,f,11,co,'right')
ligne(168,'Secteur',['Points','Méd. V47','Méd. V48','P90 V47','P90 V48'],True)
for i,(s,v)in enumerate(data['lidar'].items()):
    ligne(198+i*29,s,[nb(v['apparies'])]+[fr(v[t][k])for k in ['mediane_cm','p90_cm']for t in ['avant','apres']],False,i%2==0)
line(38,449,922,449)
label(38,475,'Ce que mesure le tableau')
y=para(38,497,'Le rayon part devant le mur, ou au-dessus du toit. Le P90 est la valeur sous laquelle se trouvent 90 % des écarts. Les fenêtres de mesure et les points sans impact figurent dans les fichiers de contrôle.',425,10.7,15)
label(488,475,'Ce que le tableau ne garantit pas')
para(488,497,'Les points IGN ont aussi servi au calage. Le versant est plus échantillonné que les murs. Une faible médiane ne garantit ni la forme exacte de chaque détail ni la précision absolue du monument.',420,10.7,15)
fin()
page(10,'Coupe du pied','La pente sous le Saut-Gaultier',
 'La coupe rassemble les points de la travée, projetés suivant le profil du talus. Les deux axes sont en mètres.')
talus=data['talus']
with open('Mesures/laser-V48.csv') as f:
    rows={r['point_IGN']:r for r in csv.DictReader(f) if r['secteur']=='Pied du Gaultier'}
with open('Mesures/talus-V48.csv')as f:
    nu={r['point_IGN']:r for r in csv.DictReader(f)}
box(38,145,460,398,'#EEEEE6')
def X(d):return 125+112*d
def Y(z):return 488-80*(z-65.5)
for z in range(66,70):
    line(84,Y(z),472,Y(z),'#CAD2C8',.55)
    texte(76,Y(z)+4,str(z),'texte',10,gris,'right')
for d in np.arange(0,3.1,.5):
    line(X(d),166,X(d),490,'#CAD2C8',.55)
    texte(X(d)-6,508,fr(d),'texte',10,gris)
texte(84,164,'Altitude NGF','fort',9,gris)
texte(465,529,'Avancée vers la baie','fort',9,gris,'right')
for j,r in rows.items():
    z=float(r['z']);u=float(r['d'])
    point(X(u),Y(z),2.5,'#54696A')
    if nu[j]['visible']!=nu[j]['sans_vegetation_V47']:
        point(X(u+float(r['ecart_m'])),Y(z),2.6,'#96A451')
    if nu[j]['ecart_m']:
        point(X(u+float(nu[j]['ecart_m'])),Y(z),1.9,oranger)
for i,(couleur,txt)in enumerate([('#54696A','Retour laser IGN'),(oranger,'Premier impact hors végétation V47'),('#96A451','Feuillage ou ramure devant le parement')]):
    point(532,166+23*i,3.5,couleur);texte(549,170+23*i,txt,'texte',11,vert)
label(528,258,'Isoler la maçonnerie')
y=para(528,282,'L’ancien bloc de fondation dépassait du mur. Ses deux coins supérieurs ont été reculés sous le nouveau profil. La végétation reste au premier plan, comme sur les photographies.',381,11.7,18)
n=talus['apparies']
titre=fr(talus['avant']['mediane_cm'])+' → '+fr(talus['apres']['mediane_cm'])+' cm'
mesure(528,y+37,titre,'écart médian sur les '+str(n)+' points communs hors végétation V47',394)
y=para(528,y+92,'La grande dispersion observée sur la page précédente tient en partie aux feuilles. Pour ce second calcul, seuls les trois objets de végétation V47 sont exclus. Le bloc ancien reste dans le test.',389,11.5,17)
assert y<566
fin()
page(11,'Atlas du Mont','Où poursuivre le travail',
 'La couleur repère les cinq matières photographiques anciennes au premier impact, sur la scène complète.')
with Image.open(fig/'V48-Atlas-4.jpg')as im:
    ratio=im.height/im.width
for x,i,t in [(38,4,'Sud-est'),(352,6,'Sud-ouest')]:
    label(x,155,t)
    photo('V48','Atlas-'+str(i),x,171,298,298*ratio)
for i,(cle,nom,couleur)in enumerate([('Abbatiale','Abbatiale','#2b8e7e'),('Tribunes et bâtiments monastiques','Tribunes et bâtiments','#375ac4'),('Merveille','Merveille','#fd792c'),('Châtelet et logis','Châtelet et logis','#c13886'),('Flèche et clocher','Flèche et clocher','#c43e26')]):
    y=201+29*i
    box(678,y-8,9,9,couleur)
    texte(695,y,nom,'texte',10.5)
    texte(920,y,nb(data['apres']['lots'][cle]),'fort',10.5,pin,'right')
label(678,155,'Pixels sur les neuf vues')
line(678,334,922,334)
para(678,358,'La jonction est entre l’abbatiale et les logis reste très visible. La prochaine coupe doit distinguer le relief de la tour, les toits voisins et les pans qui ne portent encore qu’une texture.',244,11.2,16.8)
line(38,470,922,470)
mesure(38,514,nb(data['avant']['total'])+' → '+nb(data['apres']['total']),'impacts sur les cinq anciennes matières',340)
para(413,507,'Ces totaux dépendent du cadrage et des masques. Un même pan peut être vu plusieurs fois. Ils servent à choisir la prochaine zone et ne donnent pas un pourcentage d’achèvement du Mont.',500,10.9,16)
fin()
page(12,'Survol du Mont','Trois couvertures à contrôler en coupe',
     'Les deux bandes laser concordent sur ces secteurs. Une différence de hauteur peut aussi venir d’un décalage du rampant.')
with open('Mesures/toits-apres.csv')as f: t=list(csv.DictReader(f))
def xx(x):return 302+1.8*x
def yy(y):return 338-1.8*y
box(38,144,563,409,'#EEEFE8')
for x in range(-100,141,50):
    line(xx(x),164,xx(x),507,'#D4DACF',.6)
    texte(xx(x)-9,523,str(x),'texte',8,gris)
for y in range(-75,81,25):
    line(63,yy(y),580,yy(y),'#D4DACF',.6)
    texte(58,yy(y)+3,str(y),'texte',8,gris,'right')
bleu='#255785'
for r0 in t:
    dz=float(r0['modele_moins_ign_m'])
    clr=oranger if dz>=.50 else bleu if dz<=-.50 else '#65857C'
    box(xx(float(r0['x_min']))+.42,yy(float(r0['y_min'])+5)+.42,8.16,8.16,clr)
for j,(x,y,dx,dy)in enumerate([(-32.5,35,-35,-46),(97.5,12.5,35,-53),(12.5,32.5,22,-64)],1):
    a=xx(x);b=yy(y)
    c.setStrokeColor(col(vert));c.setLineWidth(1.15)
    c.circle(a,H-b,11,stroke=1,fill=0)
    d=np.hypot(dx,dy)
    line(a+11*dx/d,b+11*dy/d,a+dx,b+dy,vert,1)
    point(a+dx,b+dy,10,vert);texte(a+dx-3.5,b+dy+3.4,str(j),'fort',10,blanc)
texte(60,162,'NORD   ↑','fort',8.5,pin)
texte(579,162,'PLAN LOCAL   /   MÈTRES','fort',8.5,gris,'right')
for x,s,co in [(62,'Sous −0,50 m',bleu),(202,'Entre les deux seuils','#65857C'),(400,'Dès +0,50 m',oranger)]:
    box(x,535,8,8,co);texte(x+14,542,s,'texte',9,gris)
label(628,159,'Modèle moins relevé')
for j,(k,m) in enumerate([
    ('01   Petit pignon du cloître','Le modèle est plus haut de 1,17 à 1,29 m sur deux carrés voisins. Vérifier les deux pentes et le départ de la couverture.'),
    ('02   Saint-Pierre','Un secteur donne −0,93 m. Les autres parties de la nef ont des écarts différents. Relever le raccord local avant de corriger la hauteur.'),
    ('03   Réfectoire','Plusieurs carrés voisins dépassent +0,60 m. Contrôler ensemble la ligne de faîte, les rives et les maçonneries du pignon.')]):
    y=192+j*94
    texte(628,y,k,'fort',12,vert)
    assert para(628,y+19,m,291,10.6,14.5)<y+94
line(628,465,922,465)
assert len(t)==415
para(628,485,'415 carrés de 5 m retenus. Les blancs signalent les zones hors test. Le filtrage privilégie les surfaces dégagées. Les écarts de couleur ne donnent pas une mesure globale du Mont.',292,10.4,14.1)
fin()

page(13,'Provenance','Vues de référence et fichiers de travail',
 'Les liens ouvrent les notices des photographies. Les images de comparaison sont des rendus du modèle.')
label(38,161,'Photographies sur Wikimedia Commons')
for i,r0 in enumerate(json.load(open('Mesures/sources.json'))):
    x=38+452*(i//4);y=200+39*(i%4)
    line(x,y+12,x+421,y+12)
    texte(x,y,r0['ref'],'fort',10.8,oranger)
    texte(x+52,y,r0['author'],'texte',11.4,vert,maxi=239)
    texte(x+422,y,r0['license']+'   ↗','fort',10,pin,'right')
    c.linkURL(r0['page_url'],(x,H-y-8,x+423,H-y+16),relative=0,thickness=0)
label(38,367,'Relevé et méthode')
para(38,394,'© IGN, LiDAR HD, dalle 0367-6847. Acquisition du 4 mars 2026, édition du 20 novembre 2026. Licence Ouverte 2.0. Lambert-93, altitudes NGF-IGN69. Le projet retire 367 760 m en X et 6 846 810 m en Y.',409,11.1,16.5)
para(38,484,'Cycles, image 398, AgX, quatre échantillons débruités. Les vues rapprochées utilisent la même sélection architecturale et la même lumière pour chaque paire.',409,11.1,16.5)
label(491,367,'Dans l’archive de travail')
para(491,394,'Comparer.html permet de superposer les vues et les cartes hors ligne. Facades-V48.blend contient les 17 nouvelles pièces et dix objets de contexte, avec les matériaux intégrés et sept caméras.',424,11.1,16.5)
para(491,484,'Pour retrouver le Mont entier, suivre le fichier README.md. Les mesures et la liste des sources sont dans Mesures. Les droits et attributions se trouvent dans DROITS.md et Droits.',424,11.1,16.5)
fin()
c.save()
