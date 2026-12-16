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
c=Canvas(str(R/'Carnet-Refectoire.pdf'),pagesize=(W,H),pageCompression=1)
c.setTitle('Du réfectoire à l’Aumônerie • Mont-Saint-Michel')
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
def couverture():
    c.setFillColor(C(paper));c.rect(0,0,W,H,fill=1,stroke=0)
    txt(44,36,'MONT-SAINT-MICHEL     /     L’ABBAYE     /     LA MERVEILLE',11,'b',or1)
    txt(943,36,'SCÈNE     /     26',11,'b',or1)
    photo(1,44,59,1028,458)
    txt(41,583,'Du réfectoire à la salle des Hôtes',43,'r')
    para(45,627,707,'La visite quitte les tables des moines, descend le long des deux fenêtres du palier et rejoint les voûtes des Hôtes. À la fin de cette minute et demie, le mouvement reprend le circuit des cryptes jusqu’à l’Aumônerie.',15,23)
    ligne(818,559,818,689)
    txt(846,579,'VISITE COMPLÈTE',11,'b',or1)
    txt(846,628,'7 min 26 s',31,'r')
    txt(846,662,'430,91 m dans la maquette',13,'s',teinte)
    fin('Carnet de restitution   /   Passage V06–07   /   Vues de la scène Blender calculées avec Cycles')
def plan():
    titre('Deux salles superposées',2,'Une même orientation pour lire les deux étages. Les tracés suivent la caméra sur des coupes du modèle à hauteur variable.')
    for k,xx,leg,notes,bas in [(0,44,'Le réfectoire et les volées hautes',[1,521,929,1237],
            ['Entre les tables, vers le cloître','Porte sud du réfectoire','Demi-tour à la lumière des deux baies','Palier commun, à 2,44 m au-dessus des Hôtes']),
            (1,579,'Le retour par les Hôtes',[1237,1465,2209,3276],
            ['Départ de la volée de quatorze marches','Pied de l’escalier et premier virage','Reprise devant le pignon est','Vers les Gros Piliers par la volée voisine'])]:
        txt(xx,182,leg,20,'r')
        carte(k,xx,206,488,255,notes)
        for j,(n,t) in enumerate(zip(notes,bas)):
            yy=537+42*j;pastille(xx+12,yy-4,j+1,10);txt(xx+38,yy,P.temps(n),11,'b',or1)
            txt(xx+118,yy,t,13,'s')
    ligne(557,156,557,696)
    fin('Les deux cartes se rejoignent au palier commun. La ligne ocre indique le sens de la visite, à lire dans l’ordre des repères.')
def profil():
    titre('Les 52 marches du retour',3,'Coupe développée de l’escalier. Les paliers sont dépliés pour montrer la succession des hauteurs dans le modèle.')
    def pt(u,z):return 146+u*35,464-z*30
    for z,nom in ((9,'+9,00 m'),(5.55,'+5,55 m'),(2.44,'+2,44 m'),(0,'0,00 m')):
        _,y=pt(0,z);txt(46,y+4,nom,14,'b',vert);ligne(132,y,1055,y,raye,.6)
    chemin=c.beginPath();u=0;z=9
    chemin.moveTo(146,H-pt(u,z)[1])
    def nextpoint(u,z):
        x,y=pt(u,z);chemin.lineTo(x,H-y)
    for n,run,dz,palier,k in [(20,6.2,3.45,1.7,1),(18,5.58,3.11,2.75,2),(14,5.14,2.44,2.43,3)]:
        u+=palier;nextpoint(u,z)
        x,y=pt(u+run/2,z-dz/2);pastille(x+21,y-23,k,12)
        for i in range(n):
            z-=dz/n;nextpoint(u,z);u+=run/n;nextpoint(u,z)
    nextpoint(u+1.9,0)
    c.setStrokeColor(C(or1));c.setLineWidth(2.15);c.drawPath(chemin)
    txt(146,174,'RÉFECTOIRE',10,'b',teinte);txt(878,487,'SALLE DES HÔTES',10,'b',teinte)
    for j,(nom,t,infos) in enumerate([('La volée haute','20 hauteurs de 17,25 cm','Giron de 31 cm. Descente de 3,45 m vers la lumière du palier est.'),
            ('Le retour','18 hauteurs de 17,28 cm','Giron de 31 cm. Descente de 3,11 m le long du revers du noyau.'),
            ('Le seuil des Hôtes','14 hauteurs de 17,43 cm','Giron de 36,71 cm. Descente de 2,44 m par la porte centrale des trois ouvertures.')]):
        x=44+349*j;ligne(x,527,x+318,527);pastille(x+12,563,j+1,10)
        txt(x+36,569,nom,18,'r');txt(x,602,t,14,'b',or1);para(x,631,309,infos,13,18)
    fin('Cotes tirées des géométries de la maquette. Les longueurs de palier sont schématisées. Les élévations historiques restent à vérifier.')
def source(n,x,y,leg):
    r=catalogue[n]
    txt(x,y,leg,11,'b',or1)
    if r['Notice']:lien(x,y-16,stringWidth(leg,'b',11),21,r['Notice'])
def archives():
    titre('Lire les deux niveaux',4,'Cliquer sur les légendes des plans et des photographies pour retrouver leurs notices. Les extraits gardent leur orientation de travail.')
    for x,nom,k,leg in [(44,'Gout-1910','G392','Paul Gout   /   1910   /   niveau du promenoir'),(572,'Corroyer-1877','C16','Édouard Corroyer   /   1877   /   figure 16')]:
        pic(refs/(nom+'.jpg'),x,154,499,332,'contain')
        source(k,x,514,leg)
    ligne(44,542,W-44,542)
    txt(44,589,'Ce que montrent les plans',20,'r')
    para(44,618,475,'Les deux documents permettent de situer le niveau inférieur de la Merveille, les Hôtes et les circulations vers le chevet. La lecture des portes s’appuie aussi sur les photographies H017 et H031.',13.2,19)
    txt(572,589,'Ce qui reste à mesurer',20,'r')
    para(572,618,489,'Les hauteurs et les girons repris du master définissent une circulation possible. Les nouveaux tirages en haute définition permettront de comparer les niveaux, les murs et la largeur des retours à l’état historique choisi.',13.2,19)
    fin('Extraits du domaine public. Origine et empreintes dans References.csv. Les documents récemment versés n’ont pas servi à modifier ces cotes.')
def rapprochement():
    titre('Le regard vers le cloître',5,'La porte occidentale donne l’axe de la salle. Les tables, les entraits et les bandes du pavement permettent de comparer les proportions.')
    pic(refs/'R024.jpg',44,156,500,333,'contain')
    photo(1,571,156,500,333)
    source('R024',44,518,'R024    /    Hispalois    /    Wikimedia Commons    /    CC BY-SA 3.0')
    cle(1,572,518)
    ligne(44,546,W-44,546)
    txt(44,591,'Du bois au verre',20,'r')
    para(44,620,476,'Le lambris du berceau garde sa teinte brune. Les sources chaudes soulignent la base du berceau. Un jour plus froid pénètre entre les colonnettes et vient mourir sur les tables.',13,19)
    txt(571,591,'Une profondeur retrouvée',20,'r')
    para(571,620,490,'Les arcades, la galerie et le préau sont visibles derrière la porte du réfectoire. La caméra bifurque avant le seuil. Les deux vues ont des focales et des points de vue distincts.',13,19)
    fin('Repères complémentaires sur le mobilier et les baies dans les photographies R028 et R029 du dossier Sources.')
def portes():
    titre('Les deux issues du palier',8,'Regard depuis la salle des Hôtes vers le sud. La comparaison interactive figure dans Parcours.html.')
    pic(refs/'H031.jpg',44,156,500,334,'contain')
    pic(R/'Comparaison-H031.jpg',572,156,500,334,'contain')
    source('H031',44,517,'H031    /    Jorge Láscar    /    Wikimedia Commons    /    CC BY 2.0')
    txt(572,517,'BLENDER    /    ÉTUDE FRONTALE DE LA SCÈNE 25',11,'b',or1)
    ligne(44,543,W-44,543)
    txt(44,586,'Un passage dans chaque sens',20,'r')
    para(44,616,486,'La caméra descend par la volée jumelle située à l’est, puis revient du côté des cheminées. Le passage voisin remonte au palier commun et dessert l’entrée nord des Gros Piliers.',13.5,20)
    txt(572,586,'La troisième ouverture',20,'r')
    para(572,616,487,'Le vantail le plus à gauche s’ouvre sur un autre départ. Son prolongement reste incertain. Il ne fait donc pas partie du circuit guidé. Les indices sur place priment pour une future révision.',13.5,20)
    fin('Le parcours se lit dans le repère des Hôtes. Le détail de la comparaison photographique est conservé dans le dossier Hotes.')
def finparcours():
    titre('De la descente aux cryptes',9,'À l’image 2 209, la visite reprend le mouvement de la scène 25. Les 8 496 poses suivantes sont conservées, ainsi que l’exposition et le ciel.')
    photo(2209,44,154,550,309.375)
    cle(2209,44,491)
    txt(44,533,'Poursuivre le circuit',21,'r')
    para(44,563,544,'La visite passe par les Gros Piliers, Saint-Martin, la Roue et Saint-Étienne. Elle suit ensuite le degré nord-sud, le promenoir et les Chevaliers avant de rejoindre le Cellier et l’Aumônerie. La branche de l’Aquilon est accessible dans la scène 22 du master.',13.4,20)
    x=635
    for j,(ch,nom,texte) in enumerate([
            ('90,76 m','de parcours ajouté','La descente et la traversée du double vaisseau durent 92 secondes à 24 images par seconde.'),
            ('2,23 m','de hauteur libre minimale','Minimum observé sur le raccord dans les rayons verticaux au centre et de part et d’autre de la caméra.'),
            ('0,59 m','de dégagement radial minimal','Mesure sur seize directions à quatre hauteurs. Les tests concernent la maquette et ses volumes fixes.'),
            ('05–06','prochain seuil à vérifier','Du cloître au réfectoire. Comparer les marches et l’épaisseur du mur sur les coupes avant de prolonger la caméra.')]):
        y=158+140*j;ligne(x,y,1072,y);txt(x,y+38,ch,22,'r',or1);txt(x+116,y+33,nom,13,'b',vert)
        para(x,y+68,429,texte,12.5,18)
    fin('Le fichier autonome contient 10 704 poses. Le lecteur HTML présente 89 vues fixes. La résolution de production se règle dans Blender.')
couverture()
plan()
profil()
archives()
rapprochement()
album(6,'De la porte sud au palier éclairé','Le tournant à gauche débouche sur la volée haute. La fenêtre reste dans l’axe de la descente.',721,[521,929],
      'Une lumière qui change de côté','Le dessin des rampants reprend les joints des marches. Les mains courantes restent dégagées au-dessus de la plinthe. Les petits luminaires encastrés et les garnitures de métal sont une proposition de restitution.',
      ['Le seuil marque le passage du sol de terre cuite aux dalles de granit.','Dans le retour, les deux lancettes éclairent les volées en sens opposé.'])
album(7,'La dernière volée','Quatorze marches conduisent du palier des cryptes à la salle des Hôtes.',1393,[1117,1873],
      'Le débouché devant les verrières','Le vantail rabattu laisse le passage libre. Une fois dans la salle, le mouvement se prolonge entre les piles. La lumière des verrières hautes et le reflet sur le dallage accompagnent le changement de direction.',
      ['La seconde volée descend vers le palier commun.','La caméra rejoint le vaisseau nord avant de revenir vers les foyers.'])
portes()
finparcours()
c.save()
