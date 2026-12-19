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
assert b['L15']['V43']['n']==135
W,H=landscape(A3)
c=canvas.Canvas(str(D/'Mont-V43.pdf'),pagesize=(W,H),pageCompression=1)
c.setTitle('La barbacane du Châtelet · Mesures et restitution')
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
    txt(W-50,40,'V43     /     '+theme.upper(),'b',12,red,'right')
    ln(50,55,W-50,55)
    txt(50,110,title,'s',43)
    txt(51,140,legend,'n',16,sub)
    ln(50,781,W-50,781)
    txt(50,809,'Le Châtelet     /     Barbacane      •      © IGN, LiDAR HD 0367-6847, 4 mars 2026, édition du 20 novembre 2026','n',11.5,sub)
    txt(W-50,809,'V43      /      0'+str(i)+'    —    08','b',12,ink,'right')
def rep(x,y,note):
    txt(x,y,note,'b',12,red)
def note(x,y,label,t,w=327):
    txt(x,y,label,'s',25)
    end=para(x,y+30,w,t,14.4,20.8)
    assert end<773,(label,end)
def paire(n,leg1,leg2):
    for x,label,name,leg in [(50,'V42',n+'-avant.jpg',leg1),(606,'V43',n+'-apres.jpg',leg2)]:
        photo(name,x,173,533,320,'contain')
        txt(x,523,label,'b',14,red)
        para(x+52,523,475,leg,14.5,20)
    ln(50,589,W-50,589)
def fin():c.showPage()
page(1,'Restitution extérieure','La barbacane du Châtelet','Mont-Saint-Michel   /   Du Grand Degré au parvis, à la jonction de la Merveille et des défenses de l’abbaye')
photo('Matiere-Cour.jpg',50,168,745,447,'contain')
rep(826,190,'AU-DESSUS DE LA COUR')
txt(825,244,'Le palier ouest','s',36)
para(826,280,303,'Le LiDAR relève une surface vers 55,50 m à côté de la porte. La V42 y laissait apparaître le terrain, plus de quatre mètres en contrebas.',16,23)
para(826,413,303,'Le nouveau palier rejoint les pierres de l’avant-porte. Sur la rive opposée, une courtine crénelée borde la cour. Le passage public conserve son profil.',16,23)
txt(51,640,'Étude Cycles avec les matériaux du master, sous une lumière de contrôle. Le décor est limité à la barbacane.','i',14,sub)
ln(50,666,W-50,666)
for x,val,leg in [(50,'4,44 m','Écart vertical médian absolu en V42'),(417,'4,66 cm','Même mesure sur les 135 points en V43'),(794,'2,93 m','Hauteur libre minimale sur les tracés testés')]:
    txt(x,719,val,'s',38)
    txt(x,750,leg,'n',14,sub)
fin()
page(2,'Sources','Du plan à la pierre','Les deux dessins situent le degré et les défenses. La photographie donne la silhouette actuelle de la porte.')
photo('Grand-Degre.jpg',50,177,362,483,'contain')
photo('Corroyer-82.jpg',441,177,698,294,'contain')
photo('Gout.jpg',454,492,245,248,'contain')
rep(50,691,'LE GRAND DEGRÉ')
para(50,717,365,'Tanya Dedyukhina, Wikimedia Commons, CC BY 3.0. Crédit et lien dans Droits/Barbacane.md.',14,20)
rep(729,515,'ÉDOUARD CORROYER    /    1877')
para(729,542,403,'La figure 82, en haut, fait apparaître la cour, son enceinte et le petit degré entre la tour et l’avant-porte. Le nord est à droite.',14.3,20)
rep(729,640,'PAUL GOUT    /    1910')
para(729,666,403,'À gauche, extrait du plan du tome II, p. 388-389. Le coude au pied de la tourelle motive une montée en biais. Le nombre de marches reste une hypothèse.',14.3,20)
fin()
page(3,'Relevé','Le palier se détache du passage','Les contours noirs reprennent les cellules de détection. La ligne blanche repère la coupe A–A′ de la planche suivante.')
photo('Plans.png',42,161,W-84,478,'contain')
ln(50,656,W-50,656)
note(50,691,'L15   /   Le palier','Neuf cellules de 1 m² montrent une surface haute au droit du retour crénelé.')
note(417,691,'L33 et L30   /   La cour','Les deux îlots vers 54,4 m restent à identifier. Leur hauteur n’est pas appliquée au pavage.')
note(785,691,'La rive est','Le mur suit le bord des retours hauts. Le chemin en contrebas garde son altitude.',350)
fin()
page(4,'Coupe transversale','Le niveau des pavés est conservé','A–A′   /   Y = 32,28 m. La coupe montre la première surface rencontrée depuis le haut. Les échelles des axes diffèrent.')
photo('Coupe.png',50,164,W-100,399,'contain')
ln(50,579,W-50,579)
note(50,619,'Côté tourelle','À gauche, le palier suit le groupe de points vers 55,5 m. Le parapet monte à près de 57,7 m. La pente du degré permet de rejoindre la porte.',334)
note(421,619,'Au centre','Le chemin existant passe entre les deux ouvrages. Dans cette coupe, le pavage reste un peu plus haut que les retours du sol. Le corriger demande de reprendre toute la volée.',333)
note(790,619,'Vers la baie','Le relevé montre le chemin de ronde et son parapet. Un petit décalage horizontal sur une arête peut donner plusieurs mètres d’écart vertical.',340)
fin()
page(5,'Escalier','De l’ancien muret au petit degré','Deux cadrages identiques sous le même éclairage. Une palette simplifiée distingue les pierres et les joints.')
paire('Pied','Le muret s’élève devant le terrain. Son retour traverse le départ du degré restitué.','Le petit escalier raccorde le pavage au palier. Sa joue en pierre reprend le biais du plan ancien.')
note(50,631,'La première volée','19 hauteurs de 17,6 à 18,2 cm, mesurées sur trois lignes. Le raccord au palier est inférieur à 7 mm.')
note(417,631,'En haut','Cinq hauteurs de 17,9 à 18,8 cm complètent la montée. Le dernier giron rejoint le couronnement à 8 mm près.')
note(785,631,'Interprétation','Le tracé peut évoluer si de nouvelles vues obliques précisent les marches, la largeur du limon et les parements.',350)
fin()
page(6,'Courtine','Une seule ligne de défense à l’est','Le parement rejoint la porte au-dessus de l’escalier. Les trois contreforts sont une interprétation de l’élévation de Corroyer.')
paire('Est','Depuis la baie, la cour reste ouverte et le muret bas s’interrompt avant la porte.','Le nouveau mur porte le chemin de ronde. Son extrémité rejoint le piédroit de l’arc existant.')
photo('Corroyer-72.jpg',50,605,190,154,'contain')
note(268,635,'Le dessin de 1877','Édouard Corroyer, figure 72. Le relevé aérien donne la hauteur de la courtine. Il décrit mal la saillie des contreforts sous les créneaux.',408)
note(733,635,'Les tronçons masqués','Le modèle masque ensemble les corps et les couvertines des 22 tronçons remplacés sur les deux rives. Le masque V43 est réversible.',399)
fin()
page(7,'Raccords','La porte reste libre','Vue depuis le Grand Degré et contrôle des niveaux après réouverture du master dans Blender.')
photo('Matiere-Porte.jpg',50,167,595,357,'contain')
photo('Matiere-Degre.jpg',663,167,476,357,'cover')
txt(51,554,'Les deux vues utilisent les matériaux du master et un éclairage de contrôle. Le décor autour de la porte est isolé.','i',15,sub)
ln(50,583,W-50,583)
note(50,624,'Sous l’arc','Sept tracés sur une largeur de 2,28 m donnent 2 177 positions. Aucun changement de hauteur du sol. La garde minimale mesurée atteint 2,93 m.')
note(417,624,'Au pied du mur','465 points sur trois lignes à l’est gardent la même altitude. Les deux appuis de la porte sont couverts sur les 47 610 points de la grille de contrôle.')
note(785,624,'Pour le film','La caméra active V27 et la trajectoire V26 restent à distance. Les tracés sous la porte sont des tests locaux. La traversée filmée reste à réaliser.',350)
fin()
page(8,'Bilan','Ce que la mesure permet de conclure','Les deux versions sont comparées aux mêmes premiers retours LiDAR. Les valeurs du tableau sont en mètres.')
cols=[52,409,526,677,821,963,1135]
for x0,t in zip(cols,['Emprise','Points','Z méd. V42','Z méd. V43','Z P90 V43','3D méd. V42','3D méd. V43']):
    txt(x0,202,t,'b',13.5,sub,'left' if x0==52 else 'right')
ln(50,217,W-50,217)
def fmt(x):return ('%.3f'%x).replace('.',',')
for j,(nom,id) in enumerate([('Palier ouest · L15','L15'),('Îlot ouest · L33','L33'),('Îlot est · L30','L30'),('Rive est · toutes classes','est'),('Cadre élargi · toutes classes','ensemble')]):
    h=247+42*j;q=b[id]
    if j in (0,4):rect(50,h-23,W-100,36,pale)
    txt(56,h,nom,'b'if j==0 else'n',14.3)
    for x0,t in zip(cols[1:],[str(q['V43']['n']),fmt(q['V42']['abs']),fmt(q['V43']['abs']),fmt(q['V43']['p90']),fmt(q['surface42']['abs']),fmt(q['surface43']['abs'])]):
        txt(x0,h,t,'b'if j==0 else'n',14.3,ink,'right')
ln(50,435,W-50,435)
para(51,464,1088,'Z indique l’écart vertical absolu. Le P90 donne le seuil sous lequel se situent 90 % des écarts. La distance 3D mesure le triangle le plus proche, qui peut appartenir à la face voisine. Les lignes du tableau se recouvrent et ne doivent pas être additionnées.',14.3,21)
note(50,550,'Deux lignes de vol','Sur les neuf cellules L15, la bande 21 donne une médiane verticale absolue de 3,40 cm sur 86 points et la bande 22 de 6,02 cm sur 49 points. La détection initiale retenait 110 échos stables.')
note(417,550,'Un bord à surveiller','Un écho de L15 conserve 2,01 m d’écart vertical au bord du parapet. Il se situe à moins de 1 cm d’une face en 3D. Sur les neuf cellules, 126 des 135 écarts verticaux restent sous 20 cm.')
note(785,550,'Limites du calage','Les trois petits secteurs utilisent la classe bâti. Le cadre élargi couvre 13 × 14 m. Les façades, la tourelle et les deux îlots de cour restent à examiner. Ces points ont servi au calage.',349)
txt(51,751,'Repère local Lambert-93    /    E = 367 760 + X    •    N = 6 846 810 + Y    /    IGN69    •    Mesures détaillées et sources dans l’atelier V43.','i',14,sub)
fin()
c.save()
