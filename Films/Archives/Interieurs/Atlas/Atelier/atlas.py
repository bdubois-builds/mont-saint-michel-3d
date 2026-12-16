"""Atlas A3 de contrôle. Toutes les sections restent vectorielles dans le PDF."""
from registre import *
from reportlab.pdfgen.canvas import Canvas
from reportlab.lib.colors import HexColor as C
from reportlab.lib.pagesizes import A3,landscape
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.pdfbase.pdfmetrics import registerFont,stringWidth
from reportlab.lib.utils import ImageReader,simpleSplit
from reportlab.lib.units import mm
import os
fonts=Path(os.environ.get('NOTO','/usr/share/fonts/truetype/noto'))
for k,n in [('s','Sans-Regular'),('b','Sans-Bold'),('r','Serif-Regular'),('i','Serif-Italic')]:
    registerFont(TTFont(k,str(fonts/('Noto'+n+'.ttf'))))
W,H=landscape(A3)
c=Canvas(str(p/'Atlas.pdf'),pagesize=(W,H),pageCompression=1)
c.setTitle('Atlas comparé du Mont-Saint-Michel • Les niveaux de l’abbaye')
c.setAuthor('Atelier de restitution du Mont-Saint-Michel')
ink='#123D3D';teal='#006760';mut='#475F5D';red='#A64520';blue='#155984';rule='#C9CEC3';paper='#F9F7F1';white='#FFFFFF'
def box(x,y,w,h,col):
    c.setFillColor(C(col));c.rect(x,H-y-h,w,h,stroke=0,fill=1)
def txt(x,y,l,s=13,f='s',co=ink):
    assert x>=0 and x+stringWidth(l,f,s)<W-14 and y<H-10,(l,x,y)
    c.setFillColor(C(co));c.setFont(f,s);c.drawString(x,H-y,l)
def para(x,y,w,l,s=13.2,d=20,co=mut):
    for t in simpleSplit(l,'s',s,w):txt(x,y,t,s,'s',co);y+=d
    return y
def line(x,y,u,v,col=rule,a=.7):
    c.setStrokeColor(C(col));c.setLineWidth(a);c.line(x,H-y,u,H-v)
def link(x,y,l,url):
    txt(x,y,l,12,'b',red);b=stringWidth(l,'b',12);line(x,y+4,x+b,y+4,red,.6)
    c.linkURL(url,(x,H-y-7,x+b,H-y+16),relative=0,thickness=0)
def dot(x,y,t,r=9,col=red):
    c.setFillColor(C(col));c.setStrokeColor(C(white));c.setLineWidth(.9);c.circle(x,H-y,r,fill=1,stroke=1)
    if t:txt(x-stringWidth(t,'b',r)*.5,y+r*.32,t,r,'b',white)
nb=0
def start(nom,part,sous=''):
    global nb
    nb+=1;box(0,0,W,H,paper)
    c.bookmarkPage('p'+str(nb));c.addOutlineEntry(nom,'p'+str(nb))
    txt(40,36,'MONT-SAINT-MICHEL      /      ATLAS COMPARÉ      /      '+part.upper(),10.5,'b',red)
    txt(989,36,'MAQUETTE  27       /       %02d'%nb,10.5,'b',red)
    line(40,51,1151,51)
    if nb!=1:txt(39,100,nom,32,'r');txt(41,131,sous,13.5,'s',mut)
def fin(t):
    line(40,788,1151,788);txt(40,813,t,10.7,'s',mut)
    txt(1000,813,'A3    /    TAILLE RÉELLE',10,'b',red)
    c.showPage()
def liste(x,y,w,data,step=140):
    for j,(nom,l) in enumerate(data):
        z=y+step*j;line(x,z,x+w,z);txt(x,z+28,nom,17.4,'r')
        b=para(x,z+54,w-4,l,12.6,18)
        assert b<z+step+12,(nom,b,z+step)
def carte(n,x,y,r,ech,k=None,details=False,anneau=False,face=False,marques=True):
    m=1000*mm/ech
    a,b,d,e=r;w=(d-a)*m;h=(e-b)*m
    def pt(q):return x+(q[0]-a)*m,y+(e-q[1])*m
    box(x,y,w,h,'#F0F0E9' if k else '#FEFDF9')
    c.saveState();crop=c.beginPath();crop.rect(x,H-y-h,w,h);c.clipPath(crop,stroke=0)
    if k:
        A,B,D=map(lambda q:np.array(pt(q)),cadre_image(k));u,v=B-A,D-A
        c.saveState();c.setFillAlpha(.53)
        c.transform(u[0],-u[1],-v[0],v[1],D[0],H-D[1])
        c.drawImage(ImageReader(io.BytesIO(photo(k)[1])),0,0,1,1);c.restoreState()
    if not k:
        for ax in range(int(a)+1,int(d)):
            if ax%10==0:line(*pt((ax,b)),*pt((ax,e)),'#DDE4DC',.28)
        for ay in range(int(b)+1,int(e)):
            if ay%10==0:line(*pt((a,ay)),*pt((d,ay)),'#DDE4DC',.28)
    for g,col,z in [('Enveloppe','#A99F8A',.45),('Detail','#869E94',.32),('Architecture',teal if k else ink,.68),('Galerie',teal,.67)]:
        if g=='Enveloppe' and not face or g=='Detail' and not details:continue
        c.setLineWidth(z);c.setStrokeColor(C(col))
        for typ,o,rr in geom(n)['lignes']:
            if typ!=g:continue
            path=c.beginPath()
            for ll in rr:
                X,Y=pt(ll[0]);path.moveTo(X,H-Y)
                for q in ll[1:]:
                    X,Y=pt(q);path.lineTo(X,H-Y)
            c.drawPath(path)
    if k in niveau and marques:
        for o in planches[k]:
            v=point(k,o);u=model[o];X,Y=pt(v);i,j=pt(u)
            if not (x<X<x+w and y<Y<y+h):continue
            col=blue if o in appuis(k) else red
            line(X,Y,i,j,col,1.25);dot(X,Y,None,3.25,col);dot(i,j,None,1.9,teal)
    c.restoreState()
    return pt,w,h
def barre(x,y,e,r=10):
    a=mm*1000/e*r
    for j in range(4):box(x+a*j/4,y,a/4,4,ink if j%2==0 else '#8B9D90')
    txt(x,y-6,'0',9,'s',mut);txt(x+a-7,y-6,str(r)+' m',9,'s',mut)
def cle(x,y,over=True):
    for name,col,dx in ([('Géométrie Blender',teal,0),('Appui de calage',blue,153),('Témoin',red,290)] if over else [('Maillages intérieurs',ink,0),('Enveloppe et abords','#A99F8A',155),('Détail','#869E94',327)]):
        dot(x+dx,y-3,None,4,col);txt(x+dx+9,y,name,10.5,'b',mut)
start('Atlas comparé de l’abbaye','Contrôle des restitutions')
carte('Cloitre',40,75,(-16,-12,55,14),182,'D137',marques=False)
txt(40,528,'Les niveaux de l’abbaye',44,'r')
txt(42,573,'Huit plans d’archive, quatre comparaisons en coupe et treize dessins extraits du master Blender',18,'s',mut)
line(42,607,1150,607)
for x,val,lib in [(42,'32','points de calage'),(266,'110','témoins de contrôle'),(526,'8','points isolés au pli')]:
    txt(x,664,val,31,'r');txt(x,691,lib,13,'s',mut)
link(846,657,'Ouvrir le comparateur',web);link(846,692,'Accéder aux dessins et aux relevés',lien)
txt(42,751,'En haut, la galerie et le réfectoire sur le plan de 1873. Le vert correspond à la géométrie mesurée dans la maquette.',12,'s',mut)
fin('Mont-Saint-Michel   •   La Merveille et les abords de l’abbatiale   •   État de travail avant correction du modèle')
start('Ce que les superpositions permettent de dire','Résultats','Une distance mesure ici le décalage entre deux représentations après calage. Elle ne donne pas la précision du bâtiment réel.')
cols=[42,153,342,458,560,669,774];nns=['Feuille','Zone de calage','px / m','Témoins','Médiane','Maximum','RMS']
for u,l in zip(cols,nns):txt(u,190,l,11.2,'b',red)
for j,k in enumerate(ordre[:8]):
    z=229+47*j;v,med,maxi,rms=bilan(k);line(42,z-25,815,z-25)
    for xx,val in zip(cols,[k,['Cellier','Chevaliers','Préau'][niveau[k]],fmt(calage(k)[1])+(' *' if not baremes[k] else ''),str(v),fmt(med),fmt(maxi),fmt(rms)]):
        txt(xx,z,val,12.3,'b' if xx==42 else 's')
para(42,623,762,'Les trois dernières colonnes sont en mètres. La médiane et le maximum portent sur les témoins. La RMS est la racine de la moyenne des écarts au carré sur les quatre points servant au calage.',12.5,19)
para(42,694,762,'* Plans D de 1873, échelle estimée sur la maquette. Pour C et G, le facteur vient de la barre graphique du document. Orientation et translation ajustées sans déformation locale. Les trois séries ne constituent pas trois levés indépendants.',12.5,19)
liste(845,165,305,[('Le portail du cloître','Les deux pointages placent son centre à quelques décimètres du modèle. Les angles sud appellent un complément de mesure.'),('Les files de piles','Le Cellier et les Chevaliers donnent de bons appuis locaux. Vers l’est, la distance augmente dans plusieurs feuilles. Relever les axes avant de modifier les murs.'),('Deux volumes à retrouver','Chercher en priorité la chapelle des Trente-Cierges et sa petite avant-salle, puis les accès au nord du transept. Les sondages figurent page 9.')],179)
fin('Les valeurs sont arrondies au centimètre pour permettre le contrôle des calculs. Le trait historique est souvent plus large.')
fiches=[
('Le cloître et l’abbatiale','Haut','D137',[(1,0,0,'Cloître'),(2,32,3.5,'Réfectoire'),(3,-6,-29,'Nef'),(4,12,-27,'Croisée'),(5,25,-25,'Chœur'),(6,0,-15,'Passage vers le transept')],
'Le préau et la nef sont à des hauteurs différentes. Le portail du réfectoire se lit à une cote plus basse sur la feuille suivante.'),
('Sous l’abbatiale','Milieu','C16',[(1,1,3,'Chevaliers'),(2,34,3,'Hôtes'),(3,25,-25,'Gros Piliers'),(4,13,-42,'Saint-Martin'),(5,-26,-34,'Notre-Dame-sous-Terre'),(6,-29,-20,'Promenoir'),(7,10,-15,'Trente-Cierges à vérifier'),(8,-3,-16,'Avant-salle à vérifier')],
'La coupe passe au-dessus de certains seuils. Les deux repères orangés indiquent les emprises attendues d’après le fond de Corroyer.'),
('Les soubassements','Bas','C15',[(1,0,3,'Cellier'),(2,35,3,'Aumônerie'),(3,-30,-20,'Aquilon'),(4,-16,-21,'Escalier du promenoir')],
'Le contour extérieur et les murs intérieurs relèvent de collections différentes. Une zone blanche peut correspondre au rocher, à un changement de niveau ou à une lacune.')]
for j,(titre0,n,k,keys,note) in enumerate(fiches):
    z=geom(n)['axe'][1]
    start(titre0,'Plans du master','Section horizontale à Z = '+fmt(z)+' m HT    /    Échelle 1:500    /    Maille de 10 m    /    Nord du repère HT vers le haut')
    pt,w,h=carte(n,42,168,(-60,-72,61,21),500,details=True,face=True)
    for v,x,y,l in keys:dot(*pt((x,y)),str(v),10,red if v>6 else ink)
    barre(66,663,500,20);cle(46,735,False)
    txt(770,199,'Repères',21,'r')
    for u,(v,x,y,l) in enumerate(keys):
        yy=240+32*u;dot(782,yy-4,str(v),9,red if v>6 else ink);txt(803,yy,l,13,'s',ink)
    line(770,507,1149,507);para(770,543,360,note,13,21)
    para(770,660,360,'Altitude de cette coupe dans le modèle, '+fmt(z+69.36)+' m. La référence absolue reste à vérifier sur une cote topographique.',12.2,18)
    link(770,745,'Superposer une planche d’archive',web+'#'+k)
    fin('Scène 00    /    Repère des Hôtes    /    Géométrie brute avant modificateurs, avec un filtrage des collections et des traits très courts.')
    k=['C17','C16','C15'][j];n=ajout[niveau[k]];z=geom(n)['axe'][1]
    start(['Du préau à la table des moines','La trame des grandes salles','Entre Cellier et Aumônerie'][j],'Superposition',leg(k)+'    /    Échelle 1:200    /    Z = '+fmt(z)+' m HT    /    Le plan ancien est orienté selon la maquette.')
    pt,w,h=carte(n,42,160,(-17,-12.3,55,14.7),200,k)
    cle(49,572);barre(925,568,200)
    notes=[
        [('L’ouverture du réfectoire','Le centre PO1 est à 0,41 m du point de 1877 et 0,30 m du point de 1873. L’ouverture utile de 1,54 m à 1,20 m du sol reste une mesure du modèle.'),
         ('La lecture des angles','Les milieux des doubles files fixent le calage. L’angle sud du fond du réfectoire dépasse un mètre d’écart sur les deux feuilles. La limite exacte du parement demande vérification.'),
         ('Le choix des appuis','En écartant tour à tour un angle, la distance au portail varie de 0,14 à 0,54 m sur les deux plans. Conserver son axe jusqu’à un relevé plus précis.')],
        [('Les Chevaliers','Les deux longues files de six piles et la file courte de trois piles donnent quinze appuis libres. Quatre extrémités des longues files servent au calage.'),
         ('La salle des Hôtes','Entre les piles 1 et 6, on mesure 23,92 m dans Blender, 25,01 m sur cette figure et 25,06 m en 1873. Gout donne 24,30 m. Contrôler les entraxes et les parements avant tout déplacement.'),
         ('Le vocabulaire des planches','Dans la figure 16, la lettre K renvoie au « Réfectoire ». La figure 17 appelle « Dortoir » le volume supérieur. Les noms actuels servent à naviguer dans la maquette.')],
        [('Les douze piles','Le plan du Cellier distingue deux rangées de six supports. Les points sur les extrémités sont les appuis. Les huit autres servent de témoins.'),
         ('Les six appuis orientaux','Dans l’Aumônerie, la distance médiane aux points du plan de 1877 approche 1,00 m. Le dessin de 1873 donne 0,83 m. Ces décalages augmentent avec l’éloignement des points de calage.'),
         ('La salle de l’Aquilon','Elle se lit sur le plan général au niveau supérieur du soubassement. Éviter de comparer directement sa trame avec celle du Cellier sur un plan coupé à une seule cote.')]][j]
    for i,(tt,corps) in enumerate(notes):
        xx=42+i*375;txt(xx,623,tt,17.5,'r');para(xx,650,345,corps,12.5,18)
    link(42,766,'Consulter la planche d’origine',url(k));link(415,766,'Explorer les autres fonds',web+'#'+k)
    fin('Les pastilles vertes marquent les positions du modèle. Un segment relie chaque point du document à son homologue dans la maquette.')
start('Sous le bras nord du transept','Lacunes probables','Figure 16 de Corroyer   /   Z = +3,60 m HT   /   Échelle 1:160   /   Les points indiquent les positions de sondage.')
pt,w,h=carte('Milieu',42,165,(-13,-24,24,7.8),160,'C16',marques=False)
for z in lignes('Sondages.csv'):
    v=(float(z['X_HT']),float(z['Y_HT']))
    dot(*pt(v),None,2.3,ink if z['Premier impact'] else red)
for k,x,y in [('B',10.3,-11.1),('V',-3.2,-12.8),('T',12.3,2.1)]:dot(*pt((x,y)),k,11)
barre(61,697,160,5)
liste(725,162,425,[
('B    La chapelle des Trente-Cierges','L’abside regarde vers l’est. Le dessin la situe entre le bras nord et les Chevaliers. Dans la grille centrale, aucun des 81 rayons ne touche une surface du modèle entre +7,80 et −0,96 m HT.'),
('V    La petite avant-salle','Gout décrit quatre voûtes retombant sur une colonne et un soupirail vers le cloître. Six sondes sur 81 rencontrent le bord du vestibule existant. La pièce reste à raccorder.'),
('T    Contrôle dans les Chevaliers','Sur la même étendue verticale, les 81 sondes rencontrent des surfaces dans cette salle connue. Un contact peut être un sol, un arc ou une voûte.'),
('Portée du diagnostic','Les trois grilles de 9 × 9 sondes occupent chacune environ 2,69 m de côté. Les impacts sont en vert. Les vides en rouille signalent des secteurs à inspecter, sans certifier toute leur emprise.')],145)
link(43,764,'Examiner les deux emplacements',web+'#Trente-Cierges');link(405,764,'Consulter les sondages',raw+'Sondages.csv')
fin('Paul Gout, Le Mont-Saint-Michel, t. II, 1910, fig. 311 et p. 479–480. Voir aussi la planche XVI pour l’état historique du XIᵉ siècle.')
for est in (True,False):
    k1,k2,n=('C58','G134E','Hotes') if est else ('C59','G134O','Ouest')
    start('Les niveaux du bâtiment '+('est' if est else 'ouest'),'Coupes comparées','Échelle 1:190   /   '+('Aumônerie, Hôtes et réfectoire' if est else 'Cellier, Chevaliers et cloître')+'   /   Le nord du repère HT est à droite sur les deux dessins.')
    for j,k in enumerate((k1,k2)):
        x=40+j*380;t=leg(k);txt(x,171,t,12,'b',red)
        pt,ww,hh=carte(n,x,192,(-11.6,-8.8,12.7,23.4),190,k,face=False)
        for z in sol[n]:
            line(*pt((-11.5,z)),*pt((12.6,z)),red,.65)
        link(x,704,'Ouvrir la coupe',web+'#'+k)
    a,m=hauteurs(k1);b,_=hauteurs(k2)
    txt(817,179,'Hauteurs entre sols',19.2,'r')
    for j,l in enumerate(['Source','Bas / milieu','Milieu / haut']):txt([817,926,1044][j],226,l,11.4,'b',mut)
    for j,(nom,y) in enumerate([('Corroyer',a),('Gout',b),('Blender',m)]):
        z=267+44*j;line(818,z-25,1148,z-25)
        for x,t in zip([817,928,1046],[nom,fmt(y[0])+' m',fmt(y[1])+' m']):txt(x,z,t,13,'b' if j==2 else 's')
    txt(817,407,'Comment lire la coupe',17.6,'r')
    para(817,441,326,'Les traits rouille indiquent les trois niveaux de la maquette. Le recalage utilise le sol intermédiaire et l’axe d’un support. Les niveaux haut et bas restent libres.',12.8,19)
    para(817,555,323,('Le plan de coupe passe par la troisième pile des Hôtes à X = 31,49 m. À l’étage inférieur, l’axe de la troisième pile de l’Aumônerie est à X = 30,71 m. La seconde coupe DXF montre ce décalage de 78 cm.' if est else 'Le plan de coupe est à X = 3,48 m. La galerie se lit au-dessus de la salle des Chevaliers. Les deux auteurs ne dessinent pas tous les détails au même niveau de restauration.'),12.8,19)
    barre(828,696,190,10)
    txt(42,758,'Gris · coupe publiée. Vert · section de la maquette. Les plans de coupe et les états architecturaux anciens peuvent différer.',12,'s',mut)
    fin('Les cotes proviennent des barres graphiques des documents. Le niveau du cloître est pris sur le sol de circulation, au pied du muret.')
start('Deux coupes longitudinales','Échelle 1:400','Les coupes sont parallèles au repère des Hôtes. La seconde traverse la nef en biais. Le gris indique les éléments d’enveloppe.')
for y,n,l,r in [(198,'Merveille','A   /   La Merveille    ·    Y = +3,49 m HT',(-61,-9,62,25)),(482,'Abbatiale','B   /   La nef et le chevet    ·    Y = −28,82 m HT',(-61,-9,62,32))]:
    txt(45,y-17,l,14,'b',ink);carte(n,45,y,r,400,face=True)
line(935,173,935,758)
txt(958,215,'Lire les vides',16,'r')
para(958,248,182,'Certaines zones ne coupent aucun mur. Il faut examiner aussi les plans horizontaux avant de conclure à une lacune.',12,18)
txt(958,448,'Autres sections',16,'r')
para(958,478,182,'Le dossier DXF comporte aussi un plan à X = 11,20 m dans le transept et les deux stations voisines dans le bâtiment est.',12,18)
barre(961,689,400,20)
fin('Tracés obtenus par intersection des triangles avec les deux plans. Une section peut traverser le vide entre les appuis.')
start('De l’abbatiale au cloître','Passage V04–05','Profil de la descente au 1:55    /    L’origine des distances est le bord amont du palier de l’escalier. Les hauteurs sont dans le repère HT.')
profil=geom('Profil-V04')
pt,ww,hh=carte('Profil-V04',42,186,(-3,8,12,15),55,details=True,face=True)
axe=[(float(e['s_m']),float(e['Impact bas'])) for e in lignes('Passage-V04.csv') if not float(e['deport_m'])]
for j,((sx,a),(tx,b)) in enumerate(zip(axe,axe[1:])):
    line(*pt((sx,a)),*pt((tx,b)),teal,1.8)
    line(*pt((sx,a+1.95)),*pt((tx,b+1.95)),red,1.5)
for x,q,l in [(-2.5,10.72,'A'),(11.1,9.,'B')]:
    dot(*pt((x,q)),l,9,ink)
for v,sol0 in [(-2.55,10.72),(8.2,9)]:
    txt(*pt((v,sol0-.68)),'+'+fmt(sol0)+' m',11,'b',teal)
txt(43,173,'A   /   Collatéral nord',12,'b',ink)
txt(656,173,'B   /   Galerie sud',12,'b',ink)
txt(849,173,'Figure 17 de Corroyer   /   1:170',12,'b',ink)
plan,_,_=carte('Cloitre',850,186,(-8,-24,9.5,-4),170,'C17',marques=False)
def longitudinal(v):return plan(np.array(profil['origine'])+v*np.array(profil['direction']))
line(*longitudinal(-2.5),*longitudinal(11.1),red,2.2)
for v,lettre in [(-2.5,'A'),(11.1,'B')]:dot(*longitudinal(v),lettre,9,ink)
for xx,col,l in [(43,teal,'Sol dans l’axe'),(216,red,'Gabarit à 1,95 m'),(430,ink,'Profil du modèle'),(850,red,'Axe projeté sur le plan de 1877')]:
    line(xx,565,xx+23,565,col,2);txt(xx+29,569,l,11,'b',mut)
barre(673,565,55,2)
for i,(tt,corps) in enumerate([
    ('Dix hauteurs','Les sols sont à +10,72 m et +9,00 m. Les dix hauteurs nominales de 17,2 cm rattrapent le dénivelé de 1,72 m. Les joints et les dalles produisent de petites variations.'),
    ('Une bande de contrôle','Les cinq lignes sont espacées de 17,5 cm sur 70 cm de largeur. Les 2 725 positions, tous les 2,5 cm sur 13,60 m, passent le test. La plus petite hauteur libre mesurée est de 2,61 m.'),
    ('Portée du contrôle','La projection suit le couloir de la figure 17. Le détail des volées et les états successifs restent à préciser. Le test couvre la bande centrale et ne garantit ni les virages ni l’ensemble du trajet guidé.')]):
    xx=42+i*375;txt(xx,620,tt,17.5,'r');para(xx,647,345,corps,12.5,18)
link(42,763,'Consulter les sondages de la descente',raw+'Passage-V04.csv')
link(476,763,'Télécharger le profil DXF',raw+'DXF/Profil-V04.dxf')
link(853,763,'Revoir le plan de 1877',web+'#Descente')
fin('Seuils de test dans Blender, sans valeur réglementaire. Tolérance au sol de 5 cm. Volume de diffusion lumineuse écarté des collisions.')
start('Ordre proposé pour la restitution','Suite de l’étude','La maquette reste inchangée. Chaque correction future devra conserver les surfaces documentées et les hypothèses sur des calques distincts.')
for j,(num,nom,diagnostic,action) in enumerate([
('01','Trente-Cierges et avant-salle','Emprises visibles sur les plans du niveau intermédiaire. Le sondage de la chapelle reste vide.','Relever l’abside et les deux travées, puis la colonne et les quatre voûtes de l’avant-salle. Contrôler la connexion au vestibule et le soupirail.'),
('02','Hôtes et Aumônerie','La trame des appuis orientaux glisse par rapport à celle du Cellier. Deux stations de coupe distinctes exposent la différence dans Blender.','Reprendre les axes à chaque étage. Vérifier le report de charge et le raccord des escaliers avant de déplacer les piles.'),
('03','Portail et angle sud','Le portail est proche des deux tracés. Le retour sud du volume oriental s’en écarte davantage.','Relever l’embrasure, l’épaisseur du pignon et le retour sud. Conserver pour l’instant la trajectoire de la scène 27.'),
('04','Aquilon et promenoir','Le pli de la double page interrompt la continuité du dessin. La lecture globale de ces deux feuilles induit un décalage artificiel.','Recaler séparément les demi-feuilles sur des points locaux. Contrôler le noyau de l’escalier et le niveau de Notre-Dame-sous-Terre.'),
('05','Logis de l’abbé','L’enveloppe méridionale est présente. Les distributions intérieures restent à examiner par niveau.','Consulter les paires de notices POP APMH00114933 à APMH00114938. Séparer les états existants et les projets de travaux avant d’établir la liste des pièces.')]):
    y=169+j*115;line(41,y,1149,y);txt(43,y+31,num,13,'b',red);txt(87,y+32,nom,16,'r')
    para(357,y+30,331,diagnostic,12.6,18);para(736,y+30,404,action,12.6,18)
link(44,769,'Index des notices POP',raw+'Index-POP.csv');link(365,769,'Photographies des Trente-Cierges','https://github.com/'+repo+'/tree/'+rev+'/Traverse/References/par-zone/abbaye/interieur/notre-dame-des-trente-cierges')
fin('Les zones identifiées sont des priorités de vérification. Le chantier ne constitue pas encore un inventaire exhaustif du monument.')
start('Sources et reproductibilité','Archives','Les codes des planches renvoient aux fichiers d’origine. Les liens permettent de retrouver les images en pleine définition.')
liste(43,169,502,[
('Corroyer, 1873    /    D136 · D148 · D137','Plans des niveaux des Gardes, de la crypte et de l’église. Fonds 28 Fi des Archives de la Manche, reproductions diffusées par histoirepontorson.eu. La mise à l’échelle repose sur les quatre appuis du modèle.'),
('Corroyer, 1877    /    C15 à C17 · C58 et C59','Description de l’abbaye du Mont Saint-Michel et de ses abords. Trois plans et deux coupes transversales. Les numéros des figures restent ceux de la publication.'),
('Paul Gout, 1910    /    G388 · G392 · G134','Le Mont-Saint-Michel, tome II. Plans après restauration aux niveaux de l’Aquilon et du promenoir. Coupes de la Merveille sur la planche XXI. Les doubles pages en plan ont été tournées de 90° vers la droite.'),
('Ministère de la Culture    /    POP Mémoire','Les notices servent à ouvrir les dossiers complémentaires. Les reproductions de POP ne sont pas utilisées comme fonds métriques. Les droits sont précisés par chaque notice.')],145)
liste(614,169,527,[
('Géométrie de référence','Master du cloître, scène 00, révision 408b690. Coupes en mètres dans le repère HT. Son origine est à +69,36 m dans la maquette. Les axes ne constituent pas un système géodésique.'),
('Lecture des fichiers','Les dessins DXF conservent les couches Architecture, Galerie, Enveloppe et Detail. Les trois coupes auxiliaires en plan ajoutent les positions des repères de Corroyer dans la couche Controle.'),
('Sens de l’écart','Le vecteur va du point de la maquette vers le point historique recalé. Les projections sont des similitudes planes. Le retournement vertical corrige le sens des pixels. Aucun étirement local ne force la concordance.'),
('Limites','Il faut tenir compte de la largeur des traits, du pli, d’une possible déformation du papier, du choix des appuis et de la date de restitution. Une mesure sur place reste nécessaire pour certifier la géométrie.')],145)
link(43,765,'Registre des sources',raw+'Bibliographie.csv');link(315,765,'Coordonnées et écarts',raw+'Controles.csv')
link(615,765,'Ouvrir le dossier complet',lien)
fin('Tracés, mesures et mise en page de l’atelier. Reproductions des dessins de Corroyer et de Gout selon les crédits du registre des sources.')
c.save()
print(nb,'planches A3')
