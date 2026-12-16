from pathlib import Path
D=Path(__file__).resolve().parents[1]
import reportlab.rl_config as cfg
cfg.useA85=0
from reportlab.pdfgen.canvas import Canvas
from reportlab.lib.colors import HexColor
from reportlab.lib.units import mm
from reportlab.pdfbase import pdfmetrics as fm
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.lib.utils import simpleSplit, ImageReader
from os import environ
for name,font in [('R','Sans-Regular'),('B','Sans-Bold'),('S','Serif-Regular'),('T','Serif-Bold')]:
    fm.registerFont(TTFont(name,environ.get('NOTO','/usr/share/fonts/truetype/noto')+'/Noto'+font+'.ttf'))
fm.registerFont(TTFont('M',environ.get('DEJAVU','/usr/share/fonts/truetype/dejavu')+'/DejaVuSans.ttf'))
P=Canvas(str(D/'Confrontation.pdf'),pagesize=(420*mm,297*mm),pageCompression=1,invariant=True)
P.setTitle('Confrontation des coupes du transept • Le Mont-Saint-Michel');P.setAuthor('Mont-Saint-Michel • Atelier de restitution')
ink='#132F38';teal='#056760';bg='#F8F6F0';w='#FFFFFF';slate='#445F64';line='#C4CBC5';clay='#9A4127';ocher='#C37424'
color=dict(PM=ink,MV=teal,TC=clay)
def box(x,y,a,b,c=w):
    P.setFillColor(HexColor(c));P.rect(x*mm,(297-y-b)*mm,a*mm,b*mm,stroke=0,fill=1)
def txt(x,y,s,pt=10,font='R',c=ink,align='l',mx=None):
    s=str(s)
    if '−' in s:font='M'
    assert all(fm.getFont(font).face.charToGlyph.get(ord(c)) for c in s),s
    if mx:pt=min(pt,pt*mx*mm/fm.stringWidth(s,font,pt))
    P.setFillColor(HexColor(c));P.setFont(font,pt)
    {'l':P.drawString,'c':P.drawCentredString,'r':P.drawRightString}[align](x*mm,(297-y)*mm,s)
def para(x,y,s,a,pt=11,dy=5.5,c=ink,font='R'):
    for v in simpleSplit(s,font,pt,a*mm):
        txt(x,y,v,pt,font,c);y+=dy
    return y
def trace(pts,c=ink,ep=.22,dash=()):
    P.setDash([i*mm for i in dash]);P.setStrokeColor(HexColor(c));P.setLineWidth(ep*mm)
    p=P.beginPath()
    for i,(x,y) in enumerate(pts):(p.lineTo if i else p.moveTo)(x*mm,(297-y)*mm)
    P.drawPath(p,stroke=1,fill=0);P.setDash([])
def seg(x,y,X,Y,*a):trace([(x,y),(X,Y)],*a)
def rond(x,y,r,fill=ink,border=None,ep=.25):
    P.setLineWidth(ep*mm)
    if fill:P.setFillColor(HexColor(fill))
    if border:P.setStrokeColor(HexColor(border))
    P.circle(x*mm,(297-y)*mm,r*mm,stroke=int(bool(border)),fill=int(bool(fill)))
def fenetre(x,y,a,b):
    P.saveState();p=P.beginPath();p.rect(x*mm,(297-y-b)*mm,a*mm,b*mm);P.clipPath(p,stroke=0)
def image(path,x,y,a,h,reg=None):
    # Donner les pixels à ReportLab pour que le nom du dossier ne change pas le PDF.
    f=ImageReader(str(D/path));W,H=f.getSize()
    u,v,s,t=reg or (0,0,W,H);k=max(a/s,h/t);X=x+a/2-(u+s/2)*k;Y=y+h/2-(v+t/2)*k
    fenetre(x,y,a,h);P.drawImage(f,X*mm,(297-Y-H*k)*mm,k*W*mm,k*H*mm);P.restoreState()
    return lambda i,j:(X+i*k,Y+j*k)
def debut(j,titre,tag,fold=''):
    P.bookmarkPage(str(j));P.addOutlineEntry(titre,str(j))
    box(0,0,420,297,bg);box(16,11,8,1.3,clay)
    txt(28,13,'LE MONT-SAINT-MICHEL     /     RESTITUTION DE L’ABBAYE',9,'B',teal)
    txt(404,13,tag.upper(),9,'B',teal,'r')
    txt(16,28,titre,28,'S')
    txt(404,27,fold,10,'B',slate,'r')
    seg(16,279,404,279,line,.25);txt(16,286,'ATELIER DE RESTITUTION    /    TRANSEPT ET CRYPTES',8,'B',slate)
    txt(206,286,'Blender 4.5 LTS     •     Z du modèle en mètres     •     Sans rattachement au NGF',8.5,'R',slate,'c')
    txt(404,286,f'{j:02}    /    03',9,'B',ink,'r')
def echelle(x,y,t=75,n=5):
    for k in range(n):box(x+k*1000/t,y,1000/t,1.05,ink if k%2==0 else line)
    txt(x,y-1.4,'0',7.5,'B');txt(x+n*1000/t,y-1.4,str(n)+' m',7.5,'B',ink,'r')
def past(x,y,k,c=ink,r=3):
    rond(x,y,r,c);txt(x,y+1.08,k,8.5,'B',w,'c')

bleu='#2E5D8B'
def leg(x,y,s,a=120):
    txt(x,y,s,9,'B',slate,'l',a)
def titre(x,y,s,a=200):
    txt(x,y,s,17,'S',ink,'l',a)
def note(x,y,t,s,a,cc=teal):
    txt(x,y,t,11,'B',cc,'l',a)
    return para(x,y+6.6,s,a,10.7,5.15)


def end():P.showPage()
def fr(m,n=2):return ('%.*f'%(n,m)).replace('.',',').replace('-','−')
