"""Carnet de restitution. Python 3.11, ReportLab, Pillow et les planches du fonds documentaire."""
from pathlib import Path
from PIL import Image
from reportlab.pdfgen.canvas import Canvas
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.pdfbase.pdfmetrics import registerFont,stringWidth
from reportlab.lib.colors import HexColor as col
import sys,csv,math
S=Path(__file__).resolve().parents[1]
M=S.parent/'Master-Mont'
D=Path(sys.argv[1])
fonts=Path(sys.argv[2]) if len(sys.argv)>2 else Path('/usr/share/fonts/truetype/noto')
for k,t in {'s':'Sans-Regular','b':'Sans-Bold','r':'Serif-Regular','i':'Serif-Italic'}.items():
    registerFont(TTFont(k,str(fonts/('Noto'+t+'.ttf'))))
W,H=1120,700
doc=Canvas(str(S/'Carnet-Saint-Martin.pdf'),pagesize=(W,H),pageCompression=1)
doc.setTitle('La crypte Saint-Martin • Mont-Saint-Michel')
doc.setAuthor('Mont-Saint-Michel — La Traversée')
doc.setSubject('Restitution Blender, photographies et sources historiques')
with (S/'References.csv').open() as file:rows=list(csv.DictReader(file))
def ref(k):
    return next(r for r in rows if k in r['libpath'])
def fichier(k):
    r=ref(k);return D/Path(r['libpath']).parent.name/Path(r['libpath']).name
def vue(i):return S/'Rendus'/('Vue-%02d.jpg'%i)
beige='#F5F2EC';noir='#172327';dore='#AB7443';gris='#506162';clair='#E4D4BA';or2='#DAB079';fin='#C7C5BB'
def rect(x,y,w,h,c):
    doc.setFillColor(col(c));doc.rect(x,H-y-h,w,h,fill=1,stroke=0)
def trait(x,y,x2,y2,c=fin,e=.8):
    doc.setStrokeColor(col(c));doc.setLineWidth(e);doc.line(x,H-y,x2,H-y2)
def texte(x,y,t,n=14,f='s',c=noir,droite=False,lien=None):
    w=stringWidth(t,f,n)
    if droite:x-=w
    assert x+w < W+1 and x>=0,(x,y,t)
    doc.setFillColor(col(c));doc.setFont(f,n);doc.drawString(x,H-y,t)
    if lien:doc.linkURL(lien,(x,H-y-4,x+w,H-y+n),relative=0,thickness=0)
    return x+w
def para(x,y,t,w,n=15,f='s',c=gris,pas=22):
    ligne=''
    for mot in t.split():
        if stringWidth(ligne+' '+mot,f,n)>w:
            texte(x,y,ligne,n,f,c);y+=pas;ligne=mot
        else:ligne=(ligne+' '+mot).strip()
    if ligne:texte(x,y,ligne,n,f,c)
    return y
def img(file,x,y,w,h,cadre=None,tour=False):
    with Image.open(file) as im: iw,ih=im.size
    u,v,ww,hh=cadre or (0,0,iw,ih)
    tw,th=(hh,ww) if tour else (ww,hh)
    z=min(w/tw,h/th)
    xx=x+(w-tw*z)/2;yy=H-y-(h+th*z)/2
    doc.saveState()
    path=doc.beginPath();path.rect(xx,yy,tw*z,th*z);doc.clipPath(path,stroke=0)
    if tour:
        doc.translate(xx,yy+th*z);doc.rotate(-90)
    else:doc.translate(xx,yy)
    doc.drawImage(str(file),-u*z,(hh+v-ih)*z,iw*z,ih*z)
    doc.restoreState()
def titre(i,cat,t,dark=False):
    textcol=beige if dark else noir
    couleur=or2 if dark else dore
    rect(0,0,W,H,noir if dark else beige)
    texte(46,40,'MONT-SAINT-MICHEL     /     SAINT-MARTIN',11,'b',couleur)
    texte(1074,40,cat.upper(),11,'b',couleur,True)
    trait(46,58,1074,58,'#475151' if dark else fin)
    texte(45,111,t,34,'r',textcol)
    pied(i,dark)
def pied(i,dark=False):
    colour=clair if dark else gris
    trait(46,650,1074,650,'#475151' if dark else fin)
    texte(46,676,'LA TRAVERSÉE     /     CARNET DE RESTITUTION',10,'b',colour)
    texte(1074,676,'%02d    /    08'%i,10,'b',colour,True)
def legende(k,x,y,auteur):
    r=ref(k)
    p=texte(x,y,'PHOTOGRAPHIE     /     '+auteur,11,'b',dore,lien=r['page_url'])
    texte(p+11,y,r['license'],11,'s',gris,lien=r['license_url'])
def diptyque(k,nom,i,titreplan,paragraphe1,paragraphe2):
    img(fichier(k),46,138,488,365)
    img(vue(i),552,138,522,365)
    legende(k,46,524,nom)
    texte(552,524,'CYCLES     /     VUE %02d     •     '%i+titreplan.upper(),11,'b',dore)
    assert para(46,562,paragraphe1,472,14.5,pas=21)<642
    assert para(552,562,paragraphe2,514,14.5,pas=21)<642
    doc.showPage()
rect(0,0,W,H,noir);pied(1,True)
texte(46,49,'MONT-SAINT-MICHEL     /     ABBAYE',11,'b',or2)
texte(1074,49,'BLENDER     /     CYCLES',11,'b',or2,True)
trait(46,70,1074,70,'#475151')
img(vue(1),342,127,732,457.5)
texte(46,184,'SOUS LE TRANSEPT SUD',11,'b',or2)
texte(44,248,'La crypte',40,'r',beige)
texte(44,302,'Saint-Martin',40,'r',beige)
trait(46,339,109,339,or2,1.8)
para(46,384,'Le regard passe de la pierre sombre du seuil à la petite baie bleue de l’abside. Sur la gauche, cinq marches annoncent la suite du parcours.',256,16,'s',clair,24)
texte(46,585,'Restitution architecturale en 3D',13,'i',clair)
texte(1074,610,'01     /     VERS LE SANCTUAIRE',10,'b',or2,True)
doc.showPage()
titre(2,'Sources et proportions','Le plan sous le bras sud')
img(fichier('corroyer1877'),46,145,445,290,(1040,700,242,372),True)
img(fichier('fig54_'),512,145,229,290,(652,689,646,642))
img(fichier('fig244_'),761,145,313,290,(279,577,1178,851))
for x,k,txt in [(46,'corroyer1877','CORROYER, 1877    /    FIG. 16, DÉTAIL B′'),(512,'fig54_','GOUT, 1910    /    FIG. 54'),(761,'fig244_','GOUT, 1910    /    FIG. 244')]:
    texte(x,455,txt,11,'b',dore,lien=ref(k)['page_url'])
para(46,494,'Le plan de l’église basse donne le contour de la salle, le doubleau transversal et le décrochement de l’abside. Les deux vues publiées par Paul Gout renseignent les arcs du revers et du sanctuaire.',477,14.5,pas=21)
para(550,494,'Dans la maquette, la salle mesure 7,78 × 8,58 m hors abside. Le sommet du berceau est à environ 7,86 m du sol. Ces valeurs résultent du calage du plan et de la lecture des photographies.',518,14.5,pas=21)
texte(46,617,'Extraits du domaine public. Les légendes renvoient aux ouvrages numérisés. Les cotes restent indicatives.',12,'i',gris)
doc.showPage()
titre(3,'Maçonnerie','Les pierres autour du sanctuaire')
diptyque('_026.jpg','Jorge Láscar',3,'Au pied du doubleau',
    'Le banc, le petit escalier et la croix donnent l’échelle. L’arc qui encadre l’autel se détache de la voûte claire par ses deux rangs de pierres taillées.',
    'Les claveaux suivent la courbe du cintre. Chaque pierre reçoit sa propre nuance. Le mortier, les pavés usés et la chaux du berceau réagissent différemment à la lumière rasante.')
titre(4,'Verre et lumière','Les boucles de plomb de la baie orientale')
img(fichier('_027.jpg'),46,136,304,456)
legende('_027.jpg',46,619,'Dennis G. Jarvis')
img(vue(6),390,135,684,366)
texte(390,523,'CYCLES     /     VUE 06     •     VERRE SOUFFLÉ ET PLOMBS',11,'b',dore)
para(390,555,'Un montant et trois traverses rythment le vitrage. De fines boucles relient les plombs. La lumière froide traverse un verre légèrement ondulé. Les sources qui éclairent l’autel restent invisibles dans les reflets et à travers le verre pour éviter les rectangles lumineux.',681,14.5,pas=21)
doc.showPage()
titre(5,'Seuils et passages','La porte ouverte sur la cour')
diptyque('_030.jpg','Ptyx',4,'Revers occidental',
    'Du côté ouest, la baie haute prend place entre deux arcs de largeur différente. À gauche, la porte ouverte découvre des marches. À droite, le vantail fermé occupe le fond du renfoncement.',
    'Les marches prolongent la salle au-delà du seuil. Dans le master, un retour en pierre habille le palier devant le mur du Saut-Gaultier. La suite du trajet vers la Roue reste à restituer.')
titre(6,'Repérage','Matières et points de vue',True)
for j,(k,leg) in enumerate([(2,'L’hémicycle'),(5,'Le doubleau'),(7,'La table de l’autel'),(8,'Les cinq marches'),(10,'Les baies du sud'),(11,'Le cul-de-four')]):
    x=46+347*(j%3);y=140+248*(j//3)
    img(vue(k),x,y,334,209)
    texte(x,y+230,'%02d     /     '%k+leg.upper(),10.5,'b',clair)
doc.showPage()
titre(7,'Intégration dans Blender','Quatre salles réunies dans le Mont')
for j,leg in enumerate(['Crypte Saint-Martin','Salle de la Roue','Promenoir des moines','Salle des Chevaliers']):
    x=46+326*(j%2);y=145+244*(j//2)
    img(M/('Controle-%02d.jpg'%(10+j)),x,y,311,194.4)
    texte(x,y+216,'%02d     /     '%(10+j)+leg.upper(),10.5,'b',dore)
texte(711,163,'UN SEUL FICHIER',11,'b',dore)
para(711,195,'La scène 00 réunit le Mont et les quatre salles. Les scènes 10 à 13 partagent avec elle leurs géométries et leurs matériaux. Ces quatre images de contrôle viennent des scènes isolées du master.',355,14.5,pas=21)
texte(711,336,'POUR ENTRER DANS LA CRYPTE',11,'b',dore)
para(711,367,'Choisir « 10 • Saint-Martin • Vues » et lancer un rendu avec F12. La variante de 15 secondes propose trois plans animés, du seuil jusqu’aux arcs en passant par le verre.',355,14.5,pas=21)
texte(711,487,'LIMITES DE LA RESTITUTION',11,'b',dore)
para(711,518,'Les passages s’arrêtent après les premières marches. Les hauteurs, la patine et les lumières sont interprétées. Les sources et les licences figurent dans le dossier de la crypte.',355,14.5,pas=21)
doc.showPage()
titre(8,'Scène 00    /    Raccords','Le jour à travers les cinq baies',True)
for j,(k,leg) in enumerate([(1,'L’abside et le passage'),(4,'Le palier ouest'),(6,'Le verre et la croix'),(10,'Les fenêtres du sud')]):
    x=46+326*(j%2);y=145+244*(j//2)
    img(M/('Raccord-%02d.jpg'%k),x,y,311,194.4)
    texte(x,y+216,'%02d     /     '%k+leg.upper(),10.5,'b',clair)
texte(711,163,'DANS LE CONTEXTE DE L’ABBAYE',11,'b',or2)
para(711,195,'Les murs voisins masquent une partie du ciel. Pour retrouver le jour froid des photographies, cinq retours de chaux renvoient la lumière au travers des vitres. Les plombs se détachent sur le verre.',353,14.5,'s',beige,21)
texte(711,335,'CONTRÔLE DES OUVERTURES',11,'b',or2)
para(711,367,'Ces images conservent les volumes voisins de la crypte. Le bourg et les volumes éloignés sont exclus du calcul. Les vues correspondent aux caméras de la salle autonome.',353,14.5,'s',beige,21)
texte(711,485,'REPÈRES',11,'b',or2)
para(711,517,'Les 3 276 rayons lancés depuis les douze cadrages rencontrent le décor. Les sources restent invisibles à travers les vitres. Les retours de chaux sont un choix de mise en lumière.',353,14.5,'s',beige,21)
doc.showPage()
doc.save()
