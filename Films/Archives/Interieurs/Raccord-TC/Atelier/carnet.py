"""Carnet A3 à taille réelle. Les dimensions graphiques sont en millimètres."""
from dessins import *
from reportlab.pdfgen.canvas import Canvas
from reportlab.lib.colors import HexColor
from reportlab.lib.units import mm
from reportlab.pdfbase import pdfmetrics as fm
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.lib.utils import simpleSplit, ImageReader
from os import environ
for name,font in [('R','Sans-Regular'),('B','Sans-Bold'),('S','Serif-Regular'),('T','Serif-Bold')]:
    fm.registerFont(TTFont(name,environ.get('NOTO','/usr/share/fonts/truetype/noto')+'/Noto'+font+'.ttf'))
P=Canvas(str(D/'Raccord-Trente-Cierges.pdf'),pagesize=(420*mm,297*mm),pageCompression=1,invariant=True)
P.setTitle('Du promenoir aux Trente-Cierges • Coupes de contrôle');P.setAuthor('Mont-Saint-Michel • Atelier de restitution')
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
    seg(16,279,404,279,line,.25);txt(16,286,'PROMENOIR    /    AVANT-SALLE    /    NOTRE-DAME DES TRENTE-CIERGES',8,'B',slate)
    txt(206,286,'Maquette e54be83     •     Étude géométrique et hypothèses historiques',8.5,'R',slate,'c')
    txt(404,286,f'{j:02}    /    07',9,'B',ink,'r')
def echelle(x,y,t=75,n=5):
    for k in range(n):box(x+k*1000/t,y,1000/t,1.05,ink if k%2==0 else line)
    txt(x,y-1.4,'0',7.5,'B');txt(x+n*1000/t,y-1.4,str(n)+' m',7.5,'B',ink,'r')
def past(x,y,k,c=ink,r=3):
    rond(x,y,r,c);txt(x,y+1.08,k,8.5,'B',w,'c')
def geom(k,x,y,a,b,t=75,rect=None,grid=True):
    l,p,r,q=rect or cp[k]['rect']
    u=1000/t;X=x+a/2-(l+r)*.5*u;Y=y+b/2+(q+p)*.5*u
    def pt(i,j):return X+i*u,Y-j*u
    box(x,y,a,b);fenetre(x,y,a,b)
    if grid:
        for i in range(math.ceil(l),math.floor(r)+1):trace([pt(i,p),pt(i,q)],'#E3E8E4',.12)
        for j in range(math.ceil(p),math.floor(q)+1):trace([pt(l,j),pt(r,j)],'#E3E8E4',.12)
    for n,tr in traits(k):trace([pt(i,j) for i,j in tr],color[n],.245 if k=='Plan' else .19)
    P.restoreState()
    return pt
def planche():
    debut(1,'Du promenoir aux Trente-Cierges','01    /    Localiser le passage','Échelle 1 / 75    •    Impression A3 à 100 %')
    pt=geom('Plan',16,35,388,132)
    fenetre(16,35,388,132)
    trace([pt(*p) for p in data['ligne']],teal,.35,(1.25,1))
    trace([pt(float(c['X']),float(c['Y'])) for c in cam],ocher,.66)
    for j in axes:
        trace([pt(*plan(j,Y)) for Y in (-4.6,4.94)],ink,.25,(2.6,1.1,.4,1.1))
        past(*pt(*plan(j,4.62)),j)
    P.restoreState()
    txt(20,44,'N',9,'B',teal,'c');trace([(20,55),(20,46),(18.9,49),(20,46),(21.1,49)],teal,.41)
    txt(20,160,'z',9,'B',teal,'c');txt(20,164,'+1,161',7,'B',teal,'c')
    for x,t,c in [(16,'Promenoir et abords',ink),(74,'Vestibule',teal),(112,'Chapelle et avant-salle',clay),(183,'Caméra',ocher)]:
        seg(x,173,x+6,173,c,.75);txt(x+8,174,t,9,'B',c)
    seg(225,173,233,173,teal,.4,(1.25,1));txt(235,174,'Axe du profil développé',9,'B',teal)
    echelle(334,174)
    pt=geom('Profil',16,180,388,98)
    for j in axes:
        x=chainage(j);trace([pt(x,0),pt(x,6.46)],slate,.19,(1,1));past(*pt(x,6.46),j)
    for v in (0,2,4,6):txt(29,pt(0,v)[1]+.9,'+'+str(v)+' m',8,'R',slate,'r')
    txt(402,275,'26,73 m',8,'B',teal,'r')
    P.showPage()
def sections():
    for i,group in enumerate(('ABCD','EFGH')):
        debut(i+2,['Du promenoir à la colonne','De l’arc rampant à la chapelle'][i],'02    /    Coupes transversales','1 / 75    •    Sud à gauche    /    Nord à droite')
        for j,k in enumerate(group):
            x=16+(j%2)*196;y=36+(j//2)*117
            box(x,y,192,114)
            past(x+6,y+6,k,teal)
            txt(x+12,y+7.5,cp[k]['titre'],13,'B');txt(x+187,y+7.5,'X   '+nb(cp[k]['x'],3)+' m',9,'R',slate,'r')
            pt=geom(k,x+3,y+10,186,93,75,[-5.6,-.28,5.6,6.65])
            for z in [0,2,4,6]:
                txt(x+14,pt(0,z)[1]+1,str(z),8,'R',slate,'r')
            for ii,v in enumerate(lignes(k)):
                l,r=map(float,[v['Limite_sud'],v['Limite_nord']]);z=float(v['Sol']);h=float(v['Hauteur_sur_sol'])
                a=(l+r)/2 if k in 'AD' else 0
                for u in (l,r):trace([pt(u,.91),pt(u,1.09)],teal,.36)
                trace([pt(l,1),pt(r,1)],teal,.38)
                trace([pt(a,z),pt(a,z+h)],teal,.23,(1,.6))
                for u in [z,z+h]:rond(*pt(a,u),.65,teal)
                b=pt((l+r)/2,1)
                box(b[0]-6,b[1]+1,12,4.2,w);txt(b[0],b[1]+4.1,nb(v['Largeur_1m']),9,'B',teal,'c')
                b=pt(a,.66*h);box(b[0]-5.6,b[1]-2.2,11.2,4.4,w);txt(b[0],b[1]+1.14,nb(h),9,'B',teal,'c')
                lab=('Sud   ' if ii==0 else 'Nord   ') if k in 'AD' else ''
                lab+='L₁   '+nb(v['Largeur_1m'],3)+'      L₂   '+nb(v['Largeur_1m90'],3)+'      H   '+nb(h,3)
                txt(x+5+ii*94,y+110,lab,8.8,'B',ink,'l',92)
            if k not in 'AD':echelle(x+145,y+109,n=3)
        txt(16,274,'En mètres. L₁ et L₂ sont les largeurs libres à +1,00 et +1,90. H mesure la hauteur entre sol et sous-face au droit du trait vertical. Mobilier inclus.',9,'R',slate)
        txt(404,274,'Grille de 1 m',9,'B',teal,'r')
        P.showPage()
def volume():
    debut(4,'La colonne de l’avant-salle','03    /    Écorché au droit de D','Demi-volume ouest    •    Vue vers le promenoir')
    image('Rendus/Coupe-D-1.jpg',16,36,252,154)
    txt(16,196,'La teinte terre cuite repère les chants et les coques visibles au plan D. Le parement ouest porte le passage C, à droite.',9,'R',slate)
    x=278
    txt(x,45,'Sous les deux voûtes',19,'S')
    a=para(x,55,'Dans cette vue, le nord se trouve à droite. La caméra arrive par le fond et contourne le fût sur ce même côté. Le passage au sud ne prolonge pas l’axe de la porte.',123,11.7,6)
    for j,(lib,l) in enumerate([('Diamètre du fût à un mètre','0,458 m'),('Passage sud à un mètre','2,984 m'),('Passage nord à un mètre','2,972 m'),('Sous la nervure nord','3,851 m')]):
        yy=a+7+j*12;seg(x,yy-6,404,yy-6,line,.23);txt(x,yy+1,lib,10);txt(403,yy+1,l,11,'B',teal,'r')
    para(x,a+60,'Le fût, la corbeille et les retombées forment un ensemble. Une reprise de sa position entraîne celle des voûtains et des deux murs percés.',124,11.5,5.9)
    txt(x,185,'COUPE-D.BLEND     /     PLAN DE COUPE À X = +0,16 m',9,'B',teal)
    seg(16,202,404,202,line)
    for x,n,title,desc in [(16,'01','Le seuil C','Relever les deux tableaux, leur biais et le sol des deux côtés du vantail. Mesurer la diagonale de chaque tableau à l’axe du fût.'),(148,'02','La retombée D','Mesurer le diamètre du fût hors base, le niveau du tailloir et la position de chaque naissance. Photographier les profils de face.'),(280,'03','Le couloir E–G','Lever l’arc rampant, le changement d’axe et le pied de la reprise de maçonnerie. Rattacher le seuil G au même niveau de référence que C.')]:
        txt(x,213,n+'     /     À RELEVER',9,'B',clay);txt(x,225,title,17,'S')
        para(x,236,desc,118,11,5.6)
    txt(16,273,'Les mesures sont calculées sur les mailles de base de la scène 00 avant biseaux, textures et déplacement de rendu. La coupe 3D est une illustration.',9,'R',slate)
    P.showPage()
def calage():
    debut(5,'Où placer le fût ?','04    /    Contrôle en plan','Trois feuilles    •    Deux auteurs')
    # Dans les trois extraits, le point est celui de la feuille avant la translation sur les piles.
    for i,(n,t) in enumerate([('D148','Corroyer   /   1873   /   AD50, 28 Fi 148'),('C16','Corroyer   /   1877   /   fig. 16'),('G392','Gout   /   1910   /   pl. XXXV')]):
        X=16+i*131
        p=image('Sources/'+n+'.jpg',X,36,126,55)
        a,b=cal[n]['brut'];u,v=p((a+5.8)*80,(5.2-b)*80)
        rond(u,v,3,None,w,1.1);rond(u,v,3,None,clay,.63)
        txt(X,97,n+'    '+t,9.3,'B',ink)
    txt(16,104,'Les cercles repèrent la colonne sur les extraits de l’atlas. Le graphique ci-dessous recale ensuite chaque feuille sur la file des piles du promenoir.',9,'R',slate)
    pt=geom('Plan',16,111,172,118,50,[-5.25,-2,3.35,3.9])
    fenetre(16,111,172,118)
    trace([pt(*p[:2]) for p in data['camera']],ocher,.79)
    for j,(n,c,x,y) in enumerate([('G392',clay,-4.4,2.86),('D148',ink,-1.9,3.38),('C16',teal,.13,2.42),('Modèle',ink,1.01,-1.16)]):
        m=pt(*([.16,.11] if j==3 else cal[n]['corrige']));a,b=pt(x,y)
        rond(*m,.229*20,None,c,.55)
        trace([m,(a,b)],c,.34);rond(*m,.7,c)
        box(a-8,b-3.4,16,5,w);txt(a,b+.25,n,9,'B',c,'c')
    P.restoreState()
    txt(20,225,'1 / 50    •    Trajet initial en ocre',8.5,'B',slate);echelle(141,224.5,50,2)
    x=197
    for j,t in enumerate(['Feuille','Piles','RMS¹','PR5 → fût','Écart²','Images³']):
        txt([x,244,277,323,361,403][j],117,t,9.2,'B',slate,'r' if j else 'l')
    for i,n in enumerate(['D148','C16','G392','Maquette']):
        y=129+11*i;seg(x,y-7,404,y-7,line)
        if i<3:
            c=cal[n];v=[n,c['n'],nb(c['rms'])+' m',nb(c['portee'])+' m',nb(c['delta_local'],3)+' m',len(controle['deplacements'][n]['intersections'])]
        else:v=[n,'5','—','14,50 m','—','0']
        for j,t in enumerate(v):txt([x,244,277,323,361,403][j],y,t,10,'B' if j in (0,4) else 'R',clay if j==4 else ink,'r' if j else 'l')
    para(x,174,'1    Écart quadratique moyen sur les piles, en retirant chacune à tour de rôle. Le quatrième appui est difficile à lire sur C16. La colonne n’entre jamais dans le calcul de la translation.',205,10,4.9)
    para(x,192,'2    Distance en plan entre les deux positions du fût après translation, à l’échelle et à l’orientation de l’atlas. PR5 désigne la dernière pile. Sa distance directe au fût reste la même après translation.',205,10,4.9)
    para(x,210,'3    Images sur 768 où le centre de la caméra de la scène 28 traverse un cylindre de rayon 0,229 m si on déplace le fût seul. G392 approche le passage à 0,46 m de l’axe du fût.',205,10,4.9)
    box(16,235,388,38,ink);txt(22,245,'L’hypothèse à vérifier',14,'B',w)
    para(22,254,'Un déplacement isolé coupe la trajectoire sur les deux feuilles de Corroyer. Elles ont le même auteur. Le pli de Gout traverse la liaison. Une similitude sur les piles seules donne encore 2,17 à 3,15 m d’écart. La prochaine mesure décisive est la distance directe de PR5 au fût, accompagnée de deux diagonales jusqu’à la porte C.',372,11,5.6,w)
    P.showPage()
def niveaux():
    debut(6,'Deux écarts de niveau à distinguer','05    /    Coupes d’archives','Lecture graphique    •    Images à des échelles différentes')
    for j,(n,t,pic,desc,m,note) in enumerate([
        ('C31','Aquilon et promenoir',(99,1170,882,638),'É. Corroyer, 1877, fig. 31, p. 109','6,45 m   /   6,36 m','Sur la coupe, 278 pixels séparent les sols. La barre des 10 m en mesure 431. La dénivellation de la scène 18 est proche de cette lecture. La travée de la gravure peut différer de A.'),
        ('T478','Sous le bras nord',(1050,1196,452,337),'É. Corroyer, vers 1873, AD50, 1 Fi 5-478','2,51 m   /   0,00 m','Sur la feuille, un degré relie deux niveaux espacés de 27 pixels. La barre des 30 m en mesure 323. La différence observée porte sur le flanc nord du transept, à distance du seuil C.')]):
        X=16+197*j
        p=image('Sources/'+n+'.jpg',X,36,191,120,pic)
        for u,v,z in ([ (370,1441,'P'),(370,1719,'A') ] if j==0 else [(1195,1330,'B'),(1360,1303,'H')]):
            a,b=p(u,v);seg(a-15,b,a+15,b,clay,.55);past(a+16,b,z,clay,2.9)
        txt(X,162,desc,9,'B',slate)
        txt(X+191,162,('P   Promenoir     A   Aquilon' if j==0 else 'B   Bas     H   Haut'),8,'B',clay,'r')
        txt(X,176,t,17,'S');txt(X+191,176,m,13,'B',teal,'r')
        txt(X+191,182,'DESSIN   /   MODÈLE',8,'B',teal,'r')
        para(X,191,note,188,11,5.5)
    seg(16,209,404,209,line)
    txt(16,220,'Un nivellement continu avant de dessiner les marches',15,'S')
    para(16,230,'Dans le master, le promenoir et la chapelle ont le même zéro local, à 70,35 m. Vers les Chevaliers, la scène 23 franchit un palier à +1,86 m puis redescend à zéro. Le dessin publié par Gout, tome II, p. 341, reprend Corroyer. Les états et les plans de coupe ne coïncident pas forcément avec les seuils du parcours.',222,10.4,5.25)
    para(16,257,'À contrôler au même instrument, du sol de PR5 aux seuils C et G, puis du palier des Chevaliers à la chapelle. Relever séparément l’ancien degré condamné décrit par Gout, t. II, p. 479–480.',222,10.4,5.25,teal,'B')
    box(249,215,155,57,'#E6ECE7');txt(255,225,'Précision de lecture',11,'B',teal)
    para(255,234,'Avec un déplacement de deux pixels par trait de sol, l’écart peut varier de 0,09 m sur C31 et de 0,37 m sur T478, à barre fixe. Le papier, la numérisation et l’identification des sols ajoutent d’autres incertitudes. Les deux cotes ne sont pas des altitudes mesurées.',142,10.1,5.2)
    P.showPage()
def visite():
    debut(7,'La traversée en 42 secondes','06    /    Variante de caméra Blender','1 008 images    •    24 i/s    •    Parcours de 31,04 m')
    for i,(n,t) in enumerate([(1,'Dernière travée'),(219,'Arrivée au vantail'),(329,'Vue vers la colonne'),(449,'Corbeille du fût'),(674,'Le seuil de la chapelle'),(970,'L’autel et le chevet')]):
        X=16+i%3*131;y=36+i//3*84
        image('Rendus/Traversee-'+str(n)+'.jpg',X,y,126,70.875)
        txt(X,y+77,t,10,'B',ink)
        txt(X+126,y+77,'N° '+str(n)+'    /    '+nb((n-1)/24,1)+' s',9,'R',slate,'r')
    seg(16,202,404,202,line)
    txt(16,213,'Du promenoir à la porte C',15,'S')
    para(16,223,'Les 145 premières positions reprennent les images 8 641 à 8 785 de la scène 27. Le raccord progresse sur quatre secondes, avec un passage de 18,8 à 22 mm. La suite reprend la visite de 32 s, en éloignant la caméra du premier banc de 16 cm au plus.',120,10.8,5.35)
    txt(147,213,'Dans le virage',15,'S')
    for i,(t,av,ap) in enumerate([('Images 650 à 759','Avant','Après'),('Axe à obstacle','0,319 m','0,416 m'),('Marge au rayon de 0,30 m','0,019 m','0,116 m'),('Hauteur dégagée','2,144 m','2,213 m')]):
        y=224+i*9.4
        txt(147,y,t,9.5,'B' if i==0 else 'R',slate)
        txt(240,y,av,10,'R',slate,'r');txt(268,y,ap,10,'B',teal,'r');seg(147,y+3,268,y+3,line)
    txt(278,213,'Portée du contrôle',15,'S')
    para(278,223,'À chaque image, 48 directions sont testées à huit hauteurs. Le sol et la sous-face sont sondés au centre et sur un cercle de 30 cm de rayon. Les minima de la variante sont aux images 724 et 698. Ces sondages discrets ne certifient pas l’accessibilité du site.',124,10.8,5.35)
    txt(16,273,'Épreuves fixes rendues avec Cycles. La caméra animée est dans Traversee.blend. Le master et les scènes 27 et 28 d’origine sont conservés.',9,'R',slate)
    P.showPage()
if __name__=='__main__':
    planche();sections();volume();calage();niveaux();visite();P.save()

