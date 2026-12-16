"""Carnet 3D et crédits des photographies. Le plan est extrait séparément des maillages."""
from pathlib import Path
import csv,sys,os
from reportlab.pdfgen.canvas import Canvas
from reportlab.pdfbase.pdfmetrics import registerFont,stringWidth
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.lib.colors import HexColor as C
from reportlab.lib.utils import ImageReader
from PIL import Image
from reportlab.lib.utils import simpleSplit
R=Path(__file__).resolve().parents[1]
refs=Path(sys.argv[1]) if len(sys.argv)>1 else R/'Source';d=R/'Rendus'

fonts=Path(os.environ.get('NOTO','/usr/share/fonts/truetype/noto'))
for nom,f in [('s','Sans-Regular'),('b','Sans-Bold'),('r','Serif-Regular'),('i','Serif-Italic')]:
    registerFont(TTFont(nom,str(fonts/('Noto'+f+'.ttf'))))
W,H=1100,742
c=Canvas(str(R/'Carnet-Notre-Dame.pdf'),pagesize=(W,H),pageCompression=1)
c.setTitle('Notre-Dame-sous-Terre • Abbaye, Mont-Saint-Michel')
c.setAuthor('Mont-Saint-Michel 3D • Atelier de restitution')
papier='#F7F5EF';noir='#162C30';gris='#4C6061';or1='#925029';brun='#522C1E';ligne='#CCC8B9';blanc='#FEFCF8'
with (R/'References.csv').open(encoding='utf-8-sig') as f:catalogue={r['Repère']:r for r in csv.DictReader(f)}
def txt(x,y,t,s=13,font='s',couleur=noir,pos='g'):
    c.setFillColor(C(couleur));c.setFont(font,s)
    width=stringWidth(t,font,s)
    if pos=='c':x-=width*.5
    if pos=='d':x-=width
    assert x>=-1 and x+width<W+1,(t,x,width)
    c.drawString(x,H-y,t)
    return width
def rect(x,y,w,h,fill):
    c.setFillColor(C(fill));c.rect(x,H-y-h,w,h,fill=1,stroke=0)
def trait(x,y,X,Y,col=ligne,ep=.72):
    c.setStrokeColor(C(col));c.setLineWidth(ep);c.line(x,H-y,X,H-Y)
def texte(x,y,w,t,s=15,dy=23,font='s',couleur=gris):
    for line in simpleSplit(t,font,s,w):
        txt(x,y,line,s,font,couleur);y+=dy
    return y
def image(f,x,y,w,h,crop=False):
    iw,ih=Image.open(f).size
    a=(max if crop else min)(w/iw,h/ih)
    c.saveState()
    p=c.beginPath();p.rect(x,H-y-h,w,h);c.clipPath(p,fill=0,stroke=0)
    c.drawImage(str(f),x+(w-iw*a)*.5,H-y-h+(h-ih*a)*.5,iw*a,ih*a)
    c.restoreState()
def vue(k):
    f=d/('Vue-%02d.jpg'%k)
    return f
def photo(n):
    nom=catalogue['P%02d'%n]['Fichier']
    return (R/'Source'/nom) if n==18 else refs/'commons'/nom
def lien(url,x,y,w):
    c.linkURL(url,(x,H-y-3,x+w,H-y+14),relative=0,thickness=0)
def entete(n,titre,rub):
    rect(0,0,W,H,papier)
    txt(46,42,'MONT-SAINT-MICHEL     /     NOTRE-DAME-SOUS-TERRE',11,'b',or1)
    txt(1054,42,'%s     /     %02d'%(rub,n),11,'b',or1,'d')
    trait(46,57,1054,57)
    txt(44,106,titre,34,'r')
def pied(t):
    trait(46,688,1054,688)
    txt(46,714,t,11,'s',gris)
    txt(1054,714,'ABBAYE     /     SOUS LE PARVIS',10.5,'b',or1,'d')
    c.showPage()
def titre(x,y,t):txt(x,y,t,11.4,'b',or1)
def plan(n):return refs/'plans'/catalogue['D%02d'%n]['Fichier']
from urllib.parse import quote
def source(k,x,y,leg,size=11.4):
    r=catalogue[k]
    w=txt(x,y,leg,size,'b',or1)
    lien(quote(r['Notice'],safe=":/#?&%=+,()"),x,y,w)
def panneau(x,y,w,nom,commentaire):
    titre(x,y,nom)
    return texte(x,y+29,w,commentaire,14.6,22)
def cadre(f,x,y,w,h):
    rect(x,y,w,h,'#EAE6DD')
    image(f,x,y,w,h)
def signet(nom):
    c.bookmarkPage(nom);c.addOutlineEntry(nom,nom)
signet('Notre-Dame-sous-Terre')
rect(0,0,W,H,noir)
image(vue(2),0,0,W,522,True)
txt(45,565,'MONT-SAINT-MICHEL     /     LES INTÉRIEURS DE L’ABBAYE                                         17     /     ÉGLISE PRÉROMANE',12,'b','#D5B08B')
txt(44,635,'Notre-Dame-sous-Terre',54,'r',blanc)
txt(48,687,'Deux nefs, deux autels et un passage entre les piles',21,'i','#E9D2B6')
txt(1050,689,'BLENDER   4.5    /    CYCLES',11,'b',blanc,'d')
c.showPage()
signet('Le tracé des nefs')
entete(2,'Pourquoi la nef nord commence plus loin','IMPLANTATION')
cadre(plan(4),46,141,609,425)
source('D04',46,593,'D04     /     CEM, 2025     •     Wikipierremarc, Wikimedia Commons     •     CC BY-SA 4.0')
txt(46,619,'Plan des états de construction. Dessin reproduit en entier.',12,'s',gris)
txt(46,645,'Le nord est indiqué par la flèche du dessin. Le chevet se trouve à droite.',12,'s',gris)
panneau(690,155,361,'01     /     AU SEUIL','À l’ouest, un massif de maçonnerie empiète sur la nef nord et laisse un couloir latéral. Au sud, les bancs commencent dès que le berceau s’élève.')
panneau(690,326,361,'02     /     ENTRE LES DEUX NEFS','Deux arcades ouvrent le mur médian. Leurs portées dans Blender sont de 2,72 et 2,65 m. Un changement d’axe à droite de la pile permet de voir les deux sanctuaires.')
panneau(690,503,361,'03     /     ÉCHELLE','L’échelle graphique du plan donne environ 63 pixels par mètre. La profondeur intérieure du modèle atteint 18,54 m au sud. Les raccords irréguliers des murs ont été simplifiés.')
pied('Le fichier Plan-et-coupes.pdf donne les sections extraites de la maquette. Les hauteurs restent estimées.')
def face(n,nom,ref,cam,g,droite,comment,choix):
    signet(nom)
    entete(n,nom,'PHOTOGRAPHIE ET MAQUETTE')
    k='P%02d'%ref
    cadre(photo(ref),46,147,405,333)
    cadre(vue(cam),468,147,586,333)
    source(k,46,505,k+'     /     '+catalogue[k]['Auteur']+'     •     '+catalogue[k]['Licence'])
    titre(468,505,'BLENDER     /     VUE %02d'%cam)
    trait(46,524,1054,524)
    assert panneau(46,552,398,g,comment)<696
    assert panneau(468,552,565,droite,choix)<696
    pied('Points de vue voisins. Les focales, la position de l’observateur et l’exposition diffèrent. Cliquer sur le crédit pour voir la source.')
face(3,'Deux chapelles de part et d’autre de la pile',1,2,'CE QUE MONTRE LA PHOTO','TRADUCTION DANS LA SCÈNE',
     'Le panneau peint identifie le chœur nord, à gauche. Au fond de l’autre nef, une table plus claire se détache sur la pierre. La pile empêche de voir tout le chevet d’un seul regard.',
     'Les autels sont décalés dans la profondeur. Les quatre niches basses, deux par chapelle, reçoivent la lumière près de leur seuil. Le parement est plus régulier et moins taché que sur la photographie.')
face(4,'Sous les arcs de brique',13,1,'LES DEUX TRAVÉES','LE DÉPART DES ARCS',
     'La lumière éclaire la partie haute du mur médian. La deuxième ouverture laisse entrevoir la nef voisine. Au-dessus du sanctuaire, une petite porte en bois donne sur la tribune.',
     'Les briques rayonnent sur les faces et se poursuivent sous les arcs. Le bandeau de pierre marque leur départ. Le bord de la tribune cache encore une partie de la porte, davantage que sur la photographie.')
face(5,'La roche au fond du sanctuaire sud',12,4,'DU PLUS MASSIF AU PLUS FIN','RELIEF ET MATÉRIAUX',
     'À l’arrière, une fracture se prolonge presque d’un bord à l’autre du rocher. Au premier plan, les fines pierres du support contrastent avec la dalle sombre et le mortier clair.',
     'Les cassures sont modelées en volume. Le détail P23 a servi à remplacer les assises uniformes par des lits minces gris-bleu. Le dessin des fissures approche la photographie. Leur profondeur et la nature pétrographique des pierres restent hypothétiques.')
face(6,'Le panneau du chœur nord',18,6,'UNE LUMIÈRE DE CHAQUE CÔTÉ','UNE IMAGE INTÉGRÉE AU FICHIER',
     'Le panneau vertical est pris entre la courbe du petit berceau et la dalle de l’autel. Des pierres plus grandes que celles du socle sud en portent la table.',
     'Le motif provient de la photographie P18 d’AlSepPhoenix. Les coordonnées UV isolent la zone peinte. La source complète est intégrée à Blender, avec sa lumière d’origine. La définition limite les gros plans. Aucune partie manquante du motif n’a été redessinée.')
face(7,'Une baie étroite au revers du massif ouest',2,8,'UN ACCÈS DÉCENTRÉ','LE VERRE ET LES SOURCES DE LUMIÈRE',
     'Une ouverture claire, haute et étroite, se situe à gauche du passage. La voûte du couloir descend plus bas que celle de la nef. Les assises de pierre se lisent dans la pénombre.',
     'La fente occidentale et les quatre jours latéraux ont un verre dépoli sans émission. Les lampes restent invisibles à la caméra, dans les reflets et à travers le verre. La baie du modèle est moins jaune que sur la photo. L’éclairage intérieur est une proposition de mise en scène.')
signet('Avant la restauration')
entete(8,'Ce que les archives permettent de vérifier','DOCUMENTS HISTORIQUES')
cadre(plan(2),46,142,260,389)
cadre(plan(3),322,142,260,389)
source('D02',46,558,'D02     /     Fig. 269    •    Coupe')
source('D03',322,558,'D03     /     Fig. 270    •    Plan')
texte(46,594,532,'Paul Gout, Le Mont-Saint-Michel, tome II, 1910. Les deux documents montrent un état antérieur aux restaurations visibles sur les photographies récentes.',14.3,21)
panneau(623,152,429,'SOUS L’ABBATIALE','La figure 16 de Corroyer situe l’église basse dans l’ensemble des bâtiments. La coupe de Gout aide à lire les volumes superposés. Le plan CEM sert au tracé des murs dans Blender.')
source('D01',623,296,'D01     /     Édouard Corroyer, 1877    •    Fig. 16')
trait(623,317,1054,317)
panneau(623,348,429,'LES CLICHÉS D’EMMANUEL-LOUIS MAS','Les onze notices AP59P02286 à AP59P02296 montrent l’église avant restauration. Elles aident à distinguer les maçonneries anciennes du mobilier et des éclairages actuels. Les liens ci-dessous ouvrent quatre exemples.')
for i,(j,txtpop) in enumerate([(87,'Nef sud vers l’est'),(89,'Double pile entre les nefs'),(94,'Arcade du côté nord'),(96,'Partie ouest')]):
    k='AP59P022'+str(j);source(k,623,522+33*i,k+'     /     '+txtpop,12.2)
pied('POP Mémoire, ministère de la Culture. Les notices sont citées et liées. Les clichés du fonds ne sont pas reproduits ici.')
signet('Trois mouvements')
entete(9,'Le passage devant la pile','SCÈNE 17     /     15 SECONDES')
for i,(num,leg) in enumerate([(72,'Approche de la nef sud'),(150,'Départ face au chœur nord'),(192,'Passage devant la pile'),(232,'Découverte du chœur sud'),(300,'Approche du rocher'),(360,'Fin du mouvement')]):
    x=46+340*(i%3);y=148+(i//3)*193
    cadre(d/('Parcours-%03d.jpg'%num),x,y,328,137.35)
    titre(x,y+25+137,'F%03d     /     '%num+leg)
trait(46,533,1054,533)
panneau(46,559,465,'LA CAMÉRA','Le premier plan dure six secondes. Le second, quatre. La pile s’interpose entre les deux autels au milieu du mouvement. La caméra termine par une approche de cinq secondes vers la roche.')
panneau(569,559,478,'LES CONTRÔLES','Les trois caméras sont animées à 24 images par seconde. Les distances au décor ont été testées sur les 360 positions. Les six images ci-dessus proviennent du master rouvert dans Blender.')
pied('Les six photogrammes illustrent les mouvements enregistrés. Le film complet reste à calculer et à vérifier en lecture continue.')
signet('Limites et sources')
entete(10,'Repères pour ouvrir et vérifier la scène','ÉTAT DU MODÈLE')
panneau(46,161,474,'DEUX FICHIERS BLENDER','Dans le master, ouvrir « 17 • Notre-Dame-sous-Terre • Vues » ou « 17 • Notre-Dame-sous-Terre • 15 s ». Le petit fichier de l’église contient les mêmes deux scènes. La caméra ND 02 donne la vue des deux chœurs.')
panneau(46,341,474,'MODÈLE ET VISITE','Le décor partage ses 37 maillages avec les quatre scènes générales. Les 34 sources du studio restent dans les deux scènes de l’église. L’escalier de liaison avec les salles voisines n’est pas construit.')
panneau(46,508,474,'LIMITES DE LA RESTITUTION','La cote du sol dans le master, les voûtes, les couleurs et la profondeur des baies restent à confronter à un relevé sur site. L’inscription au sol et les fragments peints exposés dans la salle n’ont pas été reconstitués.')
panneau(563,161,491,'LECTURE DES SOURCES','Les 38 notices de References.csv donnent la provenance des 23 photos, des 4 dessins et des 11 clichés POP. Certaines images portent sur des objets laissés hors modèle. Les identifiants du carnet renvoient au même inventaire.')
panneau(563,341,491,'CITATIONS ET RÉEMPLOI','AlSepPhoenix, photos P01, P12, P13 et P18. Le panneau peint utilise P18 par projection UV. GoginkLobabi, photo P02. CEM et Wikipierremarc, plan D04. Les photographies et le plan conservent leurs licences respectives.')
for j,(abr,lic) in enumerate([('P01, P12, P13 et P18     /     CC BY 4.0','by'),('P02 et D04     /     CC BY-SA 4.0','by-sa')]):
    l2=txt(563,521+j*28,abr,12.4,'b',or1)
    lien('https://creativecommons.org/licenses/'+lic+'/4.0/deed.fr',563,521+j*28,l2)
texte(563,597,490,'Projet Mont-Saint-Michel 3D, bdubois-builds. Les crédits de la maquette et les conditions de réutilisation se trouvent dans le dossier de l’atelier.',13.7,20)
pied('Contrôles techniques détaillés dans Controle-eglise.txt et Controle-master.txt. La restitution est interprétative.')
c.save()
