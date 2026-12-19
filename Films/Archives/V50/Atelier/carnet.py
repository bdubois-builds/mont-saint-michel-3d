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
c=canvas.Canvas('Mont-V50.pdf',pagesize=(W,H),pageCompression=1)
c.setTitle('La terrasse de l’Ouest  /  Mont-Saint-Michel  —  V50')
c.setAuthor('Mont-Saint-Michel 3D')
c.setSubject('Le parvis, les deux escaliers et les niveaux de la terrasse de l’Ouest')
data=json.load(open('Mesures/ecarts.json'))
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
    texte(922,32,'V50     /     '+theme.upper(),'fort',9,oranger,'right')
    line(38,44,922,44)
    texte(37,91,titre,'titre',31,maxi=885)
    if soustitre:texte(39,118,soustitre,'texte',12,gris,maxi=881)
    line(38,573,922,573)
    texte(38,592,'ATELIER DU RELIEF      •      MONT-SAINT-MICHEL      /      ÉTUDE EN COURS','fort',8,gris)
    texte(922,592,'%02d   /   12'%i,'fort',9,vert,'right')
def label(x,y,s):texte(x,y,s.upper(),'fort',9,oranger)
def fin():c.showPage()
def mesure(x,y,v,t,l=250):
    texte(x,y,v,'titre',26,pin,maxi=l)
    texte(x,y+21,t,'texte',10.5,gris,maxi=l)

from collections import Counter
def lire(n):return json.load(open('Mesures/'+n+'.json'))
def fr(n,k=2):return f'{n:.{k}f}'.replace('.',',')
def nb(v):return f'{v:,}'.replace(',',' ')
def cm(v):return fr(100*v,1)+' cm'
faces=lire('construction')['objets_ajoutes']
controle=lire('controle')
pts=list(csv.DictReader(open('Mesures/points.csv')))
sources=lire('photos')
def stats(nom):return data[nom]['ensemble']
def lien(x,y,l,t,url):
    texte(x,y,t,'fort',10,pin,maxi=l)
    w=fonts.stringWidth(t,'fort',10)
    line(x,y+3,x+w,y+3,pin,.45)
    c.linkURL(url,(x,H-y-6,x+w,H-y+14),relative=0)
def legende(x,y,txt,couleur):
    point(x,y-3,3,couleur);texte(x+9,y,txt,'texte',10,gris)
def paire(i,cle,theme,titre,accroche,avant,apres,pied):
    page(i,theme,titre,accroche)
    for x,version,corps in [(38,"V49",avant),(490,"V50",apres)]:
        label(x,148,version+'   /   '+('Avant' if version=='V49' else 'Restitution'))
        photo(version,cle,x,159,432,259.2)
        assert para(x,442,corps,428,11.6,17)<531
    line(38,523,922,523)
    texte(38,548,pied,'ital',11.6,pin,maxi=884)
    fin()

page(1,'Carnet du parvis','La terrasse de l’Ouest','Depuis la baie jusqu’aux trois portes de l’abbatiale, deux chemins gravissent le dernier demi-mètre.')
photo('V50','Parvis',38,145,570,342)
label(637,167,'Le relief retrouvé')
para(637,195,'La grande volée occupait presque tout le premier plan. Les photos montrent un autre parcours. On avance entre deux murets avant de gravir trois marches.',274,12.1,19)
para(637,317,'Sur la gauche, un second escalier mène vers la Merveille. Sa joue inclinée relie le palier bas au garde-corps.',274,12.1,19)
mesure(637,452,'878 m²','de sols et de retours repris')
texte(38,508,'Depuis le belvédère   /   V50','ital',11,gris)
line(38,522,922,522)
texte(38,547,'Le dossier réunit le plan, deux coupes, les comparaisons à lumière égale et onze références photographiques.','texte',11,vert)
fin()

paire(2,'Parvis','Face à la nef','Le seuil recule vers la façade',
    'Au même point de vue, les deux murs latéraux apparaissent en avant de la première marche.',
    'Le large escalier commence trop tôt. Sur une partie de cet ancien palier haut, le laser rencontre encore le niveau de la terrasse basse.',
    'Le premier nez de marche se trouve 4,58 m plus près du portail. Les retours en pierre délimitent le passage jusqu’au pied de la volée.',
    'Photographies 002, 005 et 034    /    Chaque paire utilise le même objectif, la même position et le même éclairage.')

page(3,'Géométrie','Deux passages, un seul sol','Emprise des pièces modélisées. La baie est à gauche. La façade de l’abbatiale longe le bord droit du dessin.')
emprise=lire('emprise')
couleurs={'B':'#E4D6BB','C':'#DCE8E1','P':'#BDCFBF','N':'#738C82','S':'#738C82'}
xy=lambda u,n:(38+(35.7-u)*13.3,148+(19-n)*13.3)
for k,g in emprise.items():
    if type(g)!=dict:continue
    tr=c.beginPath()
    for i,(u,n) in enumerate(g['contour']):
        x,y=xy(u,n)
        (tr.lineTo if i else tr.moveTo)(x,H-y)
    tr.close()
    c.setLineWidth(.65);c.setStrokeColor(col(papier));c.setFillColor(col(couleurs.get(k,oranger)))
    c.drawPath(tr,stroke=1,fill=1)
for u,n,t in [(31,1,'Palier bas'),(12,1,'Parvis'),(18,14,'Vers la Merveille')]:
    texte(*xy(u,n),t,'ital',12,vert)
for u,n,t in [(17.01,-.55,'A'),(23.87,7.33,'B')]:
    x,y=xy(u,n);point(x,y,10.5,oranger);texte(x-4.2,y+4,t,'fort',11,blanc)
for u in [5,10.2,16.3]:
    x,y=xy(u,10.05);point(x,y,2.6,papier)
line(44,531,110.5,531,vert,2.2)
for x in [44,110.5]:line(x,526,x,535,vert,1.1)
texte(118,535,'5 m','fort',10)
line(553,147,553,545)
label(581,169,'A    /    Devant les trois portes')
para(581,192,'La largeur libre du modèle passe à 3,09 m entre les joues. Deux girons de 46 cm séparent les trois nez de marche.',322)
label(581,277,'B    /    Accès du côté nord')
para(581,301,'Le passage longe le mur extérieur. On y franchit quatre hauteurs sur 1,85 m de largeur. Cette répartition reste une hypothèse.',322)
label(581,406,'La maçonnerie')
para(581,430,'Les parties en vert sombre désignent les deux retours et la bande en relief. Les trois points clairs situent les saillies vers le nord.',322)
texte(581,535,'Plan issu des contours de la scène V50.','ital',11,pin)
fin()

paire(4,'Plan','Vue plongeante','L’empreinte des anciens murs',
    'Une vue oblique permet de suivre le dessin des pierres depuis le seuil sud jusqu’au passage nord.',
    'Le dessin régulier du dallage se poursuit sur la terrasse. Les changements de niveau et de direction sont difficiles à suivre.',
    'La bande haute change de largeur, se retourne et ménage les saillies. Les dalles suivent ces limites, y compris aux angles rentrants.',
    'Photographies 044, 049 et 050    /    Les contours sont interprétés à partir des vues et des bandes laser.')

paire(5,'Entree','Détail du portail','Trois hauteurs d’environ quinze centimètres',
    'À l’arrivée, chaque rangée de pierres projette son ombre sur la marche inférieure.',
    'Les cinq girons de la volée précédente rapprochaient la montée du belvédère. Le grand nombre de nez de marche raccourcissait la perspective.',
    'Les trois hauteurs mesurées sur cinq coupes du modèle varient de 14,7 à 15,2 cm. Les joints du dallage s’arrêtent sur les pierres de rive.',
    'Photographies 002 et 034    /    Les trois hauteurs sont lisibles. Les dimensions exactes et le calepinage sont estimés.')

paire(6,'Nord','Passage latéral','Un second escalier vers la Merveille',
    'Le mur d’appui se termine par un rampant incliné à la rencontre du garde-corps.',
    'Le bord de l’ancienne terrasse raccordait les deux sols sans restituer la petite volée visible sur les photographies du côté nord.',
    'Trois girons de 36 cm et quatre contremarches rattrapent la dénivellation. Le rampant descend vers le palier pour clore la dernière assise.',
    'Photographies 005, 012 et 025    /    La photo confirme l’accès et le rampant. Le nombre de marches reste à confirmer.')

from ecarts import mesure as charger_atlas,rayon
from repere import monde,nuage
avant=charger_atlas('avant')
laser,classe,bande=nuage()
marches=list(csv.DictReader(open('Mesures/marche.csv')))
def coupe(y,nom,n,depart,fin,largeur,titre):
    rows=[r for r in marches if r['parcours']==nom and float(r['profil_m'])==n]
    U,Z=np.array([(float(r['station_m']),float(r['z'])) for r in rows]).T
    haut=nom=='Portail'
    bloque=lambda X: np.full(len(X),n)
    p=monde(np.c_[U,bloque(U)]if haut else np.c_[bloque(U),U])
    ancien=rayon(avant,*p.T)[0]
    v,u,z=laser.T if not haut else laser[:,[1,0,2]].T
    X=lambda t:90+(t-depart)/(fin-depart)*780
    Y=lambda h:y+126-(h-79.0)*101
    label(39,y-11,titre)
    texte(916,y-11,'Hauteurs × '+fr(101*abs(fin-depart)/780,2),'texte',9.8,gris,'right')
    for h in [79.0,79.5,80.0]:
        texte(78,Y(h)+3,fr(h,1),'texte',9,gris,'right')
        line(90,Y(h),870,Y(h),regle,.55)
    for t in np.linspace(depart,fin,6):
        x=X(t);line(x,y+6,x,y+130,regle,.4)
        texte(x-7,y+145,fr(abs(t-depart),0)+' m','texte',9,gris)
    c.saveState()
    rect=c.beginPath();rect.rect(90,H-y-130,780,124)
    c.clipPath(rect,stroke=0,fill=0)
    masque=(classe==6)&(abs(v-n)<largeur)&(u>=min(depart,fin))&(u<=max(depart,fin))&(z>=79)&(z<80.2)
    for t,h in zip(u[masque],z[masque]):point(X(t),Y(h),1.5,'#989982')
    for zz,color,k in [(ancien,oranger,1.45),(Z,pin,2)]:
        tr=c.beginPath()
        for i,(t,h) in enumerate(zip(U,zz)):
            (tr.moveTo if i==0 else tr.lineTo)(X(t),H-Y(h))
        c.setStrokeColor(col(color));c.setLineWidth(k);c.drawPath(tr,stroke=1)
    c.restoreState()

page(7,'Coupes','Les niveaux à hauteur de marche','Altitudes en mètres dans le repère de la scène. Chaque coupe se lit de gauche à droite dans le sens de la montée.')
coupe(165,'Portail',-.55,24,14,.55,'A    /    Dans l’axe du portail')
coupe(356,'Merveille',23.69,5,10,.41,'B    /    Vers la Merveille')
legende(47,529,'Premiers retours IGN','#989982');legende(260,529,'V49  /  projection à 6 pixels par mètre',oranger)
legende(568,529,'V50  /  profil sur les triangles tous les centimètres',pin)
texte(39,553,'Largeur des bandes laser en coupe A et B respectivement de 1,10 m et 0,82 m. Seuls les points de 79 à 80,2 m sont tracés.','ital',10.5,gris)
fin()

paire(8,'Saillies','Côté Merveille','Trois avancées dans la pierre',
    'La vue rasante donne la hauteur relative des bandes de pierre et leur saillie au-dessus des dalles.',
    'Le passage longe une grande surface uniforme. La direction de l’ancienne nef est difficile à repérer depuis cette partie de la terrasse.',
    'Le passage est bordé de trois avancées distinctes. La hauteur du socle varie doucement le long du parvis pour rejoindre la maçonnerie existante.',
    'Photographies 040, 044 et 050    /    L’écart médian absolu sur les 547 points des ressauts passe de 11,3 à 1,8 cm.')

page(9,'Matière','Le granit des dalles et des murets','Les pierres ont une épaisseur et un chanfrein. Le lit de pose reste visible entre les blocs.')
for x,cle,titre,desc in [(38,'Parement','Les assises','Les rangs décalés suivent les angles des retours. Les pierres du couronnement présentent des taches pâles de patine.'),
     (490,'Dalles','Les joints','Le pavage associe des gris légèrement bleutés et des roses sourds. La rive plus sombre souligne la différence de hauteur.')]:
    label(x,148,titre);photo('V50',cle,x,159,432,259.2);para(x,443,desc,431,11.6,17)
line(38,511,922,511)
texte(38,537,'3 178 pièces sur un support continu   /   18 matériaux   /   11 objets organisés par ouvrage','fort',11,pin)
texte(38,557,'Photographies 012 et 041    /    La palette et les motifs d’usure interprètent les pierres visibles sur place.','ital',10.5,gris)
fin()

paire(10,'Baie','Raccords','Le trajet du retour',
    'Depuis le parvis, le regard passe entre les deux retours de pierre et rejoint la baie.',
    'La largeur de la première version ouvrait presque entièrement la vue. Le changement de niveau apparaissait beaucoup plus loin.',
    'La descente commence entre les joues. Les sept objets qui portaient le sol et les marches précédentes restent conservés sans ajouter une seconde peau visible.',
    'Photographies 045 et 049    /    Le contexte des vues rapprochées est limité au voisinage du parvis. Le lointain est indicatif.')

page(11,'Mesures','Ce que le laser permet de vérifier','Écarts verticaux absolus aux mêmes positions. Le 90ᵉ centile donne le seuil sous lequel se trouvent neuf écarts sur dix.')
box(38,145,884,34,vert)
for x,t in [(51,'SECTEUR'),(353,'POINTS'),(482,'MÉD. V49'),(618,'MÉD. V50'),(762,'P90 V49'),(907,'P90 V50')]:
    texte(x,166,t,'fort',9.6,blanc,'left'if x<60 else 'right')
for j,k in enumerate(['Terrasse entière','Carré initial','Degré central','Passage nord','Ressauts']):
    s=stats(k);h=201+j*31
    if j%2==1:box(38,h-21,884,31,pale)
    texte(51,h,k,'fort' if not j else 'texte',11.3)
    texte(353,h,nb(s['n']),'texte',11.4,gris,'right')
    for x,ver,q in [(482,'avant',1),(618,'apres',1),(762,'avant',2),(907,'apres',2)]:
        texte(x,h,cm(s[ver][q]),'fort'if ver=='apres' else 'texte',11.6,pin if ver=='apres'else gris,'right')
line(38,339,922,339)
label(38,364,'Ce que mesure le tableau')
para(38,389,'Pour chaque bande IGN, on retient le premier retour classé bâtiment le plus proche du centre de chaque carré de 50 cm. On compare sa cote à la première surface de la scène entière vue du dessus.',420,11.5,17)
para(38,477,'Les deux bandes ont aussi servi au réglage. Ces chiffres mesurent l’accord avec le relevé. Le carré initial reprend séparément les points de l’alerte et les lignes ne s’additionnent pas.',420,11.5,17)
label(489,364,'Où regarder de plus près')
total=sum(abs(float(r['erreur_apres']))>.20 for r in pts)
nord=sum(abs(float(r['erreur_apres']))>.20 and r['secteur']=='Passage nord' for r in pts)
para(489,389,f'Il reste {total} écarts supérieurs à 20 cm, dont {nord} sur les 41 mesures du passage nord. Le plus grand écart de la terrasse atteint 17,32 m à proximité de la façade. Les projections verticales y rencontrent plusieurs niveaux.',422,11.5,17)
para(489,489,'La carte Relief.html permet de retrouver chaque point, même les deux écarts dépassant un mètre dans le carré initial.',422,11.5,17)
fin()

page(12,'Sources et visites','Retrouver les vues de référence','Chaque numéro renvoie à la photographie sur Wikimedia Commons. Les auteurs et les licences figurent dans Droits/Parvis.md.')
label(38,156,'Les photographies du dépôt')
for j,s in enumerate(sources):
    h=185+j*28
    lien(38,h,48,'%03d'%s['numero'],s['page_url'])
    texte(82,h,s['observation'],'texte',11.25,vert,maxi=378)
    line(38,h+10,453,h+10)
lien(38,506,380,'© IGN   /   LiDAR HD   /   0367-6847','https://www.data.gouv.fr/datasets/nuages-de-points-lidar-hd')
para(38,529,'Acquisition du 4 mars 2026, édition du 20 novembre 2026. Licence Ouverte 2.0. Bandes 21 et 22.',400,10.5,15)
line(477,145,477,552)
label(503,156,'Dans Blender 4.5')
para(503,185,'Ouvre Parvis-V50.blend et lance la lecture en vue caméra pour avancer vers le portail. Active ensuite la caméra « Visite • Passage nord » pour la seconde montée. Chaque trajet dure quinze secondes.',406,11.6,18)
label(503,289,'Contrôle des passages')
para(503,317,'Sur 16 profils, les 22 798 rayons verticaux au-dessus des sols restent dégagés. Ces tests ponctuels ne garantissent pas le passage d’un corps entier. La caméra du film existant passe au plus près à 1,62 m des ajouts.',406,11.6,18)
label(503,433,'Dans l’archive décompressée')
para(503,462,'Ouvre Comparer.html pour déplacer la séparation entre les rendus ou lire les 24 sondages. Dans Relief.html, sélectionne une zone et une bande pour isoler les mesures dans le plan.',405,11.6,18)
fin()
c.save()

