"""Carnet A3 paysage. Les images Cycles et les figures doivent déjà être calculées."""
from pathlib import Path
from reportlab.pdfgen import canvas
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.pdfbase import pdfmetrics as fm
from reportlab.lib.colors import HexColor
from reportlab.lib.pagesizes import A3,landscape
from PIL import Image
import json,csv,os
D=Path(__file__).resolve().parents[1]
I=D/'Images'
b=json.loads((D/'Mesures/bilan.json').read_text())
s=json.loads((D/'Mesures/surface.json').read_text())
assert b['trajet']['distance_min']==.508 and s['cadre']['V42']['moins20']==.9744
W,H=landscape(A3)
c=canvas.Canvas(str(D/'Mont-V42.pdf'),pagesize=(W,H),pageCompression=1)
c.setTitle('Le passage de la Merveille · Du jardin au chemin de ronde')
c.setAuthor('Mont-Saint-Michel 3D · Atelier de restitution')
for k,m in [('n','open-sans/OpenSans-Regular'),('b','open-sans/OpenSans-Semibold'),('s','liberation/LiberationSerif-Regular'),('i','liberation/LiberationSerif-Italic')]:
    fm.registerFont(TTFont(k,os.environ.get('POLICES','/usr/share/fonts/truetype')+'/'+m+'.ttf'))
ink='#123c39';sub='#415e59';red='#a44829';grey='#b4c3b9';paper='#faf9f5';pale='#e9efea'
def rect(x,y,w,h,t):
    c.setFillColor(HexColor(t));c.rect(x,H-y-h,w,h,fill=1,stroke=0)
def ln(x,y,X,Y,t=grey,ep=.9):
    c.setStrokeColor(HexColor(t));c.setLineWidth(ep);c.line(x,H-y,X,H-Y)
def txt(x,y,text,font='n',size=15,color=ink,align='left'):
    c.setFillColor(HexColor(color));c.setFont(font,size)
    a=fm.stringWidth(text,font,size);X=x-({'right':a,'center':a*.5}.get(align,0))
    assert 0<=X and X+a<W and 0<y<H,(text,X,X+a,y)
    c.drawString(X,H-y,text)
def para(x,y,w,text,size=15,lh=22,color=sub,font='n'):
    line=''
    for word in text.split():
        trial=(line+' '+word).lstrip()
        if fm.stringWidth(trial,font,size)>w:
            txt(x,y,line,font,size,color);y+=lh;line=word
        else:line=trial
    if line:txt(x,y,line,font,size,color)
    return y
def photo(n,x,y,w,h,fit='cover',dx=.5,dy=.5):
    f=I/n
    with Image.open(f)as im:X,Y=im.size
    scale=(max if fit=='cover' else min)(w/X,h/Y)
    c.saveState();p=c.beginPath();p.rect(x,H-y-h,w,h);c.clipPath(p,stroke=0)
    c.drawImage(str(f),x+(w-X*scale)*dx,H-y-h+(h-Y*scale)*(1-dy),X*scale,Y*scale)
    c.restoreState()
def page(i,theme,title,legend):
    rect(0,0,W,H,paper)
    txt(50,40,'M O N T - S A I N T - M I C H E L     /     A T E L I E R   3 D','b',11,sub)
    txt(W-50,40,'V42     /     '+theme.upper(),'b',12,red,'right')
    ln(50,55,W-50,55)
    txt(50,110,title,'s',43)
    txt(51,140,legend,'n',16,sub)
    ln(50,781,W-50,781)
    txt(50,809,'La Merveille     /     Angle nord-est      •      © IGN, LiDAR HD 0367-6847, 4 mars 2026, édition du 20 novembre 2026','n',11.5,sub)
    txt(W-50,809,'V42      /      0'+str(i)+'    —    07','b',12,ink,'right')
def rep(x,y,note):
    txt(x,y,note,'b',12,red)
def note(x,y,label,t,w):
    txt(x,y,label,'s',24)
    return para(x,y+29,w,t,15,22)
def tag(x,y,t):
    a=fm.stringWidth(t,'b',11)+22;rect(x,y,a,24,ink);txt(x+11,y+16,t,'b',11,paper)
def cadres(nom,x,y,l,h,label):
    photo(nom+'.jpg',x,y,l,h);tag(x+12,y+12,label)
def ligne(x,y,col,leg):
    rect(x,y-8,20,5,col);txt(x+28,y,leg,'n',13)
page(1,'Restitution architecturale','Le passage de la Merveille','Le chemin du jardin passe sous deux niveaux de circulation, à l’angle nord-est de l’abbaye.')
photo('Jardin-apres.jpg',50,168,713,583,'cover',.60)
tag(66,184,'V42   /   CÔTÉ JARDIN')
rep(794,189,'01    /    LE PROBLÈME')
y=note(794,228,'Un passage sous la ronde','Le relevé aérien voyait la terrasse, tandis que le modèle exposait les pavés du chemin bas. Déplacer ces pavés aurait coupé le parcours vers le jardin.',341)
ln(794,356,W-50,356)
rep(794,389,'02    /    LA REPRISE')
note(794,428,'Deux paliers et une volée','Le tablier relie la cour à la volée de pierre. Le parapet tourne autour de la cour et rejoint les murs existants. Les arcs maintiennent le passage libre.',341)
ln(794,566,W-50,566)
txt(794,628,'97,4 %','s',48)
para(794,660,337,'des 1 213 points étudiés sont à moins de 20 cm d’une surface 3D, contre 39,1 % en V41. Ce contrôle emploie le relevé de calage.',15,21)
c.showPage()
page(2,'Sources et emprise','Un même retour sur les deux plans','Les plans situent le passage et l’escalier. Les hauteurs du modèle proviennent du relevé aérien contemporain.')
photo('Releve.png',48,165,598,517,'fit')
photo('Corroyer.jpg',679,182,193,240,'fit')
photo('Gout.jpg',890,182,244,240,'fit')
rep(677,451,'CORROYER   /   1877')
rep(897,451,'GOUT   /   1910')
para(677,476,198,'Figure 15, détail A. Mur arrondi et volée latérale.',13.5,19)
para(897,476,226,'Tome II, p. 388–389. Plan après restauration, détail du retour.',13.5,19)
ln(677,548,W-50,548)
note(677,587,'Lecture des plans','Les extraits sont orientés pour faciliter la comparaison, à des échelles différentes. La courbure et la volée se retrouvent dans le relevé. La forme exacte des passages couverts reste à vérifier sur place.',454)
ligne(64,708,'#173e82','Trajet V26');ligne(230,708,'#453f32','A et B désignent les deux coupes de la page 4.')
para(65,740,565,'Lambert-93 local, origine X 367 760 m, Y 6 846 810 m. Classes 1, 2 et 6.',12.5,18)
c.showPage()
page(3,'Avant et après','La cour, le mur et les escaliers','Les mêmes cadrages et la même lumière montrent les maillages Blender relus dans les deux versions.')
for k,nom in enumerate(['Haut','Est']):
    y=164+301*k
    for j,phase in enumerate(['avant','apres']):
        x=50+j*552
        cadres(nom+'-'+phase,x,y,538,251,'V4'+str(1+j)+'   /   '+('COUR' if k==0 else 'EST'))
    txt(50,y+275,['Le tablier est conservé. La nouvelle volée rejoint le palier haut et le chemin de ronde à l’ouest.','Un parapet continu remplace les deux lignes de couronnement qui se croisaient. L’escalier extérieur conserve sa pente.'][k],'n',14,sub)
c.showPage()
page(4,'Coupes transversales','Du chemin bas au chemin de ronde','Le trait supérieur décrit la première surface rencontrée à la verticale. Les traits fins détaillent le maillage coupé.')
photo('Profils.png',42,173,803,545,'fit')
ligne(63,741,'#946641','V41');ligne(166,741,'#073c3e','V42');ligne(275,741,'#d96537','Premiers échos IGN');ligne(495,741,'#173e82','Caméra V26')
rep(865,208,'A    /    LA VOLÉE')
txt(865,257,'2,82 m','s',37)
para(865,290,265,'La cour reprend le tablier à 51,93 m. La ronde atteint 54,75 m. La pente est répartie en 16 hauteurs de 17,6 cm. Ce nombre est une restitution.',15,21.5)
ln(865,432,W-50,432)
rep(865,467,'B    /    LE PASSAGE')
txt(865,514,'2,90 m','s',37)
para(865,546,265,'de hauteur libre minimale sur l’axe du trajet sous les ajouts. La valeur minimale descend à 2,82 m avec deux profils décalés de 22 cm.',15,21.5)
para(865,686,266,'Points IGN à 16,3 cm ou moins de la coupe, classes 1 et 6. Échelles horizontale et verticale différentes.',12.5,18)
c.showPage()
page(5,'Contrôle du relevé','Que mesurent les écarts verticaux ?','Les 1 213 premiers retours de classe bâtiment couvrent les zones L08 et L14 ainsi que leurs abords.')
photo('Ecarts.png',44,163,706,373,'fit')
ligne(61,554,'#157469','Moins de 20 cm');ligne(279,554,'#d2a13f','De 20 cm à 1 m');ligne(506,554,'#bb4e32','Plus de 1 m')
rep(775,203,'ÉCART VERTICAL ABSOLU MÉDIAN')
for x,t in zip([775,885,973,1074],['Zone','Points','V41','V42']):txt(x,243,t,'b',14)
for i,row in enumerate([['L08','155','8,28 m','1,25 cm'],['L14','108','5,37 m','5,1 cm'],['Ensemble','1 213','5,41 m','7,0 cm']]):
    y=286+42*i;ln(775,y-27,W-50,y-27)
    for x,t in zip([775,885,973,1074],row):txt(x,y,t,'b' if i==2 else 'n',15)
ln(775,387,W-50,387)
para(775,421,355,'Sur L08 et L14, 90 % des écarts absolus sont au plus de 4,5 cm et de 20,4 cm. Sur le cadre élargi, ce seuil atteint encore 3,41 m.',15,22)
ln(50,590,W-50,590)
note(50,629,'Le long des faces verticales','Un point de façade peut se trouver plusieurs mètres sous le couronnement à la même position en plan. Sur les 231 écarts verticaux de plus d’un mètre, 210 points sont à moins de 20 cm d’un triangle en 3D.',507)
note(603,629,'Distance à la surface la plus proche','Sur tout le cadre, la médiane 3D passe de 80 cm à 3,8 cm. Le seuil à 90 % passe de 3,25 m à 12,2 cm. La distance maximale observée est de 36 cm. Une surface proche peut appartenir à un autre élément.',527)
c.showPage()
page(6,'Parcours de contrôle','Sous le chemin de ronde','La caméra V26 garde son trajet. Le passage en biais débouche sur le jardin après le franchissement du porche est.')
for k,nom in enumerate(['Porche','Sortie']):
    for j,phase in enumerate(['avant','apres']):
        x=50+j*552
        cadres(nom+'-'+phase,x,169+k*266,538,250,'V4'+str(1+j)+'   /   '+('ENTRÉE EST' if k==0 else 'SORTIE JARDIN'))
para(51,719,1071,'Les 453 positions de caméra ont été testées des images 640 à 1 092. Aucun des 1 359 sondages du sol ne décèle de déplacement supérieur à 2 mm. La distance minimale de la caméra aux nouveaux objets est de 51 cm, contre 49 cm pour la scène locale complète.',15,22)
c.showPage()
page(7,'État de la restitution','Ce qui reste à confirmer','L’escalier et le petit volume couvert suivent les pentes du LiDAR. Les détails hors de vue du capteur demandent encore une vérification.')
photo('Ronde-apres.jpg',50,169,635,370)
tag(64,183,'V42   /   AU PIED DE LA VOLÉE')
note(715,197,'Ce que le modèle conserve','Sur 115 objets examinés dans le secteur initial, 113 gardent les mêmes triangles et le même ordre de matériaux. Deux maillages portent des masques réversibles. La V42 ajoute dix objets à la scène.',419)
ln(715,344,W-50,344)
note(715,385,'Les trois vues utiles','Une photo de chaque entrée prise dans l’axe documenterait la naissance et le profil des arcs. Une troisième, prise depuis le palier haut, permettrait de compter les marches et de lire le garde-corps et la couverture.',419)
ln(50,575,W-50,575)
note(50,616,'Raccords mesurés','Les sondages des deux paliers et de la rive du pont retrouvent la cote prévue à 7,5 mm près, joints compris. Les trois profils de la volée ont chacun 16 hauteurs régulières.',485)
note(593,616,'Portée du contrôle','Les vues Cycles utilisent une palette de lecture sur un extrait du décor. Le relevé employé pour le calage ne fournit pas une validation indépendante des parties cachées. Le film et la caméra active restent inchangés.',525)
para(50,757,1070,'Dossier joint     /     Comparer.html     •     Mesures/bilan.json     •     Mesures/surface.csv     •     Mesures/plans.csv     •     Droits/IGN.md',12,15)
c.showPage();c.save()
