"""Carnet de contrôle, à imprimer à 100 % sur papier A3 paysage."""
from plans import *
from lecteur import cliches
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
P=Canvas(str(D/'Variante-Cryptes.pdf'),pagesize=(420*mm,297*mm),pageCompression=1,invariant=True)
P.setTitle('Les deux cryptes • Variante du master • Le Mont-Saint-Michel');P.setAuthor('Mont-Saint-Michel • Atelier de restitution')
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
    seg(16,279,404,279,line,.25);txt(16,286,'ATELIER DE RESTITUTION    /    TRANSEPT ET CRYPTES',8,'B',slate)
    txt(206,286,'Blender 4.5 LTS     •     Z du modèle en mètres     •     Sans rattachement au NGF',8.5,'R',slate,'c')
    txt(404,286,f'{j:02}    /    06',9,'B',ink,'r')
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
def accueil():
    debut(1,'Les deux cryptes du transept','Variante de travail   /   Blender 4.5','Notre-Dame des Trente-Cierges et Saint-Martin')
    vue(24,838,16,39,248,140)
    vue(28,275,268,39,136,68);vue(28,568,268,111,136,68)
    leg(16,185,'01    /    Saint-Martin depuis le vaisseau. À gauche, les marches vers les Gros Piliers.',240)
    leg(268,185,'02    /    Le degré nord et la chapelle des Trente-Cierges.',136)
    titre(16,202,'Une hypothèse que l’on peut parcourir')
    para(16,213,'La variante replace les deux chapelles sous les bras du transept. Au nord, neuf marches rejoignent le nouveau seuil. Au sud, deux paliers prolongent la liaison avec les Gros Piliers et la salle de la Roue. Les visites empruntent maintenant les passages reconstruits.',181,12,6.2)
    para(16,249,'Les cotes sont celles de la maquette. Le nombre de marches au nord, la courbe du passage, les appareils et les raccords de voûte sont des propositions à vérifier sur place.',181,10.8,5.2,slate)
    seg(209,198,209,267,line,.32)
    rep(220,207,'positions caméra distinctes','1 938');rep(316,207,'sondages sous la dalle','29 290')
    rep(220,232,'scènes conservées','32');rep(316,232,'vues calculées avec Cycles','12')
    note(220,252,'Point à arbitrer avant intégration','Vérifier les deux niveaux par rapport au dallage haut. La différence de hauteur entre les cryptes concorde avec la coupe, mais un décalage commun de 1,48 m subsiste.',184,clay)
    end()
def sources():
    debut(2,'Ce que donnent les documents','Lecture des archives','Plan de Gout et coupe de Corroyer')
    titre(16,44,'Le décalage des absides');titre(217,44,'La différence de niveau')
    f=image('Documents/G392.jpg',16,51,191,128,(654,530,894,599))
    for x,y,s in [(1015,1019,'N'),(1018,635,'S')]:
        u,v=f(x,y);rond(u,v,2.1,w,clay,.6);seg(u+3,v,u+21,v,clay,.5);past(u+23,v,s,clay,3.3)
    leg(16,185,'G392    /    Paul Gout, pl. XXXV, niveau du Promenoir après restauration, 1910. Nord en bas.',190)
    f=image('Documents/T478.jpg',217,51,187,97,(1207,1044,626,325))
    for u,v,x,y in [(1330,1223.5,1398,1223.5),(1630,1223.5,1716,1223.5),(1330,1302.5,1398,1302.5),(1630,1310.5,1716,1310.5)]:
        seg(*f(u,v),*f(x,y),clay,.65)
    leg(217,155,'T478    /    Édouard Corroyer, vers 1873. Archives de la Manche, 1 Fi 5-478. Nord à gauche.',187)
    para(217,165,'Entre le dallage de l’église et les deux sols, on lit 79 pixels au nord et 87 au sud. L’échelle de la feuille donne 323 pixels pour 30 mètres. Un déplacement de deux pixels sur chacun des traits change la différence de près de 37 cm.',186,10.7,5.1)
    table(16,193,[66,39,44,42],[['Milieux des cordes','Nord','Sud','Écart'],['Master Nord','+11,54 m','−12,61 m','24,15 m'],['Gout, calage local','+13,53 m','−14,71 m','28,24 m'],['Variante','+13,52 m','−14,71 m','28,23 m']])
    table(217,193,[70,38,37,42],[['Z du modèle','Nord','Sud','N moins S'],['Master Nord','70,35 m','71,05 m','−0,70 m'],['Coupe sur dalle haute','73,27 m','72,53 m','+0,74 m'],['Variante','71,79 m','71,05 m','+0,74 m']])
    note(16,243,'Même abscisse, parements différents','À 5,85 m à l’est de la croisée, on recoupe les parements à hauteur de passage. L’étude précédente mesurait 24,16 m à une autre hauteur. La dispersion de 28,24 à 29,08 m entre les trois plans anciens limite la précision de la comparaison.',190)
    note(217,243,'Choix de la référence verticale','Saint-Martin garde son sol et ses marches aux deux extrémités. On relève seulement le nord de 1,443 m. Ce choix restitue la différence entre les sols. Il laisse les deux chapelles plus basses que sur la feuille calée sur le dallage haut.',186)
    end()
def section():
    debut(3,'Entre les voûtes et le dallage haut','Coupe transversale','Échelle 1/100 sur A3    •    Nord à gauche')
    x0=210;z0=160
    def uv(n,z):return (x0-10*n,z0-(z-69)*10)
    fenetre(16,38,388,129);box(16,38,388,129)
    for z in range(70,82,2):seg(16,uv(0,z)[1],404,uv(0,z)[1],line,.13)
    for k,l in lire('Section.json').items():
        for q in l:trace([uv(*v) for v in q],dict(TC=teal,SM=clay,dalle=ink)[k],.15)
    for n,z in [(14.708,71.793),(-14.394,71.05)]:
        seg(*uv(n+2.13,z+1.4795),*uv(n-2.13,z+1.4795),bleu,.46,(1.55,.88))
    P.restoreState()
    for z in range(70,82,2):txt(210,uv(0,z)[1]-1.2,'Z '+str(z),8,'B',slate,'c')
    inter(16,180,'NORD    /    Trente-Cierges',teal);inter(307,180,'SUD    /    Saint-Martin',clay)
    cle(136,180,'Sols lus sur T478, si Z haut = 80,61 m',bleu,True)
    echelle(182,158,100,5)
    table(16,193,[72,48,48,54],[['Mesure sur la grille','Nord','Sud','Unité'],['Sondages par crypte','14 645','14 645','points'],['Intervalle minimal','1,976','1,194','mètres'],['Intervalle médian','2,087','1,373','mètres'],['Sous-face du plancher','80,310','80,310','Z modèle']])
    para(16,252,'Chaque grille de 7,20 × 5,00 m est centrée sur la nef de sa chapelle. Le pas est de 5 cm. Les mesures utilisent le sommet des mailles sélectionnées et le dessous de la dalle. L’intervalle ne renseigne ni le matériau ni le remplissage réel.',220,10.4,5)
    note(250,196,'Lecture de la coupe','La coupe passe par la croisée, perpendiculairement à la nef haute. On isole les corps de voûte et les sols. Les blancs entre les traits ne décrivent pas des salles vides.',152)
    note(250,232,'Pourquoi ne pas remonter aussi le sud ?','Une translation verticale commune de 1,48 m dépasserait de 29 cm l’intervalle minimal trouvé au sud. Il faut vérifier la hauteur des voûtes et les épaisseurs de plancher avant de toucher au master de référence.',152,clay)
    end()
def plan(j):
    nord=j==28
    sc=110 if nord else 140
    axe=(-4.8,14.09) if nord else (-1.8,-13.46)
    num=4 if nord else 5
    debut(num,'Le degré des Trente-Cierges' if nord else 'Les deux paliers de Saint-Martin','Parcours nord' if nord else 'Parcours sud',f'Plan au 1/{sc} sur A3    •    Nord en haut')
    c=C[str(j)];a=trajet(j);v=origine(j)[c['i0']-1:c['i1']]
    def pos(p):return 139+(p[0]-axe[0])*1000/sc,101-(p[1]-axe[1])*1000/sc
    def chemin(l,c,ep,d=()):trace([pos(z) for z in l],c,ep,d)
    fenetre(16,39,247,125);box(16,39,247,125)
    for u in range(-20,20,2):
        chemin([(u,-26),(u,24)],'#E5E9E5',.12);chemin([(-20,u),(18,u)],'#E5E9E5',.12)
    for g,n,l in lire('Origine.json')[str(j)]:
        if g=='chapelle' or 'passage' in n or 'chambre et' in n:
            for r in l:chemin(r,'#B6AA9C',.145)
    chemin(v,'#9B8472',.32,(1.6,.9))
    for g,n,l in lire('Plans.json')[str(j)]:
        for r in l:chemin(r,dict(chapelle=teal,greffe=clay,acces=ink)[g],.178)
    chemin(a[:,1:3],w,1.12);chemin(a[:,1:3],clay,.59,(1.28,.67))
    vues=[275,451,568] if nord else [598,838,1218]
    for ii,i in enumerate(vues,1):past(*pos(a[i-c['i0'],1:3]),ii,clay,2.85)
    P.restoreState()
    echelle(21,159,sc)
    cle(16,171,'État précédent','#AB9781');cle(74,171,'Accès conservés',ink);cle(132,171,'Chapelle',teal);cle(185,171,'Raccord et trajet',clay)
    for i,im in enumerate(vues,1):
        y=39+(i-1)*80
        vue(j,im,273,y,131,68);past(278,y+5,i,clay)
        leg(273,y+73,'Image '+str(im)+'    /    '+cliches[j][im],130)
    titre(16,185,'Profil du trajet de caméra')
    txt(263,184,'Distance au sol en mètres   /   Hauteurs amplifiées',8.5,'R',slate,'r')
    x=abscisse(a)
    def pt(u,h):return 30+225*u/x[-1],228-(h-69)*3.33
    box(16,190,247,44)
    for z in (70,72,74,76,78,80):
        h=pt(0,z)[1];txt(27,h+.86,str(z),7,'R',slate,'r');seg(30,h,255,h,line,.13)
    for u in range(0,int(x[-1])+1,5):
        x1=pt(u,69)[0];txt(x1,232,str(u),7,'R',slate,'c')
    for ar,cc in zip(releve(a),(teal,ink,clay)):
        trace([pt(*q) for q in ar],cc,.33)
    cle(16,240,'Sol',teal);cle(52,240,'Caméra',clay);cle(97,240,'Première surface haute',ink)
    leg(189,240,'Longueur 3D    /    '+fr(c['longueur'])+' m',70)
    if nord:
        note(16,251,'Neuf contremarches de 16 cm','Le passage tourne en montant. Les nez sont espacés de 33 cm en projection est. L’échappée sur l’axe dépasse 2,75 m.',116)
        note(144,251,'Sur le palier haut','La porte est 1,98 m plus au nord. Trois bancs ont reculé de 24 cm vers le mur pour dégager l’approche.',119)
    else:
        note(16,251,'La chapelle garde sa hauteur','Deux tronçons de 2,09 m prolongent les paliers. Un retrait local du mur du Saut-Gaultier dégage le retour ouest.',116)
        note(144,251,'Trois volées conservées','Depuis le déambulatoire, on descend 5 marches. On en monte 9 côté ouest, puis 15 descendent vers la Roue.',119)
    end()
def bilan():
    debut(6,'Contrôler les passages','Vérification du fichier enregistré','Scènes 24 à 28    •    24 images par seconde')
    for i,(j,r) in enumerate([(24,508),(24,625),(24,1052),(24,1295)]):
        x=16+i*98
        vue(j,r,x,39,94)
        leg(x,98,str(r)+'    /    '+cliches[j][r],94)
    titre(16,115,'Contrôle à chaque image')
    table(16,122,[88,59,59],[['Mesure','Nord','Sud'],['Images examinées','1 à 768','371 à 1 540'],['Positions distinctes','768','1 170'],['Marge minimale de la caméra','0,416 m','0,624 m'],['Image la plus proche','467','630'],['Hauteur minimale sur trois sondes','2,287 m','2,453 m'],['Vitesse maximale de la caméra','0,90 m/s','1,45 m/s']],9.5)
    note(16,200,'Deux lectures de chaque mouvement','Les sondes sont lancées dans la scène de visite puis dans la géométrie de la scène 00, après réouverture du fichier sauvegardé. La marge est la distance entre le centre de la caméra et la face la plus proche. La hauteur est mesurée verticalement au centre et à 20 cm de part et d’autre.',202)
    note(16,243,'Limites du contrôle','Les mailles de base sont testées sans les modificateurs de rendu. Les sondes portent sur les parcours indiqués. Elles ne certifient ni l’absence de tout croisement entre murs ni les conditions de circulation du monument.',202,clay)
    titre(236,115,'Un mouvement, quatre départs')
    table(236,122,[79,44,45],[['Scène et origine','Début','Fin'],['24    Gros Piliers','396','1 441'],['25    Hôtes','1 980','3 025'],['26    Réfectoire','4 188','5 233'],['27    Cloître','5 484','6 529']],9.5)
    para(236,178,'Après compensation des décalages, position et direction coïncident sur les 1 046 images du passage sud reprises dans les quatre parcours. Les durées de visite restent identiques.',168,10.8,5.3)
    note(236,205,'Pour examiner le modèle','Ouvrir Parcours.html pour suivre la caméra et retrouver les images témoins. Dans Blender, ouvrir la scène 28 pour le nord ou la scène 24 pour le sud. Les ajouts portent le préfixe V.',168)
    note(236,241,'Priorité pour le prochain relevé','Sur chaque bras, relever le sol de l’église, la clé du berceau et le seuil bas dans le même repère. Mesurer ensuite chaque palier et la première marche.',168,clay)
    end()
accueil();sources();section();plan(28);plan(24);bilan();P.save()
