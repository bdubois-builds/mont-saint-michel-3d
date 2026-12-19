"""Carnet de restitution du levant. Lancer depuis le dossier de l’étude, après les rendus et mesures."""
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
c=canvas.Canvas('Mont-V56.pdf',pagesize=(W,H),pageCompression=1)
c.setTitle('Mont-Saint-Michel · Les arcatures du levant')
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
    txt(34,32,'MONT-SAINT-MICHEL     /     FAÇADE EST',9.2,'B',base)
    txt(838,32,'V56     /     '+fam,9.2,'B',base,'right')
    trait(34,46,838,46,base,.5)
    if s:txt(34,91,s,33,'S',encre)
    if k:txt(838,89,k,10,'B',marq,'right')
    trait(34,561,838,561,base,.5)
    txt(34,582,'Atelier de restitution    /    Les arcatures du levant',9,'R',base)
    txt(838,582,f'{page:02d}',10,'B',marq,'right')
def titre(x,y,s):
    txt(x,y,s,10,'B',ocre)
def mesure(x,y,n,k):
    txt(x,y,n,25,'S',cuivre);txt(x,y+19,k,9,'B',ocre)
def paire(nom,titre_pg,loc,question,suite):
    ouvrir(titre_pg,loc)
    for j,(ver,leg) in enumerate([('V55','Modèle de départ'),('V56','Nouvelle géométrie')]):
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
s=lire('coutures');test=lire('levant');r=lire('peau')
assert len(points)==3721 and len(points[points[:,4]==6])==3547 and nv==13691
assert len(t['objets'])==40 and q['baies']['V56']==[48]*17
def dec(x):return format(100*x,'.2f').replace('.',',')
def delta(k):return ' → '.join(dec(k[v]['mediane_m'])+' cm'for v in ['V55','V56'])
ouvrir(fam='CARNET DE RESTITUTION',fond=encre)
img('Grand-Logis',291,67,547,465)
txt(34,111,'LOGIS DE L’ABBAYE',10,'B',dore)
for j,ligne in enumerate(['Les arcatures','du levant']):txt(33,177+47*j,ligne,42,'S',papier)
para(35,288,'De la baie ronde de la salle des Gardes au faîte des deux toits, une lecture de la façade depuis l’est.',215,13.1,20,pale)
txt(35,461,'ÉTUDE 56',10,'B',dore)
txt(35,502,'Mont-Saint-Michel',21,'I',papier)
duo('Les volumes du front est','DC-Est','DC-Angle','DE FACE   /   COUPE DU RELEVÉ','DU NORD-EST   /   VUE PLONGEANTE','Quatre hautes fenêtres rythment huit travées.','Drones-Center pour le CMN, 2022, CC BY 4.0. Les projections du relevé recalé montrent le retrait de la tour à gauche et le biais du mur à droite. Le noir correspond aux parties hors de la sélection.')
ouvrir('Les ouvrages ajoutés','AXONOMÉTRIES')
img('Axo-Levant',34,116,391,301)
img('Axo-Toits',449,116,389,301)
for x,color,nom in [(34,'#d7c197','Maçonnerie'),(230,'#ebd8b8','Pierre de taille'),(447,'#769c9f','Couverture et rives'),(678,'#35565d','Baies et métal')]:
    rect(x,436,13,13,color);txt(x+19,447,nom,10,'B')
para(34,483,"Les couleurs servent à distinguer les ouvrages. Les 40 objets ajoutés regroupent "+nombre(nv)+" volumes fermés. Les éléments voisins sont masqués sur cette planche. La vue de droite permet de suivre le chéneau entre le pavillon et la croupe.",788,11.6,17)
paire('Arcatures','Les huit travées','ÉLÉVATION','Les grandes fenêtres occupent une travée sur deux.','Les fûts, les chapiteaux et les arcs se détachent du fond. Les jours sous les fenêtres sont moins nombreux que les arcatures. La petite grille au pied de la tour est décalée vers la gauche.')
paire('Fenetres','Le verre au fond du tableau','FENÊTRES','Le décalage du vitrage rend l’épaisseur du mur lisible.','La traverse divise chaque grande fenêtre en deux parties. Les profils des barlotières, la taille des losanges et la teinte gris-vert du verre restent interprétés. Les vues intérieures aident à lire l’organisation des baies.')
paire('Gardes','Le mur de la salle des Gardes','SOUBASSEMENT','Les contreforts montent de part et d’autre du jour rond.','Le volume avancé est masqué dans la zone reprise. Le soubassement rejoint la façade haute par une pente de pierre. Le raccord aux tableaux existants est réglé localement à partir d’une clé de forme.')
paire('Oculus','Un cercle dans les assises','DÉTAIL','Des voussoirs rayonnants entourent la croix de métal.','Les moulures sont des volumes distincts. Le relevé donne le diamètre et le retrait apparent du jour. La serrurerie et le nombre de joints restent des choix de restitution. La visite intérieure antérieure est à contrôler séparément.')
paire('Retour','L’angle du pavillon','RACCORD','Une travée en retrait apparaît derrière le contrefort.','Le retour latéral de pierre ferme la joue jusque sous le toit voisin. Le petit palier bas recouvre la jonction avec la maçonnerie ancienne. La disposition des petites baies repose sur une zone moins dense du relevé.')
paire('Croupe','La rencontre des versants','COMBLE','Trois pans d’ardoise partagent leurs arêtiers.','La découpe irrégulière entre le pan de la maquette et la couverture du relevé disparaît. Les rangs décalés sont coupés suivant les diagonales. Une bande de raccord rejoint la partie conservée à l’arrière.')
paire('Cheminee','La souche du versant nord','RETOUR','La cheminée doit rester dégagée au bord des ardoises.','Le toit a été ajusté avec la souche et le petit pavillon voisin après un premier essai incomplet. Les niveaux des bandeaux sont approchés. La section du conduit et son fonctionnement intérieur ne sont pas établis.')
duo('Vue au-dessus des deux toits','DC-Comble','V56-Couverture','DÉCOUPE DU RELEVÉ   /   CMN 2022','COUVERTURE V56   /   CYCLES','Suivre les arêtiers et les murs de rive.','La projection du relevé Drones-Center, CC BY 4.0, et la perspective Blender n’ont pas le même point de vue. Comparer les silhouettes. Les hauteurs sont contrôlées séparément sur la page suivante.')
ouvrir('La surface exposée du toit','CONTRÔLE VERTICAL')
titre(34,129,'ÉCART ABSOLU MÉDIAN   /   CENTIMÈTRES')
for j,(k,l) in enumerate([('Croupe','Croupe'),('Sud','Versant sud'),('Nord','Versant nord'),('Ensemble','Ensemble')]):
    y=172+j*66
    txt(34,y,l,12,'B',encre)
    txt(34,y+19,nombre(r[k]['V56']['points'])+' points',10,'R',gris)
    for i,v in enumerate(['V55','V56']):
        u=r[k][v]['mediane_m']
        txt(199,y+19*i,v,10,'B',gris)
        rect(238,y-10+19*i,u*1390,11,[ocre,cuivre][i])
        txt(249+u*1390,y+19*i,dec(u),10,'B',[ocre,cuivre][i])
trait(34,421,838,421)
para(34,449,'Les tirs verticaux mesurent la première surface rencontrée depuis le ciel, en retrait des cheminées et des arêtiers. Sur '+nombre(r['points'])+' échos retenus, '+nombre(r['commun'])+' sont mesurables dans les deux versions. Sept tirs manquent la V55 et tous atteignent la V56.',792)
para(34,510,'Les échos IGN ont aussi servi à régler les pentes. Le résultat mesure la cohérence du calage sur ce secteur. Il ne donne pas la précision absolue du modèle.',792)
ouvrir('Le contrôle LiDAR par ouvrage','DISTANCE 3D')
for x,h in zip([38,255,356,497,632,748],['Ouvrage','Échos','V55 méd.','V56 méd.','V56 P90','> 50 cm']):
    txt(x,140,h,11,'B',cuivre)
for j,k in enumerate(('Salle','Arcatures','Corniche','Croupe','Tour','Ensemble')):
    g=q['batiment'][k];y=177+j*38
    if j%2:rect(34,y-22,804,34,'#e5ece7')
    for x,h in zip([38,255,356,497,632,748],[k,nombre(g['V56']['points']),dec(g['V55']['mediane_m']),dec(g['V56']['mediane_m']),dec(g['V56']['p90_m']),str(g['V55']['plus_50cm'])+' → '+str(g['V56']['plus_50cm'])]):
        txt(x,y,h,11.5,'B' if j==5 else 'R')
txt(34,411,'Distances en centimètres, classe 6 de l’IGN. P90 désigne le 90ᵉ centile.',11,'R',cuivre)
para(34,451,'Distance au triangle le plus proche, y compris les sous-faces. La toiture représente 2 957 des 3 547 échos. Pour les ardoises, le test extérieur de la page précédente est plus représentatif.',785)
para(34,507,'Les 174 échos non classés sont comptés à part. Leur écart médian passe de '+delta(q['non_classes']['Ensemble']).replace(' → ',' à ')+'. Les secteurs sont identiques avant et après.',790)
ouvrir('Les raccords et les ouvertures','PREMIER CONTACT')
for j,k in enumerate(['Salle','Travées','Corniche','Tour','Toit','Total']):
    x=34+410*(j%2);y=119+83*(j//2)
    rect(x,y,391,74,'#e4ebe5')
    txt(x+14,y+23,k.upper()+'    /    '+nombre(s['V56'][k]['rayons'])+' TIRS',10,'B',ocre)
    txt(x+14,y+55,str(s['V55'][k]['manques'])+' → '+str(s['V56'][k]['manques'])+' sans contact',20,'S')
titre(34,400,'DIX-SEPT ZONES DE CONTRÔLE')
para(34,432,'Les quatre croisées sont contrôlées au-dessus et au-dessous de la traverse. Les 816 visées rencontrent un matériau attendu au bon retrait. En bordure arrière du toit, 201 sondes atteignent la partie conservée, au-delà de la coupe.',792,11.6,17)
para(34,500,'Un tir sans contact signale un jour possible. Ces grilles au pas de 5,2 cm ne détectent pas toutes les fissures plus fines ni les surfaces cachées.',792,11.6,17)
ouvrir('La pierre et l’ombre','LOGIS   /   COURTINE')
couleurs=lire('teintes')
for i,(im,nom,k)in enumerate([('V56-Logis','RENDU DE JOUR','Jour'),('Analyse-Couleur','COULEUR DIFFUSE','Couleur'),('Analyse-Relief','MATIÈRE UNIFORME','Relief')]):
    x=34+271*i
    titre(x,125,nom)
    xx,yy,ww,hh=img(im,x,141,262,210)
    for u in (742,838):
        for z in (465,558,677):
            for couleur,ep in [(encre,1.5),(papier,.65)]:
                c.setLineWidth(ep);c.setStrokeColor(HexColor(couleur))
                c.rect(xx+ww*u/1040,H-yy-hh*(z+40)/832,ww*64/1040,hh*40/832,stroke=1,fill=0)
    v=couleurs[k]['mediane']
    def signe(b):return format(b,'+.1f').replace('.',',').replace('-','−')
    txt(x,377,'ΔL*   '+signe(v[0])+'       Δa*   '+signe(v[1])+'       Δb*   '+signe(v[2]),10.2,'B',cuivre)
trait(34,398,838,398)
para(34,426,'À chaque hauteur, on soustrait la valeur de la courtine à celle du mur des logis. Les chiffres sont les médianes de trois écarts en CIELAB sur les images affichées. Un ΔL* négatif indique un mur plus sombre et un Δb* négatif un mur moins jaune.',792,11.4,16)
para(34,498,'Le raccord reste visible dans la couleur diffuse, puis s’estompe sous la matière mate commune. La teinte des matériaux explique donc une partie du contraste. Les autres faces du Mont restent à contrôler séparément.',792,11.4,16)

ouvrir('Un essai de teinte sur les logis','VARIANTE')
for j,(im,leg) in enumerate([('V56-Logis','V56   /   PIERRE DU FILM'),('Accord-Logis','ESSAI   /   GRANIT ET MORTIER')]):
    x=34+408*j
    txt(x,122,leg,10,'B',cuivre)
    img(im,x,133,396,317)
def ecart_median(k):
    return format(np.median(abs(np.array(couleurs[k]['ecarts_Lab'])[:,0])),'.1f').replace('.',',')
txt(34,483,'Écart absolu médian de clarté   /   '+ecart_median('Jour')+' → '+ecart_median('Accord')+' points L*',20,'I')
para(34,508,'Sur les trois paires, le contraste de clarté se réduit. Il reste marqué au niveau médian du mur, avec 7,3 points L* d’écart. Quatre angles sont comparables dans Comparer.html. Le modèle et le film conservent la teinte de gauche.',790,11.3,16)
ouvrir('Les deux mouvements du survol','24 IMAGES PAR SECONDE')
for i,(p,l) in enumerate([('Survol','00 – 03 s    /    La descente'),('Survol2','03 – 06 s    /    Le long des fenêtres')]):
    x=34+408*i
    img(p,x,114,396,226)
    txt(x,369,l,11,'B',cuivre)
para(34,411,'Le premier plan descend de la corniche vers l’oculus. Le second suit les fenêtres à hauteur de traverse. Le film utilise l’extrait autonome et huit objets voisins de la scène complète. Les choix de soleil et de ciel servent à lire les reliefs.',792,11.6,17)
para(34,496,'Les deux visites du fichier Blender suivent des trajectoires plus lentes de quinze secondes. La caméra de la scène complète conserve ses 2 304 positions antérieures.',792,11.6,17)
films='https://raw.githubusercontent.com/bdubois-builds/mont-saint-michel-3d/etude/arcatures-v56/Films/Archives/V56/'
lien(34,542,'Le survol du levant   /   6 s',films+'Drone-V56.mp4')
lien(442,542,'Les trois survols   /   18 s',films+'Trois-survols.mp4')
ouvrir('Sources et fichiers de travail','ATELIER')
img('Grand-Arcatures',34,121,382,285)
base='https://github.com/bdubois-builds/mont-saint-michel-3d/blob/etude/arcatures-v56/Films/Archives/V56/'
lien(34,444,'Drones-Center et CMN, 2022 · CC BY 4.0','https://sketchfab.com/3d-models/le-mont-saint-michel-1ee28153b0954635999a2c897c0fad59')
lien(34,478,'IGN · LiDAR HD · 25LHDEE',base+'Droits/IGN.md')
lien(34,512,'Photographies et attributions',base+'Droits/Levant.md')
titre(454,147,'COMPARER')
para(454,182,'Décompresser Mont-V56-Atelier.zip. Ouvrir Survol.html pour revoir les trois secteurs ou Comparer.html pour les dix-huit vues avant et après du levant. Les données figurent dans le dossier Mesures.',369,11.4,17)
lien(454,280,'Notice de l’atelier',base+'Atelier/NOTICE.md')
para(454,319,'Levant-V56.blend contient les pièces nouvelles et un contexte local. Pour retrouver le Mont entier avec sa bibliothèque, lancer le script telecharger.py dans un dossier de travail.',369)
para(454,447,'Les éléments interprétés restent modifiables. Les conditions des travaux en cours et les crédits des sources figurent dans le dossier Droits et dans DROITS.md.',369)
assert page==18,page
c.save()
