"""Carnet de lecture de la maquette. Conserve les proportions de chaque photographie."""
from reportlab.pdfgen import canvas
from reportlab.lib.colors import HexColor
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.lib.utils import simpleSplit,ImageReader
from album import R,S,D,lire,programme
from pathlib import Path
import sys
F=Path('/usr/share/fonts/truetype/liberation')
for n,sty in [('s','Sans-Regular'),('b','Sans-Bold'),('r','Serif-Regular'),('i','Serif-Italic')]:
    pdfmetrics.registerFont(TTFont(n,str(F/('Liberation'+sty+'.ttf'))))
W,H=960,665
bg='#f6f4ee';ink='#132e35';slate='#435c61';gold='#e8c788';terr='#9a481c';paper='#ffffff';faint='#d3dad5'
v={q['id']:q for q in programme()}
refs=lire(D/'photos.json');cal=lire(D/'calage.json');op=lire(D/'operations.json')
def titre_url(url,x,y,w,h):c.linkURL(url,(x,H-y-h,x+w,H-y),relative=0,thickness=0)
def rect(x,y,w,h,color):
    c.setFillColor(HexColor(color));c.rect(x,H-y-h,w,h,fill=1,stroke=0)
def trait(x,y,w,color=faint):rect(x,y,w,.8,color)
def tx(x,y,t,sz=13,face='s',co=ink,align='g',lim=None):
    w=pdfmetrics.stringWidth(t,face,sz)
    if lim and w>lim:raise AssertionError((t,w,lim))
    if align=='d':x-=w
    if align=='c':x-=w/2
    assert x>=-1 and x+w<=W+1 and 0<y<H-2,(t,x,y,w)
    c.setFont(face,sz);c.setFillColor(HexColor(co));c.drawString(x,H-y,t)
    return w
def para(x,y,w,t,sz=14,dy=20,co=ink,face='s',maxy=615):
    for ligne in simpleSplit(t,face,sz,w):
        assert y<=maxy,(c.getPageNumber(),y,ligne)
        tx(x,y,ligne,sz,face,co,lim=w+1)
        y+=dy
    return y
def image(f,x,y,w,h,mode='fit'):
    iw,ih=ImageReader(str(f)).getSize()
    s=(min if mode=='fit'else max)(w/iw,h/ih)
    x0,y0=x+(w-iw*s)/2,y+(h-ih*s)/2
    c.saveState();b=c.beginPath();b.rect(x,H-y-h,w,h);c.clipPath(b,stroke=0)
    c.drawImage(str(f),x0,H-y0-ih*s,width=iw*s,height=ih*s)
    c.restoreState()
def crop(f,x,y,w,h,source):
    u,b,l,q=source
    iw,ih=ImageReader(str(f)).getSize()
    s=min(w/l,h/q)
    x0=x+(w-s*l)/2-u*s;y0=y+(h-s*q)/2-b*s
    c.saveState();p=c.beginPath();p.rect(x,H-y-h,w,h);c.clipPath(p,stroke=0)
    c.drawImage(str(f),x0,H-y0-ih*s,width=iw*s,height=ih*s);c.restoreState()
    return lambda a,b:(x0+s*a,y0+s*b)
def im(n,k='apres'):
    return R/k/(v[n]['cle']+'.png')
def photo(k):return R/'photos'/(k+'.jpg')
def plan(k):return R/'plans'/('corroyer-1877-fig-%d.jpg'%k)
def start(z,t,ref=''):
    c.bookmarkPage('p'+str(c.getPageNumber()));c.addOutlineEntry(t,'p'+str(c.getPageNumber()))
    rect(0,0,W,H,bg)
    tx(42,35,z.upper(),11,'b',terr)
    tx(918,35,ref.upper(),10,'b',slate,'d')
    tx(41,85,t,38,'r',lim=876)
def fin(leg='',credits=()):
    trait(42,624,876)
    tx(42,645,'MONT-SAINT-MICHEL    /    ARCHES ET VERRIÈRES',9.3,'b',slate)
    tx(918,646,'%02d'%c.getPageNumber(),13,'b',slate,'d')
    x=298
    if leg:
        x+=tx(x,645,leg,10.2,'s',slate)+14
    for k in credits:
        p=refs[k]
        w=tx(x,645,k+'   '+p['author'].split(' (')[0],10.2,'s',slate)
        titre_url(p['source_url'],x,632,w,17);x+=w+9
        w=tx(x,645,p['license'].split(' (')[0],10,'b',terr);titre_url(p['license_url'],x,632,w,17);x+=w+18
    assert x<908,x
    c.showPage()
def plaque(f,x,y,w,h,t,leg='',contour=True):
    if contour:rect(x,y,w,h,'#12232a')
    image(f,x,y,w,h)
    tx(x,y+h+20,t.upper(),10.2,'b',terr,lim=w+1)
    if leg:para(x,y+h+41,w,leg,13,17,slate,maxy=609)
def note(x,y,w,tag,t):
    tx(x,y,tag.upper(),10.4,'b',terr)
    return para(x,y+23,w,t,14,20,ink)
def trip(n,t,lecon,texte,reserve,ref=None,finim='apres'):
    a=v[n];ref=ref or a['photo']
    start(a['lieu'],t,'Étude %02d   /   %s'%(n,ref))
    for j,(f,b) in enumerate([(photo(ref),'Document  ·  '+ref),(im(n,'avant'),'Blender  ·  avant'),(im(n,finim),'Blender  ·  après'+('  /  détail' if finim=='details' else ''))]):
        plaque(f,42+296*j,112,284,321,b)
    tx(42,501,lecon,23,'r',lim=870)
    para(42,532,532,texte,14,19)
    rect(592,515,2,84,terr);para(610,532,303,reserve,13.4,18.5,slate)
    fin(credits=[ref])
def pair(n,t,lecon,texte,reserve):
    a=v[n];start(a['lieu'],t,'Étude %02d   /   Cycles'%n)
    plaque(im(n,'avant'),42,114,431,313,'Avant   /   version Drone')
    plaque(im(n),487,114,431,313,'Après   /   version Arches')
    tx(42,495,lecon,23,'r',lim=870)
    para(42,526,536,texte,14,19)
    rect(592,510,2,92,terr);para(610,526,306,reserve,13.5,18,slate)
    fin('Mêmes position, objectif, exposition et éclairage.')
def couverture():
    c.bookmarkPage('debut');c.addOutlineEntry('Arches et verrières','debut')
    rect(0,0,W,H,ink)
    image(im(5,'details'),420,0,540,H,'plein')
    tx(40,55,'MONT-SAINT-MICHEL',12,'b',gold)
    trait(40,77,326,'#688187')
    tx(39,214,'Arches',68,'r',bg)
    tx(39,282,'et verrières',64,'i',bg)
    para(42,350,316,'Du dessin des plombs à la taille des pierres',23,28,gold,'r')
    para(42,477,323,'Une lecture de l’abbaye à partir des plans de Corroyer, des photographies et des deux états de la scène Blender.',15,22,bg)
    trait(42,578,324,'#688187')
    tx(42,604,'33 CADRAGES   /   26 RÉFÉRENCES VISUELLES',10,'b',gold)
    tx(42,628,'14 décembre 2026    ·    Blender 4.5 LTS',12,'s',bg)
    rect(641,610,300,32,ink);tx(791,630,'05     /     Transept nord, détail du rendu corrigé',11,'s',bg,'c')
    c.showPage()
def nord():
    start('Transept nord','Deux hauteurs de lancettes','Études 04, 05 et 30   /   E033')
    plaque(photo('E033'),42,114,294,397,'Photo du jardin  ·  E033')
    plaque(im(5,'avant'),350,114,276,276,'Avant  ·  quatre hauteurs identiques')
    plaque(im(5),641,114,276,276,'Après  ·  deux paires distinctes')
    para(350,450,566,'Les deux lancettes proches du bord sont plus basses et plus fines que les deux autres. Leurs fers transversaux, en revanche, courent au même niveau sur toute la largeur de la baie.',16,22,ink,'r')
    trait(350,524,566)
    note(350,545,566,'Dans la maquette','Les côtés passent à 1,15 × 5,77 m, le centre à 1,46 × 6,025 m. Les cotes sont estimées. Les parements, les moulures et le verre se déplacent ensemble.')
    para(42,567,287,'Le verre extérieur reste plus sombre sur le rendu sous le soleil du sud-ouest.',13,18,slate)
    fin(credits=['E033'])
def calage():
    start('Transept nord','Où la projection se rapproche','Étude 30   /   12 points')
    for j,k in enumerate(('avant','apres')):
        x=42+j*445;yy=113;co=['#ff9452','#65f4f1'][j]
        pos=crop(photo('E033'),x,yy,431,252,(38,258,344,201))
        for p in cal['points']:
            for (x0,y0),(x1,y1) in zip(p['observation'],p[k]['projection']):
                u,w=pos(x0,y0);a,b=pos(x1,y1)
                c.setStrokeColor(HexColor(co));c.setLineWidth(1.1);c.line(u,H-w,a,H-b)
                c.setFillColor(HexColor(paper));c.setStrokeColor(HexColor(ink));c.setLineWidth(.7);c.circle(u,H-w,3.2,stroke=1,fill=1)
                c.setStrokeColor(HexColor(co));c.setLineWidth(2.1)
                for s in [1,-1]:c.line(a-3.4,H-b-s*3.4,a+3.4,H-b+s*3.4)
        tx(x,395,['Avant','Après'][j]+'     /     '+('%.2f'%cal['moyenne_px'][k]).replace('.',',')+' px en moyenne',22,'r')
    para(42,427,870,'Les points blancs indiquent les observations sur la photographie. Les croix situent les contours théoriques du verre dans chaque état du modèle. Les mesures utilisent l’image de 658 × 900 pixels, ici présentée en détail.',14,19,slate)
    trait(42,473,876)
    note(42,499,418,'Le calcul','Onze repères fixent la caméra. Les quatre pointes sont mesurées en deux dimensions et huit bords en abscisse, à hauteur constante. Dix écarts diminuent. Sur la dernière lancette, la pointe passe de 10,5 à 10,9 px et le bord droit de 0,4 à 5,1 px.')
    note(494,499,422,'La limite','La photo sert à la fois au choix des largeurs et au calcul. La caméra reste estimée, avec un écart moyen de 4,87 px sur ses propres repères. Les écarts du clocher et de la toiture sont visibles sur la vue complète du jardin.')
    fin('Détails annotés',credits=['E033'])
def oblique():
    start('Transept nord','Un second angle depuis le cloître','Contrôle oblique   /   E030')
    d=lire(D/'oblique.json')
    for j,k in enumerate(('avant','apres')):
        x=42+j*445;yy=112;co=['#ff9452','#65f4f1'][j]
        pos=crop(photo('E030'),x,yy,431,273,(305,163,344,218))
        for x0,y0 in d['reperes']:
            u,w=pos(x0,y0)
            c.setStrokeColor(HexColor('#ffdf6c'));c.setLineWidth(1.5);c.rect(u-3,H-w-3,6,6,stroke=1,fill=0)
        for (x0,y0),(x1,y1) in zip(d['observation'],d[k]['projection']):
            u,w=pos(x0,y0);a,b=pos(x1,y1)
            c.setFillColor(HexColor(paper));c.setStrokeColor(HexColor(ink));c.setLineWidth(.7);c.circle(u,H-w,2.65,stroke=1,fill=1)
            c.setStrokeColor(HexColor(co));c.setLineWidth(1.8)
            for sign in [-1,1]:c.line(a-2.7,H-b-sign*2.7,a+2.7,H-b+sign*2.7)
        tx(x,415,['Avant','Après'][j]+'     /     '+('%.2f'%d[k]['moyenne_px']).replace('.',',')+' px en moyenne',21,'r')
    para(42,447,868,'Les quatre carrés jaunes suivent les fers des lancettes latérales. Ils fixent le plan du verre dans cette photo de 900 × 643 pixels. Les croix indiquent les projections. Les douze points blancs sont les contours observés.',13.6,18,slate)
    trait(42,486,876)
    note(42,512,418,'Un autre cliché','Les proportions avaient été fixées sur E033. Sur E030, la moyenne passe de 3,52 à 1,20 px pour les sommets et de 2,99 à 1,04 px pour les bords. Le calcul ne mesure pas le relief des moulures.')
    note(492,512,425,'Sensibilité du pointage','En faisant varier les coordonnées de chaque repère de ±1 px, les 2 000 essais donnent un écart moyen plus faible après correction. Ce résultat dépend du choix des repères et du plan de projection.')
    fin('Détails annotés',credits=['E030'])
def pignons():
    start('Réfectoire','Deux pignons, deux dessins','Études 21 et 22   /   R033 et R008')
    for j,(n,k,a,b) in enumerate([(21,'R033','À l’ouest','Le panneau supérieur de la porte forme désormais un trèfle. Les moulures et les plombs tracent ses trois lobes. Le pignon extérieur est indépendant.'),(22,'R008','À l’est','Les deux baies se resserrent au sommet, au-dessus des lobes latéraux. Les barres surnuméraires ont été retirées et le panneau bas reçoit son propre fer.')]):
        y=114+j*251
        for m,(f,h)in enumerate([(photo(k),k),(im(n,'avant'),'Avant'),(im(n),'Après')]):
            plaque(f,42+m*197,y,184,210,h)
        tx(647,y+41,a,25,'r');para(647,y+74,265,b,14,20)
    fin(credits=['R033','R008'])
def cloitre():
    start('Cloître','Vérifier la trame avant de sculpter','Galerie est   /   géométrie')
    plaque(plan(68),42,110,196,294,'Fig. 68  ·  plan',contour=False)
    plaque(plan(69),253,110,196,294,'Fig. 69  ·  coupe',contour=False)
    plaque(photo('C049'),464,110,202,294,'C049  ·  galerie')
    plaque(im(25),681,110,237,294,'25  ·  après')
    note(42,470,413,'Deux mesures sur les gravures','Le pas des travées se lit à environ 1,04 m sur le plan, pour 1,047 m dans la maquette. La montée de l’arc avoisine 0,60 m sur la coupe, pour 0,612 m dans la scène. La précision de la gravure permet de conserver les axes actuels.')
    note(483,470,430,'Deux files de colonnettes','Les diagonales portent de petits voûtains entre les deux rangs décalés. Les boutons descendent de 59 mm pour se détacher sous les pointes. Les fûts, la largeur des passages et le niveau des tailloirs sont conservés.')
    fin('É. Corroyer, 1877, p. 179 et 181.',credits=['C049'])
def ogive():
    start('Chœur','La naissance des arcs, au millimètre','11 grandes arcades   /   22 contacts')
    plaque(im(13,'details'),42,112,422,278,'13   /   Grandes arcades du rond-point')
    tx(493,133,'À la rencontre du pilier',23,'r')
    y=para(493,162,418,'La coupe oblique du premier segment laissait un vide triangulaire contre le haut du montant. Le noyau de la voussure a été remis à plat puis engagé de 2 mm dans le support.',14,20)
    tx(493,272,'27 254',33,'r',terr)
    tx(714,272,'0',33,'r',ink)
    tx(493,295,'RAYONS TRAVERSANTS AVANT',10,'b',slate)
    tx(714,295,'APRÈS CORRECTION',10,'b',slate)
    para(493,330,410,'Sur les 445 632 sondes, les 22 contacts présentaient des passages. Aucun ne subsiste dans les mêmes grilles après réouverture de la scène.',14,20)
    trait(42,427,876)
    for i,k in enumerate(['avant','apres']):
        x=42+445*i;y=470
        tx(x,456,['Avant    /    naissance gauche, travée 00','Après    /    même coupe'][i],13,'b')
        rect(x,y,422,62,'#25444c')
        for p in range(1,9):rect(x+p*50,y,.6,62,'#4a6870')
        trait(x,y+31,422,'#8ca2a2')
        for j,ligne in enumerate(lire(D/('coupes-'+k+'.json'))['vides']['00-G']):
            for a,b in ligne:rect(x+a,y+(47-j)*62/48,b-a,62/48+.04,'#ffb354')
    para(42,561,870,'En or, les sondes qui traversent le noyau isolé. Chaque grille mesure 422 × 24 mm, au pas de 1 mm en largeur et de 0,5 mm en hauteur. La hauteur est amplifiée pour la lecture. Les parements rapportés et les piles voisines sont exclus du test et peuvent masquer le défaut dans le rendu.',13.2,18,slate)
    fin('Vérification locale des maillages sur deux fichiers Blender.')
def verre():
    start('Chœur','Retrouver les nuances du verre','Études 15, 16 et 17   /   A024 et A073')
    for i,(f,t)in enumerate([(photo('A024'),'A024  ·  vers la voûte'),(im(15),'15  ·  après'),(photo('A073'),'A073  ·  contre-jour'),(im(16),'16  ·  après')]):
        plaque(f,42+221*i,110,212,258,t)
    note(42,433,406,'27 430 pièces de verre','Sur 15 039 pièces, la nuance négative aboutissait à la première couleur du dégradé extérieur. Le matériau répartit désormais les valeurs des deux signes. Une légère variation de surface accompagne chaque teinte.')
    note(492,433,414,'47 baies','Onze verrières hautes, onze panneaux du triforium et vingt-cinq baies de chapelles utilisent ce matériau. Le réseau extérieur suit les diagonales des plombs qui étaient visibles principalement depuis l’intérieur.')
    para(42,578,871,'Le contre-jour de la photo A073 est plus marqué. Les lumières et le réglage général du film restent en place pour conserver la continuité de la traversée.',13.6,18,slate,'i')
    fin(credits=['A024','A073'])
def chevet():
    start('Chevet','Les deux étages des arcs-boutants','Études 31 et 32   /   E027')
    plaque(photo('E027'),42,108,264,291,'E027  ·  contre-plongée')
    plaque(im(31,'avant'),321,108,233,291,'31   /   avant')
    plaque(im(31),569,108,233,291,'31   /   après')
    tx(823,154,'26',32,'r');tx(823,175,'VOLÉES',10.2,'b',terr)
    tx(823,240,'640',32,'r');tx(823,261,'CLAVEAUX',10.2,'b',terr)
    tx(823,326,'199',32,'r');tx(823,347,'DALLES',10.2,'b',terr)
    note(42,464,408,'Le profil','Les claveaux suivent les boudins et deux ressauts forment l’ombre sous la rive. Les dalles du dessus ont deux pentes et un larmier sous leur débord. Leur découpe reste une interprétation des photographies et du survol.')
    note(484,464,428,'Le contact','Sur cinq axes, la coupe du mur avait entamé les premières pierres. Dix sommiers rétablissent la jonction sur les deux niveaux. Les piles et les pinacles gardent leur emplacement. La vue 32 rapproche la caméra du raccord.')
    fin(credits=['E027'])
def matiere():
    start('Arcs-boutants','Une ombre trop noire sous la volée','Étude 32   /   matériau')
    plaque(im(32,'avant'),42,112,282,342,'Maquette de départ')
    plaque(D/'matiere/32-Sommier.png',339,112,282,342,'Premiers claveaux')
    plaque(im(32),636,112,282,342,'Après correction du matériau')
    note(42,513,416,'Le défaut du premier essai','Les matériaux des encadrements réduisent la lumière reçue d’un soleil réservé à l’intérieur. Sur les nouvelles volées, qui ne reçoivent pas cette lumière, la réduction assombrissait anormalement le granit.')
    note(490,513,417,'La correction','Trois copies de ces matériaux conservent les cartes de couleur, de relief et de rugosité des pierres. Leur réglage extérieur retrouve l’éclairage naturel de la scène. Les deux dernières images ont la même géométrie.')
    fin('Le mode Pierre permet de balayer les deux derniers états.')
def lumiere():
    start('Épreuve de lumière','L’ombre du pignon et le reflet du ciel','Deux directions   /   même énergie')
    for i,k in enumerate(('apres','soleil')):
        x=42+i*445
        plaque(im(6,k),x,110,431,192,['06   /   lumière du film','06   /   soleil au nord-est'][i])
        plaque(im(23,k),x,348,431,183,['23   /   lumière du film','23   /   soleil au nord-est'][i])
    para(42,581,871,'Les mêmes caméras regardent le transept nord et la file des baies du réfectoire. Seule la direction du soleil change. La puissance, la couleur, l’exposition et le ciel sont fixes. Ce test n’altère pas la scène de la visite.',14,19,slate)
    fin('Sept prises sous les deux éclairages dans le comparateur.')
def epreuves():
    start('Lumière et matière','Les fenêtres restent-elles lisibles ?','Clarté du verre   /   deux soleils')
    for j,(n,t)in enumerate([(4,'04   /   intérieur'),(5,'05   /   extérieur'),(20,'20   /   salle'),(29,'29   /   baie')]):
        plaque(im(n),42+222*j,110,210,155,t)
    b=lire(D/'lumiere.json')['verre']
    def numero(t):return format(t,',').replace(',',' ')
    for x,t in [(42,'Zone projetée'),(306,'Pixels'),(423,'Médiane SO'),(573,'Médiane NE'),(730,'Quasi blancs  SO / NE')]:
        tx(x,322,t.upper(),10.3,'b',terr)
    trait(42,333,876)
    for i,(n,a)in enumerate([(4,'04     Transept, intérieur'),(5,'05     Pignon nord'),(6,'06     Au-dessus du cloître'),(20,'20     Entrelacs du réfectoire'),(23,'23     Façade du réfectoire'),(29,'29     Depuis la baie')]):
        y=355+25*i;q=b[v[n]['cle']]
        p,r=[q[k]for k in ('maquette','nord_est')]
        def med(l):return ('%.1f'%l['p05_p50_p95_p99'][1]).replace('.',',')
        for x,s in [(42,a),(306,numero(q['pixels'])),(423,med(p)),(573,med(r)),(730,str(p['presque_blancs'])+'   /   '+str(r['presque_blancs']))]:tx(x,y,s,13)
        trait(42,y+8,876)
    para(42,519,877,'Chaque ligne reprend les mêmes pixels sous deux directions du soleil, sud-ouest et nord-est. Le rayon central de chaque pixel rencontre le verre dans les objets du secteur. La clarté est pondérée sur les valeurs RVB affichées de 0 à 255. Le seuil de quasi-blanc est de 235 ou plus sur les trois canaux.',13.5,18,slate)
    para(42,586,873,'Les reflets changent davantage au-dehors. Les deux intérieurs gardent un jour clair et stable sur ces épreuves. Le test ne mesure pas la transmission physique du verre.',14.6,18,ink,'i')
    fin('Lecture des PNG complets à partir des projections du secteur.')
def finissage():
    start('Vérifications','Ce qui reste à interpréter','Cycles   /   Blender 4.5.17')
    plaque(im(29),42,110,430,204,'29  /  depuis la baie')
    plaque(im(18),488,110,430,204,'18  /  au-dessus des chapelles')
    note(42,382,415,'Les parties documentées','Les relevés, les plans et 26 images ont guidé les reprises. La géométrie des visées est estimée. Seul le pignon nord fait l’objet d’un calcul sur deux photos. La couleur historique, les joints et l’ordre complet des motifs demeurent incertains.')
    note(490,382,426,'La scène rouverte','Les 336 images d’origine sont intactes. Un dessin de plomb incorporé les complète. Le contrôle retrouve les mêmes 3 111 faces à coordonnées UV aplaties que dans le modèle précédent. Il ne détecte aucune nouvelle face de ce type.')
    note(42,513,415,'Les ouvertures','Dans le réfectoire, 143 021 sondes hors cadres atteignent le vitrage depuis la salle. Au nord, les 22 950 sondes passent aussi depuis l’extérieur. Les cadres et les constructions voisines masquent encore des parties à l’est, au sud et à l’ouest.')
    note(490,513,426,'Les images','Les 33 paires et les 11 prises complémentaires sont des rendus fixes de contrôle, à 4, 5 ou 7 échantillons avec débruitage. Le film est conservé. La stabilité des plombs à pleine résolution sur toute sa durée reste à contrôler.')
    fin('Le comparateur contient l’ensemble des épreuves.')
def sources():
    start('Documents','Revenir aux sources','Liens actifs   /   documents de travail')
    for i,n in enumerate([17,23,24,68,69]):
        x=42+i*177
        plaque(plan(n),x,114,164,215,'Figure '+str(n),contour=False)
    titre_url('https://archive.org/download/descriptiondelab00corr/descriptiondelab00corr.pdf',42,108,875,296)
    para(42,388,870,'Édouard Corroyer, Description de l’abbaye du Mont-Saint-Michel et de ses abords, 1877. Plan et coupes de l’abbatiale, plan et coupe du cloître. Exemplaire numérisé conservé par Internet Archive. Un clic sur la planche ouvre le volume.',15,20,slate,'r')
    note(42,466,420,'Photographies','Les noms et les licences en pied de page pointent vers les originaux et leurs conditions. Les 26 notices complètes accompagnent le comparateur dans mesures/photos.json. Les captures drone transmises servent de repères visuels.')
    note(492,466,426,'Maquette','Le modèle de départ est Traverse-Drone.blend. Le fichier Traverse-Arches.blend réunit les corrections et la collection « Abbaye • arches et verrières ». Les modules de construction et les fiches par zone sont dans le dossier atelier.')
    tx(42,596,'SHA-256   /   '+op['sha256'],11,'s',slate)
    fin('Mont-Saint-Michel 3D   ·   La Traversée')
def produire(sortie):
    global c
    c=canvas.Canvas(str(sortie),pagesize=(W,H),pageCompression=1)
    c.setTitle('Le Mont-Saint-Michel · Arches et verrières')
    c.setAuthor('La Traversée · Revue de la maquette')
    couverture()
    nord()
    calage()
    oblique()
    trip(1,'L’orgue et les pleins cintres','Deux montants et quatre traverses par baie','Le rythme des fers se lit sur A093 et A056. Le profil de chaque barre est coupé à la rencontre du cintre. Des brides relient les deux directions du fer et un plomb de rive suit le pourtour du verre.','Le volume du bras sud est inchangé. Les fenêtres hautes ont été reprises dans leur tableau existant.','A093')
    pair(3,'Le dessin du disque sud','Un quadrillage moins dense et des attaches visibles','Cinq montants et trois traverses divisent l’oculus. Entre les fers, les losanges laissent passer un jour légèrement irrégulier. Les variations du verre soufflé se poursuivent dans les deux bras du transept.','Les plombs fins du transept sont modélisés en volume. Leur largeur est estimée à 5,7 mm dans la scène.')
    trip(20,'Les plombs du réfectoire','La tresse et les médaillons suivent la fenêtre','Les séries de plombs rectilignes identiques cèdent la place à six dessins, dont cinq alternent sur les grands murs. Le trait métallique et son relief sont incorporés au matériau. Les fers principaux restent en volume.','Le cliché indique plusieurs dessins distincts. Leur ordre dans les travées absentes des photographies est proposé par analogie.',finim='details')
    pignons()
    trip(24,'La frise derrière les archivoltes','Un relief plus présent au-dessus des colonnettes','Les deux moulures montent de part et d’autre de la gorge. Les joints séparent les six pierres de chaque arc. Un sarment et ses vrilles relient les feuilles sur 56 travées.','Les 137 archivoltes et leurs branches diagonales ont été reprises. Le dessin répété de la frise reste plus régulier et plus doux que sur la photo.',finim='details')
    cloitre()
    trip(11,'L’épaisseur des arcs romans','Deux rangs de pierre sous la courbe','Les huit grandes arcades et les huit doubleaux du bas-côté reçoivent deux rangées de claveaux à joints décalés. Les bords chanfreinés et les tailloirs détachent le profil de la maçonnerie.','La portée et la trame des quatre travées par côté sont conservées. Le nombre de pierres et la profondeur des joints sont interprétés.')
    trip(14,'Les grandes arcades brisées','Des pierres taillées contre la voussure','Les onze arcs portent 176 claveaux moulurés. Au-dessus, 833 pierres rejoignent leur contour sur les deux faces. Le noyau de chaux se voit au fond des joints.','L’appareil reprend les axes du plan de construction. Les ouvertures et les pieds des piles gardent leurs positions.')
    ogive()
    verre()
    pair(17,'Dans la chapelle axiale','Des losanges jusque dans les pointes','Les pièces de verre restent très claires au centre. Les variations bleu pâle et miel sont plus lisibles dans les baies obliques. Les diagonales du matériau suivent les plombs existants à l’intérieur.','Le contrôle des 3 092 segments mesure leur alignement numérique dans le modèle. La teinte des carreaux est estimée.')
    chevet()
    matiere()
    lumiere()
    epreuves()
    finissage()
    sources()
    print('Pages',c.getPageNumber()-1)
    c.save()
if __name__=='__main__':produire(R/'Arches-et-verrieres.pdf')
