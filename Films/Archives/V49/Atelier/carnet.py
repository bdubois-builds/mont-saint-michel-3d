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
c=canvas.Canvas('Mont-V49.pdf',pagesize=(W,H),pageCompression=1)
c.setTitle('Les toits du Mont  /  Mont-Saint-Michel  —  V49')
c.setAuthor('Mont-Saint-Michel 3D')
c.setSubject('Cloître, réfectoire et Saint-Pierre')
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
    texte(922,32,'V49     /     '+theme.upper(),'fort',9,oranger,'right')
    line(38,44,922,44)
    texte(37,91,titre,'titre',31,maxi=885)
    if soustitre:texte(39,118,soustitre,'texte',12,gris,maxi=881)
    line(38,573,922,573)
    texte(38,592,'ATELIER DU RELIEF      •      MONT-SAINT-MICHEL      /      ÉTUDE EN COURS','fort',8,gris)
    texte(922,592,'%02d   /   11'%i,'fort',9,vert,'right')
def label(x,y,s):texte(x,y,s.upper(),'fort',9,oranger)
def fin():c.showPage()
def mesure(x,y,v,t,l=250):
    texte(x,y,v,'titre',26,pin,maxi=l)
    texte(x,y+21,t,'texte',10.5,gris,maxi=l)
from profils import *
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
def section(nom,f,absc,rayon,hb,hh,gauche,droite):
    # Tracer chaque sondage dans la bande de coupe. La ligne décrit le profil analytique choisi.
    A=[r for r in pts if r['secteur']==nom and abs(float(r['u_local'])-absc)<rayon]
    assert len(A)>7
    x0,x1=83,481;y0,y1=217,408
    def x(v):return x0+(v-gauche)*(x1-x0)/(droite-gauche)
    def y(v):return y1-(v-hb)*(y1-y0)/(hh-hb)
    box(x0,y0,x1-x0,y1-y0,blanc)
    for b in np.linspace(hb,hh,5):
        line(x0,y(b),x1,y(b),regle,.48)
        texte(x0-8,y(b)+3,fr(b,1),'texte',8.6,gris,'right')
    for b in np.linspace(gauche,droite,5):
        line(x(b),y1,x(b),y1+4)
        texte(x(b)-7,y1+16,fr(b,1),'texte',8.6,gris)
    for key,couleur,r in [('z_avant',oranger,2.5),('z_apres',pin,2.1),('z_lidar','#152E3D',1.48)]:
        for e in A:
            v,h=map(float,(e['v_local'],e[key]))
            if gauche<=v<=droite and hb<=h<=hh:point(x(v),y(h),r,couleur)
    v0,v1=max(gauche,min(q[1]for q in f.contour)),min(droite,max(q[1]for q in f.contour))
    for v in np.linspace(v0,v1,100)[:-1]:
        t=v+(v1-v0)/99
        if min(f.z(absc,v),f.z(absc,t))>=hb:line(x(v),y(f.z(absc,v)),x(t),y(f.z(absc,t)),pin,.82)
    texte(44,203,'Altitude NGF (m)','texte',9,gris)
    texte(x1,445,'Position transversale v (m)','texte',9,gris,'right')
    legende(48,445,'V48',oranger);legende(117,445,'V49',pin);legende(181,445,'IGN','#152E3D')
    para(43,483,f'Bande de {fr(2*rayon,1)} m centrée à u = {fr(absc,1)} m dans le repère du bâtiment. Le trait vert suit la coupe du profil retenu. Les points donnent les altitudes relevées et celles des deux maquettes. Échelles horizontale et verticale distinctes.',427,10.8,16)
page(1,'Carnet de restitution','Les toits du Mont','De l’église Saint-Pierre à la Merveille, trois couvertures recalées sur le relief de la baie.')
photo('V49','Cloitre',38,144,563,337.8)
label(625,158,'Retrouver la ligne du toit')
y=para(625,188,'Au cloître, le pignon dépasse les ardoises. Au réfectoire, les merlons cachent le bas des pentes. À Saint-Pierre, la couverture passe au-dessus des annexes et sous le mur de la sente.',287,12,19)
line(625,y+4,922,y+4)
label(625,y+33,'Comparer les versions')
para(625,y+60,'Les planches suivantes mettent en regard la V48 et la V49. Dans l’atelier, ouvrir Comparer.html pour déplacer la séparation des images et retrouver les coordonnées de 22 repères dans Blender.',289,11.5,18.5)
mesure(38,523,'7','pans de toiture')
mesure(278,523,nb(sum(f[3]for f in faces)),'ardoises modélisées')
mesure(540,523,nb(len(pts)),'retours comparés aux mêmes positions')
fin()


def duo(i,site,vue,titre,accroche,gauche,droite):
    page(i,site,titre,accroche)
    for j,v in enumerate(['V48','V49']):
        x=38+j*451
        label(x,154,'Avant   /   V48' if not j else 'Après   /   V49')
        photo(v,vue,x,166,433,259.8)
        y=para(x,454,[gauche,droite][j],427,11.6,17.6)
        assert y<557,(vue,y)
    fin()
def detail(i,site,f,titre,vue,bande,txt):
    a=stats(site)
    page(i,site,titre,'Le détail de la couverture est confronté aux hauteurs des deux modèles et aux retours laser.')
    label(39,160,'Coupe transversale');label(511,160,'Détail   /   V49')
    section(site,f,*bande)
    photo('V49',vue,511,174,411,246.6)
    y=para(511,453,txt,404,11.5,17.2)
    assert y<562,(site,y)
    fin()
duo(2,'Saint-Pierre','Saint-Pierre','Au-dessus du porche de Saint-Pierre',
    'Le flanc nord se prolonge au-dessus des annexes, jusqu’au mur de la sente.',
    'Un fragment du terrain numérisé recouvre le toit. Des arêtes du précédent ouvrage traversent la pente et coupent la lecture de la couverture au-dessus des petites pièces.',
    'Les deux versants et la croupe se rejoignent sur les arêtiers. La pente descend sous le lierre du mur. Le sol du porche, les marches, les baies et la croix gardent leur position.')
detail(3,'Saint-Pierre',S,'La croupe et le versant de la sente','Croupe',
    (-1.1,1.58,26,30,13,20),
    'Les hauteurs des deux pans varient légèrement le long du bâtiment. Leurs plans déterminent le tracé du faîte. Le troisième plan ferme la croupe près du porche. Le schiste et les dimensions des pièces sont interprétés à partir des vues disponibles.')
duo(4,'Cloître','Cloitre','La pointe en pierre, le faîte en retrait',
    'Le toit du petit pignon descend derrière le couronnement des six arcades.',
    'Le faîtage arrivait presque au niveau de la pointe maçonnée. Les rangs visibles venaient du matériau appliqué sur les pans. La toiture masquait le raccord au mur de la galerie.',
    'Le profil rejoint la ligne mesurée à 84,21 m NGF au faîte, avant les façonnés métalliques. Les assises du fond ferment la rive découverte. Le pignon et ses lancettes restent en place.')
detail(5,'Cloître',C,'Les ardoises derrière les arcades','Chatiere',
    (2.35,1.35,81,86,-2.5,2.5),
    'Sur les photographies de Francesco Bandarin et d’AlSepPhoenix, un petit capot se détache des rangs. La chatière est restituée avec ses joues et sa grille. La découpe de la crête et ses intervalles restent à confirmer par un relevé rapproché.')
duo(6,'Réfectoire','Refectoire','Une couverture de pignon à pignon',
    'Les grands pans se glissent derrière le crénelage du réfectoire.',
    'Les deux surfaces de toiture étaient trop hautes sur presque toute leur longueur. Le dessin répétitif de la matière faisait apparaître un damier, particulièrement visible depuis le nord.',
    'Les rangs se décalent d’une demi-ardoise. La couverture descend derrière les merlons sur les deux côtés. Au premier plan, le chéneau recueille le bas du versant. Les cheminées et la tourelle restent à leur cote.')
bois=lire('berceau')
detail(7,'Réfectoire',R,'Un espace pour le berceau de chêne','Faitiere',
    (18.,1.13,84,94,-6.5,6.5),
    f'Le cintrage des lames et de leurs couvre-joints a été repris sans déplacer le sommet ni les appuis. Le contrôle des {nb(bois["sommets"])} sommets laisse au minimum {cm(bois["apres_m"])} entre ces bois et le plan intérieur des voliges. Cet espace dans la maquette reste à confronter au bâti réel.')
page(8,'Réfectoire','Du berceau au chéneau sud','Détail en coupe du flanc sud. Le lambris s’appuie au même niveau après resserrement des cintres.')
label(38,156,'Coupe   /   altitude NGF en mètres')
label(512,156,'Chéneau sud   /   V49')
photo('V49','Egout',512,171,410,246.)
a=np.loadtxt('Mesures/cintre.csv',skiprows=1,delimiter=',')
assert len(a)>45
def U(x):return 97+(x+6.5)*62
def V(h):return 476-(h-84.25)*62
box(U(-6.5),V(89.12),U(-.25)-U(-6.5),V(84.25)-V(89.12),blanc)
for z in range(85,90):
    line(U(-6.5),V(z),U(-.25),V(z),regle,.5)
    texte(63,V(z)+3,str(z),'texte',10,gris)
# Les deux courbes sont l'extrados des lames extraites du maillage évalué.
for j,couleur in enumerate([oranger,pin]):
    for A,B in zip(a,a[1:]):line(U(A[j]),V(A[2]),U(B[j]),V(B[2]),couleur,2)
h=lambda u:plan(R.plans[0],20,u)
for t in [0,-.107*np.hypot(1,R.plans[0][1])]:
    line(U(-5.84),V(h(-5.84)+t),U(-2.74),V(h(-2.74)+t),'#334864',1.7)
line(U(-6.18),V(85.095),U(-5.77),V(85.095),'#334864',2)
box(U(-6.45),V(85.99),.28*62,1.61*62,'#AF9D80')
line(U(-6.17),V(85.10),U(-6.17),V(85.28),'#334864',2)
legende(42,510,'Bois avant réglage',oranger);legende(198,510,'Bois V49',pin);legende(291,510,'Support et plomb','#334864')
texte(42,542,'Échelles identiques sur les deux axes. Une ligne par mètre d’altitude.','texte',10,gris)
para(513,450,'Avec le nouveau toit seul, le lambris traversait le support de '+cm(-bois['avant_m'])+'. Les lames et leurs couvre-joints ont été resserrés ensemble au-dessus de 85,06 m NGF. Les pièces du chéneau suivent la rupture de pente à environ 85,10 m NGF.',405,11.7,18)
fin()

page(9,'Vérification','Des écarts mesurés aux mêmes endroits','Hauteur du modèle moins hauteur IGN. Les écarts sont en centimètres et les effectifs comptent les retours comparés.')
def rangee(y,vals,head=False):
    for j,(x,v) in enumerate(zip([52,317,452,590,730,872],vals)):
        texte(x,y,v,'fort' if head or j==0 else 'texte',10 if head else 11.8,blanc if head else vert,'right' if j else 'left')
box(38,150,884,36,vert)
rangee(173,['Emprise','Retours','Méd. abs. V48','Méd. abs. V49','P90 abs. V49','Biais méd. V49'],True)
for j,n in enumerate(['Saint-Pierre','Cloître','Réfectoire']):
    a=stats(n);u,v=a['avant'],a['apres']
    if j%2==0:box(38,186+44*j,884,44,pale)
    rangee(214+44*j,[n,nb(a['n']),fr(u[1]*100,1),fr(v[1]*100,1),fr(v[2]*100,1),fr(v[0]*100,1)])
line(38,319,922,319)
label(38,351,'Méthode de lecture')
q=para(38,379,'Le contrôle retient le premier retour classé bâtiment le plus proche du centre de chaque carré de 50 cm, séparément sur les deux bandes. Les emprises évitent les rives et les pignons. On relève la première surface de chaque scène complète depuis le haut, à six pixels par mètre.',418,11.4,17)
para(38,q+10,'La médiane absolue décrit le milieu de la distribution des écarts en valeur absolue. Au P90, neuf écarts sur dix sont inférieurs ou égaux au seuil indiqué.',419,11.4,17)
label(499,351,'Limites de la comparaison')
q=para(499,379,'Le relevé a aussi servi à ajuster les sept plans. La mesure décrit leur accord avec cette source. Une mesure indépendante sur place serait nécessaire pour confirmer les cotes.',413,11.4,17)
para(499,q+10,'Deux points du cloître sont situés bien sous la couverture, à 58,87 et 64,29 m NGF. Ils restent dans les calculs. Les graphiques sont cadrés sur les combles. Le fichier points.csv contient aussi les retours hors cadre.',409,11.4,17)
fin()


page(10,'Photographies','Les indices visibles dans les photographies','Les liens en vert ouvrent les originaux sur Wikimedia Commons. Les droits de chaque image restent ceux de son auteur.')
for j,ref in enumerate(sources):
    x=38+(j%2)*452;y=145+112*(j//2)
    line(x,y,x+428,y)
    label(x,y+21,ref['legende'])
    texte(x,y+46,ref['objet'],'texte',11,vert,maxi=421)
    lien(x,y+76,220,ref['author'],ref['page_url'])
    lien(x+242,y+76,171,ref['license'],ref['license_url'])
line(38,486,922,486)
label(38,510,'Relevé laser')
para(38,535,'© IGN, LiDAR HD 0367-6847, acquisition du 4 mars 2026, édition du 20 novembre 2026. Licence Ouverte 2.0. Le repère du Mont est exprimé en mètres, en Lambert-93, avec une origine à E 367 760 et N 6 846 810. Les altitudes sont en NGF-IGN69.',881,10.8,16)
fin()
page(11,'Atelier','Vérifier les raccords dans la scène','L’atelier réunit la scène de détail, les notes de calcul et le comparateur hors ligne.')
for j,n in enumerate(['Cloître','Réfectoire','Saint-Pierre']):
    x=38+j*300;v=data[n]
    label(x,159,n)
    texte(x,190,'Écart médian absolu par bande','texte',10.5,gris)
    for k,b in enumerate(['21','22']):
        s=v[b];texte(x,221+23*k,'Bande '+b+'     '+cm(s['avant'][1])+'   →   '+cm(s['apres'][1]),'fort',11.5,vert)
line(38,272,922,272)
label(38,304,'Scène de détail')
q=para(38,336,'Combles-V49.blend réunit les trois toits, des éléments de contexte et sept caméras. Pour retrouver les autres constructions et le terrain, reconstituer le Mont complet avec telecharger.py. Les cadrages de contrôle utilisent une sélection des objets du Mont.',409,11.6,18)
para(38,q+11,'La plus petite distance entre les 2 304 positions de caméra et les treize nouveaux objets est de '+fr(controle['distance_minimale_m'])+' m. Ce contrôle concerne les positions enregistrées du film.',409,11.6,18)
label(493,304,'Suite du relevé')
q=para(493,336,'Les dalles de la terrasse ouest, la couverture principale de Saint-Pierre et le toit du chœur de l’abbatiale présentent encore des écarts locaux. Les nouvelles pentes ne règlent pas toutes les questions de niveau sur le Mont.',415,11.6,18)
para(493,q+11,'Les cartes dans Comparer.html situent les matières photographiques résiduelles. Les deux diagnostics se complètent. Un écart de hauteur et une texture provisoire peuvent concerner des zones différentes.',413,11.6,18)
fin()
c.save()

