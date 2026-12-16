"""Planche des vues de contrôle. Lire les JPEG en pleine taille dans Rendus."""
from pathlib import Path
from reportlab.pdfgen.canvas import Canvas
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.pdfbase.pdfmetrics import registerFont
from reportlab.lib.colors import HexColor
from io import BytesIO
import fitz,os
from PIL import Image
R=Path(__file__).resolve().parents[1]
d=R/'Rendus'
fonts=Path(os.environ.get('NOTO','/usr/share/fonts/truetype/noto'))
for nom,f in [('s','Sans-Regular'),('b','Sans-Bold'),('r','Serif-Regular')]:registerFont(TTFont(nom,str(fonts/('Noto'+f+'.ttf'))))
buf=BytesIO()
W,H=1640,1712
c=Canvas(buf,pagesize=(W,H))
def label(x,y,t,sz,font='s',couleur='#193839'):
    c.setFillColor(HexColor(couleur));c.setFont(font,sz);c.drawString(x,H-y,t)
def card(k,u,v,n,t):
    w=n*388-16;h=n*266-34
    x,y=52+388*u,150+266*v
    f=d/('Vue-%02d.jpg'%k)
    with Image.open(f) as im:a,b=im.size
    scale=max(w/a,h/b)
    c.saveState();p=c.beginPath();p.rect(x,H-y-h,w,h);c.clipPath(p,stroke=0)
    c.drawImage(str(f),x+(w-a*scale)*.5,H-y-(h+b*scale)*.5,width=a*scale,height=b*scale)
    c.restoreState()
    label(x,y+h+21,'%02d'%k,14,'b','#974F2D');label(x+33,y+h+21,t,15,'s')
c.setFillColor(HexColor('#F9F7F0'));c.rect(0,0,W,H,fill=1,stroke=0)
label(52,53,'MONT-SAINT-MICHEL      /      L’ABBAYE      /      LE NIVEAU DE L’AQUILON',16,'b','#974F2D')
label(49,116,'La salle de l’Aquilon',48,'r')
label(1275,109,'ÉTUDE EN TREIZE VUES     /     18',18,'b')
card(1,0,0,2,'Les deux nefs depuis l’escalier')
card(3,2,0,2,'Le degré du promenoir')
for j,(k,n) in enumerate([(9,'La grille ouverte'),(10,'Le palier sous la voûte'),(13,'La baie nord depuis les marches'),(5,'Corbeille et tailloir')]):card(k,j,2,1,n)
card(4,0,3,2,'La file des trois colonnes et les doubleaux')
for j,(k,n) in enumerate([(6,'Les jours du nord'),(12,'Les reins de la voûte'),(2,'Au pied des marches'),(11,'Le long du dallage')]):card(k,2+j%2,3+j//2,1,n)
for j,(k,n) in enumerate([(7,'Le plein cintre de la porte basse'),(8,'Depuis le seuil occidental')]):card(k,j,5,1,n)
label(841,1559,'Le parcours en mouvement',28,'r')
label(842,1600,'Scène 18     •     Du promenoir à la galerie basse     /     32 s',20)
label(842,1642,'Restitution partielle de la galerie 7 d’après Paul Gout. Images de travail sous Cycles.',15)
c.showPage();c.save()
pdf=fitz.open(stream=buf.getvalue(),filetype='pdf')
pix=pdf[0].get_pixmap()
Image.frombytes("RGB",(pix.width,pix.height),pix.samples).save(R/'Apercu.jpg',quality=95,subsampling=0)

