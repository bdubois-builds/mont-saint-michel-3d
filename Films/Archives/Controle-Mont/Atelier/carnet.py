"""Carnet A4 en paysage. Les points et profils proviennent des mesures du dossier de calcul."""
from reportlab.pdfgen.canvas import Canvas
from reportlab.lib.pagesizes import A4,landscape
from reportlab.pdfbase import pdfmetrics as fm
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.lib.utils import simpleSplit
from reportlab.lib.colors import HexColor
import numpy as np,json,csv
from pathlib import Path
for n,f in [('r','open-sans/OpenSans-Regular'),('b','open-sans/OpenSans-Bold'),('h','liberation/LiberationSerif-Regular'),('i','liberation/LiberationSerif-Italic')]:
 fm.registerFont(TTFont(n,'/usr/share/fonts/truetype/'+f+'.ttf'))
def rows(n):return list(csv.DictReader(open(n+'.csv')))
def index(n,k='id'):return {v[k]:v for v in rows(n)}
az=index('axes-M','cle');g=index('bilan-M');l=index('ecarts');p=rows('contacts-M')
c=Canvas('Controle-Mont.pdf',pagesize=landscape(A4))
c.setTitle('Mont-Saint-Michel   /   LiDAR, murs et terrasses')
c.setAuthor('Mont-Saint-Michel 3D')
W,H=landscape(A4)
fond='#FAF8F1';ink='#123B35';light='#516862';line='#AABBB1';red='#A23F22';bleu='#125781';warm='#EBE9DF'
def txt(x,y,s,fs=10,f='r',col=ink,right=False):
 c.setFillColor(HexColor(col));c.setFont(f,fs)
 (c.drawRightString if right else c.drawString)(x,H-y,s)
def para(x,y,s,w,fs=10.8,lead=15,col=ink):
 for t in simpleSplit(s,'r',fs,w):txt(x,y,t,fs,'r',col);y+=lead
 return y
def li(x,y,a,b,col=line,d=.65):
 c.setLineWidth(d);c.setStrokeColor(HexColor(col));c.line(x,H-y,a,H-b)
def box(x,y,w,h,col):
 c.setFillColor(HexColor(col));c.rect(x,H-y-h,w,h,stroke=0,fill=1)
def point(x,y,r,col):
 c.setFillColor(HexColor(col));c.circle(x,H-y,r,stroke=0,fill=1)
def header(k,name,title):
 c.bookmarkPage(str(k));c.addOutlineEntry(title,str(k))
 box(0,0,W,H,fond)
 txt(36,28,'MONT-SAINT-MICHEL     /     CONTRÔLE DES EXTÉRIEURS',8.4,'b')
 txt(805,28,name.upper()+'     /     0'+str(k),8.4,'b',red,True)
 li(36,39,805,39);txt(35,77,title,30,'h')
 li(36,557,805,557);txt(36,575,'V39    /    ÉTUDE DU JARDIN SUD     •     PR 38',7.6,'b')
 txt(805,575,'LiDAR HD © IGN, 4 mars 2026     /     Coordonnées locales en mètres     /     '+str(k)+' sur 5',8,'r',light,True)
def tag(x,y,s,col=red):txt(x,y,s.upper(),8.5,'b',col)
def hr(n):return ('%+.2f'%float(n)).replace('.',',').replace('-','−')
header(1,'Vue générale','Où reprendre le Mont en premier ?')
x0=36;y0=99;w=468;h=w*15/16
c.drawImage('fond.jpg',x0,H-y0-h,w,h)
def pos(x,y):return x0+w*(float(x)+160)/320,y0+h*(150-float(y))/300
for key,t in g.items():
 if int(t['collisions'])>0:point(*pos(t['x'],t['y']),2.5,red)
for key,t in l.items():
 if int(t['confirmation']):point(*pos(t['x'],t['y']),2.2,bleu)
for k,a,b in [('L01',-1,42),('L02',-53,-28),('L09',-38,30),('M03',14,-35),('M12',-50,15),('M02',-27,37),('M57',-45,34),('M27',-49,-25),('L21',22,-17),('M09',22,21)]:
 t=(l if k[0]=='L'else g)[k];x,y=pos(t['x'],t['y']);color=bleu if k[0]=='L'else red
 point(x,y,4.8,fond);point(x,y,3.3,color);li(x,y,x+a,y+b,color,.85)
 box(x+a-14,y+b-8,28,15,color);txt(x+a-9.5,y+b+3,k,8.6,'b',fond)
txt(55,124,'N',9,'b');li(58,131,58,152,ink,1);li(54,136,58,130,ink,1);li(62,136,58,130,ink,1)
box(52,513,w*50/320,2,ink);txt(52,507,'50 m',8,'b')
txt(36,549,'Le nord est en haut. Les repères renvoient à la carte interactive et aux tableaux de mesures.',8.3,'i',light)
tx=530
tag(tx,111,'01   /   Tour Basse',bleu)
txt(tx,146,'+4,18 m',30,'h',bleu)
para(tx,168,'Le pavage du chemin de ronde se prolonge à la même altitude sur une plateforme plus basse. Traiter le changement de niveau et le raccord de la courtine est.',266)
li(tx,228,805,228)
tag(tx,250,'02   /   Murets du bourg')
txt(tx,285,'41 zones',30,'h',red)
para(tx,306,'Les pierres de couverture se recoupent par endroits. Commencer par M12 près de Saint-Pierre, puis M02 et M09 au sud du bourg et M03 au nord-est.',265)
li(tx,367,805,367)
tag(tx,389,'03   /   Jardin sud')
para(tx,411,'La reprise a écarté 111 paires proches. Le secteur M57, plus bas côté baie, conserve deux lignes rapprochées. Vérifier leur rôle sur une vue oblique.',269)
point(tx+4,497,3,bleu);txt(tx+14,500,'38 écarts concordants sur deux bandes de vol',9,'r',bleu)
point(tx+4,517,3,red);txt(tx+14,520,'41 groupes avec intersection de dalles',9,'r',red)
c.showPage()
header(2,'Rempart est   /   L01','La tour Basse a son propre niveau')
para(36,103,'Coupe ouest–est à Y = −34,74 m. Les points LiDAR sont issus d’une bande de 1,30 m de largeur, centrée sur le profil.',755,10.2)
A=np.load('ign.npz');x,y,z=A['xyz'].T*.01;B=A['bande']
G=np.load('v39.npz')['z']*.01
def coupe(xmin,xmax,y0,zmin,zmax):
 px=lambda v:65+(v-xmin)*733/(xmax-xmin)
 py=lambda v:335-(v-zmin)*185/(zmax-zmin)
 for k in range(zmin,zmax+1,2):
    li(65,py(k),798,py(k),'#CAD5C9',.55);txt(54,py(k)+3,str(k),8,'r',light,True)
 for k in range(xmin,xmax,2):txt(px(k)-7,351,str(k),8,'r',light)
 for i in np.flatnonzero((abs(y-y0)<.65)&(x>xmin)&(x<xmax)&(z>zmin)&(z<zmax)):
    point(px(x[i]),py(z[i]),1.45,bleu if B[i]==21 else '#338E77')
 zz=G[int((y0+150)*10)]
 u=np.arange(len(zz))*.1-159.95
 c.saveState();clip=c.beginPath();clip.rect(64,H-336,735,188);c.clipPath(clip,stroke=0)
 for i in np.flatnonzero((u>xmin-.1)&(u<xmax)):
    li(px(u[i]),py(zz[i]),px(u[i+1]),py(zz[i+1]),red,1.9)
 c.restoreState()
 txt(36,134,'Z · m',8,'b');txt(798,351,'X · m',8,'b',light,True)
 return px,py
px,py=coupe(122,146,-34.74,6,22)
li(139,129,158,129,red,2);txt(164,132,'Modèle Blender',8.5,'b',red)
for xx,s,col in [(285,'Bande 21',bleu),(384,'Bande 22','#338E77')]:
 point(xx,129,2.4,col);txt(xx+7,132,s,8.5,'b',col)
txt(px(124),py(18.3),'Maison 092',10,'b');txt(px(133.4),py(19.1),'Chemin',10,'b')
txt(px(136),py(11),'Plateforme basse',10,'b',bleu)
li(px(139),py(16.76),px(139),py(12.58),ink,1.3)
for h in (16.76,12.58):li(px(139)-4,py(h),px(139)+4,py(h),ink,1.3)
txt(px(139)+7,py(14.4),'4,18 m',12,'b')
li(36,374,805,374)
for xx,t1,t2,t3 in [(36,'Le laser','12,58 m','2 354 premiers retours classés bâti sur 117 cellules. Les bandes 21 et 22 donnent chacune un écart médian de +4,18 m.'),(302,'La scène','16,76 m','Au point X = 138,88 m, le revêtement des venelles à 16,76 m couvre le support à 16,75 m. Les deux couches suivent la même ligne.'),(570,'La reprise','Image 617','Repère le plus proche sur le trajet V25. Conserver la cote du chemin, reprendre la plateforme et documenter la liaison. Le type d’accès reste à vérifier.')]:
 tag(xx,398,t1);txt(xx,431,t2,24,'h');para(xx,454,t3,228,10.3,14.6)
txt(36,542,'Les altitudes citées sont les médianes du groupe. L’échelle verticale du graphique est resserrée pour la lecture.',9.2,'i',light)
c.showPage()
header(3,'Parallèles et croisements','Deux murs proches peuvent avoir des rôles différents')
para(36,103,'Les dessins utilisent la largeur du couronnement et les axes 3D du modèle. Le nord est en haut. Chaque extrait a sa propre échelle.',772,10)
def zoom(k,x0,y0,w,h):
 pairs=[r for r in p if r['id']==k]
 tab={r[i]:i for r in pairs for i in ('a','b')};cpts=[]
 for n,j in tab.items():
    a=az[n];x,y,u,v,d=[float(a[q])for q in ('x','y','u','v','largeur')]
    v0=np.array([x,y]);v1=np.array([u,v]);N=np.array([v-y,x-u]);N*=d*.5/np.linalg.norm(N)
    cpts.append((np.array([v0-N,v1-N,v1+N,v0+N]),j))
 pts=np.vstack([v for v,i in cpts]);C=(pts.min(0)+pts.max(0))*.5;r=min((w-24)/np.ptp(pts[:,0]),(h-30)/np.ptp(pts[:,1]))
 def place(a):return (a-C)*[r,-r]+[x0+w*.5,y0+h*.5]
 box(x0,y0,w,h,'#E6EBE3')
 for j in ['a','b']:
    c.saveState();c.setFillAlpha(.76)
    for V,t in cpts:
        if j!=t:continue
        path=c.beginPath()
        for i,(xx,yy)in enumerate(place(V)):(path.moveTo if i==0 else path.lineTo)(xx,H-yy)
        path.close();c.setFillColor(HexColor(bleu if j=='a'else red));c.setStrokeColor(HexColor(fond));c.setLineWidth(.35);c.drawPath(path,fill=1,stroke=1)
    c.restoreState()
 for row in pairs:
    if row['collision']=='1':
        xx,yy=place(np.array([float(row['x']),float(row['y'])]));point(xx,yy,3.7,fond);point(xx,yy,2,ink)
 metres=1 if r>19 else 5
 li(x0+12,y0+h-15,x0+12+r*metres,y0+h-15,ink,1.6);txt(x0+12,y0+h-21,str(metres)+' m',8,'b')
for i,(k,t1,t2,leg)in enumerate([('M02','Bourg sud','6 intersections','Deux séries de murs se recoupent le long du coude. Contrôler le raccord aux deux extrémités avant de choisir un seul couronnement.'),('M12','Saint-Pierre','5 intersections','Cinq paires sur cinq se traversent. Les deux rangées présentent seulement 2 cm de différence médiane de hauteur. Reprendre ce linéaire en premier.'),('M57','Sous le jardin sud','1 intersection','Deux rangées suivent le bas du jardin avec 6,9 cm de jeu médian. La petite collision se situe à X = −4,08 m et Y = −84,44 m. Relire la rive côté baie.')]):
 xx=36+262*i;tag(xx,132,k+'   /   '+t1);zoom(k,xx,145,245,196)
 txt(xx,373,t2,21,'h');para(xx,397,leg,236,10.3,14.5)
li(36,482,805,482)
point(40,504,3,ink);txt(49,507,'Milieu de la paire dont les dalles se traversent. Bleu et rouge distinguent les deux axes comparés dans chaque paire.',9,'r',light)
para(36,530,'Un muret médian peut séparer un escalier de sa rampe. Un mur de soutènement peut également porter une seconde rive. Le laser aérien seul ne tranche pas ces cas.',752,10.1,14)
c.showPage()
header(4,'Ordre des contrôles','Les écarts à vérifier avant de déplacer la maçonnerie')
para(36,105,'L’écart est positif quand la surface supérieure de Blender est plus haute que les retours IGN. Les chiffres portent sur chaque groupe de cellules.',770,10)
box(36,127,769,27,ink)
for x,t in [(46,'ID'),(90,'Secteur'),(258,'Écart'),(327,'Cellules'),(389,'21   /   22  (m)'),(502,'Décision proposée')]:txt(x,145,t,9,'b',fond)
for i,(k,t,rec) in enumerate([('L01','Tour Basse','Reprendre la rupture de niveau et le garde-corps.'),('L02','Courtine est, côté bourg','Rechercher une toiture ou un retour de terrasse.'),('L03','Arrière de la courtine','Vérifier le vide entre la maison et le rempart.'),('L06','Jardins orientaux','Distinguer terrain nu, annexe et couvert végétal.'),('L09','Fanils, retour ouest','Vérifier le volume de couverture côté tour Gabriel.'),('L13','Maison 008','Recaler les pans de toit à partir des égouts.'),('L21','Châtelet','Vérifier la hauteur du couronnement et les saillies.'),('L10','Ruelle est','Regarder le débord du toit avant de toucher au sol.')]):
 q=l[k];y=154+i*32
 if i%2==0:box(36,y,769,32,warm)
 for xx,s in [(46,k),(90,t),(258,hr(q['ecart_m'])+' m'),(330,q['cellules']),(389,hr(q['bande21'])+'  /  '+hr(q['bande22'])),(502,rec)]:txt(xx,y+20,s,9.2,'b'if xx in [46,258]else'r',bleu if xx==46 else ink)
tag(36,439,'Pourquoi la valeur extrême ne passe pas en tête')
para(36,462,'Dans la ruelle L10, un pavage à 8,68 m est comparé à des retours classés bâti vers 23,68 m sur quatre cellules. Le faisceau peut avoir intercepté un étage en surplomb. Il faut regarder la silhouette avant de déplacer les pavés.',350,10.3,14.8)
tag(437,439,'Le prochain passage de caméra')
para(437,462,'Sur le parcours de contrôle V25, les images 617, 768 et 788 sont les plus proches de L01, L02 et L03 en plan. Prévoir une plongée et une vue rasante depuis la baie. Les numéros correspondent au trajet de contrôle des remparts.',356,10.3,14.8)
c.showPage()
header(5,'Fiabilité et suite','Ce que vérifie le contrôle')
def bloc(x,y,w,t,body):
 tag(x,y,t);return para(x,y+22,body,w,10.25,14.7)
bloc(36,112,355,'Le relief visible depuis le ciel','La dalle 0367-6847 contient 14 791 744 échos. Le carré de 380 m autour du Mont en contient 3 096 184. Le calcul compare les premiers retours du sol et du bâti à la surface supérieure des triangles Blender sur une grille de 10 cm. La mer et la végétation principale sont écartées.')
bloc(36,227,355,'Les zones stables de la V39','Sur 233 565 points du sol, l’écart absolu médian vaut 7 cm. Sur 205 727 points classés bâti, il vaut 11 cm. Le 90ᵉ centile atteint respectivement 33 cm et 3,18 m. Les décalages en plan et les surplombs amplifient les écarts en hauteur.')
bloc(36,330,355,'Les limites du relevé','Les 53 groupes sont des signaux de contrôle. 38 se retrouvent avec des valeurs proches sur les deux bandes. Le relevé a déjà servi à certains calages. Il ne fournit pas une validation indépendante, ni une mesure des pièces intérieures ou des faces cachées.')
bloc(436,112,365,'Le modèle avec le jardin de la PR 38','Sur 6 554 tronçons, le filtre retient 1 273 paires à relire. Parmi les 1 182 paires de l’ancien réseau, 87 présentent une intersection des dalles, réparties sur 41 zones. Les 91 autres paires associent des profils différents ou remaniés et restent à contrôler par coupe.')
bloc(436,227,365,'Les autres murs','Un second passage compare 239 305 faces verticales de toutes les maçonneries et des autres objets maillés. Sur les faces coïncidentes, 4 565 sont opposées et quatre ont le même sens dans la fondation du coude ouest. Examiner cette fondation avant de retoucher les volumes.')
bloc(436,343,365,'Avant le prochain tournage','Contrôler les niveaux de part et d’autre, choisir le tracé à garder, puis masquer les anciennes faces de façon réversible. Rejouer le test sur les paires et relire la vue depuis le chemin. Les repères M et L sont communs à la carte, aux tableaux de mesures et à la maquette.')
li(36,457,805,457)
txt(36,479,'Sources et repères',16,'h')
para(36,499,'LiDAR HD © IGN, mission 25LHDEE du 4 mars 2026, édition du 20 novembre 2026, Licence Ouverte 2.0. Origine Lambert-93 en mètres (367 760, 6 846 810), altitudes IGN69. Blender 4.5.17 LTS, master V39 et étude du jardin sud. La méthode et les exclusions figurent dans le dossier de mesures.',752,9.6,13.6,light)
c.showPage();c.save()
