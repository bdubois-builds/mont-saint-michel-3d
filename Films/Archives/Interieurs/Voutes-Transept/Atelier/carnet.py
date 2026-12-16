"""Carnet de contrôle, à imprimer à 100 % sur papier A3 paysage."""
import csv,json,numpy as np
from pathlib import Path
D=Path(__file__).resolve().parents[1]
def lire(n):return json.loads((D/n).read_text())
I=lire('Relecture.json')
J=lire('Coupes.json');avant=lire('Documents/Avant.json')

C=lire('Controle.json');G=lire('Grilles.json')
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
fm.registerFont(TTFont('M',environ.get('DEJAVU','/usr/share/fonts/truetype/dejavu')+'/DejaVuSans.ttf'))
P=Canvas(str(D/'Voutes-Transept.pdf'),pagesize=(420*mm,297*mm),pageCompression=1,invariant=True)
P.setTitle('Les voûtes sous le transept • Le Mont-Saint-Michel');P.setAuthor('Mont-Saint-Michel • Atelier de restitution')
ink='#132F38';teal='#056760';bg='#F8F6F0';w='#FFFFFF';slate='#445F64';line='#C4CBC5';clay='#9A4127';ocher='#C37424'
color=dict(PM=ink,MV=teal,TC=clay)
def box(x,y,a,b,c=w):
    P.setFillColor(HexColor(c));P.rect(x*mm,(297-y-b)*mm,a*mm,b*mm,stroke=0,fill=1)
def txt(x,y,s,pt=10,font='R',c=ink,align='l',mx=None):
    s=str(s)
    if '−' in s:font='M'
    assert all(fm.getFont(font).face.charToGlyph.get(ord(c)) for c in s),s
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
    # Donner les pixels à ReportLab pour que le nom du dossier ne change pas le PDF.
    f=ImageReader(str(D/path));W,H=f.getSize()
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
    seg(16,279,404,279,line,.25);txt(16,286,'ATELIER DE RESTITUTION    /    TRANSEPT ET CRYPTES',8,'B',slate)
    txt(206,286,'Blender 4.5 LTS     •     Z du modèle en mètres     •     Sans rattachement au NGF',8.5,'R',slate,'c')
    txt(404,286,f'{j:02}    /    05',9,'B',ink,'r')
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


def end():P.showPage()
def fr(m,n=2):return ('%.*f'%(n,m)).replace('.',',').replace('-','−')
def vue(j,i,x,y,a,h=None):
    image('Rendus/%d-%04d.jpg'%(j,i),x,y,a,h or a*9/16)
def rep(x,y,t,v,c=teal):
    txt(x,y,v,19,'S',c);txt(x,y+6,t,9,'B',slate)
def inter(x,y,s,c=teal):
    txt(x,y,s,10,'B',c)
def table(x,y,largeurs,lignes,pas=10):
    for i,t in enumerate(lignes):
        if not i:box(x,y,sum(largeurs),pas,ink)
        elif i%2:box(x,y,sum(largeurs),pas,'#E9ECE5')
        u=x
        for j,(l,s) in enumerate(zip(largeurs,t)):
            txt(u+(l-3 if j else 3),y+pas/2+1.2,s,10,'B' if not i or not j else 'R',w if not i else ink,'r' if j else 'l',l-6)
            u+=l
        y+=pas
def cle(x,y,label,c,point=False):
    seg(x,y-1.1,x+8,y-1.1,c,.65,(1.7,1) if point else ());txt(x+10,y,label,9,'B',slate)

def section(x,y,n,z,t,clef,a,b,old=False):
    # Centre de l'extrait en N et en Z, dessin au 1/t.
    def F(m,h):return (x+(n-m)*1000/t,y+(z-h)*1000/t)
    fenetre(x-a/2,y-b/2,a,b)
    for h in range(70,82,2):seg(x-a/2,F(n,h)[1],x+a/2,F(n,h)[1],'#E1E7E2',.16)
    if old:
        for r in avant.values():
            for li in r:trace([F(*p) for p in li],'#CB9B88',.156)
    for k,c in [('reins',ocher),('dalle',ink),('TC',teal),('SM',bleu)]:
        for li in J[clef][k]:
            pts=[F(*p) for p in li]
            if k=='reins' and len(pts)>4:
                path=P.beginPath()
                for i,(u,v) in enumerate(pts):(path.lineTo if i else path.moveTo)(u*mm,(297-v)*mm)
                path.close();P.setFillColor(HexColor('#F0DEBD'));P.drawPath(path,stroke=0,fill=1)
            trace(pts,c,.186 if k!='reins' else .24)
    P.restoreState()
    return F
def feuille1():
    debut(1,'Les voûtes sous le transept','Abbaye  /  Étude des niveaux','Variante de travail    •    Niveaux à confirmer')
    image('Rendus/Ensemble-28.jpg',16,36,192,112)
    image('Rendus/Ensemble-24.jpg',212,36,192,112)
    inter(16,155,'NORD     /     Notre-Dame des Trente-Cierges')
    inter(212,155,'SUD     /     Saint-Martin',bleu)
    txt(208,155,'Sol  73,27 m',10,'B',teal,'r')
    txt(404,155,'Sol  72,53 m',10,'B',bleu,'r')
    titre(16,169,'Le sol de l’église reste à 80,61 m')
    cle(225,169,'Plancher',ink);cle(262,169,'Blocage restitué',ocher);cle(313,169,'Nord',teal);cle(337,169,'Sud',bleu)
    txt(404,169,'1 / 125',9,'B',slate,'r')
    box(16,174,388,83)
    F=section(210,215.5,0,76.26,125,'0.002',387,82)
    seg(210,178,210,250,line,.22,(2,1))
    txt(210,211,'Croisée',12,'S',slate,'c')
    txt(210,219,'Axe transversal',9,'R',slate,'c')
    for n,z,k,c in [(14.7078,73.27254,'7,34 m',teal),(-14.3944,72.5295,'8,08 m',bleu)]:
        X,Y=F(22 if n>0 else -22,z);u=F(n,80.61)[1]
        seg(X,Y,X,u,c,.32)
        for h in [Y,u]:seg(X-1.3,h,X+1.3,h,c,.36)
        txt(X+(3 if n>0 else -3),.5*(Y+u)+1.5,k,10,'B',c,'l' if n>0 else 'r')
    echelle(191,249,125)
    para(16,265,'Les deux sols sont rehaussés de 1,48 m. Les cintres conservent leur courbure. Les murs sous les arcs et le dessous des planchers absorbent la différence de hauteur.',252,10.6,5.2)
    txt(404,265,'Coupe dans les maillages de la variante',9,'B',slate,'r')
    txt(404,271,'Seuls les ouvrages étudiés sont représentés.',9,'R',slate,'r')
    end()
def feuille2():
    debut(2,'Ce que permet de lire la coupe','Référence  /  T478','Édouard Corroyer    •    vers 1873')
    box(16,36,216,140)
    image('Documents/T478-detail.png',20,40,208,96)
    image('Documents/T478-regle.png',78,139,92,13)
    leg(21,161,'COUPE TRANSVERSALE     /     ARCHIVES DE LA MANCHE     /     1 FI 5-478',204)
    txt(21,168,'Détail et règle extraits de la même feuille, reproduits ici à deux grossissements.',9,'R',slate)
    titre(244,43,'Les deux hauteurs de niveau')
    para(244,52,'La règle de 30 m occupe 323 pixels. Le trait du sol de l’église se lit à la ligne 1 223,5. Les deux traits inférieurs sont lus au même bord du dessin.',155,11.3,5.5)
    table(244,78,[66,45,49],[['Dans la feuille','Nord','Sud'],['Sol inférieur en px','1 302,5','1 310,5'],['Écart en px','79','87'],['De sol à sol','7,34 m','8,08 m'],['Ancien modèle','8,82 m','9,56 m'],['Écart à reprendre','1,48 m','1,48 m']],10.4)
    note(244,151,'Limite de lecture','Un pixel vaut environ 9 cm. Deux pixels représentent 19 cm. Le bord des traits et les ombres de la gravure limitent la précision historique.',155,clay)
    seg(16,184,404,184,line)
    titre(16,197,'Du dessin aux deux berceaux')
    table(16,205,[95,60,58],[['En mètres','Trente-Cierges','Saint-Martin'],['Sol précédent','71,793','71,050'],['Sol restitué','73,273','72,530'],['Hauteur nominale du berceau','6,316','6,966'],['Retrait des naissances','0,079','0,904'],['Épaisseur ajoutée sous le plancher','0,085','0,085']],10)
    note(244,209,'Choix de restitution','Le haut de l’intrados est repéré dans les premières lignes sombres du berceau, vers 1 234,5 au nord et 1 235,5 au sud. La lecture en travée diffère de celle sous les arcs doubleaux.',156)
    note(244,242,'Ce qui reste à confirmer','Une coupe cotée indépendante permettrait de contrôler les naissances et la composition du plancher. Le tracé en plan conserve le calage antérieur sur la planche XXXV de Paul Gout.',156,clay)
    end()
def detail(k):
    nord=k=='TC';j=28 if nord else 24
    c=teal if nord else bleu
    debut(3 if nord else 4,'Notre-Dame des Trente-Cierges' if nord else 'Saint-Martin','Bras nord  /  Scène 28' if nord else 'Bras sud  /  Scène 24','Relevé du modèle    •    1 / 70')
    a,b=((299,456) if nord else (598,1098))
    for i,y,st in [(a,37,'Montée du vestibule' if nord else 'Arrivée depuis les Gros Piliers'),(b,155,'Sous le doubleau peint' if nord else 'Retour ouest vers la Roue')]:
        vue(j,i,16,y,185);txt(16,y+110.5,st,10,'B',c)
        txt(201,y+110.5,'Image '+str(i),9,'R',slate,'r')
    box(209,37,195,162)
    mid=14.7078 if nord else -14.3944
    F=section(306,118,mid,75.87,70,'-2.0',193,159,True)
    X=224 if nord else 218
    for h,val,col in [(80.61,'80,61',ink),(73.27254 if nord else 72.5295,'73,27' if nord else '72,53',c),(71.793 if nord else 71.05,'71,79' if nord else '71,05',clay)]:
        y=F(mid,h)[1]
        seg(X,y,X+8,y,col,.25);txt(X,y-1.8,val,8.4,'B',col)
    echelle(366,194,70,2)
    leg(212,206,'TRAVÉE OUEST    /    À 2 M DE L’AXE')
    cle(292,206,'Précédent','#BC846A');cle(329,206,'Reprise',c);cle(361,206,'Blocage',ocher)
    if nord:
        note(211,219,'La courbure du doubleau est conservée','Le retrait de 7,9 cm se répartit dans les assises sous le départ de l’arc. La douelle peinte et ses rinceaux conservent leurs proportions. Le sol du vestibule reste à 70,35 m.',189,c)
        note(211,247,'Un escalier plus haut dans le même passage','La volée incurvée franchit 2,92 m en 17 marches de 17,2 cm. Le berceau suit la montée. L’échappée minimale relevée sur l’axe de la volée est de 2,70 m.',189,c)
    else:
        note(211,219,'Une reprise plus importante au sud','À hauteur de voûte constante, le relèvement du sol aurait entraîné un chevauchement de 29 cm avec l’ancien support. Les assises sous les cintres absorbent 90,4 cm. Le mobilier garde son échelle.',189,c)
        note(211,247,'Deux raccords à des paliers fixes','Depuis le coude des Gros Piliers, cinq marches montent vers la chapelle. À l’ouest, deux marches descendent vers la chambre de retour. Les paliers des salles voisines restent en place.',189,c)
    end()
def profil(j,x,y,wid,h,deb,fin,z0,z1):
    def tableur(chemin):
        with (D/chemin).open() as f:
            a=np.array([r[:6] for r in list(csv.reader(f))[1:]],float)
        return a[(a[:,0]>=deb)&(a[:,0]<=fin)]
    a=tableur('Trajet-%s-master.csv'%j);b=tableur('Documents/Avant-%s.csv'%j)
    def X(t):return x+(t-deb)/(fin-deb)*wid
    def Y(z):return y+h-h*(z-z0)/(z1-z0)
    box(x,y,wid,h)
    for i in range(int(z0)+1,int(z1),2):
        seg(x,Y(i),x+wid,Y(i),line,.17)
        txt(x-2,Y(i)+1,str(i),8,'R',slate,'r')
    fenetre(x,y,wid,h)
    for taux,c,e in [(b[:,3]-b[:,4],'#C78D73',.51),(a[:,3]+a[:,5],slate,.27),(a[:,3]-a[:,4],teal,.52),(a[:,3],bleu,.46)]:
        trace(zip(X(a[:,0]),Y(taux)),c,e)
    P.restoreState()
    for i in np.linspace(deb,fin,5).astype(int):
        txt(X(i),y+h+4.5,str(i),8,'R',slate,'c')
def feuille5():
    debut(5,'Contrôles avant intégration','Relecture du fichier enregistré','32 scènes    •    Blender 4.5 LTS')
    titre(16,44,'Hauteurs sur les parcours')
    cle(211,44,'Ancien sol','#C78D73');cle(249,44,'Sol repris',teal);cle(287,44,'Caméra',bleu);cle(321,44,'Premier obstacle au-dessus',slate)
    for x,j,d,f,z0,z1,t in [(23,28,225,505,69.5,80.5,'28    /    Du vestibule à la chapelle'),(222,24,465,1265,70,80,'24    /    Des Gros Piliers au retour ouest')]:
        inter(x,56,t,teal if j==28 else bleu)
        profil(j,x,61,179,54,d,f,z0,z1)
    txt(16,128,'Abscisses en images à 24 i/s. Les ordonnées sont les cotes Z du modèle en mètres. Les profils présentent les portions modifiées des deux parcours.',9.5,'R',slate)
    seg(16,135,404,135,line)
    titre(16,148,'La place entre voûte et plancher')
    titre(218,148,'Les passages après correction')
    table(16,156,[98,45,45],[['Dans les deux grilles centrales','Nord','Sud'],['Sondages par crypte','14 645','14 645'],['Intervalle initial minimal','1,976 m','1,194 m'],['Intervalle après reprise','0,491 m','0,534 m'],['Hauteur libre sur le parcours','2,234 m','2,193 m'],['Plus proche surface de la caméra','0,416 m','0,625 m']],10)
    note(218,162,'1 938 positions dans deux contextes','Les 768 images de la scène 28 et les images 371 à 1 540 de la scène 24 sont contrôlées dans leur scène et dans la scène générale. Les caméras des montages 25, 26 et 27 sont synchronisées sur la portion commune.',180)
    note(218,193,'Critères de passage','Une sonde centrale et deux sondes à 20 cm contrôlent le sol et le plafond. Seuils de contrôle de 1,95 m de hauteur libre et de 29 cm autour de la caméra. Aucune alerte résiduelle sur ces deux parcours.',180)
    note(16,229,'Sondages verticaux dans les travées','Les deux grilles couvrent chacune 7,20 × 5 m au pas de 5 cm. Sur 45 144 points complémentaires décalés de 2,5 cm, le remplissage rejoint le plancher sans dépasser sous la voûte. Les 4 456 sommets des 557 dalles conservent leurs coordonnées.',183,clay)
    note(218,229,'Portée de la vérification','À Saint-Martin, la hauteur libre sur les volées atteint au minimum 2,96 m à l’est et 2,16 m à l’ouest, sur trois lignes de mesure. L’appareil caché et les marches restent hypothétiques. Les cotes historiques restent à vérifier sur site. La stabilité structurelle n’est pas évaluée.',180,clay)
    txt(16,271,'Sources    É. Corroyer, coupe transversale, AD50, 1 Fi 5-478, vers 1873.    •    P. Gout, Le Mont-Saint-Michel, 1910, pl. XXXV.    •    Variante des cryptes, révision 893297d.',9,'R',slate)
    end()
feuille1();feuille2();detail('TC');detail('SM');feuille5();P.save()
