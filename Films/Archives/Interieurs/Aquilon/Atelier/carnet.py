"""Carnet PDF de comparaison, à partir des rendus Cycles et des sources référencées."""
import csv,sys,json,os
from pathlib import Path
from reportlab.pdfgen.canvas import Canvas
from reportlab.pdfbase.pdfmetrics import registerFont,stringWidth
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.lib.colors import HexColor as C
from reportlab.lib.utils import ImageReader,simpleSplit
from PIL import Image
R=Path(__file__).resolve().parents[1]
with (R/'References.csv').open(encoding='utf-8-sig') as f:catalogue={r['Repère']:r for r in csv.DictReader(f)}
refs=Path(sys.argv[1])
d=R/'Rendus'
fonts=Path(os.environ.get('NOTO','/usr/share/fonts/truetype/noto'))
for nom,f in [('s','Sans-Regular'),('b','Sans-Bold'),('r','Serif-Regular'),('i','Serif-Italic')]:registerFont(TTFont(nom,str(fonts/('Noto'+f+'.ttf'))))
W,H=1116,776
c=Canvas(str(R/'Carnet-Aquilon.pdf'),pagesize=(W,H),pageCompression=1)
c.setTitle('L’Aquilon • Plans, restitution et liaisons des salles • Mont-Saint-Michel')
c.setAuthor('Mont-Saint-Michel 3D • Atelier de restitution')
paper='#F8F6F0';vert='#183739';teinte='#536767';or1='#994D28';raye='#CCC8B9';blanc='#FFFDF8'
def txt(x,y,t,s=13,font='s',color=vert):
    assert x+stringWidth(t,font,s)<W-17,(x,t)
    c.setFillColor(C(color));c.setFont(font,s);c.drawString(x,H-y,t)
def para(x,y,w,t,s=13,dy=20,color=teinte):
    for v in simpleSplit(t,'s',s,w):txt(x,y,v,s,'s',color);y+=dy
    return y
def ligne(x,y,u,v,z=raye,a=.8):
    c.setStrokeColor(C(z));c.setLineWidth(a);c.line(x,H-y,u,H-v)
def titre(nom,num,sous):
    c.setFillColor(C(paper));c.rect(0,0,W,H,fill=1,stroke=0)
    txt(44,36,'MONT-SAINT-MICHEL     /     L’ABBAYE     /     SALLE DE L’AQUILON',11,'b',or1)
    txt(933,36,'RESTITUTION     /     0'+str(num),11,'b',or1)
    ligne(44,52,W-44,52);txt(43,98,nom,31,'r')
    if sous:txt(45,127,sous,13,'s',teinte)
def fin(lib):
    ligne(44,726,W-44,726)
    txt(44,750,lib,11,'s',teinte);txt(944,750,'BLENDER    /    4.5 LTS',10,'b',or1);c.showPage()
def lien(x,y,w,h,url):
    c.linkURL(url,(x,H-y-h,x+w,H-y),relative=0,thickness=0)
def pic(f,x,y,w,h,fit='cover',dx=.5,dy=.5):
    if type(f)==int:f=d/('Vue-%02d.jpg'%f)
    if isinstance(f,str):f=d/(f+'.jpg')
    with Image.open(f) as im:iw,ih=im.size
    k=(max if fit=='cover' else min)(w/iw,h/ih)
    c.saveState();p=c.beginPath();p.rect(x,H-y-h,w,h);c.clipPath(p,stroke=0)
    c.drawImage(str(f),x+dx*(w-iw*k),H-y-ih*k-(h-ih*k)*dy,width=iw*k,height=ih*k)
    c.restoreState()
def ref(id):
    r=catalogue[id]
    return next(f for f in [refs/(id+'.jpg'),refs/r['Chemin'],refs/Path(r['Chemin']).name] if f.exists())
def note(x,y,w,t,leg):
    txt(x,y,t,16,'r',vert);return para(x,y+26,w,leg,12.5,18)
def cadre(n,i,x,y,w,h):
    pic(f'Passage-{n}-{i:03d}',x,y,w,h)
titre('L’Aquilon, sous le promenoir',1,'Une salle à deux nefs, un escalier traversant et une première liaison vers la galerie basse.')
pic(1,44,151,688,430)
txt(44,604,'Depuis le repos de l’escalier, vers la porte occidentale. Vue 01.',12,'i',teinte)
txt(756,170,'DANS LE FICHIER BLENDER',11,'b',or1)
y=para(756,204,306,'La caméra quitte le promenoir, descend entre les joues de pierre et débouche dans la nef sud. Elle passe sous les doubleaux, puis franchit le cintre de la porte basse.',14,21)
for a,b,v in [('32 s','trajet continu à 24 images/s',341),('36','hauteurs entre les deux salles',408),('6,36 m','dénivelé retenu pour la maquette',475)]:
    ligne(756,v-30,1069,v-30)
    txt(756,v,a,18,'r',or1);txt(756,v+21,b,12.5,'s',teinte)
ligne(43,633,W-44,633)
para(44,660,994,'Le modèle privilégie l’état visible sur les photographies récentes. Les plans de Gout renseignent les états historiques. Le tronçon de galerie 7 est proposé pour étudier la circulation. Ses extrémités marquent la limite de la restitution.',14,22)
fin('Module autonome Aquilon-et-Promenoir.blend   /   Scènes 18, vues fixes et traversée')
titre('Le point de vue de l’escalier',2,'La photo et le rendu sont rapprochés selon les travées visibles. Le cadrage et la focale restent estimés.')
pic(ref('P17'),44,150,507,337,'contain');pic(1,565,150,507,337)
txt(44,510,'Photographie   /   AlSepPhoenix, Salle Aquilon (05), CC BY 4.0',12,'b',or1)
lien(44,150,507,370,catalogue['P17']['Notice'])
txt(565,510,'Blender   /   Depuis le repos de la volée basse',12,'b',or1)
note(44,552,316,'Trois appuis libres','Les colonnes monolithes, les bases carrées et les corbeilles à volutes suivent la figure 54 de Corroyer. Le détail de la sculpture est interprété.')
note(396,552,317,'Lumière au nord','Des baies profondes, une allège reprise et les bancs occupent le côté nord. Le verre et les fers sont distincts. Les lumières de visite restent hors des reflets.')
note(748,552,317,'Différences visibles','Le dallage et les maçonneries sont plus réguliers que sur la photo. La teinte du granit, le mobilier et les traces d’humidité restent des propositions visuelles.')
txt(44,697,'La photographie est reproduite ici sans retouche. Cliquer dessus pour consulter son auteur et sa notice.',11,'s',teinte)
lien(44,680,684,25,'https://creativecommons.org/licenses/by/4.0/')
fin('Comparaisons complémentaires   /   P29, P30, P31 et P32   /   POP Mémoire AP07R06514, AP07R06516 et AP07R06521')
titre('Distinguer les époques',3,'Les états du XIᵉ et du XIIᵉ siècle permettent de situer les pièces. Ils précèdent l’escalier photographié par Neurdein.')
pic(ref('D25'),44,147,266,397,'contain');lien(44,147,266,397,catalogue['D25']['Notice'])
pic(3,328,147,462,293);pic(ref('C31'),808,147,264,397,'contain');lien(808,147,264,397,catalogue['C31']['Notice'])
txt(328,464,'La montée vers le promenoir   /   Vue 03',12,'b',or1)
para(328,490,447,'La rampe monte à gauche. Les volées de 13, 9 et 14 hauteurs rejoignent la trémie du modèle du promenoir. Les deux repos absorbent les différences de pente.',12,18)
txt(48,564,'Gout, t. II, p. 627, fig. 433',12,'b',or1);txt(815,564,'Corroyer, 1877, fig. 31',12,'b',or1)
ligne(44,584,W-44,584)
note(44,614,318,'Les salles 5 et 5′','Les planches XV et XVIII placent l’Aquilon au niveau bas. La planche XVI situe le promenoir au-dessus, le long du même axe.')
note(394,614,318,'La galerie 7','La planche XV donne un départ de marches à l’ouest. Le bâti évolue entre les planches XV et XVIII. La galerie n’est restituée qu’en partie.')
note(744,614,322,'L’autre Aumônerie','La figure 292 montre la salle plus tardive de la Merveille. Ses six supports ne sont pas reportés dans l’Aquilon.')
fin('Livres et gravures du domaine public   /   Gout, tome II, plans XV, XVI et XVIII   /   Corroyer, figures 31 et 54')
titre('La descente en neuf images',4,'Scène 18   /   Extraits du même mouvement de caméra. Les poses sont indiquées à 24 images par seconde.')
for j,(k,t) in enumerate([(25,'Dans le promenoir'),(95,'La trémie'),(164,'La grille rabattue'),(224,'Le palier intermédiaire'),(289,'Le débouché haut'),(361,'À hauteur des chapiteaux'),(466,'Dans la nef sud'),(562,'Les marches du seuil bas'),(744,'Le retour de la galerie 7')]):
    u=44+j%3*346;v=147+j//3*191
    cadre(18,k,u,v,334,155);txt(u,v+175,f'{k:03d}',11,'b',or1);txt(u+41,v+175,t,12,'s',teinte)
fin('Les limites de la galerie sont fermées. Les sondes de passage suivent la caméra sur trois axes espacés de 29,6 cm.')
titre('Trois passages praticables dans le master',5,'L’itinéraire de chaque scène est continu. Pour passer d’un secteur à un autre, sélectionner une autre scène.')
for j,(n,lib,ks,description) in enumerate([(19,'Du Cellier à l’Aumônerie    /    9 s',[5,97,205],'Le tableau ouvert remplace les vantaux dans la version de visite. Les studios du Cellier et de l’Aumônerie restent disponibles.'),
(20,'De Saint-Étienne à la Roue    /    10 s',[5,121,234],'Le portillon pivote sur le côté. La caméra monte sept marches et traverse le passage en biais, sous une voûte reprise au droit des joints.')]):
    v=159+j*230;txt(44,v,'0'+str(n) if n<10 else str(n),13,'b',or1);txt(88,v,lib,16,'r')
    for i,k in enumerate(ks):cadre(n,k,44+i*346,v+13,335,139)
    para(44,v+176,1024,description,12.5,17)
ligne(44,585,W-44,585)
txt(44,615,'Prochain raccord à documenter',18,'r',or1)
para(44,641,1009,'L’escalier nord-sud sous la terrasse ouest permettrait de relier le secteur de Saint-Étienne au promenoir. Il faut repérer les deux paliers avant de tracer les volées. Les passages vers les Chevaliers et le Cellier restent ensuite à compléter. Le petit jour w vers Notre-Dame-sous-Terre reste une ouverture de lumière.',13.25,20)
fin('Voir l’onglet Passages de l’inventaire et les points de raccord en coordonnées locales dans Passages.json.')
c.save()

