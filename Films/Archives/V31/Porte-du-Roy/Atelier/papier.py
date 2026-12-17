"""Grille commune aux deux documents d'étude. Les coordonnées de mise en page partent du haut à gauche."""
from pathlib import Path
from reportlab.pdfgen.canvas import Canvas
from reportlab.lib.colors import HexColor
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.lib.units import mm
from reportlab.lib.pagesizes import A3,landscape
from PIL import Image
import csv,json,sys,numpy as np
D=Path(__file__).resolve().parents[1];R=D/'Rendus';J=D/'Etudes';E=D/'Calcul'
pre=False;E.mkdir(exist_ok=True)
foret='#142e33';froid='#496166';argile='#984329';sauge='#e2c592';ecru='#f8f6ef';sable='#eeebdf';sep='#d6d5c7';gris='#455957';blanc='#ffffff';olive='#748857'
fonts=Path('/usr/share/fonts/truetype/liberation')
for k,nom in [('texte','Sans-Regular'),('fort','Sans-Bold'),('titre','Serif-Regular'),('it','Serif-Italic')]:
    pdfmetrics.registerFont(TTFont(k,str(fonts/('Liberation'+nom+'.ttf'))))
def fr(f,nd=2):return f'{f:.{nd}f}'.replace('.',',')
def vue(i,apres=True,hd=False):
    fn='Vue-%03d.png'%i;p=R/('Apres' if apres else 'Avant')/fn
    if hd and (R/'Details'/fn).is_file() and apres:p=R/'Details'/fn
    dst=E/('papier-'+('a' if apres else 'v')+str(i)+'.jpg')
    with Image.open(p) as im:im.convert('RGB').save(dst,quality=94,subsampling=0,optimize=True)
    return dst
class Livre:
    def __init__(self,nom,titre,fmt,nb):
        self.w,self.h=fmt
        self.c=Canvas(str((E if pre else D)/(nom+'.pdf')),pagesize=fmt,pageCompression=1)
        self.c.setTitle(titre);self.c.setAuthor('Atelier de restitution du Mont-Saint-Michel')
        self.c.setSubject('Mont-Saint-Michel • V31 • Vers la porte du Roy')
        self.nn=nb;self.n=0;self.bord=42
    def fin(self):
        assert self.n==self.nn
        self.c.save()
    def box(self,x,y,w,h,fill):
        c=self.c;c.setFillColor(HexColor(fill));c.rect(x,self.h-y-h,w,h,stroke=0,fill=1)
    def rond(self,x,y,r,fill,trait=None):
        c=self.c;c.setFillColor(HexColor(fill));c.setLineWidth(1.45)
        if trait:c.setStrokeColor(HexColor(trait))
        c.circle(x,self.h-y,r,stroke=int(bool(trait)),fill=1)
    def ligne(self,x,y,xx,yy,col=sep,s=.8):
        self.c.setStrokeColor(HexColor(col));self.c.setLineWidth(s);self.c.line(x,self.h-y,xx,self.h-yy)
    def courbe(self,p,c,s=1.35,fill=None):
        q=self.c.beginPath()
        for i,(x,y)in enumerate(p):(q.moveTo if i==0 else q.lineTo)(float(x),self.h-float(y))
        if fill:q.close();self.c.setFillColor(HexColor(fill))
        self.c.setStrokeColor(HexColor(c));self.c.setLineWidth(s);self.c.setLineJoin(1);self.c.drawPath(q,stroke=1,fill=int(bool(fill)))
    def texte(self,x,y,t,taille=13,fonte='texte',col=foret,align='g',maxi=None):
        t=str(t)
        while maxi and pdfmetrics.stringWidth(t,fonte,taille)>maxi:taille-=.1
        self.c.setFillColor(HexColor(col));self.c.setFont(fonte,taille)
        {'g':self.c.drawString,'d':self.c.drawRightString,'c':self.c.drawCentredString}[align](x,self.h-y,t)
        return pdfmetrics.stringWidth(t,fonte,taille)
    def leg(self,x,y,t,col=argile):self.texte(x,y,t.upper(),10.2,'fort',col)
    def bloc(self,x,y,w,t,k=13.5,inter=19,col=gris,fonte='texte'):
        ligne=''
        for mot in t.split():
            if pdfmetrics.stringWidth((ligne+' '+mot).strip(),fonte,k)>w:
                self.texte(x,y,ligne,k,fonte,col);y+=inter;ligne=''
            ligne=(ligne+' '+mot).strip()
        self.texte(x,y,ligne,k,fonte,col)
        return y
    def lien(self,u,x,y,w,h):
        if u:self.c.linkURL(u,(x,self.h-y-h,x+w,self.h-y),relative=0,thickness=0)
    def image(self,p,x,y,w,h,mode='plein',m=.5):
        with Image.open(p)as im:W,H=im.size
        z=(min if mode=='entier'else max)(w/W,h/H)
        xx=x+(w-z*W)/2;yy=y+(h-z*H)*m
        c=self.c;c.saveState();zone=c.beginPath();zone.rect(x,self.h-y-h,w,h);c.clipPath(zone,stroke=0)
        c.drawImage(str(p),xx,self.h-yy-H*z,W*z,H*z)
        c.restoreState()
from PIL import ImageOps
from angles import stations
import html,re,math
W=1120;H=740
def lire(n):return json.load(open(J/n))
axe=np.array([[q[k]for k in ('x','y','z')]for q in lire('Axe.json')[:169]])
fac=lire('Facades.json')
refs={q['id']:q for q in csv.DictReader(open(J/'Reperes.csv'))}
o=lire('Ouvrages.json')

def photo(k,x,y,w,h):
    q=refs[k];p=E/(k+'-notice.jpg')
    im=Image.open(J/'Photos'/(k+'.jpg'));im.thumbnail((852,574),Image.Resampling.LANCZOS);im.save(p,quality=87,optimize=True)
    d.box(x,y,w,h,sable);d.image(p,x,y,w,h,'entier');d.lien(q['url'],x,y,w,h)
    t(x,y+h+14,k+'    /    '+q['auteur']+'   ·   '+q['licence'],10.4,'texte',gris,maxi=w)
    d.lien(q['conditions']or q['url'],x,y+h+1,w,17)
def page(title,titre):
    d.c.showPage();d.n+=1;d.box(0,0,W,H,ecru)
    d.leg(42,33,'GRANDE RUE     /     '+title);t(W-42,33,'RESTITUTION    •    31',10.5,'fort',froid,'d')
    t(40,81,titre,34,'titre',foret);d.ligne(42,690,W-42,690)
    t(42,714,'LE MONT-SAINT-MICHEL     /     ÉTUDE DE TRAVAIL',10.2,'fort',gris)
    t(W-42,714,f'{d.n:02d}    /    {d.nn:02}',11,'fort',argile,'d')
def illustration(n,x,y,w,h,apres=True,label=None):
    d.image(vue(n,apres),x,y,w,h)
    badge=label or ('V31'if apres else 'V30')
    k=pdfmetrics.stringWidth(badge,'fort',10)+21
    d.box(x+9,y+9,k,21,foret if not apres else argile)
    t(x+19,y+23,badge,10,'fort',blanc)
def dessiner_plan(d,ox,oy,k,nb=False):
    """Rotation du dessin. Les cotes et le DXF conservent le repère Blender."""
    t=d.texte
    rot=np.array([[-.436,-.9],[-.9,.436]])/math.hypot(.436,.9)
    def xy(u):return np.array([ox,oy])+k*((np.array(u)[...,:2]-axe[168,:2])@rot)
    p=xy(axe)
    for a,b in [(0,168)]:d.courbe(p[a:b+1],'#ebe4d4',k*2.32);d.courbe(p[a:b+1],foret,1.8)
    for i in range(0,169,2):d.rond(*p[i],1.14,sauge)
    d.courbe(p[55:79],argile,3.27)
    for q,pa in fac.items():
        if q in ['39','79']:continue
        v=xy(pa)
        d.courbe(v,olive if q in ['16','35','160','17','18','34'] else froid,3.3)
    # Code, chaîne sur axe, position du libellé en mètres, justification
    infos=[('Départ',168,1,5,'g'),('Vieille Auberge',137,17,-29,'c'),('Mouton Blanc',107,44,-41,'c'),('Auberge Saint-Pierre',72,74,-44,'c'),('Les clés',61,94,-43,'c'),('Les Lutins',54,110,-42,'c'),('La Sirène',59,90,-20,'c'),('L’Artichaut',39,127,-36,'c'),('La Poste',26,111,-12,'c'),('Porte du Roy',1,142,7,'d')]
    for i,(nom,s,a,h,al)in enumerate(infos,1):
        x,y=ox+k*a,oy+k*h
        xx,yy=p[s]
        sens=1 if yy>y else -1
        d.ligne(xx,yy,x,y+(3 if sens>0 else -11),froid,.62);d.rond(xx,yy,3.6,foret,blanc)
        t(x,y,nom,12.3 if not nb else 13.5,'fort',foret,al)
    x=ox+42*k;y=oy-3*k
    for i in range(4):d.box(x+5*k*i,y,5*k,4,foret if i%2==0 else '#c0c6bc')
    for i,l in [(0,'0'),(10,'10'),(20,'20 m')]:t(x+k*i,y+19,l,10.6,'texte',foret,'c')
    x=ox+72*k;y=oy-2*k
    d.ligne(x,y,x-26,y+12,foret,1.2);d.courbe([(x-30,y+14),(x-18,y+4),(x-15,y+11)],foret,1,foret)
    t(x+6,y+4,'N',11,'fort',foret)
def coupe(d,x,y,w,h):
    t=d.texte;p=axe[::-1,2];line=np.stack([x+w*np.arange(169)/168,y+h-h*(p-7.)/14.],axis=1)
    d.courbe([[x,y+h],*line,[x+w,y+h]],sable,.5,sable)
    for n in [8,12,16,20]:
        top=y+h-h*(n-7)/14;d.ligne(x,top,x+w,top,sep,.65);t(x-9,top+3,str(n),10,'texte',froid,'d')
    d.courbe(line,foret,1.83);d.courbe(line[90:114],argile,3)
    for i in [0,30,60,90,120,150,168]:
        a=x+w*i/168;d.ligne(a,y+h,a,y+h+4,froid,.75);t(a,y+h+17,str(i),10.3,'texte',froid,'c')
    return line
