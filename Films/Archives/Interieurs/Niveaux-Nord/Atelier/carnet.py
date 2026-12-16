"""Carnet A3 à taille réelle. Les dimensions graphiques sont en millimètres."""
from dessins import *
import reportlab.rl_config as cfg
cfg.useA85=0
from reportlab.pdfgen.canvas import Canvas
from reportlab.lib.colors import HexColor
from reportlab.lib.units import mm
from reportlab.pdfbase import pdfmetrics as fm
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.lib.utils import simpleSplit, ImageReader
from os import environ
for name,font in [('R','Sans-Regular'),('B','Sans-Bold'),('S','Serif-Regular'),('T','Serif-Bold')]:
    fm.registerFont(TTFont(name,environ.get('NOTO','/usr/share/fonts/truetype/noto')+'/Noto'+font+'.ttf'))
P=Canvas(str(D/'Niveaux-Nord.pdf'),pagesize=(420*mm,297*mm),pageCompression=1,invariant=True)
P.setTitle('Les niveaux de l’abbaye • Escaliers, paliers et cryptes');P.setAuthor('Mont-Saint-Michel • Atelier de restitution')
ink='#132F38';teal='#056760';bg='#F8F6F0';w='#FFFFFF';slate='#445F64';line='#C4CBC5';clay='#9A4127';ocher='#C37424'
color=dict(PM=ink,MV=teal,TC=clay)
def box(x,y,a,b,c=w):
    P.setFillColor(HexColor(c));P.rect(x*mm,(297-y-b)*mm,a*mm,b*mm,stroke=0,fill=1)
def txt(x,y,s,pt=10,font='R',c=ink,align='l',mx=None):
    s=str(s)
    if mx:pt=min(pt,pt*mx*mm/fm.stringWidth(s,font,pt))
    P.setFillColor(HexColor(c));P.setFont(font,pt)
    {'l':P.drawString,'c':P.drawCentredString,'r':P.drawRightString}[align](x*mm,(297-y)*mm,s)
def para(x,y,s,a,pt=11,dy=5.5,c=ink,font='R'):
    for v in simpleSplit(s,font,pt,a*mm):
        txt(x,y,v,pt,font,c);y+=dy
    return y
def trace(pts,c=ink,ep=.22,dash=()):
    P.setDash([i*mm for i in dash]);P.setStrokeColor(HexColor(c));P.setLineWidth(ep*mm)
    p=P.beginPath()
    for i,(x,y) in enumerate(pts):(p.lineTo if i else p.moveTo)(x*mm,(297-y)*mm)
    P.drawPath(p,stroke=1,fill=0);P.setDash([])
def seg(x,y,X,Y,*a):trace([(x,y),(X,Y)],*a)
def rond(x,y,r,fill=ink,border=None,ep=.25):
    P.setLineWidth(ep*mm)
    if fill:P.setFillColor(HexColor(fill))
    if border:P.setStrokeColor(HexColor(border))
    P.circle(x*mm,(297-y)*mm,r*mm,stroke=int(bool(border)),fill=int(bool(fill)))
def fenetre(x,y,a,b):
    P.saveState();p=P.beginPath();p.rect(x*mm,(297-y-b)*mm,a*mm,b*mm);P.clipPath(p,stroke=0)
def image(path,x,y,a,h,reg=None):
    f=str(D/path);W,H=ImageReader(f).getSize()
    u,v,s,t=reg or (0,0,W,H);k=max(a/s,h/t);X=x+a/2-(u+s/2)*k;Y=y+h/2-(v+t/2)*k
    fenetre(x,y,a,h);P.drawImage(f,X*mm,(297-Y-H*k)*mm,k*W*mm,k*H*mm);P.restoreState()
    return lambda i,j:(X+i*k,Y+j*k)
def debut(j,titre,tag,fold=''):
    P.bookmarkPage(str(j));P.addOutlineEntry(titre,str(j))
    box(0,0,420,297,bg);box(16,11,8,1.3,clay)
    txt(28,13,'LE MONT-SAINT-MICHEL     /     RESTITUTION DE L’ABBAYE',9,'B',teal)
    txt(404,13,tag.upper(),9,'B',teal,'r')
    txt(16,28,titre,28,'S')
    txt(404,27,fold,10,'B',slate,'r')
    seg(16,279,404,279,line,.25);txt(16,286,'ATELIER DE RESTITUTION    /    NIVEAUX DU FLANC NORD',8,'B',slate)
    txt(206,286,'Blender 4.5 LTS     •     Z du modèle en mètres     •     Sans rattachement au NGF',8.5,'R',slate,'c')
    txt(404,286,f'{j:02}    /    09',9,'B',ink,'r')
def echelle(x,y,t=75,n=5):
    for k in range(n):box(x+k*1000/t,y,1000/t,1.05,ink if k%2==0 else line)
    txt(x,y-1.4,'0',7.5,'B');txt(x+n*1000/t,y-1.4,str(n)+' m',7.5,'B',ink,'r')
def past(x,y,k,c=ink,r=3):
    rond(x,y,r,c);txt(x,y+1.08,k,8.5,'B',w,'c')

bleu='#2E5D8B'
def leg(x,y,s,a=120):
    txt(x,y,s,9,'B',slate,'l',a)
def titre(x,y,s,a=200):
    txt(x,y,s,17,'S',ink,'l',a)
def note(x,y,t,s,a,cc=teal):
    txt(x,y,t,11,'B',cc,'l',a)
    return para(x,y+6.6,s,a,10.7,5.15)
def jauge(i,j,x,y):
    txt(x,y,i,25,'S',teal);leg(x,y+6,j,68)
def coupe(k,x,y,a,h,Y,Z,T,levels=()):
    # Y, Z sont les valeurs du point haut / nord.
    e=1000/T
    def pt(i,j):return x+(Y-i)*e,y+(Z-j)*e
    box(x,y,a,h);fenetre(x,y,a,h)
    for j in range(60,102,5):
        X,U=pt(Y,j);seg(x,U,x+a,U,line,.12,(1,1.6))
    for lay in ['Enveloppe','Galerie','Detail','Architecture']:
        for layer,ob,ls in data['dessins'][k]:
            if layer!=lay:continue
            c=teal if ob.startswith(('AQ •','MV •','TC •','SM •','Galerie sud')) else ink
            for q in ls:trace([pt(*v) for v in q],c if lay=='Architecture' else '#9CA7A5',.155 if lay=='Architecture' else .1)
    for z in levels:
        X,U=pt(Y,z);seg(x,U,x+a,U,clay,.26,(2,1));box(x+.2,U-3.6,11.6,4.15,w);txt(x+1,U-.62,nb(z),8,'B',clay)
    P.restoreState()
    return pt
def profil(k,x,y,a,h,lo,hi,z,Z,labels,show=True):
    box(x,y,a,h)
    A=routes[k][lo-1:hi];q=A[:,0];l=q[0];b=q[-1]
    def u(i):return x+16+(i-l)/(b-l)*(a-21)
    def v(i):return y+h-8-(i-z)/(Z-z)*(h-15)
    fenetre(x,y,a,h)
    for j in range(math.ceil(z),int(Z)+1):
        if (Z-z>10 and j%5) or (Z-z<=10 and Z-z>5 and j%2):continue
        seg(x+15,v(j),x+a-4,v(j),line,.13,(1,1.2));txt(x+12,v(j)+1,str(j),8,'B',slate,'r')
    for val in np.linspace(l,b,5):
        txt(u(val),y+h-2.3,nb(val,1),8,'R',slate,'c')
    for j,c,th in [(5,'#90A19D',.19),(3,ocher,.32),(4,teal,.6)]:
        if (not show and j!=4) or (k=='04' and j==3):continue
        pts=[(u(i),v(t)) for i,t in zip(q,A[:,j])]
        trace(pts,c,th)
    P.restoreState()
    for frame,s,dy in labels:
        p=routes[k][frame-1];X=u(p[0]);U=v(p[4])
        seg(X,U,X,U+dy,clay,.21);rond(X,U,.83,clay)
        L=fm.stringWidth(s,'B',8.7)/mm
        y0=U+dy+(-1 if dy<0 else 3.25);box(X-L/2-.5,y0-3,L+1,4,w)
        txt(X,y0,s,8.7,'B',clay,'c')
def cmp(x,y,c,wide=182):
    txt(x,y,'SOURCE',8,'B',slate)
    txt(x+21,y,'INTERVALLE',8,'B',slate)
    for v,t in [(wide-61,'DESSIN'),(wide-39,'BLENDER'),(wide-20,'ÉCART'),(wide,'± LECT.')]:txt(x+v,y,t,8,'B',slate,'r')
    for j,i in enumerate(c):
        r=com[i];v=y+8*(j+1)
        if j%2==0:box(x-1,v-5.3,wide+3,7.9,w)
        txt(x,v,r['Coupe'],9,'B',teal);txt(x+21,v,r['Intervalle'],9.5,'R',ink,'l',wide-102)
        for q,t in enumerate(('Dessin_m','Modele_m','Dessin_moins_modele_m','Sensibilite_m')):
            val=float(r[t]);txt(x+[wide-61,wide-39,wide-20,wide][q],v,('+' if q==2 and val>0 else '')+nb(val),9.7,'B' if q==2 else 'R',clay if q==2 else ink,'r')
def clic(x,y,a,u):
    seg(x,y+1,x+a,y+1,teal,.12);P.linkURL(u,(x*mm,(296-y)*mm,(x+a)*mm,(302-y)*mm),relative=0)
def p1():
    debut(1,'Les escaliers de l’abbaye','Carnet de restitution    /    Flanc nord','Mont-Saint-Michel     •     Merveille et transept')
    hero=image('Rendus/Plateau-1.png',16,39,258,173)
    for i,j,t,off in [(34,170,'Grand degré',-38),(135,191,'Aquilon',41),(196,90,'Vis des Chevaliers',-41),(248,131,'Entrée au cloître',-52),(369,132,'Hôtes',-78),(299,238,'Saint-Martin',41),(235,247,'Roue',54),(388,211,'Gros Piliers',48)]:
        X,Y=hero(i*1496/525,j*1496/525);a=Y+off*.46
        seg(X,Y,X,a,slate,.15);rond(X,Y,.8,clay);txt(X,a+(-1.2 if off<0 else 4),t,9,'B',ink,'c')
    txt(16,220,'Axonométrie des volées extraites de la maquette',12,'B')
    para(16,227,'Les marches et les paliers apparaissent en terre cuite. Les traits de couleur suivent les caméras à hauteur d’œil. Les sols intermédiaires sont masqués pour laisser voir les changements d’étage.',247,11,5.6)
    for x,c,txt0 in [(16,teal,'27   Cloître et Merveille'),(101,bleu,'22   Branche de l’Aquilon'),(187,clay,'28   Trente-Cierges')]:
        seg(x,249,x+8,249,c,1);txt(x+11,250,txt0,9.7,'B',c)
    txt(16,267,'Ouvrir le profil interactif',10,'B',teal);clic(16,267,43,'https://bdubois-builds.github.io/mont-saint-michel-3d/niveaux-nord.html')
    txt(104,267,'Escaliers.blend    •    quatre vues fixes aux images 1 à 4',10,'B',slate)
    seg(281,39,281,270,line)
    titre(290,47,'Trois résultats',109)
    note(290,61,'01    Le palier des Chevaliers','Le modèle monte de 1,86 m avant de redescendre. La figure 59 de Corroyer donne environ 1,81 m pour un palier comparable. Cette lecture concerne la porte, pas le sol du bras nord.',111)
    note(290,104,'02    Le sol des deux cryptes','La coupe du transept dessine le sol nord plus haut que le sol sud. Dans la maquette, les Trente-Cierges sont 70 cm sous Saint-Martin. Le décalage demande un relevé commun.',111,clay)
    note(290,146,'03    Les joints de l’Aquilon','Le nouveau master reçoit quatre lits de mortier. Ce sont les seules retouches physiques. Les altitudes, les nez de marche et les caméras sont conservés.',111)
    seg(290,183,404,183,line)
    jauge('25','volées distinctes',290,199);jauge('265','hauteurs',351,199)
    jauge('128','repères vérifiés',290,224);jauge('7','coupes Blender',351,224)
    para(290,245,'Les numéros renvoient aux scènes du master. Un relevé complémentaire suit l’entrée au cloître. La dernière feuille prépare la vérification sur place.',111,10.7,5.3,slate)
    P.showPage()
def p2():
    debut(2,'Le relief des parcours','01    /    Caméras et sols','En abscisse, distance horizontale cumulée en mètres')
    for x,c,n in [(16,teal,'Sol sous l’axe'),(77,ocher,'Caméra'),(122,'#90A19D','Première sous-face')]:
        seg(x,40,x+8,40,c,.7);txt(x+11,41,n,10,'B',c)
    txt(404,41,'La hauteur est dilatée pour rendre les paliers lisibles.',10,'R',slate,'r')
    titre(16,54,'27    Du cloître à l’aumônerie');txt(404,54,'462,63 m     /     12 000 images',10,'B',teal,'r')
    profil('27',16,60,388,74,1,12000,60,90,[(775,'Réfectoire',-11),(3200,'Hôtes',-21),(4950,'Gros Piliers',-13),(6000,'St-Martin',-19),(6750,'Roue',-9),(8000,'Grand degré',-14),(9460,'Chevaliers',-16),(10940,'Cellier',-11)])
    titre(16,148,'22    De la Roue à la galerie 7');txt(254,148,'103,52 m',10,'B',teal,'r')
    profil('22',16,154,238,65,1,2688,60,81,[(348,'St-Étienne',-13),(1114,'Promenoir',-16),(2052,'Trémie',-13),(2408,'Aquilon',-16)])
    titre(264,148,'28    Trente-Cierges',118);txt(404,148,'19,22 m',10,'B',teal,'r')
    profil('28',264,154,140,65,1,768,69,79,[(203,'Avant-salle',-24),(563,'Chapelle',-34)])
    note(16,232,'Lecture du profil','Chaque image fournit cinq verticales, à l’axe et à 12,5 et 25 cm de part et d’autre. Les valeurs tabulées retiennent aussi les bords. Un détail de porte peut donc donner un minimum plus bas que la ligne grise.',119)
    note(146,232,'Les tronçons communs','Les scènes 27 et 22 partagent sept volées de la Roue au promenoir. On compte une seule fois leurs 45 hauteurs. L’entrée au cloître ajoute dix marches sur le sondage 04, hors caméra.',119)
    note(276,232,'À la porte ouest du promenoir','Minimum vertical de 2,04 m à 25 cm de l’axe, images 8 284 et 1 372. Aux Gros Piliers, l’axe revient à 22 cm du pied d’une pile. Ces mesures ponctuelles ne certifient pas le passage.',124,clay)
    P.showPage()
def p3():
    debut(3,'La Merveille sur trois niveaux','02    /    Comparaison des étages','Coupes 1/200    •    A3 à 100 %    •    Nord à gauche')
    for x,k,y,levels,rows in [(16,'O',14,[61.79,70.35,78.36],[11,13,12,14]),(214,'E',14,[61.79,69.36,78.36],[7,9,8,10])]:
        titre(x,42,k+'   '+sections[k]);txt(x+190,42,'X = '+nb(data['axes'][k])+' m',9,'B',slate,'r')
        coupe(k,x,48,190,142,y,87.7,200,levels)
        echelle(x+151,184,200);cmp(x,201,rows,186)
    note(16,247,'Des écarts de quelques décimètres','Les quatre lectures du niveau inférieur diffèrent du modèle de 5 à 20 cm. Au-dessus, les restitutions de Corroyer et de Gout divergent davantage. Conserver les sols actuels en attendant une cote commune.',186)
    note(214,247,'Mesures relatives en mètres','L’écart se calcule en retranchant la maquette au dessin. La dernière colonne déplace chaque trait de deux pixels en sens opposés. Elle ignore les déformations du papier et les changements du bâti.',187)
    P.showPage()

def p4():
    debut(4,'Le nord et le sud sont-ils au bon niveau ?','03    /    Transept','T     •     X = 11,20 m     •     Nord à gauche')
    leg(16,41,'A     /     Corroyer vers 1873. AD50, 1 Fi 5-478. Extrait de la coupe transversale.',240)
    pos=image('Sources/T478.jpg',16,46,236,84,(1059,1174,745,265))
    for x,y,z,k in [(1200,1330,1245,'1'),(1290,1308,1252,'2'),(1379,1303,1203,'3'),(1670,1311,1203,'4')]:
        a,b=pos(x,y);_,h=pos(x,z)
        seg(a,b,a,h,clay,.45);rond(a,b,1,clay);past(a,h,k,clay)
    leg(16,139,'1   Chevaliers          2   Palier          3   Sol sous le bras nord          4   Sol sous le bras sud',230)
    titre(262,48,'Une inversion à élucider',141)
    for xx,u,t in [(262,'+0,74 m','T478  •  nord moins sud'),(337,'−0,70 m','Blender  •  nord moins sud')]:
        txt(xx,65,u,21,'S',clay if xx==262 else teal);txt(xx,72,t,9,'B',slate)
    para(262,83,'Sur la feuille T478, huit pixels séparent les deux traits. La barre de 30 m en occupe 323. Deux pixels de lecture sur chaque trait font varier la différence de 37 cm.',140,11,5.55)
    para(262,110,'Le dessin repris par Gout, tome II, page 341, est du même auteur. Les sols y paraissent plus proches. Cette reproduction ne fournit pas un second relevé indépendant.',140,10.6,5.35)
    leg(16,151,'B     /     Coupe du master au 1/250. Les cercles repèrent les sols touchés par les sondes.',231)
    pt=coupe('T',16,156,236,99,12,83.3,250)
    for i,nom,dx in [(0,'Chevaliers',1),(1,'Trente-Cierges',0),(2,'Saint-Martin',-9)]:
        a=controle[128+i];x,y=pt(float(a['Y_HT']),float(a['Z_sol']))
        rond(x,y,1.4,teal,w);seg(x,y+1,x,y+18,teal,.25)
        box(x+dx-13,y+19,26,11,w)
        txt(x+dx,y+23,nom,9,'B',teal,'c');txt(x+dx,y+28,nb(a['Z_sol'],3)+' m',9,'R',teal,'c')
    echelle(212,249,250)
    txt(16,265,'X commun dans Blender. Le plan de coupe du XIXᵉ siècle reste à recaler en plan.',10,'R',slate)
    cmp(261,159,[3,4,5,6],140)
    note(261,206,'* Rapprochement à confirmer','Le point bas du transept et le palier des Chevaliers ne désignent pas le même sol. Les identifier aux ouvrages visités aujourd’hui exige des repères partagés entre les deux états.',140,clay)
    para(261,241,'Le décalage relatif atteint environ 1,44 m. Une translation globale du modèle ne changerait pas cet écart. Contrôler les deux cryptes et les Chevaliers dans une même boucle de nivellement.',141,10.6,5.25)
    P.showPage()
def p5():
    debut(5,'Le palier des Chevaliers et la trémie de l’Aquilon','04    /    Ouest','Nord à gauche dans les deux extraits de la maquette')
    for x,t in [(16,'Deux volées vers la galerie'),(215,'Trois volées vers l’Aquilon')]:titre(x,43,t)
    pos=image('Sources/C59.jpg',16,50,91,83,(978,955,506,461))
    for a,b,l in [(1187,1249,'CH'),(1250,1186,'P')]:
        X,Y=pos(a,b);rond(X,Y,1,clay);seg(X,Y,X+8,Y,clay,.43);txt(X+9,Y+1,l,8.6,'B',clay)
    note(114,55,'Figure 59   /   Corroyer','Le dessin place le seuil du personnage 63 pixels au-dessus du trait des Chevaliers. À 34,9 px/m, cela donne 1,81 m, avec une sensibilité de 11 cm.',89)
    para(114,99,'Le modèle gagne 1,86 m. Une montée de quatre puis six hauteurs précède la descente de dix marches vers la salle.',88,10.6,5.4)
    image('Sources/C31.jpg',215,50,95,83,(153,1174,729,637))
    note(317,55,'Figure 31   /   Corroyer','Les deux sols sont distants de 278 pixels. La barre de 10 m en occupe 431. Le dessin donne 6,45 m, le modèle 6,36 m.',86)
    para(317,99,'La lecture de cette même coupe a guidé la modélisation. L’accord vérifie la transcription du dessin. Il reste à contrôler le monument.',86,10.6,5.4)
    leg(16,143,'V    /    X = −6,82 m. Coupe au 1/100 par la montée du vestibule.',190)
    coupe('V',16,148,189,73,-1.8,75.2,100,[70.35,72.21]);echelle(160,215,100,3)
    leg(215,143,'P    /    X = −23,80 m. Coupe au 1/150 par les deux salles.',189)
    coupe('P',215,148,189,73,-7.6,74.,150,[63.99,70.35]);echelle(350,215,150)
    note(16,233,'Deux directions distinctes','La coupe V est à 18,02 m de la coupe T suivant X. Le sol de départ du vestibule et l’arrivée aux Chevaliers se retrouvent à 70,35 m. La scène 28 bifurque vers l’est au niveau bas.',187)
    note(215,233,'Deux repos intermédiaires','En quittant le promenoir, la descente franchit 14, puis 9, puis 13 hauteurs. Les repos sont à 67,832 et 66,260 m. Neuf marches supplémentaires mènent à la galerie 7, à 62,46 m.',186)
    P.showPage()
def p6():
    debut(6,'Les trois portes des Hôtes','05    /    Photographies et coupe est','Mur sud     •     Ouest à droite sur la vue de face')
    image('Sources/H031.jpg',16,40,230,132,(1210,2170,4580,2628))
    image('Sources/H017.jpg',253,40,151,84,(1250,2340,4400,2450))
    leg(16,180,'H031   /   Baie centrale à X = 23,11 m. Baie occidentale à X = 20,40 m dans la maquette.',230)
    note(253,134,'H017   /   Vue oblique','Le battant ouvert et le retour de maçonnerie dissimulent une partie des degrés. L’éclairage différent révèle le jour en partie haute. La profondeur du palier reste difficile à lire.',149)
    image('Sources/C58.jpg',16,188,80,66,(274,1143,302,249))
    image('Rendus/Plateau-4.png',101,188,99,66)
    leg(16,261,'C58    /    Sud à gauche',79);leg(101,261,'Écorché des volées centrales',98)
    note(207,188,'Un dénivelé mieux établi que le compte','Sur la figure 58 de Corroyer, la volée gagne environ 2,38 m. La maquette franchit 2,44 m entre les Hôtes et le palier. Une douzaine de ressauts se distinguent sur le dessin. Une ligne épaisse peut englober une marche en rive.',194)
    para(207,217,'Dans la scène 27, la caméra descend 14 marches au centre puis en remonte 14 à l’ouest. Les clichés permettent de suivre une dizaine de nez sans ambiguïté. Ils ne suffisent pas à trancher la dernière marche et le seuil supérieur.',194,10.7,5.2)
    txt(207,246,'Conserver les deux volées et compter les contremarches sur place.',10.6,'B',clay,'l',196)
    txt(207,257,'H031 et H017    •    Jorge Láscar, Wikimedia Commons, CC BY 2.0. Photos recadrées.',9,'R',slate,'l',195)
    for x,s0,u in [(207,'Photo H031',7),(240,'Photo H017',6),(274,'Licence',-1)]:
        ss={i['Cote']:i for i in liste('Sources')}
        txt(x,266,s0,9,'B',teal);clic(x,266,23,ss['H031']['Licence'] if u==-1 else ss['H031' if u==7 else 'H017']['Notice'])
    P.showPage()

def p7():
    debut(7,'Sous les dalles de l’Aquilon','06    /    Correction du master','Blender Cycles     •     Repos haut à 67,832 m')
    image('Rendus/Aquilon.jpg',16,39,218,136.25)
    image('Rendus/Avant.jpg',242,39,77.8,65,(132,100,490,410))
    image('Rendus/Apres.jpg',326,39,77.8,65,(132,100,490,410))
    leg(242,111,'Avant    /    fond à 114 mm',77);leg(326,111,'Après    /    retrait de 9 mm',77)
    note(242,125,'Ce que touche le rayon','Sur cinq images, de 2 120 à 2 124 dans la scène 22, la sonde à +25 cm tombe dans le même joint. La caméra reste sur la dalle. Le creux se remarque peu sur les vues en perspective.',158)
    leg(16,183,'Depuis le degré du promenoir vers la salle. Rendu du nouveau master avec ses éclairages de visite.',213)
    titre(16,199,'Profil du joint');txt(222,199,'Dimensions en millimètres   •   schéma agrandi',9,'B',slate,'r')
    for x,flag in [(16,False),(123,True)]:
        box(x,206,100,54)
        for k in [0,1]:
            box(x+7+k*35,215,33.6,38.8,'#CEC7B6')
            seg(x+7+k*35,215,x+40.6+k*35,215,ink,.32)
        box(x+7,253.8,68.6,3.8,'#A29985')
        X=x+41.3
        if flag:box(x+40.6,218.06,1.4,35.74,teal)
        y=218.06 if flag else 253.8
        seg(X,207.5,X,y,clay,.44);rond(X,y,.72,clay)
        seg(X+1,y,x+80,y,clay,.22,(1,1))
        txt(x+81,y+1,'−9' if flag else '−114',9.5,'B',clay)
        txt(x+7,212,'Mortier en retrait' if flag else 'Blocage visible',8,'B')
    leg(16,268,'Coupe perpendiculaire à la fente de 4 mm. Biseaux et irrégularités de surface omis.',211)
    note(242,179,'Quatre joints repris dans douze scènes','Les dalles et leur usure sont préservées. Un seul objet réunit les quatre bandes de chaux, avec le matériau de l’Aquilon. Les bords passent sous les dalles pour suivre les biseaux.',158)
    note(242,220,'Vérification après réouverture','Sur chaque joint, 37 sections croisent 65 sondes espacées de 0,25 mm. Parmi ces 9 620 points, 2 257 trouvent un appui plus haut. Les autres conservent leur niveau. Les contrôles géométriques précèdent les modificateurs.',158)
    P.showPage()
def p8():
    debut(8,'Les 25 volées de la visite','07    /    Registre','Dénivelés en mètres    •    Hauteur moyenne en millimètres')
    x0=[18,41,105,156,177,200,224,251,277]
    for i,t in enumerate(['SCÈNE','VOLÉE','IMAGES','N','DÉPART','FIN','ÉCART','MARCHE','LIBRE']):
        txt(x0[i],44,t,8.4,'B',slate,'l' if i<3 else 'r')
    for j,a in enumerate(vol):
        y=53+j*8.54
        if j%2==0:box(16,y-5.9,266,8.5,w)
        if j in [20,24]:seg(16,y-5.9,282,y-5.9,teal,.25)
        u=a['Hauteurs_signees'];v=a['Premier_point']+'–'+a['Dernier_point']
        for i,t in enumerate([a['Scene'],a['Volée'],v,('+' if int(u)>0 else '')+u,nb(a['Depart_m']),nb(a['Arrivee_m']),nb(a['Variation_m']),nb(a['Moyenne_mm'],1),nb(a['Hauteur_libre_min_m'])]):
            txt(x0[i],y,t,9.6,'B' if i in [1,3] else 'R',teal if i in [0,3] else ink,'l' if i<3 else 'r',61 if i==1 else 33)
    image('Rendus/Plateau-2.png',290,39,114,76)
    leg(290,121,'La vis descend de 45 hauteurs.',110)
    note(290,136,'Méthode','Une variation de plus de 65 mm entre deux images signale un nez. Deux sauts consécutifs de même sens sur une arête biseautée comptent pour un seul. Chaque volée est vérifiée sur les cinq lignes.',111)
    note(290,181,'Repères','N est signé dans le sens du trajet. Les valeurs de départ et d’arrivée sont des médianes locales. La hauteur libre est le minimum près de la volée. Les photos ne confirment pas le compte historique.',111)
    note(290,226,'Exceptions','La ligne 04 emploie des numéros de sonde. Les 545 stations couvrent 13,60 m à pas de 25 mm. La scène 28 ne présente aucune marche sur son axe.',111)
    P.showPage()
def p9():
    debut(9,'Relever les trois sols sur une même boucle','08    /    Feuille de terrain','Exemplaire à compléter     •     Écrire les dénivelées signées en mètres')
    titre(16,45,'Repères de la maquette')
    x=16;y=52;a=185;h=144;box(x,y,a,h)
    def m(X,Y):return x+8+(X+42)*1.84,y+8+(13-Y)*1.84
    for k,color in [('27',teal),('22',bleu),('28',clay),('04',slate)]:
        pts=routes[k]
        if k=='22':pts=pts[1390:]
        trace([m(*p[1:3]) for p in pts[::2]],color,.48)
    for k in ['T','V']:
        v=data['axes'][k];X,Y=m(v,13);seg(X,Y,X,m(v,-52)[1],clay,.21,(1,1))
        txt(X,Y-2,k,9,'B',clay,'c')
    for i,n in enumerate(['C   Chevaliers','N   Trente-Cierges','S   Saint-Martin']):
        b=controle[128+i];X,Y=m(float(b['X_HT']),float(b['Y_HT']))
        rond(X,Y,1.7,clay,w);seg(X+1,Y,X+6,Y,clay,.27)
        box(X+6,Y-3,32,5,w);txt(X+7,Y+1,n,8.8,'B',ink)
    seg(25,185,43.4,185,ink,.66);txt(25,182,'10 m',8,'B')
    seg(188,78,188,64,ink,.35);trace([(186,67),(188,64),(190,67)],ink,.35);txt(188,61,'N',9,'B',ink,'c')
    leg(16,204,'Projections des trajets. Le trait T passe par les trois stations de contrôle.',182)
    for i,n in enumerate(['C','N','S']):
        t=controle[128+i]
        txt(16,214+i*7,n,10,'B',teal);txt(26,214+i*7,'X HT   '+nb(t['X_HT'])+' m          Y HT   '+nb(t['Y_HT'])+' m          Z sol    '+nb(t['Z_sol'],3)+' m',10,'R')
    para(16,242,'Les coordonnées permettent de retrouver les objets dans Blender. Sur site, choisir une dalle saine du même espace, hors gradin et hors joint. Photographier les visées et les seuils et marquer leur position sur un plan.',178,10.6,5.4)
    titre(213,45,'Mesures à consigner')
    def champ(name,x,y,a):
        box(x,y-5,a,7.3,w);seg(x,y+2.4,x+a,y+2.4,line,.21)
        P.acroForm.textfield(name=name,tooltip=name,x=x*mm,y=(297-y-2)*mm,width=a*mm,height=6.7*mm,borderWidth=0,fillColor=HexColor(w),textColor=HexColor(ink),fontSize=10,forceBorder=False)
    for i,l in enumerate(['Lieu et date','Instrument et unité','Repère de départ','Repère de fermeture']):
        yy=59+i*11;txt(213,yy,l,10,'B');champ(['Date','Instrument','RepereInitial','RepereFinal'][i],262,yy,142)
    for i,t in enumerate(['LIAISON','BLENDER','MESURE','OBSERVATIONS']):
        txt([213,269,305,340][i],111,t,8.3,'B',slate)
    for i,(k,n,v) in enumerate([('CN','C vers N','0,00'),('NS','N vers S','+0,70'),('SC','S vers C','−0,70'),('fermeture','Fermeture','0,00'),('CP','C vers palier P','+1,86'),('H','Hôtes vers palier','+2,44'),('AQ','Aquilon vers PM','+6,36')]):
        yy=121+12*i;txt(213,yy,n,10,'B');txt(269,yy,v,10,'R')
        champ(k,305,yy,29);champ('Observation'+k,340,yy,64)
    note(213,209,'Fermer la boucle avant de corriger','Additionner C vers N, N vers S et S vers C. Conserver la fermeture brute et la précision de l’instrument. Refaire les visées si le retour ne respecte pas la tolérance du relevé. P est le palier de la galerie, PM le promenoir.',187)
    para(213,250,'Aux Hôtes, photographier les trois départs de face, puis chaque arrivée en sens inverse. Distinguer le nombre de contremarches du nombre de surfaces horizontales.',187,10.6,5.4)
    P.showPage()
for p in [p1,p2,p3,p4,p5,p6,p7,p8,p9]:p()
P.save()

