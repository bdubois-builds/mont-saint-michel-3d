"""Carnet visuel des trois plans, photogrammes extraits du master validé."""
from pathlib import Path
from reportlab.pdfgen import canvas
from reportlab.lib.colors import HexColor as col
from reportlab.pdfbase import pdfmetrics as typo
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.lib.utils import simpleSplit
from PIL import Image
import sys,subprocess as sp
for nom,police in [('Titre','NotoSerif-Regular'),('Ital','NotoSerif-Italic'),('Texte','NotoSans-Regular'),('Index','NotoSans-Bold')]:
    typo.registerFont(TTFont(nom,f'/usr/share/fonts/truetype/noto/{police}.ttf'))
film='Chevaliers-Master-10bits.mp4'
W,H=1024,670
fond,encre,orbrun,cendre,trait='#F6F3ED','#222321','#885022','#545650','#D0C8B9'
test='test' in sys.argv
c=canvas.Canvas('/tmp/chfilm/test.pdf' if test else 'La-lumiere-des-verrieres.pdf',pagesize=(W,H),pageCompression=1)
c.setTitle('La lumière des verrières  /  Salle des Chevaliers')
c.setAuthor('Mont-Saint-Michel 3D • La Traversée')
def texte(x,y,t,police='Texte',taille=14,couleur=encre,droite=False):
    c.setFillColor(col(couleur))
    c.setFont(police,taille)
    (c.drawRightString if droite else c.drawString)(x,H-y,t)
def bloc(x,y,t,w=257,r=14,dy=21):
    ls=simpleSplit(t,'Texte',r,w)
    for i,l in enumerate(ls):texte(x,y+i*dy,l,'Texte',r,cendre)
    return y+len(ls)*dy
def filet(y,x1=40,x2=W-40):
    c.setLineWidth(.7);c.setStrokeColor(col(trait));c.line(x1,H-y,x2,H-y)
def ouvrir(i,section):
    c.setFillColor(col(fond));c.rect(0,0,W,H,fill=1,stroke=0)
    texte(40,36,'MONT-SAINT-MICHEL     /     LA MERVEILLE', 'Index',11,orbrun)
    texte(344,36,section,'Texte',11,cendre)
    texte(W-40,36,f'0{i}    /    04','Index',11,orbrun,True)
    filet(53)
def photo(img,x,y,w):
    with Image.open(img) as j:h=j.height/j.width*w
    c.drawImage(str(img),x,H-y-h,w,h)
    return y+h
ouvrir(1,'SALLE DES CHEVALIERS')
texte(39,112,'La lumière des verrières','Titre',39)
texte(W-40,108,'Baie ouest     /     Image 80     /     00:00:03:07','Texte',13,cendre,True)
for tag,leg,x in [('avant','AVANT     /     Panneau visible',40),('apres','APRÈS     /     Verre corrigé',375)]:
    b=photo('Controles/'+tag+'.jpg',x,153,322)
    texte(x,b+25,leg,'Index',12,orbrun)
texte(727,178,'Le rectangle blanc','Titre',21)
z=bloc(727,212,'Le panneau qui éclaire la pierre apparaissait à travers la vitre. On voit son bord horizontal dans le tiers inférieur de la baie, à gauche.')
filet(z+3,727,984)
texte(727,z+38,'Le réglage dans Cycles','Titre',20)
z=bloc(727,z+71,'La lampe reste active. Seule sa visibilité à travers le verre change entre les deux images. La lumière naturelle et les reflets de la salle restent visibles.')
z=bloc(727,z+18,'Le fin quadrillage correspond aux carreaux assemblés au plomb. Il reste en place sur les deux vues.')
assert z<594,z
filet(607)
texte(40,640,'Même caméra, même exposition. Deux rendus Blender calculés avant étalonnage.','Texte',12,cendre)
texte(W-40,640,'Ouest  •  Grand jour  •  Jour 03','Ital',13,orbrun,True)
c.showPage()
plans=[
 (80,'01','La traversée','00:00 – 00:06','Au ras des colonnes, le regard suit la bande de soleil qui traverse le dallage depuis la grande baie ouest.'),
 (192,'02','Sous les ogives','00:06 – 00:11','La caméra monte le long des chapiteaux. Les fenêtres hautes éclairent les nervures au-dessus des cheminées.'),
 (321,'03','Depuis la galerie','00:11 – 00:15','Depuis le passage surélevé, un lent panoramique réunit les trois files de piliers et les ouvertures du mur nord.')]
for n,(i,num,titre,temps,desc) in enumerate(plans,2):
    ouvrir(n,'SALLE DES CHEVALIERS     /     PLAN '+num)
    texte(39,106,titre,'Titre',34)
    texte(W-40,103,temps,'Ital',18,orbrun,True)
    if test:p=Path('/tmp/chfilm/cine80.jpg')
    else:
        p=Path('Controles')/('Plan-'+num+'.jpg')
        sp.run(['ffmpeg','-v','error','-y','-threads','3','-ss',str((i-1)/24),'-i',film,'-frames:v','1','-vf','scale=in_color_matrix=bt709:out_color_matrix=bt601:flags=lanczos+accurate_rnd,format=yuvj444p','-q:v','1','-threads','2',str(p)],check=True)
    b=photo(p,40,136,944)
    z=bloc(40,b+39,desc,800,15,21)
    assert z<612
    texte(984,b+39,f'IMAGE  {i:03d}','Index',11,orbrun,True)
    filet(607)
    texte(40,640,'La Traversée   /   Reconstitution 3D de la salle des Chevaliers   /   CC BY 4.0','Texte',12,cendre)
    texte(984,640,'2 560 × 1 072     /     24 i/s','Texte',12,cendre,True)
    c.showPage()
c.save()
