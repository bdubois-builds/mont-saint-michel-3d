"""Carnet de contrôle. Mise en page vectorielle et photographies calculées dans Cycles."""
from pathlib import Path as P
from PIL import Image
from reportlab.pdfgen.canvas import Canvas
from reportlab.pdfbase import pdfmetrics as fm
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.lib.colors import HexColor as col
import csv,json,math,sys
from legendes import duos
for n,f in [('R','open-sans/OpenSans-Regular'),('B','open-sans/OpenSans-Bold'),('S','liberation/LiberationSerif-Regular'),('I','liberation/LiberationSerif-Italic')]:
    fm.registerFont(TTFont(n,'/usr/share/fonts/truetype/'+f+'.ttf'))
W,H=980,650
cv=Canvas('Mont-V57.pdf',pagesize=(W,H),pageCompression=1)
cv.setTitle('Le Mont-Saint-Michel  •  Atlas des reprises  /  V57')
cv.setAuthor('Atelier de restitution du Mont-Saint-Michel')
en='#18383a';fond='#f9f6ee';vert='#006c59';rouge='#a33f27';or1='#e8c187';gris='#465b5b';trait='#c2cbc1';pa='#d6e1d7'
def rect(x,y,w,h,c):
    cv.setFillColor(col(c));cv.rect(x,H-y-h,w,h,stroke=0,fill=1)
def ligne(x,y,x2,y2,c=trait,l=.62):
    cv.setStrokeColor(col(c));cv.setLineWidth(l);cv.line(x,H-y,x2,H-y2)
def texte(x,y,msg,s=12,f='R',c=en,align='l',mx=None):
    msg=str(msg);w=fm.stringWidth(msg,f,s)
    if mx is not None and w>mx:s*=mx/w;w=mx
    left=x if align=='l' else x-w if align=='r' else x-w/2
    assert left>=-1 and left+w<=W+1 and y<=H-4,(cv.getPageNumber(),x,y,msg)
    cv.setFillColor(col(c));cv.setFont(f,s);cv.drawString(left,H-y,msg)
def petit(x,y,msg,c=rouge):texte(x,y,msg,10.4,'B',c)
def sy(x,y,msg,w,s=13,lh=20,c=gris,f='R',fin=599):
    l=''
    for m in msg.split():
        q=(l+' '+m).strip()
        if fm.stringWidth(q,f,s)>w:texte(x,y,l,s,f,c);y+=lh;l=m
        else:l=q
    if l:texte(x,y,l,s,f,c)
    assert y<fin,(cv.getPageNumber(),y,msg)
    return y
def img(n,x,y,w,h,plein=False):
    file=P(n)if '/' in n else P('Images')/(n+'.jpg')
    if not file.exists() and '--essai'in sys.argv:
        rect(x,y,w,h,'#455f5e');texte(x+5,y+18,n,10,'B',fond);return
    with Image.open(file) as im:u,v=im.size
    r=(max if plein else min)(w/u,h/v)
    cv.saveState();a=cv.beginPath();a.rect(x,H-y-h,w,h);cv.clipPath(a,stroke=0)
    cv.drawImage(str(file),x+(w-u*r)/2,H-y-h+(h-v*r)/2,u*r,v*r)
    cv.restoreState()
def debut(t,rub,gris1=False):
    if cv.getPageNumber()>=1:cv.showPage()
    p=cv.getPageNumber()
    cv.bookmarkPage(str(p));cv.addOutlineEntry(t,str(p))
    rect(0,0,W,H,en if gris1 else fond)
    a,b,c=(fond,pa,or1) if gris1 else (en,gris,rouge)
    petit(40,39,'MONT-SAINT-MICHEL     /     ATLAS  57',c)
    texte(940,39,rub.upper(),10.4,'B',c,'r')
    ligne(40,54,940,54,b)
    texte(40,102,t,36,'S',a,mx=900)
    ligne(40,610,940,610,b)
    texte(40,633,'ATELIER DE RESTITUTION     /     CONTRÔLE DE LA MAQUETTE',9,'B',b)
    texte(940,633,'%02d'%p,11,'B',c,'r')
def badge(x,y,t,c):
    rect(x,y,49,23,c);texte(x+24.5,y+16,t,10,'B',fond,'m')
def duo(n,t,rub,a,b):
    debut(t,rub)
    for j,(v,x) in enumerate([('Avant',40),('Apres',496)]):
        img(v+'-'+n,x,130,444,311,n not in ('Calotte','Lancettes','GrandeRue','RueHaute'))
        badge(x+10,140,['V56','V57'][j],[en,vert][j])
    texte(40,481,a,23,'I',vert,mx=895)
    sy(40,515,b,835,14,21,gris)
def chiffre(x,y,n,d,w=270,c=vert):
    texte(x,y,n,31,'S',c,mx=w);sy(x,y+22,d,w,11.8,17,gris)
def nb(n):return format(n,',').replace(',',' ')
def fr(n,d=2):return f'{float(n):.{d}f}'.replace('.',',')
fiches=json.load(open('Mesures/profils.json'))
rect(0,0,W,H,en)
img('Apres-Rayon',363,0,617,650,True)
petit(39,50,'MONT-SAINT-MICHEL    /    3D',or1)
ligne(39,74,321,74,'#76918b')
texte(36,208,'Atlas des',55,'S',fond)
texte(36,263,'reprises',55,'S',fond)
texte(39,318,'Des Fanils au chevet',24,'I',or1)
sy(39,378,'Comparer les volumes, suivre les raccords et situer ce qui reste à vérifier sur le Mont.',263,14,22,pa)
ligne(39,558,321,558,'#76918b')
texte(39,591,'ÉTUDE  57',13,'B',or1)
texte(39,615,'DÉCEMBRE  2026',10,'B',pa)
debut('Le Mont depuis la baie','Vue générale   /   sud')
img('Grand-Ile',40,116,681,371)
petit(745,154,'DEPUIS LE SUD')
sy(745,186,'À gauche, la tour Gabriel et les Fanils. La montée longe les arbres du degré sud. Les toits du bourg se serrent à droite, sous l’abbatiale.',190,13.1,20)
ligne(745,322,940,322)
petit(745,350,'DANS L’ATELIER',vert)
sy(745,378,'Le survol rapproche la caméra du rempart puis des fenêtres du chevet. Les paires de vues permettent d’examiner les détails à l’arrêt.',190,12.,17)
chiffre(40,524,'7 015 objets','Scène Blender complète, dont 4 934 maillages. Le nombre inclut les caméras et les lumières.')
chiffre(349,524,'92 maillages','Nouveaux ouvrages dans la collection V57, avec 57 963 pièces contrôlées.')
chiffre(664,524,'54 → 42','Zones signalées par le contrôle de hauteur. Le recensement des intérieurs reste ouvert.')
debut('La carte des écarts','Emprise 320 × 286 m   /   nord en haut',True)
img('Atlas',35,116,543,477)
petit(604,146,'LIRE LA CARTE',or1)
sy(604,179,'Les numéros renvoient aux 54 groupes de la V56. Ils restent fixes dans cet atlas pour suivre un même lieu d’une version à l’autre.',319,13.3,20,pa)
for j,(c,label,desc)in enumerate([('#009179','11 reprises du bâti','Les deux bandes LiDAR concordent et le contrôle local montre une nette amélioration.'),('#bb5533','Bâti restant à étudier','En priorité la descente du cloître, le versant est et le toit de l’hôtel 037.'),('#40536a','Sol ou mesure à confirmer','La vue du dessus peut toucher un ouvrage au-dessus du sol que le laser a mesuré.')]):
    y=266+91*j
    cv.setFillColor(col(c));cv.circle(613,H-y+5,8,fill=1,stroke=0)
    texte(635,y,label,14,'B',fond)
    sy(635,y+24,desc,295,12,17,pa)
sy(604,566,'Le groupe 4, au pied de Gabriel, reste à vérifier bien qu’il sorte du classement automatique.',322,11.6,16,or1)
debut('Les mêmes points, avant et après','Contrôle LiDAR   /   hauteurs')
petit(40,147,'ÉCART ABSOLU MÉDIAN   /   MÈTRES')
for j,(x,t) in enumerate([(40,'Repère'),(105,'Ouvrage'),(449,'Points'),(541,'V56'),(618,'V57')]):
    texte(x,183,t,11,'B',gris,'r' if j>1 else 'l')
for j,i in enumerate([2,3,5,7,8,9,10,11,15,17,18]):
    q=fiches[i-1];y=212+28*j
    ligne(40,y-18,620,y-18)
    texte(40,y,q['id'],11,'B',rouge)
    texte(105,y,q['nom'],12,'R',en)
    for x,key in [(449,'n'),(541,'abs_avant'),(618,'abs_apres')]:
        texte(x,y,q[key]if key=='n'else fr(q[key],3),12,'B'if x>600 else 'R',vert if x>600 else en,'r')
rect(650,132,290,385,'#e6ece1')
petit(671,161,'ENSEMBLE DU MONT')
for j,(val,txt) in enumerate([('201 627','Points de bâti stables dans les deux versions.'),('1,62 → 1,46 m','Seuil sous lequel se trouvent 90 % des écarts absolus sur ces points.'),('8,2 cm','Médiane du sol inchangée. Les écarts au-delà de 1 m passent de 6 502 à 6 546 sur 209 340 points.')]):
    chiffre(671,207+107*j,val,txt,247)
sy(40,553,'Les fortes différences de la Grande Rue viennent de toits trop courts. La projection atteignait les pavés sous les débords manquants. Les déplacer de plusieurs mètres aurait faussé la pente de la rue.',872,13.2,20)
duo('Couesnon','Le retour du rempart','Les Fanils   /   vue ouest','La tour, le pavillon et le chemin se lisent ensemble.','L’ancien profil de la tour masquait une partie du passage. Le pavillon retrouve sa toiture à croupe. Du côté du logis, le parapet revient sur la courtine sans la seconde ligne de maçonnerie qui la longeait.')
duo('Fanils','Le pavillon et sa cour','Les Fanils   /   G002 · G008 · G010','Le faîte se place à environ 18,35 m NGF.','Sur les 557 points retenus au pavillon, l’écart absolu médian passe de 2,50 m à 6,9 cm. Le relevé de 2022 montre aussi des locaux de service dans l’enclos. Les plantations, la souche et la zinguerie sont des hypothèses de restitution.')
duo('Moulin','La tour Gabriel côté baie','Fortifications   /   G004 · G015','Un même rayon pour les moellons, les mâchicoulis et le parement.','Le double couronnement a été retiré. La pente rejoint une seule ligne de garde. La forme du retour suit les points hauts de la tour, tandis que l’axe du moulin reste fixe. La géométrie de la tour Boucle reste inchangée.')
debut('Le bord de la tour en plan','Gabriel   /   contrôle horizontal')
img('Apres-Acces',40,130,472,317,True)
petit(546,149,'ÉCART DE RAYON AU LIDAR   /   MÈTRES')
rs=list(csv.DictReader(open('Mesures/rayons-gabriel.csv')))
def courbe(points,c,w):
    a=cv.beginPath();debut=True
    for p in points:
        if p is None:debut=True;continue
        x,y=p
        if debut:a.moveTo(x,H-y);debut=False
        else:a.lineTo(x,H-y)
    cv.setStrokeColor(col(c));cv.setLineWidth(w);cv.drawPath(a)
for h in (-1,0,1,2):
    y=308-h*47
    ligne(570,y,935,y,trait if h else gris)
    texte(561,y+4,str(h),10,'R',gris,'r')
for j in range(5):
    texte(570+365*j/4,384,str(90*j)+'°',10,'R',gris,'m')
for n,c in [('r_v56_m',rouge),('r_v57_m',vert)]:
    seq=[]
    for r in rs:
        a=float(r['angle_deg']);dv=float(r[n])-float(r['r_max_haut_m'])
        seq.append((570+a*365/360,308-min(2.7,max(-1.19,dv))*47))
    courbe(seq,c,1.6)
for j,(c,k) in enumerate([(rouge,'V56'),(vert,'V57')]):
    x=551+81*j;ligne(x,410,x+23,410,c,2);texte(x+29,414,k,10,'B',c)
sy(547,441,'0° à l’est, angles croissants vers le nord.',382,11,16)
texte(40,485,'Sur l’arc libre, la médiane absolue passe de 1,51 m à 13 cm.',22,'I',vert)
sy(40,516,'De 24° à 294°, les 136 rayons couvrent le front dégagé. Sur les 180 directions, la médiane passe de 1,42 m à 18 cm. Le pied de la tour reste à vérifier. La largeur radiale des marches hautes atteint 84 cm sur une tranche du modèle. Cette mesure ne garantit pas le passage libre.',866,13.2,19)
duo('Rue3','Au-dessus de la Grande Rue','Bourg   /   G003 · G005 · G007','Trois débords retrouvés, sans modifier la pente de la rue.','Au repère 3, la toiture manquait sur les 36 points contrôlés. En V56, les tirs verticaux rencontraient la voie 15 m plus bas. La saillie de la croupe et le nouveau plan de couverture ramènent l’écart médian à 9 cm.')
duo('Rue5','La rive haute','Bourg   /   G005','Vérifier la continuité entre les deux matières de couverture.','Les joints de la couverture métallique s’arrêtent à la naissance des ardoises. Les deux étages inférieurs sont conservés. Sur 38 échos, l’écart médian est de 6,6 cm. Le bord vu depuis la rue se contrôle dans la vue « Le passage en montant ».')
duo('Terrasse','Deux terrasses pour la villa','Villa Saint-Michel   /   G011 · G018','La photo donne l’usage du lieu, le laser précise les niveaux.','Les terrasses, les quatre portes et les séparations sont restituées à partir de la photogrammétrie. Les petites tables, les chaises longues et la végétation en pot suggèrent une occupation possible de ces espaces.')
duo('Jumeaux','Les deux ouvrages du jardin','Degré sud   /   G009','Les couronnements descendent à 43,62 et 44,03 m NGF.','Le modèle antérieur s’élevait à près de 50 m. La reprise conserve deux ouvrages distincts, sans attribuer de fonction à ces volumes. Au pied de l’escalier, les retours se raccordent par une seule ligne de parapet. Les arbres sont masqués pour le contrôle.')
debut('Une couverture sous les arbres','Degré sud   /   contrôle complémentaire')
img('Apres-Comble',40,131,444,311,True)
img('Apres-Palier',496,131,444,311,True)
texte(40,477,'À gauche, le pignon. À droite, la relation avec le mur des marches.',22,'I',vert)
sy(40,510,'Les deux plans ajustés séparément retrouvent 143 des 144 échos de bâti dans une tolérance de 8 cm. Une fois le faîte mis en commun, 141 satisfont ce seuil théorique. Sur les 68 premiers retours de contrôle, l’écart médian au toit modélisé passe de 3,06 m à 3,2 cm. Le vantail et son ferrage restent proposés.',873,13.4,20)
duo('Calotte','Une absidiole au bras nord','Transept   /   G017','Le demi-cône accompagne la courbe de la chapelle.','Une partie du volume rectangulaire du transept recouvrait la petite toiture. La coupe du débord libère le sommet. L’ardoise, le chéneau et la corniche du mur nord sont raccordés. Sur les points de contrôle, la médiane passe de 3,74 m à 11,8 cm.')
duo('Lancettes','Le pignon de la Merveille','Réfectoire   /   côté est','Le petit jour se découpe au-dessus des grandes baies.','Les rangs de granite se terminent sous les rampants. Le haut du pignon, la fente, les retours de maçonnerie et les chaperons sont modélisés séparément. La forme du jour est une interprétation. Les points 20 et 26 concernent les niveaux plus bas.')
duo('Chevet','Les chapelles rayonnantes','Abbatiale   /   sud-est','Les neuf chapelles retrouvent leurs verrières.','Le relevé photographique conservé en arrière-plan recouvrait une partie des baies déjà modélisées. Une découpe locale dégage ces ouvertures. Les appuis et contreforts reconstitués suivent les facettes des chapelles et les niveaux de la crypte.')
duo('Rayon','La pierre autour du verre','Abbatiale   /   détail','L’ombre des supports permet de lire la profondeur des tableaux.','Le relief est obtenu par les assises, appuis, larmiers et consoles. La couleur est appréciée sous un éclairage identique entre les deux prises. Les détails du profil et l’épaisseur des assises demeurent interprétés.')
debut('Les surfaces encore photographiques','Matières   /   17 directions')
petit(40,144,'PIXELS VISIBLES DANS LES PROJECTIONS DE CONTRÔLE')
res=list(csv.DictReader(open('Mesures/surfaces-photo.csv')))
for i,r in enumerate(sorted(res,key=lambda x:-int(x['pixels_apres']))):
    y=182+71*i
    texte(40,y,r['ouvrage'],13,'B',en)
    for j,k in enumerate(('pixels_avant','pixels_apres')):
        tot=int(r[k]);xx=100+tot*.00935;cc=rouge if j==0 else vert
        texte(40,y+19+j*16,['V56','V57'][j],10,'B',cc)
        rect(85,y+10+j*16,max(.85,xx-100),9,cc)
        texte(xx,y+19+j*16,nb(tot),10,'B',cc)
rect(598,130,342,389,'#e8e9dc')
chiffre(619,184,'100 473 → 49 222','Une baisse de 51 % dans les vues testées. Un même mur peut compter plusieurs fois. Cette mesure ne représente ni une surface en m², ni un taux d’achèvement.',296)
petit(619,331,'LE RACCORD DES LOGIS')
sy(619,359,'La correction de la V56 rapproche neuf matières de la teinte de la courtine. Dans Blender, régler à zéro le facteur du nœud « V56 • Accord avec la courtine » restitue la couleur précédente. Le verre, l’ardoise et les autres granites restent indépendants.',294,12.5,18)
sy(40,551,'Examiner le parement clair à droite du chevet dans le dernier plan du film. Il reste aussi des surfaces issues du relevé au raccord du transept et des tribunes. Le tableau par maille de six mètres permet de les localiser.',857,13,19)
debut('Sous les toits et au pied des murs','Contrôle de la découpe   /   mêmes points')
petit(40,149,'LES 78 POINTS À L’ORIGINE DU DERNIER RACCORD')
sy(40,178,'En dégageant les fenêtres, la première découpe avait également retiré des surfaces voisines. Les faces du logis et du passage nord ont été rétablies à leur position d’origine. Les valeurs ci-dessous mesurent la distance verticale absolue au LiDAR, en mètres.',897,13.2,19.5)
for x,r in [(40,'Secteur'),(413,'Points'),(600,'Premier essai'),(766,'Après reprise'),(928,'Maximum final')]:
    texte(x,260,r,11.2,'B',gris,'l' if x==40 else 'r')
for i,d in enumerate(csv.DictReader(open('Mesures/controle-solins.csv'))):
    y=299+i*39
    if i%2==0:rect(35,y-23,905,34,'#eaeade')
    texte(40,y,d['ouvrage'],15,'R')
    for x,k in [(413,'n'),(600,'med_abs_essai'),(766,'med_abs_final'),(928,'max_abs_final')]:
        texte(x,y,d[k] if k=='n' else fr(d[k],3),14,'B',vert if x==766 else en,'r')
sy(40,368,'Les deux colonnes centrales indiquent des médianes. Les 78 points ont servi à détecter la découpe excessive.',885,11.7,17)
ligne(40,396,940,396)
petit(40,427,'BÂTI   /   201 627 POINTS')
petit(491,427,'SOL   /   209 340 POINTS')
texte(40,465,'1 007 écarts en moins',26,'S',vert)
texte(491,465,'44 écarts en plus',26,'S',rouge)
sy(40,496,'Au seuil d’un mètre, 1 191 points reviennent sous le seuil ou à sa hauteur et 184 le dépassent à présent. Le bilan sur les mêmes points passe de 25 660 à 24 653 dépassements.',408,13,19.5)
sy(491,496,'Sur les 48 nouveaux dépassements, la vue du ciel rencontre d’abord la villa dans 37 cas, un toit de rue dans huit cas et un muret dans trois cas. Quatre anciens dépassements disparaissent. Relire les niveaux inférieurs en coupe.',441,12.8,18.9)
debut('Les deux rives des murets','75 profils témoins   /   étude des rapprochements')
murs=json.load(open('Mesures/murs.json'))
for k,i in enumerate([2,43]):
    x=40+458*k
    m=murs[i];g=m['profil']
    petit(x,149,m['n']+'   /   '+('NORD-OUEST' if k==0 else 'VERSANT NORD'))
    rect(x,168,439,224,'#ffffff')
    def mx(t):return x+47+(t+3)*373/6
    def my(h):return 358-(h-g['min'])*165/(g['max']-g['min'])
    rect(mx(.1*g['lo']),193,mx(.1*g['hi'])-mx(.1*g['lo']),165,'#f9e4b9')
    for r in range(5):
        h=g['min']+(g['max']-g['min'])*r/4
        ligne(mx(-3),my(h),mx(3),my(h))
        texte(x+40,my(h)+4,fr(h,1),10,'R',gris,'r')
    for r in range(-3,4):texte(mx(r),379,r,10,'R',gris,'m')
    for j,c in [(1,rouge),(2,vert)]:
        courbe([None if v==None else (mx(t/10-3),my(v))for t,v in enumerate(g['courbes'][j])],c,1.9)
    for t,h,*rest in g['tirs']:
        cv.setFillColor(col(en));cv.circle(mx(t),H-my(h),1.85,fill=1,stroke=0)
    for j,(n,c) in enumerate([('CMN',rouge),('V57',vert),('LiDAR',en)]):texte(x+46+j*87,415,n,11,'B',c)
    sy(x,448,['Le creux de 6,51 m dans le modèle ne se retrouve pas dans le relevé CMN. Vérifier en priorité la paroi et le niveau de la terrasse inférieure.','La coupe croise un creux de 64 cm dans la V57 et de 30 cm dans le relevé CMN. Ici, supprimer une rive sans la voir de côté pourrait effacer un relief réel.'][k],432,12.7,18.2)
ligne(40,519,940,519)
sy(40,543,'Chaque coupe parcourt six mètres. La bande dorée délimite le creux central. Les points du laser sont pris à moins de 20 cm de l’axe. Les ordonnées sont en mètres NGF. Dans 67 coupes sur 75, le creux est absent aux mêmes coordonnées dans le relevé CMN. La résolution du relevé et le décalage des arêtes limitent la comparaison.',894,12.4,17.5)
debut('Le passage à vérifier en premier','G012   /   descente du cloître')
img('DC-Cloitre',40,133,440,293,True)
petit(40,447,'COUPE DU RELEVÉ  /  DRONES-CENTER  ·  CMN 2022')
prof=fiches[11]['profil']
petit(505,148,'SURFACE HAUTE   /   ALTITUDE NGF EN MÈTRES')
def xx(t):return 545+(t+9)*386/18
def yy(h):return 392-(h-prof['min'])*201/(prof['max']-prof['min'])
for h in [80,85,90,95]:
    ligne(545,yy(h),933,yy(h));texte(536,yy(h)+4,str(h),10,'R',gris,'r')
for t in [-9,-6,-3,0,3,6,9]:texte(xx(t),410,str(t),10,'R',gris,'m')
for j,c in [(1,rouge),(2,vert)]:
    courbe([None if v==None else (xx(k/10-9),yy(v))for k,v in enumerate(prof['courbes'][j])],c,1.8)
for t,h,*rest in prof['tirs']:
    cv.setFillColor(col(en));cv.circle(xx(t),yy(h),1.6,fill=1,stroke=0)
for j,(n,c) in enumerate([('CMN',rouge),('V57',vert),('LiDAR',en)]):texte(545+j*94,443,n,11,'B',c)
texte(40,491,'La voûte apparaît 4,46 m au-dessus du niveau relevé dans la cour.',22,'I',vert)
sy(40,522,'Dans cette zone, 49 échos de bâtiment et le relevé CMN convergent. La descente actuelle relie un palier et une volée. Avant de la déplacer, recaler le départ, le débouché et le profil de la voûte sur une coupe d’archive. Le tracé horizontal couvre 18 m. Le profil représente la première surface vue du ciel.',865,13,19)
for j in (0,1):
    debut('Les 54 repères de terrain','Table de lecture   /   '+str(j+1)+' sur 2')
    for x,t in [(40,'N°'),(97,'Secteur'),(394,'Nature'),(510,'Points'),(612,'V56'),(715,'V57'),(840,'CMN'),(938,'Bandes')]:
        texte(x,134,t,10,'B',rouge if x==612 else vert if x==715 else gris,'l'if x<500 else 'r')
    for i,r in enumerate(fiches[j*27:j*27+27]):
        y=157+15.4*i
        if i%2==0:rect(36,y-11.6,908,15.4,'#eeeade')
        co=[vert,rouge,en][r['etat']]
        texte(40,y,r['id'],9.7,'B',co)
        texte(97,y,r['nom'],10.1,'R',en,mx=292)
        texte(394,y,'Bâti' if r['classe']=='6' else 'Sol',10.,'R',gris)
        for x,k in [(510,'n'),(612,'abs_avant'),(715,'abs_apres'),(840,'cmn_abs')]:
            texte(x,y,r[k]if k=='n'else fr(r[k],3),9.9,'B'if k=='abs_apres' else 'R',vert if k=='abs_apres'else en,'r')
        texte(938,y,'Accord'if r['bandes']=='1' else 'À revoir',9.8,'R',gris,'r')
    sy(40,584,'Écarts absolus médians en mètres au LiDAR IGN. La colonne CMN mesure le relevé 3D de 2022 aux mêmes points. « Accord » indique la concordance des deux bandes sur le signal initial. Les couleurs renvoient à la carte de la page 3.',896,10.6,14,gris)
debut('Ce qui reste à vérifier','Priorités de la prochaine passe')
for j,(n,a,b)in enumerate([('01','Cloître et transept','G012 · Lever les deux extrémités du passage, confronter le profil du berceau au plan de coupe et contrôler la volée voisine. La voûte reste en place dans la V57.'),('02','Bourg oriental','G013 et G014 · Les écarts atteignent 4,11 et 3,54 m. Distinguer le toit absent, le décroché de façade et le niveau de la pente avant de déplacer les murs.'),('03','Couronnement des murs','75 profils rapprochés restent à relire. Les plus longs sont au nord de l’abbaye et sur le versant sud. Deux crêtes peuvent border un passage. Il faut une coupe et une vue à hauteur d’œil pour conclure.'),('04','Pièces cachées','2 645 objets géométriques ne touchent aucun pixel des 17 vues de contrôle. L’inventaire distingue aussi 72 objets hors projection et 43 hors rendu. Prévoir des parcours intérieurs et un contrôle des seuils.')]):
    y=158+j*112
    texte(40,y+13,n,30,'S',rouge)
    texte(110,y,a,21,'S',en)
    sy(110,y+27,b,789,13.2,19,gris)
    if j<3:ligne(110,y+83,937,y+83)
debut('Méthode et sources','Repères de lecture')
colonnes=[
[('TIRS VERTICAUX','La surface haute du modèle est échantillonnée tous les 10 cm. Le test retient les premiers retours IGN de classes 2 et 6 au-dessus de 6,20 m NGF. Autour du pixel, le relief sur neuf cases par neuf doit rester inférieur à 1,50 m et l’altitude minimale au-dessus de 6,10 m.'),
('DÉTECTION','Une maille d’un mètre doit réunir cinq points ou plus. La médiane signée atteint au moins un mètre en valeur absolue, avec une dispersion limitée. Il faut trois mailles voisines de même signe. Pour confirmer une alerte, chacune des deux bandes doit apporter au moins cinq retours, de même signe médian et à moins de 50 cm l’une de l’autre.'),
('INTERPRÉTATION','Une voûte, une corniche et la chaussée sous un toit peuvent occuper les mêmes coordonnées en plan. Le laser aide à régler la géométrie. Les écarts mesurés sur ces mêmes points ne constituent donc pas une validation indépendante.')],
[('MODÈLE DE TRAVAIL','Blender 4.5.17, Cycles et AgX. Les matériaux, le mobilier et certains profils sont des hypothèses. Les cadrages isolent une sélection du contexte. Les arbres peuvent être écartés pour la lecture des détails. Les 2 304 positions de la caméra du projet ont été contrôlées séparément.'),
('RÉFÉRENCES','© IGN, LiDAR HD, mission 25LHDEE du 4 mars 2026, dalle 0367-6847, Licence Ouverte 2.0. Coordonnées locales en Lambert-93, origine 367 760 / 6 846 810 m. Altitudes NGF-IGN69. Photogrammétrie Le Mont-Saint-Michel, Drones-Center pour le Centre des monuments nationaux, 2022, CC BY 4.0, recalée et projetée.'),
('OUVRIR LE DOSSIER','Décompresser le dossier de l’atelier et ouvrir Comparer.html. Les 54 coupes, la carte, les paires d’images, les tableaux et les sources restent disponibles hors ligne. Les conditions du projet et les licences des éléments tiers figurent dans DROITS.md et Droits/Atlas.md.')]]
for j,items in enumerate(colonnes):
    x=40+j*462;y=146
    for h,msg in items:
        petit(x,y,h)
        y=sy(x,y+23,msg,426,12.65,17.7)+38
cv.save()

