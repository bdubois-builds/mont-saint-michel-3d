from guide import *
from reportlab.pdfgen.canvas import Canvas
from reportlab.lib.colors import HexColor
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.lib.utils import ImageReader
for n,k in [('texte','Sans-Regular'),('fort','Sans-Bold'),('titre','Serif-Regular'),('ital','Serif-Italic')]:
    pdfmetrics.registerFont(TTFont(n,'/usr/share/fonts/truetype/liberation/Liberation'+k+'.ttf'))
encre='#19362f';tilleul='#d9eac1';gris='#4b5d57';roux='#994727';paille='#f7f5eb';bord='#c6ccbd';blanc='#ffffff'
def couleur(v):return HexColor(v)
def image(c,path,x,y,w,h):
    r=ImageReader(io.BytesIO(jpg(path,920,87)))
    a,b=r.getSize();k=min(w/a,h/b)
    c.drawImage(r,x+(w-k*a)/2,y+(h-k*b)/2,k*a,k*b)
def texte(c,x,y,s,pt=12,fonte='texte',col=encre,align='g',maxi=None):
    if maxi:pt=min(pt,pt*maxi/max(.02,pdfmetrics.stringWidth(s,fonte,pt)))
    c.setFillColor(couleur(col));c.setFont(fonte,pt)
    {'g':c.drawString,'d':c.drawRightString,'c':c.drawCentredString}[align](x,y,s)
def boite(c,x,y,w,h,col):
    c.setFillColor(couleur(col));c.rect(x,y,w,h,fill=1,stroke=0)
def ligne(c,x,y,a,b,col=bord,width=.65):
    c.setStrokeColor(couleur(col));c.setLineWidth(width);c.line(x,y,a,b)
def bloc(c,x,y,s,w,taille=14,pas=20,font='texte',col=gris):
    mots=s.split();l=''
    for m in mots:
        if pdfmetrics.stringWidth((l+' '+m).strip(),font,taille)>w:
            texte(c,x,y,l,taille,font,col);y-=pas;l=''
        l=(l+' '+m).strip()
    texte(c,x,y,l,taille,font,col)
    return y-pas
def rond(c,x,y,r,col):
    c.setFillColor(couleur(col));c.circle(x,y,r,stroke=0,fill=1)
