"""Créer le carnet avec les rendus et deux originaux Commons de la PR 29."""
from pathlib import Path
import sys, json
from reportlab.pdfgen.canvas import Canvas
from reportlab.pdfbase import pdfmetrics as fm
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.lib.colors import HexColor
from reportlab.lib.pagesizes import A4,landscape
from reportlab.lib.utils import simpleSplit

for k,name in [('Sans','open-sans/OpenSans-Regular'),('Demi','open-sans/OpenSans-Semibold'),
               ('Serif','liberation/LiberationSerif-Regular'),('It','liberation/LiberationSerif-Italic')]:
    font=Path('/usr/share/fonts/truetype/'+name+'.ttf')
    if not font.exists():font=Path(str(font).replace('Semibold','SemiBold'))
    fm.registerFont(TTFont(k,str(font)))
W,H=landscape(A4)
papier='#F8F6F0'
ink='#182C30'
taupe='#445758'
bronze='#8B471D'
line='#BEC9C6'
teal='#14636B'
d=Path(__file__).resolve().parents[1]
img=d/'Images'
p=Path(sys.argv[1])
res=d/'Terrasse-du-chevet.pdf'
c=Canvas(str(res),pagesize=(W,H),pageCompression=1)
c.setTitle('Mont-Saint-Michel   /   La terrasse du chevet')
c.setAuthor('Mont-Saint-Michel 3D — La Traversée')
repo='https://github.com/bdubois-builds/mont-saint-michel-3d'
hub=repo+'/blob/d99c490b429821cf0342a816ca2bac8f0517cf5d/Traverse/References/par-zone/'
arcs=hub+'abbaye/exterieur/chevet-arcs-boutants/'
gout='https://archive.org/details/lemontsaintmiche02gout/page/658/mode/1up'
pop='https://pop.culture.gouv.fr/notice/memoire/'
lien39=repo+'/blob/d77c53d043230d47081f20319b0ea671098ce8a6/Traverse/Revision/Abbaye360/arcs_boutants.md'
lic='https://creativecommons.org/licenses/by-sa/3.0/igo/deed.fr'
L=35
G=18
w=(W-2*L-G)/2
R=L+w+G
def texte(x,y,t,font='Sans',size=10,color=ink):
    c.setFillColor(HexColor(color))
    c.setFont(font,size)
    c.drawString(x,y,t)
    return fm.stringWidth(t,font,size)
def trait(x,y,X,Y,col=line,ep=.6):
    c.setStrokeColor(HexColor(col))
    c.setLineWidth(ep)
    c.line(x,y,X,Y)
def bloc(x,y,t,largeur=w,font='Sans',size=10.5,inter=15,couleur=taupe):
    for v in simpleSplit(t,font,size,largeur):
        texte(x,y,v,font,size,couleur)
        y-=inter
    return y
def lien(x,y,t,url,size=9.1):
    n=texte(x,y,t,'Demi',size,teal)
    trait(x,y-2,x+n,y-2,teal,.42)
    c.linkURL(url,(x,y-5,x+n,y+size+2),relative=0,thickness=0)
    return n
def debut(n,section,titre,sous):
    c.setFillColor(HexColor(papier))
    c.rect(0,0,W,H,fill=1,stroke=0)
    c.bookmarkPage('p'+str(n))
    c.addOutlineEntry(titre,'p'+str(n))
    texte(L,H-30,'MONT-SAINT-MICHEL     /     L’ABBATIALE','Demi',8.9,teal)
    texte(R,H-30,section,'Demi',8.9,bronze)
    texte(W-65,H-30,f'0{n} / 04','Demi',8.9,ink)
    trait(L,H-41,W-L,H-41)
    texte(L,H-82,titre,'Serif',34)
    texte(L,H-104,sous,'Sans',11,taupe)
    trait(L,38,W-L,38)
    texte(L,21,'LA TRAVERSÉE     /     ÉTUDE DE RESTITUTION     •     EXTRAIT DE LA V39','Demi',8.1,taupe)
    lien(W-204,21,'Références GitHub   /   PR nº 29',repo+'/pull/29',8.5)
def photo(f,x,titre,ratio,label):
    texte(x,461,label,'Demi',9.3,bronze)
    texte(x+69,461,titre,'Demi',10.2)
    y=450-w*ratio
    c.drawImage(str(f),x,y,width=w,height=w*ratio,preserveAspectRatio=True,anchor='c')
    return y
def vues(k,a,b,ratio):
    photo(img/(k+'-V39.jpg'),L,a,ratio,'V39')
    return photo(img/(k+'-Etude.jpg'),R,b,ratio,'ÉTUDE')
debut(1,'01    /    LA COUVERTURE','La terrasse du chevet',
      'Au-dessus des chapelles et du déambulatoire, deux finitions comparées depuis le même point de vue.')
vues('Terrasse','Zinc à joints debout','Surface minérale mate',9/16)
texte(L,211,'Ce que dit le texte','Serif',20)
texte(R,211,'Ce que propose le modèle','Serif',20)
bloc(L,188,'« La couverture des chapelles et du déambulatoire a donc été faite en ciment »',w-7,'It',14.1,18,ink)
bloc(L,138,'Paul Gout décrit les travaux de son époque. Le fac-similé situe ce passage à la page 658. La note du projet renvoie par erreur à la page 698.',w-4)
bloc(R,188,'La surface suit les dix appuis sans le rythme des joints en zinc. La pente de la V39 et les percements sont conservés. Le grain, la teinte et les petits raccords arrondis restent des hypothèses.',w-5)
bloc(R,122,'Les archives appuient cette lecture. Une vue récente du pied des arcs aiderait à confirmer la finition visible aujourd’hui.',w-4)
lien(L,64,'Paul Gout  /  Le Mont-Saint-Michel, tome II, p. 658',gout)
lien(R,64,'Noël Le Boyer  /  Arcs-boutants et galerie, AP43LE00243',pop+'AP43LE00243')
c.showPage()
debut(2,'02    /    LE GARDE-CORPS','Trois panneaux entre quatre pinacles',
      'Vue depuis la terrasse, dans l’axe du chevet. De gauche à droite, les pinacles R08, R07, R06 et R05.')
y=vues('Galerie','Motifs en X','Branches courbes et redents',.8)
bloc(L,y-20,'Sur la photographie de Guibert, les tiges montent depuis la lisse basse et se partagent en branches. De petites pointes de pierre recoupent les ouvertures.',w-3,'Sans',10.2,14.3)
bloc(R,y-20,'Six motifs sont repris sur les trois panneaux visibles. Les hauteurs, la main courante et les autres panneaux sont conservés. La profondeur des profils reste estimée.',w-3,'Sans',10.2,14.3)
lien(L,60,'Guibert  /  POP Mémoire, APTCF18109A',pop+'APTCF18109A')
lien(R,60,'Guibert  /  POP Mémoire, APTCF18109B',pop+'APTCF18109B')
c.showPage()
debut(3,'03    /    LES PHOTOGRAPHIES','Où la pierre prend la lumière',
      'Deux des vues ajoutées avec les pinacles dans la PR nº 29. Ces prises de vue datent du 6 mai 2005.')
for x,ident,num,titre,comment in [
    (L,'01e5f7f15d','108190','Fleurons et crochets','Les lichens jaune ocre se regroupent sur les saillies. Pour la prochaine passe, comparer ces zones aux faces verticales et au dessous des crochets.'),
    (R,'7eac66a689','108200','Pied des arcs et baies','Le granite autour des baies reste lisible à l’ombre. Vérifier séparément les joints, les coulures et les retours de pierre autour du verre.')]:
    y=photo(p/('cc4_'+ident+'.jpg'),x,titre,.75,num)
    bloc(x,y-18,comment,w-3,'Sans',10.1,14)
    lien(x,96,'Francesco Bandarin  /  Mont-Saint-Michel and its Bay-'+num,
         'https://commons.wikimedia.org/wiki/File:Mont-Saint-Michel_and_its_Bay-'+num+'.jpg',8.7)
    a=lien(x,77,'CC BY-SA 3.0 IGO',lic,8.5)
    texte(x+a+10,77,'Photographie reproduite intégralement.','Sans',8.5,taupe)
    lien(x,56,'Ouvrir le fichier de la PR nº 29',arcs+'commons/pinacles/cc4_'+ident+'.jpg',8.6)
c.showPage()
debut(4,'04    /    LE RELEVÉ LASER','Le sol se situe vers 90,60 m',
      'Contrôle de la couverture du chevet avec le LiDAR HD de l’IGN. Altitudes en mètres NGF, nord en haut du plan.')
plan=json.loads((d/'Mesures/Plan.json').read_text())
chiffres=json.loads((d/'Mesures/Niveaux.json').read_text())
assert chiffres['couverture']['n']==2292 and chiffres['est']['n']==29
assert len(plan['points_bas'])==1348 and len(plan['points_est'])==29
def xy(pt):
    return L+8+9.73*pt[0],266+9.73*pt[1]
path=c.beginPath()
for contour in plan['rives']:
    path.moveTo(*xy(contour[0]))
    for v in contour[1:]:path.lineTo(*xy(v))
    path.close()
c.setLineWidth(.82)
c.setStrokeColor(HexColor('#6B8B87'))
c.setFillColor(HexColor('#DFE9E6'))
c.drawPath(path,stroke=1,fill=1,fillMode=0)
c.saveState()
c.setDash(3,3)
c.setStrokeColor(HexColor('#B88458'))
c.rect(*xy((22,-10)),14*9.73,28*9.73,stroke=1,fill=0)
c.restoreState()
for key,color,ray in [('points_bas',teal,1.02),('points_est',bronze,2.7)]:
    c.setFillColor(HexColor(color))
    c.setStrokeColor(HexColor(papier))
    c.setLineWidth(.42)
    for coord in plan[key]:c.circle(*xy(coord),ray,stroke=int(ray>1.1),fill=1)
texte(L+60,288,'CHŒUR','Demi',9.6,ink)
texte(L+60,272,'de l’abbatiale','It',11,taupe)
texte(L+14,441,'N','Demi',10)
trait(L+18,433,L+18,409,ink,1.1)
trait(L+18,433,L+14,425,ink,1.1)
trait(L+18,433,L+22,425,ink,1.1)
trait(L+15,135,L+15+9.73*5,135,ink,1.6)
for x in [L+15,L+15+9.73*5]:trait(x,131,x,139,ink,.9)
texte(L+74,132,'5 m','Demi',8.6)
for y,k,t in [(103,teal,'90,54 à 90,64 m   /   emprise intérieure de la couverture'),
              (85,bronze,'96,04 à 96,14 m   /   secteur est délimité en pointillé')]:
    c.setFillColor(HexColor(k))
    c.circle(L+9,y+3,3,stroke=0,fill=1)
    texte(L+22,y,t,'Demi',9.1,k)
texte(R,442,'Un niveau continu au pied des arcs','Serif',20)
bloc(R,416,'Sur la couverture, à plus de 40 cm des bords et des appuis, on compte 2 292 premiers retours entre 88 et 98 m. La médiane est de 90,59 m. La surface figurée dans Blender varie de 90,58 à 90,62 m.',w-5)
bloc(R,338,'Dans cette même emprise, 1 348 points se situent entre 90,54 et 90,64 m. Seuls 10 se trouvent entre 96,04 et 96,14 m.',w-6)
texte(R,277,'À quoi correspondent les points hauts ?','Serif',19.5)
bloc(R,253,'En élargissant la recherche au secteur est, on retrouve 29 points dans la tranche haute. Pour 18 d’entre eux, la surface la plus proche est un petit pinacle, toujours à moins de 17 cm. Pour 9 autres, il s’agit d’un arc-boutant.',w-8)
bloc(R,162,'La proximité ne prouve pas la cible de chaque écho. La répartition des points justifie toutefois de conserver le sol et les sommets à leurs niveaux actuels.',w-8)
lien(L,54,'© IGN  /  LiDAR HD, 4 mars 2026, édition du 20 novembre 2026',
     'https://www.data.gouv.fr/datasets/nuages-de-points-lidar-hd',8.7)
lien(R,54,'Licence Ouverte 2.0','https://www.etalab.gouv.fr/licence-ouverte-open-licence/',8.7)
lien(R+121,54,'Note des pinacles',arcs+'pinacles/PINACLES.md',8.7)
lien(R+227,54,'Calage de la dalle',lien39,8.7)
c.showPage()
c.save()
print(res)
