"""Huit planches du vol. Le repère du temps est la première image du fichier MP4."""
from pathlib import Path
import sys,json
from reportlab.pdfgen.canvas import Canvas
from reportlab.pdfbase import pdfmetrics as fonts
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.lib.colors import HexColor
from reportlab.lib.utils import simpleSplit
from PIL import Image
A=Path(__file__).resolve().parent
sys.path.insert(0,str(A.parent/'Atelier'))
from piste import REPERES,N,COUPE
for key,ttf in [('r','Sans'),('b','Sans-Bold'),('s','Serif')]:
    fonts.registerFont(TTFont(key,'/usr/share/fonts/truetype/dejavu/DejaVu'+ttf+'.ttf'))
w,h=960,565
c=Canvas(str(A/'Feuille-de-vol.pdf'),pagesize=(w,h),pageCompression=1)
c.setTitle('Le versant sud • Survol de contrôle V51');c.setAuthor('Mont-Saint-Michel 3D')
vert='#173D35';pin='#266758';terre='#914222';gris='#41564E';papier='#F8F6EF';regle='#BFC9BD'
traj=json.load(open(A/'Trajectoire.json'));assert len(traj)==N
def txt(x,y,t,pol='r',taille=12,coul=vert,largeur=None,droite=False):
    l=fonts.stringWidth(t,pol,taille)
    if largeur:assert l<=largeur,(t,l,largeur)
    if droite:x-=l
    assert 0<x<w-l and 0<y<h,(t,x,y)
    c.setFillColor(HexColor(coul));c.setFont(pol,taille);c.drawString(x,h-y,t)
def paragraphe(x,y,t,l,z=12,inc=18):
    for line in simpleSplit(t,'r',z,l):
        txt(x,y,line,'r',z,gris,l);y+=inc
    return y
def trait(x,y,X,Y,col=regle,k=.8):
    c.setStrokeColor(HexColor(col));c.setLineWidth(k);c.line(x,h-y,X,h-Y)
def point(x,y,r,col):
    c.setFillColor(HexColor(col));c.circle(x,h-y,r,stroke=0,fill=1)
def fr(v,n=2):return f'{v:.{n}f}'.replace('.',',')
def image(x,y,l,f,ver):
    src=A/'arrets'/f'{ver:03d}-{f:04d}.jpg'
    with Image.open(src)as im:assert im.size==(800,400)
    c.drawImage(str(src),x,h-y-l*.5,width=l,height=l*.5)
def entete(i,nom,rub):
    c.bookmarkPage(str(i));c.addOutlineEntry(nom,str(i))
    c.setFillColor(HexColor(papier));c.rect(0,0,w,h,stroke=0,fill=1)
    txt(36,31,'MONT-SAINT-MICHEL     /     FEUILLE DE VOL     +     51','b',9,pin)
    txt(924,31,rub,'b',9,terre,280,True);trait(36,44,924,44)
    txt(35,88,nom,'s',32,vert,810)
    trait(36,523,924,523)
    txt(36,544,'BLENDER CYCLES     /     VERSANT SUD     /     RENDU DE CONTRÔLE','b',8.5,gris)
    txt(924,544,f'{i:02d}    /    08','b',9,vert,120,True)
entete(1,'Survol de l’abbatiale','DEUX PLANS     /     12 S')
image(36,115,580,0,51)
txt(642,131,'01    /    DE 0 À 7 SECONDES','b',10,terre)
paragraphe(642,160,'Le premier mouvement passe au-dessus du comble des infirmeries et descend vers le portail. La tourelle sert de repère pour comparer les teintes des pierres.',275,12.4,18)
txt(642,278,'02    /    DE 7 À 12 SECONDES','b',10,terre)
paragraphe(642,307,'La vue se rapproche des arcades de l’oratoire. Le mouvement latéral révèle l’épaisseur des arcs et la profondeur de la galerie.',275,12.4,18)
txt(36,440,'ALTITUDE DE LA CAMÉRA   /   NGF','b',9,gris)
for i,(a,b)in enumerate(((0,COUPE),(COUPE,N))):
    def coord(j):return 36+j*580/287,501-(traj[j]['position'][2]-80)*1.73
    for j in range(a,b-1):trait(*coord(j),*coord(j+1),pin if not i else terre,2)
    for j in REPERES:
        if a<=j<b:point(*coord(j),3.5,pin if not i else terre)
for f in (0,COUPE,N-1):
    x,y=coord(f)
    txt(x,511,fr(traj[f]['position'][2],1)+' m','r',9.2,gris,droite=f!=0)
paragraphe(642,439,'Les sept points du profil renvoient aux planches suivantes. Les vues V50 et V51 reprennent les mêmes poses et le même soleil.',272,11.1,16)
c.showPage()
for i,(k,(titre,detail))in enumerate(REPERES.items(),2):
    s=traj[k];pos=s['position']
    entete(i,titre,f'IMAGE {k+1:03d}     /     288')
    txt(36,125,'V50    /    AVANT','b',10,terre)
    txt(491,125,'V51    /    APRÈS','b',10,pin)
    image(36,140,433,k,50);image(491,140,433,k,51)
    for j in (0,COUPE):
        x=36+888*j/N
        trait(x,380,36+888*(COUPE-1 if j==0 else N)/N,380,vert if j==0 else terre,2)
    for v in REPERES:
        point(36+888*v/N,380,6 if v==k else 2.6,terre if v==k else pin)
    point(36+888*k/N,380,2.4,papier)
    txt(36,410,s['plan'].upper(),'b',10,pin)
    paragraphe(36,438,detail,487,14,20)
    txt(595,410,'TEMPS','b',9,terre)
    txt(705,410,'ALTITUDE NGF','b',9,terre)
    txt(839,410,'FOCALE','b',9,terre)
    for x,val in ((595,fr(k/24)+' s'),(705,fr(pos[2])+' m'),(839,fr(s['focale_mm'],1)+' mm')):
        txt(x,437,val,'s',16,pin)
    txt(595,472,'24 images par seconde   /   800 × 400 px','r',11,gris)
    txt(595,492,'Focale rapportée à un capteur de 36 mm.','r',11,gris)
    c.showPage()
c.save()

