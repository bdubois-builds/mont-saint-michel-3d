"""Carnet photographique. Les comparaisons utilisent des rayons identiques pour les deux passes."""
from visite import *
import csv,math,collections
from reportlab.pdfgen.canvas import Canvas
from reportlab.pdfbase import pdfmetrics as fm
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.lib.utils import ImageReader
from reportlab.lib.colors import HexColor
from reportlab.lib.pagesizes import A4,landscape
from pathlib import Path
for key,path in [('Texte','open-sans/OpenSans-Regular'),('Gras','open-sans/OpenSans-Semibold'),('Titre','liberation/LiberationSerif-Regular'),('It','liberation/LiberationSerif-Italic')]:
    file=Path('/usr/share/fonts/truetype/'+path+'.ttf')
    if not file.exists():file=Path(str(file).replace('Semibold','SemiBold'))
    fm.registerFont(TTFont(key,str(file)))
W,H=landscape(A4)
fond='#F8F6F0'; encre='#162527'; bronze='#905B32'; clair='#E6C493';gris='#53605F';ligne='#C9C9BE';blanc='#FFFFFF'
c=Canvas(str(sortie()/'Carnet-Pinacles-360.pdf'),pagesize=(W,H),pageCompression=1)
c.setTitle('Le Mont-Saint-Michel  |  Le chevet à 360°')
c.setAuthor('Mont-Saint-Michel 3D')
def box(x,y,w,h,color):
    c.setFillColor(HexColor(color));c.rect(x,H-y-h,w,h,stroke=0,fill=1)
def trait(x,y,r,s,color=ligne,ep=.55):
    c.setLineWidth(ep);c.setStrokeColor(HexColor(color));c.line(x,H-y,r,H-s)
def t(x,y,text,font='Texte',size=10,color=encre,right=False):
    c.setFillColor(HexColor(color));c.setFont(font,size)
    (c.drawRightString if right else c.drawString)(x,H-y,str(text))
def parag(x,y,text,width,size=11,esp=16,color=encre,font='Texte'):
    phrase=''
    for mot in text.split():
        if fm.stringWidth((phrase+' '+mot).strip(),font,size)>width:
            t(x,y,phrase,font,size,color);y+=esp;phrase=mot
        else:phrase=(phrase+' '+mot).strip()
    if phrase:t(x,y,phrase,font,size,color)
    return y+esp
def pc(x):return ('%.2f'%x).replace('.',',')
def img(a,x,y,w,h):
    c.drawImage(ImageReader(io.BytesIO(jpeg(a,91))),x,H-y-h,w,h)
def top(titre,numero,section='POSTES D’OBSERVATION'):
    box(0,0,W,H,fond)
    t(34,29,'MONT-SAINT-MICHEL     /     LE CHEVET À 360°','Gras',8.7,bronze)
    t(W-34,29,section,'Gras',8.7,gris,True)
    trait(34,41,W-34,41)
    t(34,83,titre,'Titre',33)
    trait(34,H-36,W-34,H-36)
    t(34,H-17,'MONT-SAINT-MICHEL 3D     /     ÉTUDE DE LA V33     •     B L E N D E R    4.5    /    C Y C L E S','Gras',7.4,gris)
    t(W-34,H-17,'%02d    /    13'%numero,'Gras',8.1,bronze,True)
def cover():
    box(0,0,W,H,encre)
    img(viser(lire(poses[2],0),poses[2],2048,906,0,-7,75),0,0,W,W*906/2048)
    t(37,409,'M O N T - S A I N T - M I C H E L      /      C A R N E T   D E   R E N D U      3 4','Gras',9,clair)
    t(34,472,'Le chevet à 360°','Titre',58,fond)
    t(37,508,'Dix stations autour des pinacles du chœur','It',22,fond)
    t(W-35,466,'6 144 × 3 072  px','Gras',12,clair,True)
    t(W-35,487,'Lumière et couleur diffuse','Texte',11,fond,True)
    t(W-35,505,'Même ciel, même exposition','Texte',11,fond,True)
    trait(37,537,W-35,537,'#637274')
    t(37,561,'IMAGES DE SYNTHÈSE     /     MODÈLE V33     /     USAGE INTERNE','Gras',8,clair)
    t(W-35,561,'03    •    LE FLEURON E03','Gras',8,clair,True)
    c.showPage()
def terrasse():
    top('Pourquoi les quatre pinacles diffèrent',2,'COULEUR     /     TERRASSE DES CHAPELLES')
    z=poses[8]
    donnees=list(csv.DictReader((root/'Mesures/pierres.csv').open()))
    def v(code,passe):return next(q for q in donnees if q['objet']==code and q['passe']==passe)
    for k,leg in enumerate(['Rendu éclairé','Couleur diffuse']):
        x=34+393*k;w=382;h=w*9/16
        img(project(8,1120,k),x,106,w,h);t(x,338,leg,'Gras',10.4)
        for obj in ['R08','R07','R06','R05']:
            p=v(obj,'Eclairage')
            a=(int(p['x_pixel'])/6144-.5)*2*math.pi; b=(.5-int(p['y_pixel'])/3072)*math.pi
            q=math.radians(cadrage(8)['view'][1]);sc=w/2/math.tan(math.radians(cadrage(8)['view'][2]/2))
            z0=math.cos(a)*math.cos(b)*math.cos(q)+math.sin(b)*math.sin(q)
            u=x+w/2+sc*math.sin(a)*math.cos(b)/z0
            y=106+h/2-sc*(math.sin(b)*math.cos(q)-math.cos(a)*math.cos(b)*math.sin(q))/z0
            c.setStrokeColor(HexColor('#FFF6DD'));c.setLineWidth(1);c.circle(u,H-y,4)
            trait(u,y+4,u,y+20,blanc);box(u-12,y+20,24,13,encre);t(u-7.5,y+29.3,obj,'Gras',8,blanc)
    t(34,375,'Même niveau de prélèvement','Titre',20)
    for x,txt in [(34,'Axe'),(116,'Z local'),(209,'Éclairé'),(298,'Diffus')]:t(x,400,txt,'Gras',9.4,gris)
    for i,o in enumerate(['R08','R07','R06','R05']):
        e=v(o,'Eclairage');d=v(o,'Diffus');y=428+i*28
        trait(34,y-17,380,y-17)
        t(34,y,o,'Gras',10);t(116,y,pc(float(e['z_axe']))+' m','Texte',10)
        for x,b in [(209,e),(298,d)]:
            box(x,y-9.5,12,10.5,'#'+'%02x%02x%02x'%tuple(int(b[t+'_med'])for t in 'RVB'))
            t(x+20,y,pc(float(b['Y_med'])),'Gras',10)
    t(428,375,'Conserver la base de pierre','Titre',20)
    y=parag(428,403,'Les zones de R08 et R06 ont des valeurs diffuses très proches. Dans le rendu, leur écart atteint 57 niveaux sur 255. L’orientation des faces et les ombres expliquent une grande part de cette différence.',367,10.5,15)
    y=parag(428,y+10,'Les quarante pinacles partagent la pierre grise à lichens et le matériau des crochets. Les variations ocre apparaissent déjà dans la couleur diffuse.',364,10.5,15)
    parag(34,538,'Médiane du signal pondéré sRVB sur 19 × 19 pixels éclairés et 9 × 9 diffus. Repères projetés à 1,60 m sous la tête de chaque axe. Comparer les écarts au sein de chaque colonne.',769,8.1,11,gris)
    c.showPage()
notes=[
("Baie et versant habité","Le gris des couvertures relie les maisons et les toits de l’abbaye. Les assises du soubassement sont plus claires que le granite des remparts.","Garder cet écart de valeur pour détacher le sommet. Vérifier la jonction de l’eau et des rochers en regardant vers le bas."),
("Survol et volumes","Les trois rangs s’inscrivent bien autour de la toiture. Les couronnements extérieurs se détachent sur le toit plus sombre.","Suivre le raccord entre le toit du chœur et la tour de croisée. Surveiller les grandes plages d’ardoise à l’échelle du vol."),
("Fleuron et patine","Les touches ocre de la tête E03 se voient dans les deux passes. Elles proviennent en partie du matériau. La pointe dorée en arrière-plan appartient au toit.","En très gros plan, le contour des feuilles reste anguleux. Pour un plan aussi proche, adoucir localement les arêtes avant de changer la teinte."),
("Le niveau des toitures","Sur ce versant, l’ardoise souligne la teinte chaude du parapet. Les ombres des pinacles restent nettes et lisibles sur le rampant.","Comparer le soubassement du garde-corps et les dalles en face. Les motifs en croix se répètent assez régulièrement."),
("Les couronnes du nord","Le retrait des verrières et le ton froid des maçonneries accentuent l’ombre. Les crochets se lisent encore contre le ciel.","Vérifier les verrières sur un essai en contre-jour. La passe diffuse seule ne permet pas de conclure sur la transmission du verre."),
("Les arcs-boutants du sud","La lumière accroche les angles. Le lichen forme des îlots ocre jusque sur les flancs des gâbles. Leurs contours persistent dans la passe diffuse.","Observer les horizontales sur la culée de droite. La superposition des traces et des joints demande un contrôle avant un très gros plan."),
("Les culées du chevet","Les baies en retrait se détachent sur les fûts. Le passage du parement clair aux remplages plus sombres est particulièrement visible au centre.","Examiner les points de départ des arcs dans l’ombre. Conserver la différence de profondeur et surveiller le contraste des vitrages."),
("La dentelle de pierre","La mer découpe la silhouette des petites têtes. Le changement de hauteur par rapport à la vue 09 sépare mieux les reliefs du couronnement.","Comparer le dessin des crochets avec la vue 09. Les découpes aiguës sont à contrôler en mouvement pour prévenir le scintillement."),
("La terrasse des chapelles","Sur le parapet, R08, R07, R06 et R05 se succèdent de gauche à droite. Les ombres de R06 et R05 assombrissent la pierre sans rupture générale de matériau.","Retrouver les quatre prélèvements en page 2. Conserver les nuances du granite et contrôler les arêtes des petites têtes."),
("Les murs bas","La corniche et les cheminées du premier plan ont des contours plus mous que les pinacles. Le ton bleu-gris du retour droit persiste dans la passe diffuse.","Avant le vol, reprendre le relief de la corniche, la netteté des joints et les bords de toiture. Vérifier le dépliage des textures sur le mur de droite.")]
def poste(i):
    p=cadrage(i)
    nom,obs,geste=notes[i]
    n=str(i+1).zfill(2)
    top(n+'    /    '+nom,i+3,'STATION     '+n+'    /    10')
    a,b=project(i,1440),project(i,896,1)
    w=486;h=w*9/16
    img(a,34,105,w,h)
    img(b,536,105,272,153)
    t(34,394,'LUMIÈRE    /    AgX    +0,20 IL','Gras',8.3,gris)
    t(536,274,'COULEUR DIFFUSE    /    sRVB','Gras',8.3,gris)
    parag(536,298,obs,264,10.8,15)
    t(536,396,'À examiner','It',19,bronze)
    parag(536,418,geste,264,10.8,15)
    img(viser(lire(p,0),p,1110,266,180,-2,120),34,410,w,116.47)
    t(34,541,'CONTRECHAMP    /    ROTATION DE 180°','Gras',8.2,gris)
    trait(536,489,808,489)
    t(536,509,'COTE DU POINT DE VUE','Gras',8.2,gris)
    t(807,509,'CHAMP HORIZONTAL','Gras',8.2,gris,True)
    t(536,535,pc(p['eye'][2])+' m','Titre',21)
    t(807,535,str(p['view'][2])+'°','Titre',21,encre,True)
    c.showPage()
def fiche():
    top('Protocole et limites de lecture',13,'ANNEXE     /     REPRODUCTIBILITÉ')
    t(34,128,'Série photographique','Titre',19)
    y=parag(34,151,'Même modèle, même instant et même lumière pour toutes les prises. Les altitudes sont des cotes locales du modèle. Les rendus sont des images de synthèse.',344,10.6,15)
    for label,val in [
    ('Source','Mont-V33.blend et Traverse-Tournage.blend'),
    ('Moteur','Blender 4.5.17 LTS, Cycles et OptiX'),
    ('Calcul','RunPod, NVIDIA L40S'),
    ('Panoramas','6 144 × 3 072 px, JPEG 360°'),
    ('Couleur diffuse','3 072 × 1 536 px, EXR vers JPEG sRVB'),
    ('Prise de vue','Image 398, exposition fixe de +0,20 IL'),
    ('Échantillons','8 à 48 par pixel, seuil adaptatif 0,032'),
    ('Lumière','8 rebonds, 16 traversées transparentes')]:
        y+=10;trait(34,y,379,y);y+=17
        t(34,y,label,'Gras',9.1,bronze);t(126,y,val,'Texte',9.3)
    t(422,128,'Ce que montre la comparaison','Titre',19)
    y=parag(422,151,'La passe DiffCol donne la part diffuse du matériau. Elle ne contient ni les ombres, ni les reflets, ni le ciel du rendu final. Certaines surfaces sans contribution diffuse y sont noires.',372,10.6,15)
    y=parag(422,y+12,'La passe lumineuse suit le profil AgX du film. Les nombres du tableau mesurent une clarté codée en sRVB. Ils permettent de comparer deux zones dans une même passe. Ils ne représentent ni une réflectance physique ni une température de couleur.',370,10.6,15)
    t(422,y+25,'Comment reprendre la lecture','Titre',19)
    y=parag(422,y+49,'Ouvrir la visite dans un navigateur. Cliquer sur Comparer et déplacer le curseur. Le viseur donne la moyenne RVB au centre. Les mesures de la page 2 utilisent une médiane sur des carrés plus larges.',374,10.6,15)
    parag(422,y+13,'Chaque fiche montre une perspective extraite de la sphère et le contrechamp de la même prise. Ces dix points de vue fixes ne vérifient ni le scintillement en mouvement ni la fidélité métrique à un relevé indépendant.',372,10.6,15)
    trait(34,478,808,478);t(34,501,'Sources et droits','It',16,bronze)
    parag(34,520,'Mont-Saint-Michel 3D, bdubois-builds. Photogrammétrie de Drones-Center pour le Centre des monuments nationaux. Données IGN et contributeurs d’OpenStreetMap. Ciel de Poly Haven. Voir les notices jointes pour les crédits, les licences et les conditions des travaux en cours.',767,9.1,13,gris)
    c.showPage()
cover()
terrasse()
for i,p in enumerate(poses):
    if dispo(p):poste(i)
    elif '--essai' not in sys.argv:raise FileNotFoundError(p['id'])
fiche()
c.save()

