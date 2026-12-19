"""Confection du carnet comparatif. Pages en coordonnées depuis la marge supérieure."""
import sys,io,math
from PIL import Image,ImageDraw,ImageFont,ImageOps
from reportlab.pdfgen.canvas import Canvas
from reportlab.pdfbase import pdfmetrics as fm
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.lib.colors import HexColor
from reportlab.lib.utils import ImageReader
from catalogue import *
prototype='test' in sys.argv
dossier=P('Bureau/Prototype') if prototype else out
S='/usr/share/fonts/truetype/'
font={'s':S+'open-sans/OpenSans-Regular.ttf','b':S+'open-sans/OpenSans-Semibold.ttf','r':S+'liberation/LiberationSerif-Regular.ttf','i':S+'liberation/LiberationSerif-Italic.ttf'}
for k,path in font.items():fm.registerFont(TTFont(k,path))
W,H=1280,906
bleu='#102526';nuit='#0b1c1e';ocre='#935729';orFin='#ebc798';brume='#bfd0cb';doux='#46625d';lig='#c6cec3';lin='#f7f5ed';blanc='#fffffc';vert='#23554d';clair='#e8eee6'
dossier=out
c=None
def rectangle(x,y,w,h,col):
 c.setFillColor(HexColor(col));c.rect(x,H-y-h,w,h,stroke=0,fill=1)
def filet(x,y,w,h,col=lig,e=1):
 c.setLineWidth(e);c.setStrokeColor(HexColor(col));c.line(x,H-y,x+w,H-y-h)
def mot(x,y,txt,taille,face='s',col=bleu,align='g',maxi=None):
 t=str(txt).replace('\u202f',' ').replace('\xa0',' ')
 if maxi:
  while fm.stringWidth(t,face,taille)>maxi and taille>10:taille-=.25
 c.setFillColor(HexColor(col));c.setFont(face,taille)
 {'g':c.drawString,'d':c.drawRightString,'c':c.drawCentredString}[align](x,H-y,t)
def bloc(x,y,txt,largeur,n=5,taille=16,col=bleu,face='s'):
 for t in [taille-i*.25 for i in range(25)]:
  lignes=[];ligne=''
  for token in txt.split(' '):
   s=(ligne+' '+token).strip()
   if fm.stringWidth(s,face,t)>largeur:
    lignes.append(ligne);ligne=token
   else:ligne=s
  lignes.append(ligne)
  if len(lignes)<=n:break
 assert t>=11 and len(lignes)<=n,(txt,t)
 for i,l in enumerate(lignes):mot(x,y+i*t*1.34,l,t,face,col)
 return len(lignes)
def url(x,y,w,h,l):
 if l:
  box=(x,H-y-h,x+w,H-y)
  if l.startswith('#'):c.linkRect('',l[1:],box,relative=0,thickness=0)
  else:c.linkURL(l,box,relative=0,thickness=0)
def cadrage(desc,w,h,tw=3840,th=2160):
 _,x,y,u=desc;v=u*h/w
 if v>th:u=u*th/v;v=th
 l=round(max(0,min(x-u/2,tw-u)));a=round(max(0,min(y-v/2,th-v)))
 return l,a,l+round(u),a+round(v)
def image(path,x,y,w,h,roi=None,contain=False,qualite=90,mul=2.3):
 with Image.open(path)as z:
  if roi:
   x0,y0,x1,y1=cadrage(roi,w,h);z=z.crop(tuple(round(u*z.width/3840)for u in [x0,y0,x1,y1]))
  if contain:
   fact=min(w/z.width,h/z.height)
   dx=z.width*fact;dy=z.height*fact
   x+=(w-dx)/2;y+=(h-dy)/2;w=dx;h=dy
  elif not roi and abs(z.width/z.height-w/h)>.001:
   z=ImageOps.fit(z,(int(w*mul),int(h*mul)),method=Image.Resampling.LANCZOS)
  z.thumbnail((int(w*mul),int(h*mul)),Image.Resampling.LANCZOS)
  f=io.BytesIO();z.convert('RGB').save(f,format='JPEG',quality=qualite,optimize=True,subsampling=0)
  f.seek(0)
  c.drawImage(ImageReader(f),x,H-y-h,width=w,height=h,preserveAspectRatio=False)
groupes=[
 ('Le versant habité','R01','R21'),
 ('La cour du Boulevard','R02','R03'),
 ('La Grande Rue','R04','R05'),
 ('Du passage à l’escalier','R06','R07'),
 ('Les passages étroits','R08','R10'),
 ('Les chemins hauts','R11','R18'),
 ('Les deux couvertures','R12','R14'),
 ('Du toit au rempart','R13','R17'),
 ('Les abords de Saint-Pierre','R15','R16'),
 ('Les volées du village','R19','R20'),
 ('La cuisine de l’auberge','H01','H04'),
 ('La salle de la Mère Poulard','H02','H03'),
 ('La chambre de Tiphaine','T01','T02'),
 ('Le cabinet et la croisée','T03','T04'),
 ('La nef de Saint-Pierre','S01','S02'),
 ('Le chœur et la chapelle','S03','S04')]
ids=P('Controle/selection.txt').read_text().split()+intérieurs
assert sorted(ids)==sorted(k for _,a,b in groupes for k in(a,b))
tab={q['id']:q for q in vues(ids,False)}if prototype else {q['id']:q for q in lire(out/'Donnees/Vues.json')}
def pic(k):
 p=P('Photos',k+'.jpg')
 return p if p.exists()else P('Essais',k+'.jpg')
c=Canvas(str(P('Bureau/essai.pdf')if prototype else out/'Carnet.pdf'),pagesize=(W,H),pageCompression=1)
c.setTitle('Le village du Mont-Saint-Michel · Étude V59')
c.setAuthor('Mont-Saint-Michel 3D')
def page(ident,titre,chapitre):
 c.bookmarkPage(ident);c.addOutlineEntry(titre,ident,0)
 rectangle(0,0,W,H,lin)
 mot(42,40,'MONT-SAINT-MICHEL    /    VILLAGE',14,'b',vert)
 mot(640,42,titre,30,'r',bleu,'c')
 mot(1238,40,chapitre,14,'b',ocre,'d')
 filet(42,61,1196,0)
 filet(42,857,1196,0)
 mot(42,886,'RETOUR AU SOMMAIRE',12,'b',vert)
 url(36,864,158,30,'#sommaire')
 mot(640,886,'ÉTUDE  59      /      MODÈLE BLENDER      /      LES GRANDS RENDUS OUVRENT LES TIRAGES 4K',12,'s',doux,'c')
 mot(1238,887,'%02d'%c.getPageNumber(),17,'b',bleu,'d')
def cadre(k,x,y,w,h):
 image(pic(k),x,y,w,h,mul=1.83,qualite=88)
 url(x,y,w,h,baseURL+'Photos/'+k+'.jpg')
rectangle(0,0,W,H,bleu)
cadre('R01',0,0,1280,720)
rectangle(0,718,W,188,bleu)
mot(49,765,'LE MONT-SAINT-MICHEL     /     RECONSTITUTION 3D                                        CARNET  59',16,'b',orFin)
mot(45,841,'Le village, des rues aux intérieurs',66,'r',lin)
mot(1230,767,'32 VUES  •  4K',18,'b',lin,'d')
mot(1230,833,'Sommaire   ›',25,'i',orFin,'d')
url(1046,784,196,85,'#sommaire');c.showPage()
page('sommaire','Parcours dans le village','SOMMAIRE')
mot(42,121,'Du boulevard aux toits',45,'r')
bloc(44,161,'Pour entrer dans une série, choisir son titre. Chaque double vue associe deux cadrages du même secteur. Les photographies sont des témoins de forme et de matière, parfois pris ailleurs dans le bourg.',514,4,18)
for i,(t,a,b)in enumerate(groupes):
 y=279+33.1*i
 mot(46,y,'%02d'%(i+3),15,'b',ocre)
 mot(90,y,t,18,'s',bleu)
 mot(548,y,a+'  /  '+b,14,'b',doux,'d')
 filet(44,y+9,505,0,lig,.6)
 url(42,y-22,515,32,'#'+a)
for j,k in enumerate(('R05','T01')):
 cadre(k,599,89+367*j,640,360)
mot(598,840,'19     Le contrôle des passages',15,'b',ocre);url(595,818,284,32,'#passages')
mot(1236,840,'20     Sources et limites',15,'b',ocre,'d');url(943,818,296,32,'#sources')
c.showPage()
for i,(titre,a,b)in enumerate(groupes):
 page(a,titre,'DANS LES MAISONS' if a[0] in 'HT' else 'DANS L’ÉGLISE' if a[0]=='S' else 'À CIEL OUVERT')
 for j,k in enumerate([a,b]):
  y=83+389*j
  q=tab[k]
  cadre(k,42,y,656,369)
  x=726
  mot(x,y+20,k+'     /     '+q['lieu'].upper(),14,'b',ocre)
  mot(1236,y+20,'%g mm'%q['mm'],15,'s',doux,'d')
  mot(x-1,y+65,q['titre'],32,'r',bleu,maxi=512)
  bloc(x,y+96,q['legende'],505,4,16.5)
  if k in ('H02','H03','R21','R17','R06','R08','R10','R11','R14','R18','R19','R20'):
   # Le détail est un agrandissement de la projection 3D, sans changement d’angle.
   image(pic(k),x,y+179,509,161,('détail',1920,1160,1780),mul=1.65,qualite=90)
   mot(x,y+362,'DÉTAIL DU RENDU',12,'b',doux)
   mot(1235,y+362,'Agrandissement',13,'i',doux,'d')
  else:
   r=q['temoins'][0]
   rectangle(x,y+174,269,194,clair)
   image(out/r['src'],x+1,y+175,267,192,contain=True,mul=1.55)
   url(x,y+174,269,193,r['url'])
   mot(x+284,y+197,'PHOTO  /  '+P(r['src']).stem,12,'b',vert)
   bloc(x+284,y+222,r['titre'],221,4,13.3)
   mot(x+284,y+309,r['auteur'],13,'s',doux,maxi=222)
   mot(x+284,y+332,r['licence'],13,'b',ocre,maxi=220)
   url(x+280,y+314,224,26,r['licence_url'])
   mot(x+284,y+357,'Voir la source sur Commons',13,'i',vert)
   url(x+280,y+339,224,27,r['url'])
 c.showPage()
page('passages','Reprendre le passage de la tour Gabriel','CONTRÔLE')
mot(43,125,'La boucle et son degré',43,'r')
bloc(45,168,'Le profil enregistré avant la reprise de la tour longeait le sommet du mur. Le nouveau chemin se décale vers les dalles du moulin et rejoint l’escalier par son palier supérieur.',480,5,19)
for j,(n,texte)in enumerate([
 ('10 842','stations de contrôle sur les anciens tracés. Un support proche a été trouvé pour 10 826 profils, avant les recherches latérales.'),
 ('388','points contrôlés après reprise de 90 tronçons. Les 388 rayons rencontrent un support depuis une hauteur de 1,80 m.'),
 ('214','milieux de segments testés à Gabriel. Trois sondes touchent un chant de dalle et aucune ne rencontre le parapet.')]):
 y=324+j*122
 mot(44,y,n,36,'r',vert)
 bloc(180,y-12,texte,340,4,16.5)
filet(44,665,468,0)
mot(45,703,'Ce que le contrôle ne mesure pas',25,'r')
bloc(45,739,'Ces sondes ponctuelles ne garantissent ni la largeur de passage ni l’absence d’obstacles entre chaque paire de points. À la tour Basse, l’embranchement sans issue s’arrête désormais avant le mur.',465,5,16)
from relief import grid, np
dz,nz,ob,z=grid(True)
p=np.empty((380,400,3),np.uint8);p[:]=[215,222,213]
p[dz<-.4]=[225,231,224];p[dz>.4]=[121,125,114]
p[(abs(dz)<=.4)&(nz>=.55)]=[255,252,240]
p[(abs(dz)<=.4)&(nz>=.55)&(z<18.4)]=[188,206,195]
p[ob==106]=[200,202,188]
x0=563;y0=98;u=1.69
c.drawImage(ImageReader(Image.fromarray(p[::-1])),x0,H-y0-380*u,width=400*u,height=380*u)
a=lire('Atelier/chemins.json')['revisions'];init={r['id']:r['xyz']for r in lire('Atelier/voies-axes.json')['voies']}
for j,(data,col)in enumerate([(init,'#a14220'),(a,'#006558')]):
 for k in ('w41667881','w948249092'):
  curve=c.beginPath()
  for i,(x,y,_)in enumerate(data[k]):
   (curve.lineTo if i else curve.moveTo)(x0+(x+123)*20*u,H-y0-(-39-y)*20*u)
  c.setLineWidth(3.1 if j else 2.5);c.setStrokeColor(HexColor(col));c.setDash([]if j else [6,5]);c.drawPath(curve,stroke=1,fill=0)
 c.setDash([])
mot(870,416,'Moulin',22,'i',bleu,'c')
mot(1140,166,'Degré',20,'i',bleu,'c')
filet(596,698,169,0,bleu,2)
mot(597,689,'5 m',12,'b')
mot(568,769,'– – –   Ancien tracé',16,'b','#a14220')
mot(805,769,'——   Axe de visite',16,'b','#006558')
mot(1236,768,'Nord en haut',14,'s',doux,'d')
bloc(565,806,'Projection sur le modèle, au pas de 5 cm. Les tons foncés indiquent les obstacles en élévation. Tracé initial adapté du fonds © contributeurs OpenStreetMap, ODbL.',666,2,14,doux)
c.showPage()
page('sources','Des sources aux volumes','REPÈRES')
cadre('S01',42,90,580,326.25)
cadre('H01',656,90,580,326.25)
for i,(titre,txt)in enumerate([
 ('Couvertures et façades','Sur 76 immeubles répertoriés, 60 reçoivent de nouvelles ardoises, 5 conservent les ardoises détaillées de la première campagne et 11 ont un toit entièrement en zinc. Avec les annexes, 230 948 ardoises ont été posées. Sur la nef, 9,52 m² de surfaces gauches conservent la texture existante.'),
 ('Rues et cheminements','Les 348 tronçons représentent 2,74 km projetés, dont 121 tronçons d’escalier. Le relevé concerne les axes disponibles du projet. Les joints et les variations d’usure sont interprétés. Les petits châssis des maisons 069 et 071 et le choix des jardinières sont des propositions.'),
 ('Trois intérieurs autonomes','La cuisine et la salle, la chambre et le cabinet, puis la nef et sa chapelle sont accessibles par choix de scène. Le décor reprend des détails visibles sur les photographies. La profondeur des pièces et leur emplacement exact derrière les façades restent à confirmer.'),
 ('Photographies et crédits','Les titres et noms des photographes figurent à côté des témoins. Chaque licence ouvre sa notice. Les reproductions ont été redimensionnées. Les crédits des films, de la géométrie et des ciels figurent dans le dossier Droits. © contributeurs OpenStreetMap, IGN et auteurs des photographies.')]):
 x=44+614*(i%2);y=470+173*(i//2)
 mot(x,y,titre,29,'r',vert)
 bloc(x,y+34,txt,566,6,16.4)
mot(44,834,'Crédits et sources des photographies',15,'b',ocre)
url(42,809,348,35,baseURL+'Droits/Village.md')
mot(1234,834,'Blender 4.5.17 LTS    /    Cycles    /    3 840 × 2 160',15,'b',vert,'d')
c.showPage()
c.save()
