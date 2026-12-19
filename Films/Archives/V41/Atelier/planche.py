"""Planche distincte de comparaison de la PR 40 et de la V41. Commande python3 Atelier/planche.py."""
from pathlib import Path
import json
from reportlab.pdfgen import canvas
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.lib.colors import HexColor as col
from reportlab.lib.utils import simpleSplit
D=Path(__file__).resolve().parents[1]
m=json.loads((D/'Mesures/comparaison-PR40.json').read_text())
for n,f in [('R','DejaVuSans'),('B','DejaVuSans-Bold'),('S','DejaVuSerif')]:
    pdfmetrics.registerFont(TTFont(n,'/usr/share/fonts/truetype/dejavu/'+f+'.ttf'))
W,H=920,680
p=canvas.Canvas(str(D/'Boucle-PR40.pdf'),pagesize=(W,H))
p.setTitle('Tour Boucle   /   Le modèle de Claude et la V41')
vert='#13685b';ink='#163733';gris='#47655f'
def t(x,y,s,size=12,font='R',c=ink):
    assert x+pdfmetrics.stringWidth(s,font,size)<896,s
    p.setFillColor(col(c));p.setFont(font,size);p.drawString(x,H-y,s)
def ligne(y):
    p.setStrokeColor(col('#bbd2c8'));p.line(40,H-y,880,H-y)
def par(x,y,s,w=402):
    for l in simpleSplit(s,'R',12,w):
        assert y<625
        t(x,y,l);y+=17
def decor(i,title,sub,nom):
    p.setFillColor(col('#faf9f4'));p.rect(0,0,W,H,fill=1,stroke=0)
    t(40,34,'MONT-SAINT-MICHEL    /    TOUR BOUCLE     •     PR 40     /     V41',10,'B',vert)
    t(705,34,'fix/tour-boucle-v40   •   02c9718',10,'B',gris);ligne(49)
    t(40,93,title,31,'S');t(40,121,sub,13,c=gris)
    for x,label,k in [(40,'PR 40    /    MODÈLE DE CLAUDE SUR LA V39','claude'),(470,'V41    /    INTÉGRATION AVEC LES MURETS','apres')]:
        t(x,155,label,10,'B',vert if x>40 else gris)
        p.drawImage(str(D/'Images'/(nom+'-'+k+'.jpg')),x,H-412,width=410,height=246)
    ligne(633);t(40,655,'© IGN   •   LiDAR HD 0367-6847   /   04.03.2026    •    Rendus de géométrie isolée sous lumière fixe    /    Consultation interne',10,c=gris)
    t(834,655,'0%d / 02'%i,10,'B',vert)
decor(1,'Ce que la PR 40 avait déjà restitué','Le script original de Claude produit 15 objets et 19 280 faces sur la V39. Les deux vues ont le même cadrage.','Boucle')
t(40,450,'Les quatre commits de la branche',16,'B')
for j,(h,texte)in enumerate([('7e46a8a','Logis, parapet et guérite'),('484bc80','Guérite, glacis et croupe'),('63bcf95','Calage des volumes sur le LiDAR'),('02c9718','Audit du front de mer sur la V39')]):
    t(40,483+j*29,h,11.8,'B',vert);t(126,483+j*29,texte,12)
t(40,601,'Le quatrième commit conserve le générateur du troisième.',11,c=gris)
t(470,450,'Le changement visible au pied du mur',16,'B')
par(470,481,'À gauche, une ancienne enveloppe forme un second mur devant le talus. La V41 masque ces faces, recoupe le support du pavage et conserve les deux retours de courtine. La couverture du logis garde son altitude. Le niveau du parapet et celui de la guérite baissent de 7 cm. Les deux retours sont des raccords de maquette, à confirmer sur site.')
p.showPage()
decor(2,'Sept centimètres au niveau du parapet','Sur 1 722 échos communs, le décalage vertical médian signé du parapet passe de +7,01 cm à +0,01 cm.','Rive')
t(40,443,'Écarts absolus médians au LiDAR',15,'B')
for x,s in [(40,'OUVRAGE'),(208,'ÉCHOS'),(310,'VERTICAL  /  PR 40    →    V41'),(600,'SURFACE 3D  /  PR 40    →    V41')]:t(x,466,s,10,'B',vert)
ligne(474)
def cm(z):return ('%.2f cm'%(100*z)).replace('.',',')
for j,(label,k)in enumerate([('Parapet','parapet'),('Guérite','guérite'),('Toit du logis','toit du logis')]):
    y=493+j*21
    t(40,y,label,12);t(208,y,str(m[k]['PR40']['n']),12)
    for x,part,champ in [(310,k,'abs'),(600,k+'_3D','mediane')]:
        t(x,y,cm(m[part]['PR40'][champ])+'      →      '+cm(m[part]['V41'][champ]),12)
ligne(545)
par(40,566,'Le rayon vertical peut frapper une rive au-dessus d’un retour de façade. À la guérite, 61 des 63 écarts verticaux de plus d’un mètre sont à moins de 20 cm du modèle en 3D.')
par(470,566,'La PR 40 suit légèrement mieux les surfaces en 3D. La V41 privilégie la cote verticale du parapet. Ces chiffres ne justifient pas de descendre toute la tour.')
p.showPage();p.save()
