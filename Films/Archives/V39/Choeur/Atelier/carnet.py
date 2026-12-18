"""Carnet du chevet. Images de la scène seule, sans incrustation des photographies de référence."""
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
e=m["reprises"]["terrasse"]
r=d if len(sys.argv)==1 else Path(sys.argv[1])
r.mkdir(exist_ok=True,parents=True)
c=Canvas(str(r/'Choeur-V39.pdf'),pagesize=(W,H),pageCompression=1)
c.setTitle('Le chevet de l’abbatiale   /   La pierre et le zinc')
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
    taille=(586 if n.endswith('E03') else 840) if len(sys.argv)>1 else (1300 if n.endswith('E03') else 1780)
    q=subprocess.check_output(['ffmpeg','-nostdin','-v','error','-i',d/'Images'/(n+'.jpg'),'-vf','scale=%s:-2:flags=lanczos'%taille,'-frames:v','1','-q:v',('6' if len(sys.argv)>1 else '2'),'-f','mjpeg','-'])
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
    label(36,31,'MONT-SAINT-MICHEL      /      LE CHEVET', 'Demi',8.5,vert)
    label(W-36,31,'39     /     '+a.upper(),'Demi',8.5,vert,True)
    filet(36,43,W-36,43)
    label(36,81,b,'Serif',29)
    filet(36,552,W-36,552)
    label(36,572,'ATELIER DE RESTITUTION     /     LE CHEVET DE L’ABBATIALE','Demi',8,taupe)
    label(W-36,572,'0%d    /    05'%k,'Demi',9,taupe,True)
def note(x,y,head,txt,largeur=370):
    label(x,y,head,'Demi',9.1,vert)
    return prose(x,y+21,txt,largeur,10.5,15)
def leg(x,y,n,txt):
    label(x,y,n,'Demi',9.5,gold);label(x+38,y,txt,'Demi',9.5,ink)

def paire(v,y,h,cx=.5,cy=.5,zoom=1):
    vue('Avant-'+v,36,y,378,h,cx,cy,zoom)
    vue('Finition-'+v,428,y,378,h,cx,cy,zoom)
    leg(36,y+h+18,'V38','Avant');leg(428,y+h+18,'V39','Après')
rect(0,0,W,H,ink)
vue('Finition-Ensemble',0,0,W,422,.5,.40)
label(37,452,'MONT-SAINT-MICHEL     /     L’ABBATIALE','Demi',9.4,light)
label(W-37,452,'RESTITUTION EXTÉRIEURE     /     V39','Demi',9.4,light,True)
label(36,503,'Le chevet, la pierre et le zinc','Serif',40,white)
label(38,545,'Quatre points de vue à lumière identique pour relire le parement et la couverture du déambulatoire.','Sans',11.7,'#DCE4E2')
c.showPage()

tit(2,'Le mur du chœur','Derrière le pinacle E03')
for x,phase,ver in [(36,'Avant','V38'),(284,'Finition','V39')]:
    vue(phase+'-E03',x,104,234,411,.5,.52)
    leg(x,534,ver,'Avant' if phase=='Avant' else 'Après')
note(544,125,'Regarder à droite du grand pinacle',
     'En contrebas de l’arc, le parement bleu-noir se confondait avec le verre. Dans le second rendu, on distingue les assises du mur et la profondeur des baies.',250)
note(544,253,'D’où venait la teinte ?',
     'Une correction compensait le soleil très chaud des prises de vue intérieures. Elle retirait encore du rouge et du vert quand ce soleil était coupé. Le mur devenait trop sombre et trop froid.',250)
note(544,395,'Le changement dans Blender',
     'Le matériau suit désormais l’état de cette source. Les deux images gardent le même ciel, le même soleil extérieur et la même exposition. Les ombres des arcs demeurent.',250)
c.showPage()

tit(3,'Les verrières','Le grain du granite autour des baies')
paire('Baies',105,268,.48,.5)
note(36,427,'Le parement',
     'Le contraste entre blocs clairs et foncés faisait ressortir un quadrillage. Leurs teintes sont maintenant plus proches. Les assises et les joints en retrait restent lisibles.')
note(428,427,'Les ombres et le verre',
     'Le vitrage en losanges, le plomb et la patine des pinacles conservent leurs matériaux. Les nuances plus froides sous les arcs dépendent encore de la part de ciel visible depuis la pierre.')
c.showPage()

tit(4,'Au pied des arcs','Une couverture qui suit la courbe du chevet')
paire('Terrasse',105,256,.53,.52)
note(36,416,'Le passage de la pierre au zinc',
     'La surface grise recouvre le déambulatoire. Chaque feuille suit le mouvement de l’abside. Des joints debout et des agrafures interrompent les reflets. Un relevé de zinc épouse les angles des appuis.')
note(428,416,'Ce que permettent les photographies',
     'La balustrade masque une partie de la couverture sur les vues depuis la baie. Le zinc vient de la maquette. La pente, la largeur des feuilles et le détail des plis sont des choix de restitution.')
c.showPage()

tit(5,'Contrôle des matériaux','Une lumière stable et une pierre moins froide')
t=json.loads((d/'Mesures/diffus.json').read_text())
mur=t['Parement'];dent=t['Dentelle']
def rvb(a,phase):
    return [round(v) for v in a[phase]['diffus_sRGB']]
def code(q):return '#' + ''.join('%02x'%v for v in q)
def nb(v):return f'{v:,}'.replace(',',' ')
vue('Finition-E03',36,105,256,423,.69,.68,1.59)
label(315,118,'COULEUR DIFFUSE      /      MÉDIANE RVB EN sRGB','Demi',8.8,vert)
for i,(nom,a) in enumerate([('Mur des baies',mur),('Pinacles et appuis',dent)]):
    yy=147+i*65
    label(315,yy+7,nom,'Demi',10.5)
    label(315,yy+26,nb(a['pixels'])+' pixels','Sans',9,taupe)
    for j,phase in enumerate(['avant','apres']):
        q=rvb(a,phase)
        xx=468+j*176
        rect(xx,yy-7,43,38,code(q))
        label(xx+52,yy+5,('V38','V39')[j],'Demi',9.3,gold)
        label(xx+52,yy+24,'  /  '.join(map(str,q)),'Sans',10,ink)
filet(315,267,W-36,267)
ratio=abs(mur['apres']['direct']/mur['avant']['direct']-1)*100
note(315,293,'Une mesure avant le traitement d’affichage',
     'Sur les mêmes pixels du mur, la lumière diffuse directe médiane varie de '+num(ratio)+' %. Le changement de teinte vient principalement du matériau. Ces échantillons donnent la couleur diffuse calculée par Cycles, avant les ombres et le contraste de l’image finale.',482)
note(315,392,'Conditions du contrôle',
     'La paire E03 a été recalculée en EXR linéaire à 1 080 × 1 920 pixels. Le masque élimine les contours. Les huit photographies 4K conservent les mêmes réglages du ciel et du soleil pour chaque paire.',482)
filet(315,468,W-36,468)
prose(315,492,'Références visuelles du projet   /   Chevet et arcs-boutants, vue 009. Toitures et vues hautes, vue 053. Les photographies de référence ne figurent pas dans ce carnet.',482,9.3,14)
c.showPage()
c.save()
