"""Carnet de restitution de la flèche. Lancer depuis le dossier de l’étude, après les rendus et mesures."""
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
c=canvas.Canvas('Mont-V52.pdf',pagesize=(W,H),pageCompression=1)
c.setTitle('Mont-Saint-Michel · De la corniche à l’archange')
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
    txt(838,32,'V52     /     '+fam,9.2,'B',base,'right')
    trait(34,46,838,46,base,.5)
    if s:txt(34,91,s,33,'S',encre)
    if k:txt(838,89,k,10,'B',marq,'right')
    trait(34,561,838,561,base,.5)
    txt(34,582,'Atelier de restitution    /    La flèche de la croisée',9,'R',base)
    txt(838,582,f'{page:02d}',10,'B',marq,'right')
def titre(x,y,s):
    txt(x,y,s,10,'B',ocre)
def mesure(x,y,n,k):
    txt(x,y,n,25,'S',cuivre);txt(x,y+19,k,9,'B',ocre)
def paire(nom,titre_pg,loc,question,suite):
    ouvrir(titre_pg,loc)
    for j,(ver,leg) in enumerate([('V51','Relevé de départ'),('V52','Nouvelle géométrie')]):
        x=34+j*408
        txt(x,122,ver+'    /    '+leg,10,'B',cuivre)
        rect(x,134,396,303,'#e4e9e4')
        img(ver+'-'+nom,x,134,396,303)
    txt(34,476,question,21,'I',encre)
    para(34,505,suite,789,11.8,17,gris)
def lire(n):
    return json.loads(Path('Mesures/'+n+'.json').read_text())
ouvrir(fam='CARNET DE RESTITUTION',fond=encre)
img('Grand-Lanternon',322,66,516,475)
txt(34,113,'LE SOMMET DU MONT',10,'B',dore)
for j,a in enumerate(['De la corniche','à l’archange']):
    txt(34,179+49*j,a,42,'S',papier)
para(34,282,'La saillie des gargouilles, le vide des arcatures et les reflets du cuivre, vus depuis le sud de la croisée.',250,14,22,pale)
trait(34,392,262,392,'#608379')
txt(34,424,'8 s de survol',23,'S',papier)
txt(34,459,'14 cadrages comparés',23,'S',papier)
txt(34,494,'3 037 points LiDAR',23,'S',papier)
ouvrir('Deux plans au-dessus du comble','LE VOL   /   8 S','SURVOL')
for j,(n,sec,t,q)in enumerate([('Survol','00 – 04 s','Des ardoises au balcon','La caméra monte le long du versant sud-ouest. La ligne d’arêtier et la lucarne donnent l’échelle du toit avant la transition vers le cuivre.'),('Survol2','04 – 08 s','À hauteur des gargouilles','Le second plan passe devant les colonnettes. Les épis se détachent de la pyramide et les têtes des gargouilles changent de profil.')]):
    x=34+408*j
    img(n,x,119,396,223)
    titre(x,370,sec)
    txt(x,402,t,23,'S')
    para(x,429,q,379,11.4,16)
para(34,517,'Le film de travail utilise 192 vues Cycles, calculées individuellement. Le ciel est un fond d’étude. Le paysage et les bâtiments éloignés restent dans le fichier complet.',791,10.6,15)
ouvrir('La tour et la pointe','DU GRANITE À LA DORURE')
for j,v in enumerate(['V51','V52']):
    x=34+251*j
    img(v+'-Tour',x,118,243,405);txt(x,545,v,10,'B',ocre)
mesure(561,159,'158,72 m','SOMMET DU MODÈLE  /  NGF')
y=para(561,212,'La maçonnerie de la tour conserve ses dimensions. Le nouveau comble prend appui sous la corniche à environ 115 m d’altitude.',266,11.6,17)
y=para(561,y+18,'Entre le toit et le tambour, le profil passe de quatre pans à huit faces. La lanterne est traversée par la lumière du jour.',266,11.6,17)
para(561,y+18,'Le maillage de la statue est conservé. La hampe et le garde-corps qui l’accompagnent plus bas sont des volumes indépendants.',266,11.6,17)
paire('Toit','Le toit de la croisée','01   /   COUVERTURE','Comment la pente rejoint-elle le clocher ?','La pente principale est ajustée sur 1 167 échos du relevé aérien. Au pied, le coyau adoucit progressivement la pente jusqu’à la corniche. Une volige continue ferme les interstices entre les ardoises.')
paire('Lucarne','Le retour des ardoises','02   /   LUCARNE','La lucarne est-elle réellement creusée ?','Le percement se poursuit derrière l’arc trilobé, entre les deux jouées et jusqu’au fond en retrait. Les lames sont une interprétation. L’éclairage latéral permet de distinguer le tableau du pan d’ardoise.')
paire('Balcon','Le balcon à jour','03   /   GARDE-CORPS','Le ciel passe-t-il entre les petites arcades ?','Chaque pan comprend cinq jours. Les quarante ouvertures laissent apparaître le poinçon central, les liens et les jours du côté opposé. Les essais de passage sont décrits dans le tableau des raccords.')
paire('Lanternon','Le vide de la lanterne','04   /   ARCATURES','Les arcs se lisent-ils sur les huit faces ?','Les colonnettes, les redents et le fond de charpente sont séparés. Le nombre et la position des contreventements intérieurs sont des hypothèses. Les baies et les chapiteaux suivent le rythme observé sur les photographies.')
paire('Chapiteaux','Les chapiteaux et les agrafes','05   /   RELIEF','Où la lumière accroche-t-elle les saillies ?','Les cabochons changent de reflet quand la caméra tourne. L’étagement des bases et la découpe des feuilles interprètent les vues rapprochées de la lanterne. Le détail sculpté reste à confirmer.')
paire('Pinacles','Les huit clochetons','06   /   COURONNEMENT','Que voit-on entre les épis et la pyramide ?','Deux étages de gargouilles encadrent les baies, huit en bas et seize en haut. Au-dessus, des liens rejoignent le corps central. La tôle se retourne le long de chaque arête et les plis forment des chevrons.')
paire('Fleurons','La patine et les fleurons','07   /   MATIÈRES','La dorure reste-t-elle distincte du cuivre ?','Les moulures, les feuilles de couverture et les agrafes réagissent séparément au soleil. La patine varie dans la continuité du support. Ses nuances ont été choisies d’après les photos, sans relevé colorimétrique.')
ouvrir('La lumière sur le cuivre','MÊME CAMÉRA   /   V52')
for j,(n,t) in enumerate([('Lanternon','Soleil du sud-ouest'),('Diffus','Ciel diffus')]):
    x=34+408*j;titre(x,124,t)
    img('V52-'+n,x,136,396,315)
para(34,487,'La caméra et les matériaux restent fixes. La lumière diffuse atténue les ombres sous le balcon. Les nuances vertes encore visibles sur les colonnettes viennent de la patine. La texture des métaux est procédurale.',791,12,18)

ouvrir('L’axe de l’archange','LA HAMPE   /   V52')
img('V52-Pointe',34,117,225,416)
img('V52-Ange',270,117,272,416)
mesure(565,164,'55,7 cm','DÉPLACEMENT HORIZONTAL')
y=para(565,218,'Le centre de l’ancienne base était décalé par rapport à l’axe ajusté sur le toit. Le déplacement relatif de la statue remet sa base en contact avec la hampe.',261,11.6,17)
y=para(565,y+19,'Sur les 68 échos les plus hauts, la distance médiane à la surface passe de 25,7 à 6,7 cm. La silhouette de l’aile reste à vérifier depuis un autre angle.',261,11.6,17)
para(565,y+19,'Le masque de la couverture précédente et le décalage de la statue sont réversibles. Le maillage d’origine reste disponible.',261,11.6,17)
ouvrir('La vue depuis l’ouest','Z A I R O N    /    078','LECTURE PHOTOGRAPHIQUE')
x,y,w,h=img('Grand-Ouest',34,107,237,438)
for a in csv.DictReader(open('Mesures/reperes.csv')):
    u=x+w*float(a['image_x'])/418;v=y+h*float(a['image_y'])/772
    i=x+w*float(a['proj_x'])/418;j=y+h*float(a['proj_y'])/772
    trait(u,v,i,j,'#ffffff',1.2)
    c.setLineWidth(1.15);c.setStrokeColor(HexColor('#a63d10'));c.circle(u,H-v,2.65,stroke=1,fill=0)
    c.setFillColor(HexColor('#0c4544'));c.circle(i,H-j,1.6,stroke=0,fill=1)
titre(303,133,'CERCLE BRUN   /   PHOTO                 POINT VERT   /   MODÈLE')
para(303,165,'Le cliché de Zairon sert à replacer la caméra. L’image de gauche est un rendu Blender du sommet isolé. Le pignon au premier plan sur la photo est hors de l’extrait.',506,11.7,17)
mesure(303,257,'2,4 px','MÉDIANE SUR 9 REPÈRES DE CALAGE')
mesure(576,257,'4,7 px','MÉDIANE SUR 8 AUTRES REPÈRES')
para(303,322,'Les pointages sont manuels, sur une grille de 418 × 772 pixels. Les paramètres de perspective ont été ajustés sans modifier le modèle. Le cadrage de la photo et sa distorsion exacte restent inconnus.',506,11.5,17)
para(303,398,'Les écarts les plus visibles concernent le sommet de la statue (11,1 px) et le petit gâble de la hampe (9,4 px). Le pointage des crochets est délicat. Il faudra confronter ces deux profils à une autre vue du sommet.',506,11.5,17)
txt(303,515,'Ouvrir la photographie originale sur Wikimedia Commons  ↗',11,'B',cuivre)
c.linkURL(lire('photos')[1]['source_url'],(303,H-526,726,H-497))
ouvrir('Ce que mesure le LiDAR','3 037 ÉCHOS   /   BANDES 21 ET 22','DISTANCES')
m=lire('ecarts')
mesure(34,147,'9,0 → 2,0 cm','DISTANCE MÉDIANE')
mesure(293,147,'19,3 → 8,9 cm','90ᵉ CENTILE')
mesure(553,147,'2 794 sur 3 037','À 10 CM OU MOINS EN V52')
for x,s in [(34,'ZONE'),(187,'POINTS'),(261,'V51'),(322,'V52'),(400,'DISTANCES MÉDIANES EN CM')]:titre(x,208,s)
for j,(nom,d) in enumerate(list(m.items())[:9]):
    y=236+j*26
    trait(34,y-17,837,y-17)
    txt(34,y,nom,11.2,'B'if nom=='Archange'else'R')
    txt(225,y,str(d['retours']),11,'R',gris,'right')
    for k,(v,col) in enumerate([('V51','#9c552b'),('V52',cuivre)]):
        a=d[v][0]*100
        txt(281+k*61,y,f'{a:.1f}'.replace('.',','),11,'B',col,'right')
        rect(400,y-11+6*k,16.3*a,4.5,col)
para(34,487,'Distance de chaque premier écho classé bâtiment à la surface évaluée la plus proche. Ces mêmes données ont guidé la forme de la flèche. Les chiffres décrivent un ajustement au relevé et ne donnent pas une précision absolue. Deux échos près du pied du toit restent à plus d’un mètre (1,65 m et 1,20 m). Ils sont conservés dans les résultats.',795,11,16)
ouvrir('Raccords et surfaces à revoir','NEUF DIRECTIONS   /   MONT COMPLET','DIAGNOSTIC')
titre(34,128,'LES CONTRÔLES DU SOMMET')
for j,(s,n)in enumerate([('Appui sur la corniche','940'),('Couverture de la pyramide','608'),('Jours du balcon','240'),('Baies de la lanterne','120'),('Lucarnes et fonds','96')]):
    y=160+j*28;trait(34,y-17,380,y-17)
    txt(34,y,s,11.1);txt(378,y,n+' / '+n,11,'B',cuivre,'right')
para(34,311,'Les 2 004 rayons retrouvent le plein ou le vide attendu. Les surfaces de la statue et de la hampe se coupent bien. Les 26 150 pièces contrôlées ont chacune un volume signé positif. Ces tests restent ponctuels.',338,11.3,16)
para(34,416,'Au-dessus de 114,99 m, les 18 989 pixels de la flèche portant encore l’ancienne texture disparaissent des neuf vues. Sous ce seuil, 83 pixels subsistent sur la tour. Ces comptes dépendent des cadrages choisis.',338,11.3,16)
img('apres-plan.jpg',411,102,424,254)
titre(408,380,'TRACES DE LA TEXTURE DU RELEVÉ')
for j,(col,key) in enumerate([('#2b8e7e','Abbatiale'),('#375ac4','Tribunes et bâtiments monastiques'),('#fd792c','Merveille'),('#c13886','Châtelet et logis')]):
    y=405+20*j
    rect(408,y-8,9,9,col);txt(425,y,key,10.3)
    txt(830,y,format(lire('visibilite')['V52'][key]['pixels'],',').replace(',',' ')+' px',10.3,'B',gris,'right')
para(408,502,'La carte montre le plan. Les totaux cumulent les neuf vues. Les cellules les plus chargées indiquent où inspecter le modèle de près.',413,10.4,15)
ouvrir('Retrouver les vues et les sources','FICHIERS   /   CRÉDITS','ATELIER')
titre(34,133,'OUVRIR LA RESTITUTION')
for i,(nom,corps)in enumerate([('Drone-V52.mp4','Deux plans muets de quatre secondes. Les textures de la vidéo sont plafonnées à 2 048 px. Le débruitage rapide peut adoucir les détails fins.'),('Comparer.html','Ouvrir la page dans le dossier décompressé. Les quatorze paires reprennent les mêmes caméras et les mêmes éclairages dans les deux versions.'),('Cime-V52.blend','L’extrait autonome se télécharge séparément. Deux parcours et quatorze vues fixes sont disponibles dans Blender 4.5.'),('Mont-V52.blend','Le script telecharger.py rassemble la scène et sa bibliothèque. Le parcours du Mont complet conserve ses 2 304 positions.')]):
    y=167+94*i;txt(34,y,nom,18,'S')
    para(34,y+20,corps,362,10.2,14.5)
titre(442,133,'PHOTOGRAPHIES OBSERVÉES    /    LIENS ACTIFS')
for j,r in enumerate(lire('photos')):
    y=163+24*j
    trait(442,y-16,838,y-16)
    txt(442,y,f"{r['numero']:03d}",10,'B',ocre)
    txt(484,y,r['author'],10.4,'B')
    txt(838,y,r['license']+'    ↗',10,'R',cuivre,'right')
    c.linkURL(r['source_url'],(442,H-y-4,838,H-y+14))
para(442,376,'Les huit photographies de référence restent sur Wikimedia Commons. Les notices et les licences figurent dans Droits/Cime.md. Les images de ce carnet proviennent du modèle et de ses contrôles.',392,10.5,15)
para(442,458,'© IGN, LiDAR HD, mission 25LHDEE, dalle 0367-6847. Mesures en Lambert-93, altitudes NGF-IGN69. Les sources, les droits antérieurs et les conditions du travail en cours sont joints à l’atelier.',392,10.5,15)
c.save()
print('Carnet',page,'pages')

