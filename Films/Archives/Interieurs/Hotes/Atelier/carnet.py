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
refs=R/'Sources'
d=R/'Rendus'
fonts=Path(os.environ.get('NOTO','/usr/share/fonts/truetype/noto'))
for nom,f in [('s','Sans-Regular'),('b','Sans-Bold'),('r','Serif-Regular'),('i','Serif-Italic')]:registerFont(TTFont(nom,str(fonts/('Noto'+f+'.ttf'))))
W,H=1116,776
c=Canvas(str(R/'Carnet-Hotes.pdf'),pagesize=(W,H),pageCompression=1)
c.setTitle('Des Hôtes à l’Aumônerie • Mont-Saint-Michel')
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
    txt(44,36,'MONT-SAINT-MICHEL     /     L’ABBAYE     /     LA MERVEILLE',11,'b',or1)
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
import points as P
def photo(n,x,y,w,h):
    fic=P.image(n)
    pic(fic,x,y,w,h)
def cle(n,x,y):
    txt(x,y,'IMAGE  '+str(n)+'     /     '+P.temps(n),10,'b',or1)
def album(num,nom,sous,grande,petites,t1,texte,leg):
    titre(nom,num,sous)
    photo(grande,44,151,664,373.5)
    cle(grande,44,553);txt(44,588,t1,21,'r')
    para(44,619,641,texte,13.5,20)
    for j,n in enumerate(petites):
        x=735;y=151+285*j
        photo(n,x,y,337,189.56)
        cle(n,x,y+210)
        para(x,y+232,335,leg[j],12,16)
    fin('Le compteur indique les minutes, les secondes et le numéro d’image dans la seconde à 24 images par seconde.')
def couverture():
    c.setFillColor(C(paper));c.rect(0,0,W,H,fill=1,stroke=0)
    txt(44,36,'MONT-SAINT-MICHEL     /     L’ABBAYE     /     LA MERVEILLE',11,'b',or1)
    txt(943,36,'SCÈNE     /     25',11,'b',or1)
    photo(303,44,59,1028,458)
    txt(41,583,'Des Hôtes à l’Aumônerie',46,'r')
    para(45,627,706,'Entre la lumière des hautes verrières et la pénombre du bas-chœur, quatorze marches relient les deux salles. La caméra traverse le palier, suit le passage oblique et rejoint le déambulatoire des Gros Piliers.',15,23)
    ligne(818,559,818,689)
    txt(846,579,'VISITE COMPLÈTE',11,'b',or1)
    txt(846,628,'5 min 54 s',31,'r')
    txt(846,662,'340,15 m dans la maquette',13,'s',teinte)
    fin('Carnet de restitution   /   Le passage des Hôtes   /   Vues calculées dans Blender avec Cycles')
def pastille(x,y,n,r=10):
    c.setStrokeColor(C(paper));c.setLineWidth(1.5);c.setFillColor(C(or1));c.circle(x,H-y,r,stroke=1,fill=1)
    txt(x-stringWidth(str(n),'b',r)*.5,y+r*.344,str(n),r,'b',blanc)
def carte(k,x,y,w,h,notes=(),barre=True):
    a,b,u,v=P.limites(k);e=min(w/(u-a),h/(v-b))
    def point(X,Y,*reste):return x+w/2+e*(X-(u+a)*.5),H-(y+h/2)+e*(Y-(v+b)*.5)
    pl=P.plans[k]
    chemin=c.beginPath()
    for pol in pl['section']:
        chemin.moveTo(*point(*pol[0]))
        for q in pol[1:]:chemin.lineTo(*point(*q))
        chemin.close()
    c.setFillColor(C('#47605b'));c.setStrokeColor(C('#47605b'));c.setLineWidth(.53)
    c.drawPath(chemin,stroke=1,fill=1,fillMode=0)
    chemin=c.beginPath();chemin.moveTo(*point(*P.camera[pl['debut']-1]))
    for q in P.camera[pl['debut']-1:pl['fin']:4]:chemin.lineTo(*point(*q))
    chemin.lineTo(*point(*P.camera[pl['fin']-1]))
    c.setLineCap(1);c.setLineJoin(1)
    for couleur,largeur in [(paper,5.3 if h>300 else 3.7),(or1,2.7 if h>300 else 1.85)]:
        c.setStrokeColor(C(couleur));c.setLineWidth(largeur);c.drawPath(chemin)
    for j,n in enumerate(notes,1):
        nx,ny=point(*P.camera[n-1]);pastille(nx,H-ny,j)
    if barre:
        u=x+w-10*e;v=y+h+19
        ligne(u,v,u+10*e,v,vert,1.2)
        for i in range(3):ligne(u+5*i*e,v,u+5*i*e,v-6,vert,1.2)
        txt(u-39,v+3,'10 m',10,'b',teinte)
def plan():
    titre('De la salle des Hôtes au bas-chœur',2,'Coupe des maillages à hauteur variable. La ligne ocre suit les 74,10 m ajoutés à la visite.')
    notes=[1,303,547,727,1068,1218,1585]
    carte(0,44,165,467,508,notes)
    ligne(549,156,549,691)
    for j,(n,t,d) in enumerate(zip(notes,['Les lancettes','Le double vaisseau','Les deux foyers','Le degré ouest','La galerie en biais','Les Gros Piliers','La reprise'],
                ['La visite commence à l’est, devant les baies du midi.',
                 'Le regard franchit la file de colonnes et revient vers les verrières du nord.',
                 'La masse des cheminées signale le mur ouest. Trois portes donnent sur les premières marches.',
                 'La volée proche des foyers rejoint le palier commun à 2,44 m au-dessus du dallage.',
                 'Deux arcs marquent le changement d’axe entre la Merveille et le chevet.',
                 'La chapelle latérale éclaire le passage derrière les piles du chœur.',
                 'La caméra rejoint la pose initiale de la scène 24, à 1 min 06 s.'])):
        y=175+j*76;pastille(587,y-4,j+1)
        txt(611,y,t,16,'r');txt(968,y,P.temps(n),11,'b',or1)
        para(611,y+23,435,d,12,16)
    fin('Le plan est exprimé dans le repère des Chevaliers. Les niveaux suivent les sols du modèle.')
def archives():
    titre('Deux lectures de l’accès nord',3,'Sur les deux extraits, la salle des Hôtes est en haut. Le chœur se reconnaît à l’arc de cercle des piles.')
    for x,cle,nom,a,b,rec in [(44,'C16','Édouard Corroyer  /  1877','K désigne ici la salle des Hôtes.','Les deux vaisseaux longent le côté nord du chevet. Le passage rejoint l’église basse par la petite travée au pied du chœur.',(.271,.654)),
                          (570,'G392','Paul Gout  /  1910','Les escaliers sont au sud de la salle 18.','Les marches en regard des foyers et le retour vers la galerie précisent la distribution. Le dessin ne fixe pas le nombre actuel des hauteurs.',(.239,.544))]:
        f=R/catalogue[cle]['Extrait']
        pic(f,x,154,501,366,'contain')
        txt(x,553,nom,18,'r');txt(x,581,a,12,'b',or1)
        para(x,604,477,b,12.4,18)
        txt(x,692,'OUVRIR LE VOLUME',10,'b',or1)
        lien(x,676,154,24,catalogue[cle]['Notice'])
    fin('Extraits du domaine public. Corroyer, figure 16. Gout, tome II, plan après restauration au niveau du promenoir.')
def photos():
    titre('Les trois portes du mur sud',4,'Deux vues documentaires ont permis de reprendre les battants, les joues des marches et le refend.')
    pic(refs/'H031.jpg',44,151,503,335)
    pic(R/'Comparaison-H031.jpg',569,151,503,335)
    txt(44,512,'H031   /   PHOTOGRAPHIE',11,'b',or1)
    txt(569,512,'SCÈNE 25   /   VUE DE CONTRÔLE',11,'b',or1)
    pic(refs/'H017.jpg',44,536,240,160)
    txt(304,559,'L’angle de la volée',17,'r')
    para(304,585,236,'H017 montre le retour du mur entre les deux premières volées et la porte du côté des foyers, vue de biais.',12.25,17)
    txt(569,559,'Ce que le modèle restitue',17,'r')
    para(569,585,481,'La volée de gauche tourne hors de vue. Sa destination reste à confirmer. Le cadrage est ajusté sur 18 points avec un écart médian de 17,4 pixels sur 800. À droite, un fût apparaît au premier plan dans le rendu. Sa position et le point de vue restent à recaler.',12.55,18.2)
    for x,k,w,h,y in [(44,'H031',503,335,151),(44,'H017',240,160,536)]:lien(x,y,w,h,catalogue[k]['Notice'])
    lien(44,730,556,30,catalogue['H031']['Licence'])
    fin('H031 et H017  /  Jorge Láscar, Wikimedia Commons, CC BY 2.0. Cliquer sur une photographie pour ouvrir sa notice.')
def suite():
    titre('Du chevet à l’Aumônerie',8,'Les plans suivent les étages de la maquette. Le passage d’un plan au suivant conserve la position de la caméra.')
    for k,num,temps,note in [(1,1585,'01:06','Gros Piliers, Saint-Martin, Roue'),
            (2,3409,'02:22','Saint-Étienne, grand degré, promenoir'),
            (3,5291,'03:40','Galerie, Chevaliers, départ de la vis'),
            (4,6798,'04:43','Vis, Cellier, Aumônerie')]:
        x=44+523*((k-1)%2);y=152+273*((k-1)//2)
        ligne(x,y,x+503,y,raye)
        txt(x,y+26,temps,13,'b',or1);txt(x+66,y+26,note,15,'r')
        carte(k,x+12,y+44,475,191,barre=False)
    fin('Échelles propres à chaque vue. Les deux dernières cartes séparent les niveaux reliés par l’escalier en vis.')
def profil():
    titre('Les dénivelés du parcours',9,'L’altitude de l’objectif permet de suivre les montées et les descentes sur toute la durée de la prise.')
    x0,x1=97,1056
    def x(n):return x0+(x1-x0)*(n-1)/8495
    def y(h):return 360-13.6*(h-62)
    for h in (62,65,68,71,74):
        Y=y(h);txt(47,Y+4,str(h)+' m',11,'b',teinte);ligne(x0,Y,x1,Y)
    for n,t in [(1,'0:00'),(1585,'1:06'),(3409,'2:22'),(5291,'3:40'),(6798,'4:43'),(8496,'5:54')]:
        X=x(n);ligne(X,183,X,362)
        txt(X-12,385,t,11,'b',vert)
    for j,m in enumerate(P.plans):
        a=m['debut'];b=m['fin']
        z=or1 if j%2==0 else '#17685D'
        txt(x(a)+8,168,P.groupes[j],11,'b',z)
        tr=c.beginPath();tr.moveTo(x(a),H-y(70.35+P.camera[a-1][2]))
        for n in range(a+1,b+1,2):tr.lineTo(x(n),H-y(70.35+P.camera[n-1][2]))
        c.setStrokeColor(C(z));c.setLineWidth(2.3);c.drawPath(tr,stroke=1)
    ligne(44,406,W-44,406)
    for x0a,t,s in [(44,'8 496','poses à 24 images par seconde'),(414,'2,23 m','de hauteur libre sur la partie ajoutée'),(780,'2,04 m','de hauteur libre sur tout le trajet')]:
        txt(x0a,456,t,25,'r');txt(x0a,479,s,12,'b',or1)
    txt(44,538,'Contrôles de passage',18,'r')
    para(44,568,476,'Le sol et le plafond sont sondés sur l’axe et à 26,2 cm de part et d’autre. Sur la nouvelle portion, seize rayons à quatre hauteurs vérifient aussi les côtés. Le point le plus proche est à 29,7 cm de l’axe, au droit d’une pile. Ce contrôle numérique ne constitue pas un relevé sur place.',12.8,18.6)
    txt(567,538,'Lecture dans Blender',18,'r')
    para(567,568,482,'Ouvrir Visite-des-Hotes.blend et lancer la lecture en vue caméra. Les repères permettent de rejoindre le degré et le bas-chœur. Le fichier Parcours.html réunit 21 vues de cette scène et 49 vues d’archives aux mêmes poses. La durée de 5 min 54 s correspond à la caméra animée.',12.8,18.6)
    fin('Mont-Saint-Michel 3D   /   La Traversée   /   Rendus de la maquette sous CC BY 4.0   /   Registre joint dans References.csv')
def creer():
    couverture();plan();archives();photos()
    album(5,'Du verre au granit','Le premier mouvement suit la lumière du côté sud avant de franchir la file des colonnes.',
        1,[399,547],'La couleur des lancettes',
        'Les deux paires de baies du midi ont chacune leur verre. La transmission du matériau et la lumière vue de face sont réglées séparément. Le réseau de plomb se détache sur les lancettes. Le verre émeraude teinte légèrement le sol sous les fenêtres.',
        ['Le regard suit les nervures de la travée avant de rejoindre les baies du nord.','Les deux cheminées marquent le mur ouest. Les trois départs de marches se trouvent à gauche.'])
    album(6,'Au seuil des trois volées','Un dernier déplacement latéral isole la porte la plus proche des foyers.',
        641,[814,944],'Une montée de 2,44 m',
        'Les quatorze marches du modèle mènent au palier commun. La main courante accompagne la pente. Les veilleuses sont intégrées au parement. Le seuil des Gros Piliers se trouve un centimètre plus haut que le palier dans l’assemblage.',
        ['Les marches avancent devant l’ouverture dans le mur sud.', 'Le jour tombe depuis l’escalier en retour. Le passage voûté s’ouvre face à la caméra.'])
    album(7,'Entre les deux doubleaux','Deux arcs déjà présents dans le modèle donnent les directions du nouveau berceau.',
        1068,[1138,1218],'Une voûte qui change d’axe',
        'La travée relie des murs qui ne sont pas parallèles. Les assises suivent le biais du passage et les extrémités retombent sur quatre petits supports. Le profil du berceau et le détail des tailloirs restent des hypothèses de restitution.',
        ['À la porte nord, le jour d’une chapelle éclaire le fond du passage.', 'La file des piles se décale et laisse voir la profondeur du déambulatoire.'])
    suite();profil();c.save()
if __name__=='__main__':creer()
