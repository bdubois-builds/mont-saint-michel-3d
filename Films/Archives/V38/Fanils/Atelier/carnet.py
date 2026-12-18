"""Carnet des Fanils. Images de la scène seule, sans incrustation des photographies de référence."""
from pathlib import Path
from reportlab.pdfgen.canvas import Canvas
from reportlab.pdfbase import pdfmetrics as fm
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.lib.colors import HexColor, Color
from reportlab.lib.pagesizes import A4,landscape
for k,name in [('Sans','open-sans/OpenSans-Regular'),('Demi','open-sans/OpenSans-Semibold'),('Serif','liberation/LiberationSerif-Regular'),('It','liberation/LiberationSerif-Italic')]:
    font=Path('/usr/share/fonts/truetype/'+name+'.ttf')
    if not font.exists():font=Path(str(font).replace('Semibold','SemiBold'))
    fm.registerFont(TTFont(k,str(font)))
W,H=landscape(A4)
papier='#F7F5EF';ink='#15272C';taupe='#545F60';gold='#92532A';light='#F0C38E';rule='#C8CECA';fond='#E8ECE8';white='#FFFFFF';vert='#226D70'

import io,sys,subprocess,functools
from reportlab.lib.utils import ImageReader
import json
d=Path(__file__).resolve().parents[1]
m=json.loads((d/'Mesures/master.json').read_text())
e=m['mesures']
r=d if len(sys.argv)==1 else Path(sys.argv[1])
r.mkdir(exist_ok=True,parents=True)
c=Canvas(str(r/'Fanils-V38.pdf'),pagesize=(W,H),pageCompression=1)
c.setTitle('Les Fanils   /   Le logis face à la grève')
c.setAuthor('Mont-Saint-Michel 3D')
def num(x,n=2):return f'{x:.{n}f}'.replace('.',',')
def label(x,y,s,font='Sans',size=10,col=ink,end=False):
    c.setFillColor(HexColor(col));c.setFont(font,size)
    s=str(s)
    w=fm.stringWidth(s,font,size)
    assert (x-w if end else x)>0 and (x if end else x+w)<W and y<H-3,(s,x,w)
    (c.drawRightString if end else c.drawString)(x,H-y,s)
def prose(x,y,s,width,size=10,lh=14,col=taupe,font='Sans'):
    line=''
    for mot in s.split():
        suivant=(line+' '+mot).strip()
        if fm.stringWidth(suivant,font,size)>width:
            label(x,y,line,font,size,col);line=mot;y+=lh
        else:line=suivant
    if line:label(x,y,line,font,size,col)
    return y
def rect(x,y,w,h,color):
    c.setFillColor(HexColor(color));c.rect(x,H-y-h,w,h,fill=1,stroke=0)
def filet(x,y,x2,y2,color=rule,lw=.55):
    c.setStrokeColor(HexColor(color));c.setLineWidth(lw);c.line(x,H-y,x2,H-y2)
@functools.lru_cache(None)
def image(n):
    taille=1434 if n.startswith('Logis') else 945
    q=subprocess.check_output(['ffmpeg','-nostdin','-v','error','-i',d/'Images'/(n+'.jpg'),'-vf','scale=%s:-2:flags=lanczos'%taille,'-frames:v','1','-q:v','2','-f','mjpeg','-'])
    return ImageReader(io.BytesIO(q))
def vue(n,x,y,w,h,cx=.5,cy=.5,zoom=1):
    pic=image(n)
    l,L=pic.getSize();z=max(w/l,h/L)*zoom
    X=x+min(0,max(w-z*l,w/2-z*l*cx));Y=y+min(0,max(h-z*L,h/2-z*L*cy))
    c.saveState()
    path=c.beginPath();path.rect(x,H-y-h,w,h)
    c.clipPath(path,stroke=0,fill=0)
    c.drawImage(pic,X,H-Y-z*L,z*l,z*L)
    c.restoreState()
def tit(k,a,b):
    rect(0,0,W,H,papier)
    label(36,31,'MONT-SAINT-MICHEL      /      LES FANILS', 'Demi',8.5,vert)
    label(W-36,31,'38     /     '+a.upper(),'Demi',8.5,vert,True)
    filet(36,43,W-36,43)
    label(36,81,b,'Serif',29)
    filet(36,552,W-36,552)
    label(36,572,'ATELIER DE RESTITUTION     /     LE LOGIS SUR LA GRÈVE','Demi',8,taupe)
    label(W-36,572,'0%d    /    06'%k,'Demi',9,taupe,True)
def note(x,y,head,txt,largeur=370):
    label(x,y,head,'Demi',9.1,vert)
    return prose(x,y+21,txt,largeur,10.5,15)
def leg(x,y,n,txt):
    label(x,y,n,'Demi',9.5,gold);label(x+38,y,txt,'Demi',9.5,ink)
def paire(v,y,h):
    vue('Avant37-'+v,36,y,378,h)
    vue('Logis-'+v,428,y,378,h)
    leg(36,y+h+18,'V37','Avant');leg(428,y+h+18,'V38','Après')

# Couverture
rect(0,0,W,H,ink)
vue('Logis-Couchant',0,0,W,432,.5,.466)
label(37,461,'MONT-SAINT-MICHEL     /     LES FANILS','Demi',9.4,light)
label(W-37,461,'RESTITUTION EXTÉRIEURE     /     V38','Demi',9.4,light,True)
label(36,515,'Le logis face à la grève','Serif',41,white)
label(38,552,'Du pied de la courtine aux ardoises du pavillon, à gauche de l’entrée du Mont.','Sans',12,'#DCE4E2')
c.showPage()
tit(2,'Approche','En arrivant par la baie')
paire('Arrivee',104,252)
note(36,408,'L’ancien volume','Une avancée polygonale doublait l’angle du logis. Les fenêtres répétées jusqu’au niveau de la grève effaçaient la différence entre le bâtiment habité et sa base fortifiée.')
note(428,408,'Le profil retrouvé','L’aile basse compte cinq travées sur deux niveaux. Le pavillon en compte quatre sur trois niveaux et porte une toiture en croupe. Le talus de pierre forme le premier plan du logis.')
filet(36,492,806,492)
prose(36,516,'Les images de chaque paire partagent le point de vue, la focale, le niveau de l’eau, le soleil et l’exposition. Les photographies de référence servent uniquement à la lecture des formes et des matières.',764,9.7,13.4,taupe)
c.showPage()
tit(3,'Le soubassement','Une ouverture murée, un quai et un contrefort')
vue('Logis-Arc',36,102,507,327,.5,.55)
vue('Avant37-Arc',560,102,246,164)
leg(560,285,'V37','Avant la reprise')
note(560,319,'Sous la petite baie','L’ancienne ouverture reste bouchée. Les 23 claveaux dessinent l’arc en saillie et son intrados conduit au remplissage de pierre en retrait. La composition des assises est une interprétation.',239)
leg(36,448,'V38','En regardant vers la tour Gabriel')
note(36,479,'Le talus','Le fruit du mur et les changements de pente du couronnement suivent la grève. Les assises ne se prolongent plus à travers les baies.')
note(428,479,'Le retour du quai','Le renfort incliné rejoint la plate-forme arrondie. Les teintes des blocs et l’humidité varient selon leur niveau au-dessus du sable.')
c.showPage()
tit(4,'L’élévation','La chaux, le granite et les ardoises')
vue('Logis-Aile',36,103,374,250)
vue('Logis-Ardoise',425,103,381,250,.50,.392)
leg(36,374,'01','L’aile basse en lumière de jour')
leg(425,374,'02','Le pavillon au soleil bas')
note(36,410,'Le rythme des baies','Les 22 ouvertures côté grève comprennent une baie réduite, en bas à gauche du pavillon. Les châssis clairs et les petits carreaux prennent place en retrait des jambages. La chaux s’efface par endroits au-dessus du talus.',364)
note(425,410,'La ligne du toit','Les deux hauteurs d’égout, les descentes de zinc et les pierres d’angle séparent les volumes. La croupe s’appuie sur les pentes du relevé. Les ardoises décalées sont recoupées sur les arêtiers.',367)
label(36,532,'Les deux images emploient les mêmes matériaux. La lumière du soir est simulée pour observer leur réponse.','It',11,taupe)
c.showPage()
tit(5,'Le passage','Le retour au-dessus des embrasures')
paire('Retour',102,252)
note(36,410,'Une façade qui tourne','Au-dessus de la porte des Fanils, les deux rangs de six fenêtres prolongent les bandeaux du pavillon. Deux autres baies plus basses complètent le retour. Les pierres d’angle alternent en longueur.')
note(428,410,'La cour reste accessible','La reprise concerne l’enveloppe extérieure. La porte, ses vantaux, le berceau du passage et les fenêtres sur cour gardent leurs positions. Le parement du corps de garde reprend le granite du soubassement.')
filet(36,499,806,499)
label(36,522,'Les formes masquées derrière la muraille, les intérieurs et le sol de la baie ne font pas l’objet d’un nouveau relevé.','It',11,taupe)
c.showPage()
tit(6,'Relevé et limites','Contrôle de la façade sur le nuage de points')
label(36,111,'PROFONDEUR DU PAREMENT  /  MÉDIANES PAR BANDE D’UN MÈTRE','Demi',8.4,vert)
def tr(u,z):return (58+(u+11)*24.52,254-z*31)
for z in [0,1,2,3,4]:
    x,y=tr(-11,z)
    filet(x,y,794,y)
    label(49,y+3,str(z)+' m','Sans',8,taupe,True)
c.saveState()
for j,col in [(2,gold),(3,vert)]:
    for a,b in zip(e['profils'],e['profils'][1:]):
        filet(*tr(a[0],a[j]),*tr(b[0],b[j]),col,1.8)
for a in e['profils']:
    x,y=tr(a[0],a[1]);c.setFillColor(HexColor(ink));c.circle(x,H-y,1.9,stroke=0,fill=1)
c.restoreState()
label(56,293,'←  Tour Gabriel','Sans',9,taupe)
label(794,293,'Porte des Fanils  →','Sans',9,taupe,True)
for x,col,txt in [(249,gold,'V37'),(329,vert,'V38'),(411,ink,'Points IGN')]:
    if col==ink:
        c.setFillColor(HexColor(ink));c.circle(x+7,H-290,2,fill=1,stroke=0)
    else:filet(x,290,x+16,290,col,1.8)
    label(x+23,293,txt,'Demi',9,col)
rect(36,311,770,81,fond)
for i,(n,a,b)in enumerate([('ÉCHANTILLON',str(e['total']['points']),'points sur la façade'),('ÉCART MÉDIAN ABSOLU',num(e['total']['avant'][0])+' m  →  '+num(e['total']['apres'][0]*100,1)+' cm','avant et après le recalage'),('90ᵉ CENTILE',num(e['total']['avant'][1])+' m  →  '+num(e['total']['apres'][1]*100,1)+' cm','avant et après le recalage')]):
    x=52+250*i
    label(x,329,n.replace('ᵉ','e'),'Demi',8,vert)
    label(x,360,a,'Serif',22,ink)
    label(x,380,b,'Sans',9,taupe)
note(36,418,'Ce que mesure l’écart','Entre les baies, on compare le corps V37 et le parement V38 en profondeur, perpendiculairement à la façade. Le LiDAR a aussi servi au calage. Ces chiffres ne mesurent donc pas la précision absolue du bâtiment.',366)
note(428,418,'Sources et limites','LiDAR HD © IGN, dalle 0367_6847. Photogrammétrie de Drones-Center pour le CMN, 2022, CC BY 4.0. Vues de 2014 et 2018 fournies au projet. Les joints, les carreaux, les ferrures et le vieillissement restent interprétés.',370)
label(36,535,'Blender 4.5 LTS   /   Cycles   /   Les mesures, les crédits et les vues à pleine résolution sont joints au dossier Fanils.','It',10,taupe)
c.showPage();c.save()
