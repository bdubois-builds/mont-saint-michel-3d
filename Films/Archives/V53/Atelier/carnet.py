"""Carnet de restitution du croisillon nord. Lancer depuis le dossier de l’étude, après les rendus et mesures."""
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
c=canvas.Canvas('Mont-V53.pdf',pagesize=(W,H),pageCompression=1)
c.setTitle('Mont-Saint-Michel · Le croisillon nord')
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
    txt(34,32,'MONT-SAINT-MICHEL     /     ABBATIALE',9.2,'B',base)
    txt(838,32,'V53     /     '+fam,9.2,'B',base,'right')
    trait(34,46,838,46,base,.5)
    if s:txt(34,91,s,33,'S',encre)
    if k:txt(838,89,k,10,'B',marq,'right')
    trait(34,561,838,561,base,.5)
    txt(34,582,'Atelier de restitution    /    Le croisillon nord',9,'R',base)
    txt(838,582,f'{page:02d}',10,'B',marq,'right')
def titre(x,y,s):
    txt(x,y,s,10,'B',ocre)
def mesure(x,y,n,k):
    txt(x,y,n,25,'S',cuivre);txt(x,y+19,k,9,'B',ocre)
def paire(nom,titre_pg,loc,question,suite):
    ouvrir(titre_pg,loc)
    for j,(ver,leg) in enumerate([('V52','Modèle de départ'),('V53','Nouvelle géométrie')]):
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
a=q['lidar']['Ensemble'];points=np.loadtxt('Mesures/lidar.csv',skiprows=1,delimiter=',')
assert len(points)==4998 and sum(points[:,-1]>.5)==51 and nv==12687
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
img('Grand-Jonction',301,66,537,470)
txt(34,114,'DEPUIS LE CLOÎTRE',10,'B',dore)
for j,ligne in enumerate(['Le croisillon','nord']):
    txt(34,179+51*j,ligne,44,'S',papier)
para(34,281,'Des fenêtres hautes de la nef aux cinq lucarnes des combles, une lecture du raccord entre les deux toitures.',228,14,22,pale)
txt(34,469,'V52   /   V53',11,'B',dore)
txt(34,495,'Modèle, sources et mesures',11,'R',papier)
txt(838,538,'Vue rapprochée du retour occidental    /    Blender Cycles',9,'R',pale,'right')

ouvrir('Ce qui a été reconstruit','AXONOMÉTRIE')
img('Axo-Nord',28,126,565,391)
titre(611,148,'LES AJOUTS DE LA V53')
para(611,181,'Les 21 objets sont isolés ici. Les volumes de l’abbatiale et les garde-corps antérieurs sont masqués pour rendre les raccords lisibles.',219)
for i,(teinte,nom) in enumerate([('#d7bd96','Appareil et contreforts'),('#648e95','Couverture d’ardoise'),('#b75e32','Lucarnes et chatières'),('#315459','Métal et vitres')]):
    rect(612,290+28*i,11,11,teinte);txt(632,300+28*i,nom,11,'R',encre)
mesure(612,448,nombre(nv),'PIÈCES EN RELIEF')
para(611,500,'Les teintes de ce schéma servent uniquement à repérer les ouvrages.',220,10.3,15)
duo('Retrouver les lucarnes','DC-Croisillon','V53-Lucarnes','01    /    Photogrammétrie du CMN','02    /    Restitution V53',
    'Une croupe et un volet au-dessus du parapet',
    'Sur le versant ouest, deux lucarnes émergent à des niveaux différents. La petite ouverture circulaire se lit sur les volets. À gauche, projection du relevé Drones-Center pour le CMN, 2022, CC BY 4.0. À droite, interprétation des volumes et des matériaux.')
duo('La lucarne du bas-côté','DC-Bas-cote','V53-Oeil','01    /    Relevé vu de haut','02    /    Vue depuis la balustrade',
    'Un cinquième relief au pied des fenêtres de la nef',
    'Les deux bandes de points IGN situent son faîtage à environ 91,5 m. La croupe et les jouées suivent les pentes observées. Le détail des planches, des rives et de l’œilleton est interprété. Source à gauche, Drones-Center pour le CMN, 2022, CC BY 4.0.')
paire('Flanc','Les fenêtres de la nef','DEPUIS LE NORD',
    'Les quatre vitrages étaient déjà dans la scène.',
    'À gauche, le vitrage proche du transept était recouvert par le relevé. Les quatre arcs et les appuis suivent désormais les verres conservés. La photographie F021 de Zairon renseigne la saillie des contreforts et la ligne de la corniche.')
paire('Jonction','Le retour de la nef','DÉTAIL DE L’ANGLE',
    'Les rangs de pierre s’arrêtent au droit du raccord.',
    'Le nouveau retour enveloppe la partie saillante de la maçonnerie intérieure. La bande de plomb suit la pente du toit inférieur. La fenêtre voisine reste lisible sur toute sa hauteur. Les matériaux des deux façades partagent la même palette.')
paire('Bras','Le mur de la coursière','VERS L’EST',
    'Le mur se lit entre deux glacis et la toiture voisine.',
    'L’ancien relevé continu est remplacé par des assises en relief et des contreforts à plusieurs retraits. Le parapet à arcades reste en place. Seule la baie dont le cintre apparaît dans le relevé a été ouverte sur ce retour.')
paire('Coursiere','La petite baie en plein cintre','CÔTÉ GALERIE',
    'Un fond de pierre obstruait la vue derrière l’ouverture.',
    'Les faces du fond sont conservées sous un masque réversible. Les arcatures intérieures et la dalle restent en place. L’appui se situe juste au-dessus du plancher. La forme de la baie est documentée, son vitrage à losanges reste une proposition.')
paire('Redent','La rencontre des deux combles','RAMPANTS',
    'Les faîtages sont décalés de 57 cm dans le modèle.',
    'Le parement intermédiaire suit les deux pentes. À la jonction avec les ardoises, un solin protège le pied du pignon. Les pierres de rive, les bandes de plomb et l’angle de la balustrade sont modélisés séparément.')
paire('Retour','Les reliefs de la couverture','ARDOISE',
    'Chaque rang a un nez et des joints décalés.',
    'Les ardoises suivent les deux versants et le faux équerrage du bas-côté. Leur relief fait varier les reflets sous le même éclairage. Les nuances bleues et grises sont réparties entre les pièces sans changer la teinte du reste de l’abbaye.')
duo('Le grain et la lumière','V53-Bras','V53-Diffus','V53    /    Éclairage direct','V53    /    Ciel diffus',
    'Même caméra, même géométrie, deux lumières',
    'Les ombres changent sous la corniche et dans les tableaux. Les grains de pierre et la patine claire des rives sont dans les matériaux. Ces deux essais servent à distinguer la variation de lumière de celle des surfaces.')

ouvrir('Les distances au LiDAR','4 998 PREMIERS RETOURS')
para(34,128,'Chaque valeur mesure la distance au triangle le plus proche, en centimètres. P90 est la distance sous laquelle se situent neuf points sur dix. Les deux dernières colonnes comptent les écarts supérieurs à 50 cm.',795,11.5,17)
xp=[34,287,386,466,555,630,738,824]
for j,h in enumerate(['Secteur','Points','Méd. 52','Méd. 53','P90 52','P90 53','> 50 / 52','> 50 / 53']):
    txt(xp[j],191,h,10,'B',cuivre,'right'if j else'left')
trait(34,203,838,203)
for i,k in enumerate([*list(q['lidar'])[1:],'Ensemble']):
    m,n=q['lidar'][k].values()
    y=228+34*i
    if k=='Ensemble':rect(29,y-19,809,28,'#e1e9df')
    for j,label in enumerate([k,nombre(m['effectif']),cm(m['mediane_m']),cm(n['mediane_m']),cm(m['p90_m']),cm(n['p90_m']),str(m['plus_50cm']),str(n['plus_50cm'])]):
        txt(xp[j],y,label,11,'B' if i==4 else 'R',ocre if i==3 and j in (3,5)else encre,'right'if j else'left')
    trait(34,y+10,838,y+10)
titre(34,409,'L’APPORT DES LUCARNES')
para(34,437,'Avant les lucarnes, la première reprise laissait encore 247 points à plus de 50 cm. Après restitution des cinq volumes, il en reste 51, tous situés au niveau des deux combles du transept.',373,11.2,17)
titre(451,409,'UNE RÉSERVE SUR LA COURSIÈRE')
para(451,437,'La première reprise du mur donnait une médiane de 6,1 cm. Le réglage des ressauts la ramène à 4,4 cm. La surface photographique de la V52 restait plus proche sur cette bande de 223 points.',371,11.2,17)
txt(34,542,'© IGN, LiDAR HD, 0367-6847, 4 mars 2026. Le relevé a aussi servi au réglage. Il ne constitue pas une validation indépendante.',9.15,'I',gris)

ouvrir('Où restent les écarts ?','PLAN DES OBSERVATIONS')
def plan(x0,col,nom):
    y0=331;scale=10.94
    def pos(x,y):return x0+(x+29.45)*scale,y0-(y-3.55)*scale
    rect(x0-3,135,391,218,'#e8ece4')
    for x in range(-25,6,5):trait(*pos(x,4),*pos(x,20),'#d1dcd4',.39)
    for y in range(5,21,5):trait(*pos(-29,y),*pos(5,y),'#d1dcd4',.39)
    for p in sorted(points,key=lambda v:v[col]):
        z=p[col];k=0 if z<.10 else 1 if z<=.5 else 2
        cercle(*pos(*p[:2]),[.68,.86,1.55][k],['#84a8a0','#746644','#bb3d1c'][k])
    trait(*pos(-28,16),*pos(-23,16),cuivre,1.36)
    for l in (-28,-23):trait(*pos(l,15.68),*pos(l,16.32),cuivre,1.36)
    txt(pos(-25.5,0)[0],pos(0,16.63)[1],'5 m',8.5,'B',cuivre,'c')
    txt(x0,120,nom,10,'B',cuivre)
    txt(x0+381,120,f'{sum(points[:,col]>.5)} points au-delà de 50 cm',10,'B',ocre,'right')
plan(37,-2,'V52');plan(449,-1,'V53')
for j,(k,l)in enumerate([('#84a8a0','Moins de 10 cm'),('#746644','De 10 à 50 cm'),('#bb3d1c','Plus de 50 cm')]):
    cercle(43+159*j,381,4.1,k);txt(55+159*j,384,l,9.6)
txt(838,384,'Le haut du dessin suit l’axe du bras nord.',10,'I',gris,'right')
titre(34,425,'PRÈS DU PIGNON NORD')
para(34,454,'Les points rouges persistent principalement au voisinage du pignon. Sur les 51 écarts restants, 50 proviennent de la bande 21. Une coupe du pignon et de son raccord avec le toit permettra de vérifier si les deux passages du capteur décrivent la même surface avant tout déplacement.',794,11.6,17)
txt(34,541,'© IGN, LiDAR HD, mission 25LHDEE   /   Points classés bâtiment dans quatre emprises fixes. Coordonnées dans Mesures/lidar.csv.',9.3,'I',gris)

ouvrir('Cinq ouvertures vérifiées','SONDES DU MODÈLE')
img('V53-Baie',33,115,399,316)
titre(470,139,'PREMIER CONTACT DES RAYONS')
para(470,170,'Les rayons partent de l’extérieur. Le contrôle exige que le verre ou ses fers soient la première surface touchée, à la profondeur prévue.',357,11.1,16.5)
for x,l in [(470,'Ouverture'),(651,'V52'),(763,'V53')]:txt(x,257,l,10,'B',cuivre)
for j,(nom,val)in enumerate(q['sondes'].items()):
    y=289+j*28
    trait(470,y-19,838,y-19)
    txt(470,y,nom)
    for i,(a,b)in enumerate(val.values()):
        txt(651+112*i,y,f'{a} / {b}',11,'B',cuivre if a==b else ocre)
trait(470,415,838,415)
txt(34,469,'De 178 à 268 rayons dégagés sur 268',22,'I')
para(34,498,'La quatrième fenêtre, près du transept, ne laissait atteindre le verre que dans quatre cas sur soixante. Le test vérifie l’absence d’obstacle aux points sondés. Il ne fixe ni le motif du vitrage historique, ni le détail des joints.',788,11.6,17)
ouvrir('Deux mouvements de caméra','SURVOL DE CONTRÔLE')
titre(34,128,'0 À 3 S     /     LE LONG DE LA NEF')
titre(442,128,'3 À 6 S     /     DU TOIT À LA COURSIÈRE')
for j,k in enumerate(['Survol','Survol2']):img(k,34+408*j,145,396,223)
vol=np.loadtxt('Mesures/vol.csv',delimiter=',',skiprows=1)
mesure(34,418,'144','IMAGES RENDUES')
mesure(226,418,'24 i/s','LECTURE DU FILM')
mesure(433,418,('%.2f m'%vol[:,-1].min()).replace('.',','),'MARGE DU VOL LOCAL')
mesure(635,418,('%.2f m'%t['distance_minimale_m']).replace('.',','),'MARGE DU VOL INITIAL')
para(34,488,'L’aperçu de six secondes utilise la scène locale. La première marge porte sur son décor. La seconde est la distance minimale des 2 304 positions de la caméra du Mont aux nouvelles pièces. Dans le fichier autonome, deux autres parcours de 15 secondes permettent une inspection plus lente.',796,11.35,16.7)
ouvrir('Sources et limites','V53    /    DÉCEMBRE 2026')
refs=lire('photos')
def lien_ref(x,y,n,leg):lien(x,y,leg,next(v for v in refs if v['numero']==n)['source_url'])
titre(34,137,'VUES ET RELEVÉS')
lien_ref(34,169,'F021','Zairon   /   Nef et cloître · F021')
lien_ref(34,199,'F033','Zairon   /   Pignon et lancettes · F033')
para(34,228,'Wikimedia Commons, CC BY-SA 4.0. Les photographies servent à la lecture des formes. Les références complémentaires et les conditions d’usage figurent dans Droits/Croisillon.md.',382,10.7,16)
lien_ref(34,316,'DC','Drones-Center   /   Le Mont Saint Michel')
para(34,344,'Centre des monuments nationaux, 2022, CC BY 4.0. Modèle recalé et projeté pour vérifier les volumes, les trappes et les profils des toitures. Les images DC de l’atelier en sont dérivées.',381,10.7,16)
lien(34,430,'IGN   /   LiDAR HD · 0367-6847','https://geoservices.ign.fr/lidarhd')
para(34,458,'© IGN, acquisition du 4 mars 2026, édition du 20 novembre 2026, Licence Ouverte 2.0. Les mesures en mètres et le repère local sont décrits dans Atelier/NOTICE.md.',382,10.7,16)
titre(458,137,'CE QUE LA SCÈNE PERMET DE VÉRIFIER')
para(458,174,'Les dimensions des cinq lucarnes et la position des contreforts s’appuient sur les relevés. Les vitrages hauts, le pignon à quatre lancettes et le parapet ajouré existaient avant la V53. Ils restent en place.',364,11.45,17)
para(458,288,'L’appareil pierre par pierre, le débit des ardoises, le motif de la petite verrière et la ferronnerie demeurent des propositions. La cadence des refends vient des photos et des axes de baie du modèle.',364,11.45,17)
para(458,406,'L’atelier contient le comparateur, les vues et les données. Le fichier Blender autonome et la scène complète s’obtiennent séparément. Les sources tierces conservent leurs licences.',364,11.45,17)
txt(458,535,'Mont-Saint-Michel 3D    /    Étude de travail',11,'I',gris)
assert page==16
c.save()
print(page,'pages')

