"""Carnet de restitution comparatif. Liens actifs sur les repères photographiques."""
from dessin import *
import hashlib
W,H=1060,730
c=Canvas(str(D/'Carnet-Terrasses.pdf'),pagesize=(W,H),pageCompression=1)
c.setTitle('Les jardins suspendus du Mont-Saint-Michel   /   Carnet de restitution V.33')
c.setAuthor('Mont-Saint-Michel 3D')
cles=table('Comptages')
bilan=table('Controle-Mont-V33')
s=lire('Profils');metres=sum(float(p['longueur']) for p in s)
def nb(n):return f'{n:,}'.replace(',',' ')
def ouverture(n,chap):
    boite(c,0,0,W,H,paille)
    texte(c,36,696,'LE MONT-SAINT-MICHEL     /     LE BOURG       +       '+chap,11,'fort',roux)
    texte(c,1024,696,'V.33     /     %02d'%n,11,'fort',encre,'d')
    ligne(c,36,681,1024,681)
def fin(s):
    ligne(c,36,39,1024,39)
    texte(c,36,17,s,10.3,'texte',gris)
    texte(c,1024,17,'RESTITUTION   /   ATELIER 3D',9,'fort',gris,'d')
    c.showPage()
boite(c,0,0,W,H,encre)
image(c,png('Apres',12),0,134,1060,596)
boite(c,0,0,W,147,encre)
texte(c,36,112,'LE MONT-SAINT-MICHEL       /       CARNET DE RESTITUTION       +       V.33',11,'fort',tilleul)
texte(c,34,60,'Les jardins suspendus',43,'titre',paille)
texte(c,37,26,'Les murets du bourg, les terrasses secondaires et les cours derrière la rue',16,'texte',paille)
texte(c,1023,63,'14  /  28',31,'titre',tilleul,'d')
texte(c,1023,28,'VUES COMPARÉES    /    PHOTOS',10,'fort',tilleul,'d')
c.showPage()
ouverture(2,'MÉTHODE')
texte(c,36,624,'Distinguer le mur du terrain',36,'titre')
for i,(nom,ch,comment) in enumerate([
('01    /    TRACÉS','%.2f m'%metres,'Le même mur suivait parfois deux axes voisins. Les nouveaux chaperons s’arrêtent au droit des changements de niveau.'),
('02    /    MATIÈRE',nb(cles['moellons'])+' moellons','Des pierres à angles ébréchés, des lits de hauteur variable et des plages de lichen modulent le relief de près.'),
('03    /    PLANTATIONS',str(cles['retombées'])+' retombées','Le lierre franchit la pierre depuis les auges, les massifs ou les fenêtres. Des creux laissent la roche à découvert.')]):
    x=36+337*i
    texte(c,x,573,nom,11,'fort',roux)
    texte(c,x,534,ch.replace('.',','),27,'titre')
    bloc(c,x,506,comment,300,13.4,18)
image(c,png('Avant',8),36,149,486,273)
image(c,png('Apres',8),538,149,486,273)
texte(c,36,129,'V.32    /    Deux lignes de mur au pied des arbres',11,'fort')
texte(c,538,129,'V.33    /    Une terrasse sur un seul parement',11,'fort')
bloc(c,36,90,'Les photographies servent à lire la maçonnerie, les seuils et les plantations du bourg. Les cours peu visibles et les espèces choisies sont des hypothèses de décor. Les dimensions indiquées sont celles du modèle.',955,13.3,18)
fin('Les planches se lisent avec Plan-Terrasses.pdf. Les vignettes de référence renvoient aux sources et aux licences.')
for j,(i,t,ids,sens) in enumerate(stations,3):
    ouverture(j,'CAMÉRA   %02d'%i)
    texte(c,36,628,t,34,'titre')
    p=poses[i-1]
    texte(c,1024,631,('%g mm    /    EV %+.2f    /    Z %.2f m'%(float(p['focale']),float(p['exposition']),float(p['z']))).replace('.',','),12,'fort',gris,'d')
    for ix,(version,l) in enumerate([('Avant','AVANT   /   V.32'),('Apres','APRÈS   /   V.33')]):
        x=36+ix*502;image(c,png(version,i),x,309,486,273.375);texte(c,x,592,l,11,'fort',roux)
    bloc(c,36,277,sens,953,15.6,21,'texte',encre)
    for ix,k in enumerate(ids.split()):
        r=photos[k];x=36+502*ix
        assert hashlib.sha256(photo(k).read_bytes()).hexdigest()==r['sha256_apercu']
        boite(c,x,61,201,152,'#e6e9df');image(c,photo(k),x,61,201,152)
        c.linkURL(r['url'],(x,61,x+201,213))
        x+=215
        texte(c,x,193,k+'     /     SOURCE',10.5,'fort',roux)
        c.linkURL(r['url'],(x,190,x+125,207))
        bloc(c,x,169,r['titre'].rsplit('.',1)[0],244,12.5,15,'ital',encre)
        texte(c,x,88,r['auteur'],11.6,'fort',encre,maxi=245)
        texte(c,x,67,r['licence'],11.4,'texte',roux)
        c.linkURL(r['conditions'] or r['url'],(x,63,x+168,82))
    fin('Même cadrage et même exposition dans chaque paire. Les photographies sont des repères de secteur, à des points de vue différents.')
ouverture(17,'VÉRIFICATION DU VOL')
texte(c,35,642,'Depuis la caméra de la montée',33,'titre')
for i,numero in enumerate([70,105,132,140]):
    x=36+(i%2)*502;y=340-(i//2)*299
    f=D/'Rendus'/'Montee'/('Image-%03d.png'%numero)
    image(c,f,x,y,486,273.375)
    texte(c,x,y+278,'IMAGE   %03d'%numero,10,'fort',roux)
fin('Vues extraites de la scène autonome avec sa caméra animée. La cadence, les focales et le parcours d’origine sont conservés.')
ouverture(18,'CONTRÔLES ET LIMITES')
texte(c,36,626,'Pour reprendre le modèle',34,'titre')
for i,(titre,contenu) in enumerate([
('Les fichiers Blender','Terrasses.blend contient le secteur autonome. Mont-V33.blend reprend le montage du Mont complet avec sa bibliothèque de tournage. Ensemble.blend regroupe les compléments de cette version.'),
('La pente des murs','Les 199 anciens tronçons restent dans les scènes. Deux modificateurs masquent les faces remplacées et leurs pierres. Pour revenir à la V.32, désactiver les modificateurs et masquer la collection V33 en suivant LIRE.md.'),
('Ce qui reste à documenter','Deux prises de vue seraient utiles pour préciser les cours. Une vue en plongée depuis le chemin de ronde donnerait les limites au sol. Une vue en sens inverse depuis le palier montrerait les retours de murs et leurs chaperons.')]):
    y=555-i*165
    texte(c,36,y,titre,21,'titre')
    bloc(c,36,y-31,contenu,474,14,20)
boite(c,555,82,469,510,'#e4eadc')
texte(c,582,553,'Contrôle du Mont complet',22,'titre')
texte(c,582,529,'BLENDER   /   '+bilan['blender'],10,'fort',roux)
for i,(label,t) in enumerate([('Géométrie ajoutée',str(bilan['objets'])+' objets'),('Maillages',nb(bilan['faces'])+' faces'),('Images manquantes',str(len(bilan['absentes']))),('Points d’appui contrôlés',str(bilan['appuis']['mesures'])),('Montée  /  positions','216'),('Descente  /  positions','960'),('Trajets coupant les ajouts','0'),('Distance minimale en montée',('%.2f m'%bilan['vols']['Montée']['minimum_plafonne_5m']).replace('.',',')),('Distance en descente','au moins 5 m')]):
    y=490-31*i;texte(c,582,y,label,13);texte(c,995,y,t,13,'fort',encre,'d');ligne(c,582,y-9,995,y-9,'#c0cbba')
bloc(c,582,202,'Le contrôle porte sur le point de vue et les segments entre les images. La recherche est limitée à cinq mètres autour des ajouts. Les rendus Cycles de comparaison font 832 × 468 pixels et sont débruités.',402,13.5,18.5)
fin('Photos et mentions complètes dans Etudes/Reperes.csv. Les droits sur les images de référence restent ceux de leurs auteurs.')
c.save()
