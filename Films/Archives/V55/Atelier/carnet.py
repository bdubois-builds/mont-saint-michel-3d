"""Carnet de restitution des infirmeries. Lancer depuis le dossier de l’étude, après les rendus et mesures."""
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
c=canvas.Canvas('Mont-V55.pdf',pagesize=(W,H),pageCompression=1)
c.setTitle('Mont-Saint-Michel · Les lancettes du versant sud')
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
    txt(34,32,'MONT-SAINT-MICHEL     /     VERSANT SUD',9.2,'B',base)
    txt(838,32,'V55     /     '+fam,9.2,'B',base,'right')
    trait(34,46,838,46,base,.5)
    if s:txt(34,91,s,33,'S',encre)
    if k:txt(838,89,k,10,'B',marq,'right')
    trait(34,561,838,561,base,.5)
    txt(34,582,'Atelier de restitution    /    Les lancettes du versant sud',9,'R',base)
    txt(838,582,f'{page:02d}',10,'B',marq,'right')
def titre(x,y,s):
    txt(x,y,s,10,'B',ocre)
def mesure(x,y,n,k):
    txt(x,y,n,25,'S',cuivre);txt(x,y+19,k,9,'B',ocre)
def paire(nom,titre_pg,loc,question,suite):
    ouvrir(titre_pg,loc)
    for j,(ver,leg) in enumerate([('V54','Modèle de départ'),('V55','Nouvelle géométrie')]):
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
sol=q['sol']
assert len(points)==1061 and len(points[points[:,4]==6])==729 and nv==38646
s=lire('coutures')
test=lire('poulain')
diff=lire('visibilite')
def virg(x):return str(x).replace('.',',')
def result(c,v='V55'):return nombre(c[v]['plus_50cm'])
def delta(k):return ' → '.join(cm(k[v]['mediane_m'])+' cm'for v in ['V54','V55'])
ouvrir(fam='CARNET DE RESTITUTION',fond=encre)
img('Grand-Infirmeries',282,62,556,479)
txt(34,114,'ANCIENNES INFIRMERIES',10,'B',dore)
for j,ligne in enumerate(['Les lancettes','du versant sud']):txt(34,179+46*j,ligne,39,'S',papier)
para(35,290,'Le mur sous la loge, ses contreforts et la pente de pierre qui rejoint la voie du Poulain.',211,13.3,20,pale)
txt(35,466,'ÉTUDE 55',10,'B',dore)
txt(35,502,'Mont-Saint-Michel',21,'I',papier)
duo('Les appuis au sud','DC-Sud','DC-Angle','ÉLÉVATION   /   SUD','VUE OBLIQUE   /   GALERIE','Trois lancettes, deux profils de contreforts','Le relevé de Drones-Center pour le CMN, réalisé en 2022, permet de suivre le petit massif à gauche et la grande pente à droite. Le vide noir marque la limite de la sélection. Projections recalées, CC BY 4.0.')
duo('Le raccord du Poulain','DC-Plan','DC-Roue','COUVERTURES   /   VUE DE DESSUS','PENTE ET VOIE   /   VUE DEPUIS LE SUD','Une galerie à l’ouest et un piédroit à l’est','Le parement s’arrête au contact de la structure existante du Saut-Gaultier. Le plan de la pente se déduit aussi des points de sol. Le petit jour est décentré. Projections du même relevé de Drones-Center, CC BY 4.0.')
paire('Infirmeries','Entre les deux arcades','FAÇADE','La paroi se creuse autour des trois lancettes.','Les anciennes ouvertures dépendaient du dessin de la photographie. Les piédroits, les appuis, le plomb et le verre ont maintenant leur propre géométrie. Avant et après, l’angle et l’éclairage sont les mêmes.')
paire('Lancettes','Les ébrasements','BAIES','Les tableaux se resserrent au fond du mur.','Chaque baie est plus large à l’extérieur que le jour vitré. Les vues du site ne permettent pas de lire la section des châssis ni le tracé précis des plombs. Ces deux détails sont proposés.')
paire('Loge','Sous le comble occidental','COUVERTURE','Deux niveaux ouverts derrière le garde-corps.','Le pignon, la couverture en ardoise et les volets font partie du nouvel ouvrage. Le toit se glisse sous le comble des infirmeries. Les dispositions intérieures sont interprétées.')
paire('Corbeau','Le retour à l’est','JONCTION','Une vue rasante pour vérifier le recoin.','Un contrôle frontal seul peut manquer un vide derrière le grand piédroit. Les tirs depuis la gauche traversent le renfoncement jusqu’à la pierre. La section intérieure du retour reste une hypothèse.')
paire('Grille','Le jour du contrefort','DÉTAIL','Le petit cintre suit le biais de la face.','Les assises du grand renfort changent de profondeur avec la hauteur. Les pierres de l’arc, la grille et le fond vitré se lisent séparément. Les barreaux sont interprétés.')
paire('Pied','Le pied du mur','SOL','Une pente de petits moellons.','Les blocs anciens qui traversaient le nouveau perré ont été masqués par pièces entières. Le versant s’infléchit sous les pierres et rejoint la roche à l’aval. La pente de la voie du traîneau est conservée.')
paire('Lierre','Entre le jour et l’échelle','PLANTATIONS','Les branches se développent dans le creux du mur.','Les photographies indiquent la silhouette de la végétation. Les feuilles et les lianes sont modélisées, mais leur nombre et le détail des espèces ne peuvent être déduits du relevé.')
paire('Ouest','Le creux de l’éperon ouest','SECOND SITE','Le rocher reçoit le feuillage repéré dans la V54.','Cette vue est prise à l’ouest, à distance du Poulain. Les arbustes complètent le lierre de l’étape précédente. Leur présence ne doit pas être lue comme une validation de la position des échos non classés.')
ouvrir('Le nouvel ouvrage isolé','AXONOMÉTRIES')
img('Axo-Ouest',34,113,388,371);img('Axo-Mur',446,113,387,371)
para(34,510,'Le beige indique le gros œuvre, le bleu les parements de sol et les couvertures. Les éléments sombres regroupent menuiseries et grilles. Le vert repère les plantations. Les arbustes du second site sont exclus de ces deux vues.',780,11.2,16)
ouvrir('Confrontation au nuage IGN','ÉCARTS INTERNES')
for x,v,l in [(34,delta(a),'MÉDIANE DU BÂTI'),(321,delta(sol),'MÉDIANE DU SOL'),(607,nombre(nv),'PIÈCES FERMÉES')]:mesure(x,141,v,l)
cols=[34,315,440,578,708]
for x,leg in zip(cols,['Zone et classe','Points','Médiane V55','90e centile','> 50 cm']):titre(x,208,leg)
trait(34,218,838,218)
for j,(nom,r)in enumerate(list(q['batiment'].items())+[('Sol de la pente',sol),('Non classés',q['non_classes']['Ensemble'])]):
    b=r['V55'];y=243+26*j
    for x,k in zip(cols,[nom if j else 'Ensemble du bâti',nombre(b['points']),cm(b['mediane_m'])+' cm',cm(b['p90_m'])+' cm',result(r)]):
        txt(x,y,k,11.6,'B'if j==0 else 'R')
    trait(34,y+8,838,y+8,'#d5dfd8')
para(34,469,'Bâti et non classés mesurent la distance au triangle le plus proche hors sol et plantations. Le sol mesure la hauteur au premier contact vertical. Le petit échantillon de bâtiment sur le grand renfort appelle à la prudence.',783,11.3,17)
para(34,518,'Les mêmes points ont guidé le réglage et le contrôle. Ces écarts ne représentent donc pas une précision absolue du modèle.',787,11.3,16)
ouvrir('Les raccords à la loupe','CONTRÔLES')
for j,n in enumerate(['Mur','Piédroit','Loge','Retour']):
    x=34+(j%2)*407;y=122+133*(j//2)
    rect(x,y,391,115,'#e5ebe5')
    u,v=[s[k][n] for k in ('V54','V55')]
    titre(x+13,y+24,n.upper()+'    /    '+nombre(v['rayons'])+' RAYONS')
    txt(x+13,y+62,f"{u['manques']} → {v['manques']} sans contact",23,'S')
    txt(x+13,y+91,'Premier contact V55 sur la nouvelle pierre ou le contexte.',10,'R',gris)
txt(34,413,'Les six percements',23,'I')
para(34,444,'Sur 48 tirs par baie, les vitrages ou leurs armatures sont atteints '+', '.join(str(v)for v in q['baies']['V55'])+' fois depuis la cour. Les contreforts masquent la base des lancettes latérales. En partant du nu du mur, on atteint '+str(sum(q['seuils']['V55']))+' cibles sur 288.',784,11.6,17)
para(34,507,'Le sondage détecte les jours sur les bandes testées. Une absence de trou dans cette grille ne garantit pas que toutes les surfaces du Mont sont jointives.',780,11.1,16)
ouvrir('Survol des infirmeries','DEUX PLANS')
for i,(im,titre_plan)in enumerate([('Survol','01     /     LES DEUX APPUIS'),('Survol2','02     /     LES LANCETTES')]):
    titre(34+i*408,134,titre_plan);img(im,34+i*408,150,396,226)
para(34,416,'Le film est un aperçu de six secondes calculé en 144 images distinctes dans Cycles. Les deux trajectoires lentes de quinze secondes sont disponibles dans l’extrait Blender. Les côtés de cet extrait sont volontairement limités au voisinage de la façade.',780,11.7,17)
para(34,496,'Les 2 304 positions de la caméra du Mont complet sont conservées. Son passage le plus proche se trouve à '+virg(round(t['distance_minimale_m'],2))+' m des pièces ajoutées, à l’image '+nombre(t['image_proche'])+'.',780,11.7,17)
ouvrir('Reprendre l’étude','SOURCES ET FICHIERS')
img('Grand-Lancettes',34,121,382,285)
base='https://github.com/bdubois-builds/mont-saint-michel-3d/blob/etude/infirmeries-v55/Films/Archives/V55/'
lien(34,444,'Drones-Center et CMN, 2022 · CC BY 4.0','https://sketchfab.com/3d-models/le-mont-saint-michel-1ee28153b0954635999a2c897c0fad59')
lien(34,478,'IGN · LiDAR HD · 25LHDEE',base+'Droits/IGN.md')
lien(34,512,'Photographies et attributions',base+'Droits/Poulain.md')
titre(454,147,'COMPARER')
para(454,182,'Ouvrir Comparer.html dans le dossier extrait pour voir les dix-huit paires de vues et le film. Le PDF et les mesures restent disponibles hors ligne.',362,11.6,17)
lien(454,272,'Notice de l’atelier',base+'Atelier/NOTICE.md')
para(454,312,'Poulain-V55.blend contient les nouvelles pièces et un contexte local. Pour charger la scène complète et sa bibliothèque, lancer telecharger.py. Les deux fichiers Blender sont fournis séparément du ZIP.',369,11.35,17)
para(454,441,'Les volumes, l’éclairage et la matière sont ceux du projet en cours. Les détails interprétés restent modifiables dans Blender. Les droits des documents sources sont conservés.',365,11.35,17)
assert page==16,page
c.save()

