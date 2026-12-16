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
c=Canvas(str(R/'Carnet-galerie.pdf'),pagesize=(W,H),pageCompression=1)
c.setTitle('De la Roue à l’Aquilon • La galerie nord-sud • Mont-Saint-Michel')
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
    txt(44,36,'MONT-SAINT-MICHEL     /     L’ABBAYE     /     GALERIE NORD-SUD',11,'b',or1)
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
from niveaux import O,E,S,N,J,D,X0,X1,SEUIL,BAS,GROUPES,voute,petite,R as rayon,pi,cos,sin
import math
with (R/'Trajectoire.csv').open() as f:
    poses=[tuple(float(r[k]) for k in ('x_m','y_m','z_m')) for r in csv.DictReader(f)]
assert len(poses)==2688
def poly(points,couleur,ep=1,fill=None):
    b=c.beginPath()
    b.moveTo(points[0][0],H-points[0][1])
    for x,y in points[1:]:b.lineTo(x,H-y)
    c.setStrokeColor(C(couleur));c.setLineWidth(ep);c.setLineJoin(1)
    if fill:c.setFillColor(C(fill));b.close()
    c.drawPath(b,stroke=1,fill=bool(fill))
def rectangle(x,y,w,h,bg,bord=None):
    c.setFillColor(C(bg));c.setStrokeColor(C(bord or bg));c.setLineWidth(.81)
    c.rect(x,H-y-h,w,h,fill=1,stroke=1)
def point(x,y,r,couleur):
    c.setFillColor(C(couleur));c.circle(x,H-y,r,fill=1,stroke=0)
def section(x,y,num,nom):
    txt(x,y,num+'     /     '+nom.upper(),11,'b',or1)
def note(x,y,sous,contenu,w=280):
    txt(x,y,sous,17,'r')
    para(x,y+25,w,contenu,12.7,19)
def video(n):return f'Film-22-{n:03d}'
def temps(i):
    sec=(i-1)//24
    return f'{sec//60:02d}′{sec%60:02d}″'
titre('De la Roue à l’Aquilon',1,'Une visite en un seul mouvement, par la chapelle Saint-Étienne, la galerie nord-sud et le promenoir des moines.')
pic(2,44,157,713,463)
txt(44,646,'Vue 02    /    Depuis la volée centrale, les deux fenêtres du mur sud.',12,'s',teinte)
section(791,173,'01','Le parcours')
txt(788,220,'1 min 52 s',32,'r')
txt(791,245,'107,2 m    /    24 images par seconde',13,'b',or1)
ligne(791,268,1072,268)
note(791,301,'Le seuil de la chapelle','Deux marches précèdent un virage. La lumière du palier laisse deviner le petit berceau qui descend sous la terrasse.')
note(791,421,'Le grand degré','En bas, la perspective bascule vers la fenêtre du nord. La caméra remonte les marches puis franchit le vantail ouvert du promenoir.')
note(791,557,'Le retour sous les voûtes','Après un demi-tour face aux arcades, la visite descend dans l’Aquilon et s’achève au seuil de la galerie basse.')
txt(44,694,'SCÈNE 21     /     DIX VUES FIXES                   SCÈNE 22     /     VISITE CONTINUE DANS LE MASTER LIÉ',11,'b',or1)
fin('Projet Mont-Saint-Michel 3D, bdubois-builds     /     Les rendus sont des épreuves de travail calculées dans Cycles.')

titre('De la photographie à la maquette',2,'Les deux vues regardent vers le nord. La focale, la hauteur de la caméra et la lumière diffèrent.')
pic(refs/'P035.jpg',44,155,291,438,'contain')
pic(1,359,155,713,438)
txt(44,616,'P035    /    AlSepPhoenix, CC BY 4.0',11.5,'b',or1)
lien(44,595,156,28,catalogue['P035']['Notice']);lien(203,595,115,28,catalogue['P035']['Licence'])
txt(359,616,'VUE 01    /    Le grand degré, caméra de 22 mm',11.5,'b',or1)
para(44,646,293,'Photo de Wikimedia Commons, réduite sans recadrage. Cliquer sur le crédit ou sur la licence pour ouvrir la source.',12.2,18)
para(359,646,339,'Trois marches précèdent un large repos. Le parement de gauche change à la reprise de la montée. À droite, le seuil est en retrait.',12.2,18)
para(724,646,348,'Les nez des marches sont creusés au centre. Les dépôts de chaux suivent la voûte. Le balisage bas et la couleur du jour sont des choix de mise en lumière.',12.2,18)
fin('La photographie guide les proportions et les matériaux. La répartition précise des marches demande encore un relevé.')

titre('Deux galeries à distinguer',3,'La galerie haute sous la terrasse rejoint le promenoir. La galerie basse commence au pied de l’Aquilon.')
pic(refs/'G392.jpg',44,153,395,432,'contain')
txt(44,611,'G392    /    Paul Gout, tome II, plan après restauration',11.5,'b',or1)
lien(44,154,395,469,catalogue['G392']['Notice'])
para(44,640,395,'Extrait réorienté, nord à gauche. Le tracé 7′ s’étire en bas du plan. Le retour 8′ monte à droite vers Saint-Étienne. Les planches XV et XVIII montrent la galerie 7 au niveau inférieur.',12,17.5)
section(481,167,'A','Trajet de la caméra en plan')
turq='#136E68';arg='#AB502C';sil='#627778';gris='#E3E1D7';creme='#EDE2D3'
# Même orientation que l’extrait du plan de Gout, en repère local.
def coord(x,y):return (563-y*14.32,582-x*14.32)
def piece(x0,y0,x1,y1,co=gris,bd='#A29C8F'):
    u,v=coord(x1,y1);w,h=coord(x0,y0);rectangle(u,v,w-u,h-v,co,bd)
def trait(x,y,u,v,color=sil,l=.8):ligne(*coord(x,y),*coord(u,v),color,l)
piece(-1.18,-3.24,26.74,3.24)
piece(3.47,-30.78,15.68,-25.49)
piece(15.68,-30.78,20.26,-28.63)
piece(O,S,E,N,creme)
piece(E,-3.24,-1.18,3.24,creme)
piece(E,J-D,6.51,J+D,creme)
piece(3.68,-25.52,5.1,J-D,creme)
for a,b,n in GROUPES:
    for i in range(n):trait(O,a+i*(b-a)/n,E,a+i*(b-a)/n,'#9A8E7F')
for i in range(12):
    x=X0+i*(X1-X0)/12;trait(x,J-D,x,J+D,'#9A8E7F')
for t in range(7):trait(14.63+t*.261,-30.72,14.63+t*.261,-28.97)
def route(ii,fin,couleur,dx=0,dy=0):
    pts=[coord(x,y) for x,y,z in poses[ii-1:fin]]
    pts=[(x+dx,y+dy) for x,y in pts]
    poly(pts,paper,5);poly(pts,couleur,2.8)
    for x,y in (pts[0],pts[-1]):point(x,y,5.4,paper);point(x,y,3.75,couleur)
    for p in (263,620,908,1355,1657,2220,2486):
        if not ii+8<p<fin-8:continue
        x,y=pts[p-ii];a,b=pts[p-ii+8];k=math.atan2(b-y,a-x)
        poly([(x-7*cos(k+.57),y-7*sin(k+.57)),(x,y),(x-7*cos(k-.57),y-7*sin(k-.57))],couleur,2)
route(1,1921,turq)
# Déport explicite de la descente, qui passe sous l’aller.
route(1921,2688,arg,-33,0)
txt(461,293,'Aquilon',11,'b',arg)
txt(461,311,'niveau bas',10,'s',arg)
txt(631,277,'Promenoir',12,'b',turq)
txt(631,297,'70,35 m',11,'s',teinte)
txt(910,277,'Roue',12,'b',turq)
txt(836,386,'Saint-Étienne',12,'b',turq)
txt(847,405,'68,74 m',11,'s',teinte)
ligne(841,533,890,533,or1)
ligne(879,568,899,568,or1)
txt(775,536,'Retour 8′',11,'b',or1)
txt(667,599,'Galerie haute 7′',12,'b',or1)
txt(493,666,'Galerie 7',11,'b',arg)
txt(819,565,'Point bas',11,'b',or1)
txt(819,582,'67,05 m',11,'s',teinte)
ligne(678,348,848,348)
para(679,377,148,'Les deux niveaux se superposent sous le promenoir.',12.2,18)
para(679,454,165,'La porte latérale vers Notre-Dame-sous-Terre reste fermée. Les niveaux de part et d’autre restent à confirmer.',12.2,17.5)
ligne(636,676,664,676,turq,2.8);txt(672,680,'Aller',11,'b',turq)
ligne(746,676,774,676,arg,2.8);txt(782,680,'Descente décalée de 2,30 m pour la lecture',11,'b',arg)
ligne(705,215,752,215,vert,1.2);poly([(712,211),(705,215),(712,219)],vert,1.2);txt(669,219,'Nord',11,'b')
ligne(934,215,1005.6,215,vert,2);txt(1014,219,'5 m',11,'b')
fin('Les aplats indiquent les volumes principaux. Le tracé vient des positions Blender, en coordonnées locales du promenoir.')

titre('Une descente avant la montée',4,'Coupe développée dans le sens de la visite. Le coude entre les deux galeries est déplié. Les hauteurs et les longueurs suivent la même échelle.')
section(44,173,'B','Profil du sol et de la voûte')
ligne(900,169,1030,169,vert,2)
for j in range(6):ligne(900+j*26,165,900+j*26,173,vert,1)
txt(1040,173,'5 m',11,'b')
def po(k,z):return (58+26*k,345-26*z)
# Du seuil au centre du grand berceau, puis axe du grand degré jusqu’au nord.
A=4.355
B=A-(O+E)/2
L=B+N-J
for z,n in [(0,'70,35 m'),(BAS,'67,05 m')]:
    ligne(*po(0,z),*po(L,z),'#DAD6CA',.9)
    txt(989,po(L,z)[1]-6,n,11,'b',teinte)
def coupe_sol():
    sol=[po(0,SEUIL)]
    z=SEUIL
    for i in range(12):
        u=A-X1+(i+1)*(X1-X0)/12
        sol.append(po(u,z));z-=(SEUIL-BAS)/12;sol.append(po(u,z))
    for a,b,n in GROUPES:
        for i in range(n):
            u=B+a-J+(b-a)*i/n
            sol.append(po(u,z));z-=BAS/24;sol.append(po(u,z))
    sol.append(po(L,z));return sol
profil=coupe_sol()
poly(profil+[(profil[-1][0],453),(58,453)],'#E1DACE',.85,'#E1DACE')
poly(profil,vert,2.1)
co=B-(E-(O+E)/2)
petit=[po(co*i/70,petite(A-co*i/70)+D) for i in range(71)]
grand=[po(co,voute(J)+rayon)]+[po(B+(N-J)*i/180,voute(J+(N-J)*i/180)+rayon) for i in range(181)]
for f in [petit,grand]:
    poly(f,gris,10);poly(f,teinte,1.3)
ligne(*petit[-1],*grand[0],teinte,1.1)
ligne(*po(L,0),*po(L,voute(N)+rayon),teinte,3)
ligne(*po(L,.549),*po(L,2.557),turq,4)
chemin=[po(A-x,z) for x,y,z in poses[480:694] if x<A]+[po(B+y-J,z) for x,y,z in poses[694:1266]]
poly(chemin,turq,2.1)
txt(59,210,'Depuis Saint-Étienne',13,'b')
txt(59,230,'Palier à 69,05 m',12,'s',teinte)
txt(58,272,'8′',19,'r',or1)
txt(281,232,'7′     /     Galerie nord-sud',13,'b',or1)
txt(804,216,'Fenêtre nord',13,'b')
txt(804,237,'Promenoir à droite',12,'s',teinte)
txt(272,373,'Point bas',12,'b')
txt(753,288,'Palier supérieur',12,'s',teinte)
for u,x,k in [(A-X1+1.8,86,'12 en descente'),(B-19.26-J,365,'3'),(B-15.57-J,463,'4'),(B-12.34-J,541,'11'),(B-8.47-J,643,'6')]:
    ux=po(u,0)[0];ligne(ux,453,ux,462,teinte)
    txt(ux-4 if k.isdigit() else x,480,k,12,'b',or1)
ligne(766,477,800,477,turq,2.3);txt(813,481,'Hauteur de la caméra',11.3,'s',teinte)
ligne(44,515,1072,515)
note(44,554,'Ce que fixe la maquette','La chapelle et le promenoir conservent les altitudes du master, 68,74 m et 70,35 m. Les deux marches existantes à la porte nord portent le palier à 69,05 m.',310)
note(393,554,'Ce qui est restitué','Le petit escalier descend de 1,99 m. Le grand degré remonte de 3,30 m en 24 hauteurs. Le profil du berceau suit les volumes des plans et les vues des deux extrémités.',310)
note(743,554,'Ce qui reste à relever','La répartition des marches et les cotes intermédiaires restent à vérifier. Le passage vers Notre-Dame et l’autre retour latéral sont fermés dans cette version.',312)
fin('Les cotes sont celles du modèle Blender. Cette coupe présente les profils nominaux, sans l’usure des marches ni le relief de la chaux.')

titre('Douze regards sur la traversée',5,'Photogrammes de contrôle de la scène 22. Le numéro à droite permet de retrouver le cadrage exact dans Blender.')
for i,(n,k) in enumerate([(5,'Le départ de la Roue'),(134,'La chapelle Saint-Étienne'),(380,'La porte nord'),(457,'Le virage du palier'),
 (502,'Les douze marches'),(712,'Au pied du grand degré'),(994,'La montée'),(1338,'Les portes jumelles'),
 (1413,'Le promenoir'),(1898,'Le demi-tour'),(1992,'La trémie'),(2273,'L’Aquilon')]):
    x=44+260*(i%4);y=157+188*(i//4)
    pic(video(n),x,y,248,139.5)
    txt(x,y+161,temps(n),10.5,'b',or1)
    txt(x+45,y+161,k,11,'s')
    txt(x+218,y+161,str(n),10.2,'b',teinte)
fin('Ouvrir Parcours.html pour retrouver les 21 points de vue sur le plan. Les photogrammes sont des rendus de contrôle à 480 × 270 pixels.')

titre('Lire et vérifier les raccords',6,'Le master rassemble les décors de visite et les scènes de travail antérieures. Les ressources initiales restent séparées.')
pic(3,44,161,493,296)
txt(44,483,'VUE 03    /    Le petit berceau depuis le palier de la chapelle',11,'b',or1)
pic(video(1898),564,161,508,296)
txt(564,483,'IMAGE 1898    /    Le débouché du promenoir face à la trémie',11,'b',or1)
note(44,536,'Dans Blender 4.5 LTS','La galerie autonome contient les dix cadrages fixes. Dans le master lié, choisir la scène 22, revenir à l’image 1 puis lancer la lecture. Le fichier de visite utilise quatre bibliothèques relatives.',310)
note(393,536,'Contrôle du trajet','Les deux scènes 00 et 22 ont été rouvertes. Pour chacune, 8 064 paires de rayons contrôlent le sol et la voûte. La hauteur libre minimale modélisée est de 2,04 m, sous les huisseries du promenoir.',310)
note(743,536,'Prochaine liaison','Recaler le palier entre le promenoir et la salle des Chevaliers avant de le prolonger vers le Cellier. Le trajet du Cellier à l’Aumônerie existe déjà dans la scène 19.',314)
fin('Les sources, les droits et les limites de restitution figurent dans References.csv, Inventaire-3D.xlsx et LIRE-MOI.md.')
c.save()
