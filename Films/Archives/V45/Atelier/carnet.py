"""Carnet A3 paysage. Les images Cycles et les figures doivent déjà être calculées."""
from pathlib import Path
from reportlab.pdfgen import canvas
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.pdfbase import pdfmetrics as fm
from reportlab.lib.colors import HexColor
from reportlab.lib.pagesizes import A3,landscape
from PIL import Image
import json,csv,os
D=Path(__file__).resolve().parents[1]
I=D/'Images'
b=json.loads((D/'Mesures/bilan.json').read_text())
assert b['L21-stable']['V45']['n']==133
W,H=landscape(A3)
c=canvas.Canvas(str(D/'Mont-V45.pdf'),pagesize=(W,H),pageCompression=1)
c.setTitle('Du Châtelet à la Merveille · Mesures et restitution')
c.setAuthor('Mont-Saint-Michel 3D · Atelier de restitution')
for k,m in [('n','open-sans/OpenSans-Regular'),('b','open-sans/OpenSans-Semibold'),('s','liberation/LiberationSerif-Regular'),('i','liberation/LiberationSerif-Italic')]:
    fm.registerFont(TTFont(k,os.environ.get('POLICES','/usr/share/fonts/truetype')+'/'+m+'.ttf'))
ink='#123c39';sub='#415e59';red='#a44829';grey='#b4c3b9';paper='#faf9f5';pale='#e9efea'
def rect(x,y,w,h,t):
    c.setFillColor(HexColor(t));c.rect(x,H-y-h,w,h,fill=1,stroke=0)
def ln(x,y,X,Y,t=grey,ep=.9):
    c.setStrokeColor(HexColor(t));c.setLineWidth(ep);c.line(x,H-y,X,H-Y)
def txt(x,y,text,font='n',size=15,color=ink,align='left'):
    c.setFillColor(HexColor(color));c.setFont(font,size)
    a=fm.stringWidth(text,font,size);X=x-({'right':a,'center':a*.5}.get(align,0))
    assert 0<=X and X+a<W and 0<y<H,(text,X,X+a,y)
    c.drawString(X,H-y,text)
def para(x,y,w,text,size=15,lh=22,color=sub,font='n'):
    line=''
    for word in text.split():
        trial=(line+' '+word).lstrip()
        if fm.stringWidth(trial,font,size)>w:
            txt(x,y,line,font,size,color);y+=lh;line=word
        else:line=trial
    if line:txt(x,y,line,font,size,color)
    return y
def photo(n,x,y,w,h,fit='cover',dx=.5,dy=.5):
    f=I/n
    with Image.open(f)as im:X,Y=im.size
    scale=(max if fit=='cover' else min)(w/X,h/Y)
    c.saveState();p=c.beginPath();p.rect(x,H-y-h,w,h);c.clipPath(p,stroke=0)
    c.drawImage(str(f),x+(w-X*scale)*dx,H-y-h+(h-Y*scale)*(1-dy),X*scale,Y*scale)
    c.restoreState()
def page(i,theme,title,legend):
    rect(0,0,W,H,paper)
    txt(50,40,'M O N T - S A I N T - M I C H E L     /     A T E L I E R   3 D','b',11,sub)
    txt(W-50,40,'V45     /     '+theme.upper(),'b',12,red,'right')
    ln(50,55,W-50,55)
    txt(50,110,title,'s',43)
    txt(51,140,legend,'n',16,sub)
    ln(50,781,W-50,781)
    txt(50,809,'Le Châtelet     /     La Merveille      •      © IGN, LiDAR HD 0367-6847, 4 mars 2026, édition du 20 novembre 2026','n',11.5,sub)
    txt(W-50,809,'V45      /      0'+str(i)+'    —    08','b',12,ink,'right')
def rep(x,y,note):
    txt(x,y,note,'b',12,red)
def note(x,y,label,t,w=327):
    txt(x,y,label,'s',25)
    end=para(x,y+30,w,t,14.4,20.8)
    assert end<773,(label,end)
def paire(n,leg1,leg2):
    for x,label,name,leg in [(50,'V44',n+'-avant.jpg',leg1),(606,'V45',n+'-apres.jpg',leg2)]:
        photo(name,x,173,533,320,'contain')
        txt(x,523,label,'b',14,red)
        para(x+52,523,475,leg,14.5,20)
    ln(50,589,W-50,589)
def fin():c.showPage()
page(1,'Restitution extérieure','Du Châtelet à la Merveille','Mont-Saint-Michel    /    La façade sur la barbacane, le chemin de ronde et le degré en fond de cour')
photo('Matiere-Parvis.jpg',50,169,745,447,'contain')
rep(823,190,'LA COUR RETROUVÉE')
txt(820,256,'14,13 m','s',61)
txt(822,289,'d’écart en V44','n',18,sub)
ln(823,317,1140,317)
txt(820,388,'4 cm','s',61,red)
txt(822,421,'après restitution','n',18,sub)
para(823,470,310,'Écart vertical médian absolu entre le modèle et 40 premiers retours classés bâtiment dans les six cellules du secteur L42. Les mêmes points servent au calage et au contrôle.',14.3,21)
ln(50,641,W-50,641)
txt(51,680,'À gauche, la tourelle du Châtelet. À droite, la tour polygonale de la Merveille.','s',26)
para(51,715,1060,'Entre les deux, un seul contrefort monte jusqu’au parapet. La maquette précédente fermait le vide derrière ce mur. Le relief reprend désormais les deux niveaux du relevé IGN. Vue Cycles des matériaux de la scène rouverte, sous une lumière de contrôle.',15,22)
fin()

page(2,'Indices photographiques','Lire le mur depuis la barbacane','Les vues de face et de biais permettent de distinguer un contrefort unique et deux rangées inégales de jours.')
for x,i in [(50,28),(422,20),(794,17)]:
    rect(x,171,345,397,pale);photo('Reference-'+str(i)+'.jpg',x,171,345,397,'contain')
for x,t in [(50,'028    /    PAREMENT'),(422,'020    /    JONCTION SUD'),(794,'017    /    PIED DE TOUR')]:rep(x,596,t)
para(50,630,335,'On distingue la traverse horizontale, les ouvertures rectangulaires et la saillie du parapet au-dessus des retraits.',14.6,21)
para(422,630,335,'Le cordon de la tourelle se prolonge sur le mur. Les tableaux de pierre portent les ombres des embrasures.',14.6,21)
para(794,630,335,'La base talutée empiète sur le retour du mur. La tour appartient à la géométrie conservée.',14.6,21)
ln(50,718,W-50,718)
txt(51,750,'Vues 028 et 020 © Hyppolyte de Saint-Rambert    •    Vue 017 © Jordiferrer    /    Wikimedia Commons, CC BY-SA 4.0. Sources et liens dans Droits/Tourelles.md.','n',12,sub)
fin()

page(3,'Comparaison des volumes','Une cour en contrebas du chemin de ronde','Vues verticales depuis la même caméra. Le nord se trouve à droite. La barbacane est au bas de l’image.')
paire('Aplomb','Un massif culminant à 75,34 m remplit la cour entre les deux tours. Les deux contreforts dépassent côté barbacane.','Le dégagement révèle le dallage et la montée du degré. La rive du chemin de ronde suit le mur de la barbacane.')
note(50,630,'Cour intérieure','Le nuage dessine un sol proche de 61,20 m. Les 77 retours de la zone centrale donnent un écart vertical médian absolu de 3,4 cm.')
note(419,630,'Chemin de ronde','Le passage supérieur rejoint la tourelle du Châtelet vers 71,34 m. Le chaperon intérieur monte de près de 42 cm vers la cour.')
note(786,630,'Nouveau raccord','Les deux anciens contreforts ont laissé place à un seul ouvrage centré. Le degré latéral suit la pente mesurée. Ses 19 marches sont une hypothèse.',355)
fin()

page(4,'Matières et lumière','De la pierre de taille au couronnement','Les assises reprennent le matériau des tourelles. Les joints, l’épaisseur des grilles et le détail des pierres sont interprétés.')
for x,n in [(50,'Assises'),(606,'Ronde')]:photo('Matiere-'+n+'.jpg',x,176,533,320,'contain')
rep(50,528,'PIÉDROITS, APPUIS ET TRAVERSE')
rep(606,528,'REDAN, MERLONS ET CHAPERON')
para(50,560,519,'Les baies s’enfoncent dans le mur. En lumière rasante, les tableaux, les linteaux et la traverse présentent des ombres distinctes. Les fonds et les barreaux sont en retrait.',15,22)
para(606,560,525,'Les merlons suivent la saillie du contrefort et la pente des couvertines ramène le regard vers la cour intérieure. Le passage rejoint le dallage du Châtelet sans relever la terrasse.',15,22)
ln(50,659,W-50,659)
txt(51,694,'Une lumière commune pour examiner les raccords','s',25)
para(51,727,1071,'Les vues utilisent les matériaux de la maquette, un soleil et un ciel communs dans une scène de contrôle séparée. La caméra, l’animation et l’éclairage du fichier maître restent en place. Les comparaisons de volumes utilisent une palette neutre.',14.5,20)
fin()

page(5,'Coupes et altitudes','Deux coupes à travers la maquette','Les traits suivent la surface supérieure. Les points orange incluent aussi les échos de façade dans une bande de 31 cm.')
photo('Profils.png',44,174,763,411,'contain')
rep(829,197,'A   /   LES SIX CELLULES L42')
para(829,230,298,'Le plateau de la V44 masquait le fond de cour. Parmi les 40 points bâtis des six cellules, 34 viennent de la bande 21 et six de la bande 22. Tous sont à moins de 20 cm en hauteur après correction.',14.6,21.3)
rep(829,403,'B   /   LE CONTREFORT')
para(829,433,297,'La coupe traverse le degré, le dallage inférieur et le mur de défense. Une verticale peut toucher le parapet plusieurs mètres au-dessus d’un retour de façade. La page suivante mesure aussi l’écart en trois dimensions.',14.6,21.3)
ln(50,606,W-50,606)
note(50,645,'Bande 21','Sur les 34 retours du secteur L42, l’écart vertical médian absolu tombe à 4,1 cm.')
note(419,645,'Bande 22','La médiane est de 2,4 cm sur six retours. Cet échantillon est plus réduit.')
note(786,645,'Explorer les profils','Dans Coupes.html, déplacer la coupe du sud au nord et isoler l’une des deux bandes. Le pas de lecture est de 2,5 cm.',353)
fin()
page(6,'Contrôle métrique','La distance au mur, point par point','1 472 premiers retours de la même emprise, dont 684 sur la bande 21 et 788 sur la bande 22. Le nord est en haut.')
photo('Ecarts.png',43,164,694,423,'contain')
for x,col,label in [(58,'#235551','< 5 cm'),(179,'#5d9a83','5 à 20 cm'),(315,'#efd591','20 à 50 cm'),(457,'#dd8244','50 à 100 cm'),(615,'#983f27','≥ 1 m')]:
    rect(x,590,12,12,col);txt(x+19,601,label,'n',12,sub)
txt(771,208,'Distance 3D médiane','s',25)
txt(768,263,'22,5 → 4,1 cm','s',42,red)
para(772,301,363,'Les cartes mesurent la distance du point IGN au triangle le plus proche. La part des écarts inférieurs à 20 cm passe de 46,6 à 90,1 %. Sur cette emprise, aucun écart 3D ne dépasse un mètre en V45.',14,20)
ln(771,411,1140,411)
txt(771,448,'Perpendiculaire à la façade','s',24)
para(772,481,359,'Pour 294 retours, la médiane absolue sur la normale passe de 57,1 à 6,8 cm. Le dixième le moins bien ajusté dépasse encore 62,6 cm. La base de la tour concentre les plus gros écarts.',14,20)
ln(50,632,W-50,632)
para(51,668,1080,'Les trois mesures répondent à des questions différentes. La verticale mesure bien les sols. La normale contrôle le premier relief touché en arrivant de la cour. La distance 3D trouve le triangle le plus proche, parfois sur un élément voisin.',15,21)
para(51,730,1081,'Le nuage ayant servi à la restitution, ces valeurs décrivent un ajustement local. Elles ne constituent pas une certification indépendante de la précision du Mont.',14,20,sub,'i')
fin()

page(7,'Étude du socle','Élargir le talus sans recouvrir les marches','Étude isolée dans Etude-Socle.blend. Le socle bleu est une variante de travail. Le master conserve le pied de tour initial.')
photo('Socle.jpg',50,174,639,383,'contain')
photo('Reference-44.jpg',706,174,245,383,'contain')
photo('Reference-22.jpg',962,174,178,383,'contain')
rep(50,586,'C   /   PROFIL DÉGAGÉ AU DROIT DES MARCHES')
txt(707,584,'044  /  Carlos Menendez San Juan','n',11.5,sub)
txt(707,600,'CC BY-SA 2.0','n',11.5,sub)
txt(964,584,'022  /  MARELBU','n',11.5,sub)
txt(964,600,'CC BY 3.0','n',11.5,sub)
note(50,640,'Le volume initial','Sur 144 échos devant le pied de tour, la distance médiane au seul socle atteint 50,3 cm. Le talus s’élargit vers la cour.')
note(420,640,'Le cône libre','Élargir le pied sans dégager le bord des marches recouvre 486 positions sur 11 020 et quatre des 84 sondes de la V43.')
note(787,640,'La variante ajustée','Les 11 020 positions restent libres et la médiane au socle tombe à 6,6 cm. Le revers et la jonction au fût demandent encore un contrôle avant intégration.',350)
fin()

page(8,'Vérifications et limites','Ce qui reste à identifier dans la cour basse','Deux groupes d’échos à environ 54,4 m se détachent au-dessus du pavage de la barbacane, plus bas que la cour du logis.')
photo('Cour.png',47,172,592,402,'contain')
txt(673,199,'Deux groupes, une fonction inconnue','s',25)
para(674,234,453,'Les deux bandes relèvent 73 points à l’ouest et 83 à l’est. Un espace de 1,22 m sépare les extrémités mesurées. Les photographies consultées ne permettent pas de déterminer ce qui portait ces surfaces le jour du vol.',14.4,20.8)
para(674,353,452,'Le fichier Releve.html contient le nuage de cette cour en 3D. Une vue récente prise du palier, orientée vers le bas de la barbacane, permettrait de situer les supports éventuels.',14.4,20.8)
ln(674,455,1133,455)
txt(674,490,'Vérifications du master V45','s',24)
para(674,522,450,'6 695 objets, dont 13 ajouts. Les 2 304 positions de caméra sont conservées. Les 20 925 points du seuil et les 2 177 sondes du parcours public gardent les mêmes hauteurs.',14.4,20.8)
ln(50,612,W-50,612)
note(50,652,'Raccords','17 837 positions vérifiées entre cour, degré et chemin de ronde. Le sol est contrôlé sous le débord de toiture à 40 endroits.')
note(418,652,'Doubles murs','Sur 40 014 traversées, les 334 contacts avec l’ancien objet appartiennent au pied de tour conservé. Aucun triangle neuf identique à 0,1 mm.')
note(785,652,'Portée','Les vues sont des études locales. Le relevé brut demeure visible à l’ouest du degré. La V45 ne restitue pas les intérieurs du logis.',355)
fin()
c.save()

