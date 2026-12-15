"""Composer la sélection annotée à partir des photographies et sorties Blender intégrales."""
from pathlib import Path
import json,sys
from reportlab.pdfgen.canvas import Canvas
from reportlab.lib.pagesizes import A4
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.lib.colors import HexColor
from reportlab.lib.utils import ImageReader
from reportlab.lib.styles import ParagraphStyle
from reportlab.platypus import Paragraph
from xml.sax.saxutils import escape
from urllib.parse import unquote

d=Path(sys.argv[1]).resolve()
D=json.loads((d/'analyses/refs.json').read_text())
A=json.loads((d/'analyses/Traverse.json').read_text())
apercu='--epreuve' in sys.argv
for name,fn in [('S','dejavu/DejaVuSans.ttf'),('B','dejavu/DejaVuSans-Bold.ttf'),('L','liberation/LiberationSerif-Regular.ttf')]:
 pdfmetrics.registerFont(TTFont(name,'/usr/share/fonts/truetype/'+fn))
W,H=A4
out=Path('/tmp/maquette360.pdf') if apercu else d/'Revue-360.pdf'
c=Canvas(str(out),pagesize=A4,pageCompression=1)
c.setTitle('Mont-Saint-Michel · L’abbaye à 360°')
c.setAuthor('Mont-Saint-Michel — La Traversée · Révision photographique')
ink='#173839';light='#edf0ea';bg='#f9f8f3';muted='#445d5d';gold='#945b24';vert='#216761';white='#fffefb'
M=35;larg=W-2*M
folio=0
def rectangle(x,y,w,h,color):
 c.setFillColor(HexColor(color));c.rect(x,H-y-h,w,h,fill=1,stroke=0)
def ligne(y,x=M,w=larg):rectangle(x,y,w,.6,'#bdc6bd')
def txt(s,x,y,t=10,font='S',color=ink,align='left',width=None):
 if width is not None:
  t=min(t,t*width/max(pdfmetrics.stringWidth(s,font,t),1))
 c.setFont(font,t);c.setFillColor(HexColor(color))
 {'left':c.drawString,'right':c.drawRightString,'centre':c.drawCentredString}[align](x,H-y,s)
def par(s,x,y,w,t=10,font='S',color=ink,esp=1.4,lim=None):
 style=ParagraphStyle('texte',fontName=font,fontSize=t,leading=t*esp,textColor=HexColor(color),splitLongWords=1,spaceBefore=0,spaceAfter=0)
 z=Paragraph(escape(s),style);_,h=z.wrap(w,H)
 if lim is not None and h>lim:print('Vérifier page',folio,h,lim,s[:36])
 z.drawOn(c,x,H-y-h);return y+h
def photo(path,x,y,w,h):
 if not path.exists() and apercu:
  for option in [Path('/tmp/essai-abbaye/apres')/path.name,d/'avant'/path.name,d/'avant/Tour090.png']:
   if option.exists():path=option;break
 assert path.exists(),path
 im=ImageReader(str(path));a,b=im.getSize()
 fac=min(w/a,h/b)
 c.drawImage(im,x+(w-fac*a)/2,H-y-h+(h-fac*b)/2,a*fac,b*fac)
def lien(t,url,x,y,tai=8,w=larg):
 txt(t,x,y,tai,'S',vert,width=w);c.linkURL(url,(x,H-y-2,x+min(w,pdfmetrics.stringWidth(t,'S',tai)),H-y+10),relative=0,thickness=0)
def page(rub,titre,st):
 global folio
 folio+=1;rectangle(0,0,W,H,bg)
 txt('LA TRAVERSÉE     /     MONT-SAINT-MICHEL',M,34,8,'B',vert)
 txt(rub.upper(),W-M,34,8,'B',gold,'right');ligne(46)
 txt(titre,M,91,31,'L',width=larg)
 par(st,M,105,larg,10,'S',muted,1.38,45)
 ligne(793)
 txt('REVUE PHOTOGRAPHIQUE      /      BLENDER 4.5 LTS',M,812,7.2,'B',muted)
 txt(f'{folio:02d}    /    10',W-M,812,8,'B',muted,'right')
L=(larg-11)/2
R=M+L+11
def paire(n,y,h=170,titres=('AVANT','APRÈS'),chemins=None):
 for i,(x,rep) in enumerate(((M,'avant'),(R,'apres'))):
  txt(titres[i],x,y,8,'B',gold if i==0 else vert)
  f=chemins[i] if chemins else d/rep/(n+'.png')
  photo(f,x,y+8,L,h)
def legende(t,y,h=46):
 par(t,M,y,larg,9.6,'S',muted,1.4,h)
def notice(n,y,t,h=152):
 p=D[n]
 rectangle(M,y,larg,h,light)
 photo(d/p['path'],M+9,y+8,193,h-16)
 x=M+215;w=larg-229
 txt('PHOTOGRAPHIE DE RÉFÉRENCE',x,y+21,8,'B',vert)
 par(t,x,y+31,w,9.15,'S',ink,1.4,h-69)
 lien(p['author']+'   ·   '+p['license'],p['license_url'],x,y+h-24,7.5,w)
 lien(p['title'].replace('_',' '),p['page_url'],x,y+h-11,7.5,w)
def nom(t,y):
 txt(t,M,y,20,'L',ink,width=larg)
def paire_et_note(n,t,y):
 paire(n,y)
 legende(t,y+187,46)
def fin():
 c.showPage()

rectangle(0,0,W,H,ink);folio=1
txt('LA TRAVERSÉE     /     MONT-SAINT-MICHEL',M,39,8.8,'B','#ebd4a5')
txt('REVUE  02',W-M,39,9,'B',white,'right')
txt('L’abbaye à 360°',M,105,52,'L',white)
txt('Arches, parements et lumière',M,137,19,'L','#dee4d9')
photo(d/'apres/SphereCloitre.png',M,166,larg,larg/2)
txt('Galerie ouest du cloître    ·    Panorama sphérique déplié',M,446,8.6,'S','#dee4d9')
for x,n,t in [(M,'06','panoramas'),(M+177,'24','vues extérieures'),(M+352,'50','comparaisons')]:
 txt(n,x,522,40,'L','#ebd4a5')
 txt(t,x,545,12,'S',white)
rectangle(M,571,larg,.5,'#93a9a0')
par('Les rendus montrent où la maçonnerie traversait le verre, où les joints laissaient passer le jour et où le relevé recouvrait les arcs. La nouvelle scène corrige ces défauts et conserve la transparence des trois grandes baies du cloître.',M,594,larg,12,'S',white,1.55,98)
par('Dans la visite interactive, ouvrir « Avant / après » et déplacer la séparation pour examiner chaque correction avec la même caméra. Les photographies documentent la forme des ouvrages sous des angles parfois différents.',M,702,larg,10,'S','#d7e3da',1.45,68)
txt('BLENDER 4.5 LTS    /    CYCLES',M,808,8,'B','#ebd4a5')
txt('01    /    10',W-M,808,8,'B','#ebd4a5','right');fin()

page('01   /   Structure','Sous les grandes arcades','La nef romane et le chœur gothique demandaient deux corrections distinctes. Dans la nef, le jour passait par les joints. Dans le chœur, certaines pierres présentaient leur revers à la caméra.')
paire_et_note('ArcadeNord','Dans le bas-côté nord, deux fragments du relevé passaient devant le verre. La correction dégage la fenêtre et conserve ses fers. Le nouveau verre diffuse la lumière du jour.',168)
nom('Les revers des arcs du chœur',430)
paire('',455,183,('AVANT    /    REVERS EN ROUGE','APRÈS    /    ORIENTATION CORRIGÉE'),
       (d/'analyses/arcchoeur.png',d/'analyses/rev_arcchoeur.png'))
legende('Projection de contrôle de trois travées. Sur 898 079 rayons, 84 131 atteignaient d’abord le revers d’une face opaque. Après réorientation, aucun. Sur les onze élévations du chœur, 65 358 faces appartenant à 198 volumes fermés ont été retournées sans déplacer les pierres.',658,56)
rectangle(M,724,larg,55,light)
par('Sur les huit travées de la nef, les joints de chaux rejoignent les piédroits. Les fuites relevées le long des grandes arcades et des baies hautes passent de 1 696 à zéro sur les lignes de test.',M+11,733,larg-22,9.3,'S',ink,1.36,43)
fin()

page('02   /   Vitrages','Le disque du transept sud','La première découpe du relevé extérieur avait dégagé les vitres latérales. La vue en contre-plongée a révélé un second obstacle dans le mur construit de l’église.')
paire_et_note('Oculus','Une assise de chaux traversait le disque. Les deux flancs ont été retaillés en gardant les claveaux, le verre et les plombs. Sur 10 909 rayons perpendiculaires au disque, 6 926 étaient masqués par la maçonnerie. Aucun ne le reste.',166)
notice('Oculus',410,'Les tuyaux de l’orgue situent les deux fenêtres. Au-dessus, on distingue la couronne de pierre d’un oculus entièrement vitré. Le quadrillage de la restitution reste plus régulier et son verre plus clair.',153)
nom('Un contrôle à travers les fenêtres',608)
par('Le sondage de 30 panneaux a détecté des fragments de photogrammétrie sur huit d’entre eux. Les maillages ont été repoussés localement derrière les vitres, sans retourner ni aplatir les triangles déplacés.',M,622,larg,10,'S',ink,1.4,55)
par('Le même sondage à 4 cm d’intervalle n’en trouve plus sur 105 192 points. Un test séparé de ces points contre le portail sud confirme que la chaux et le sommet du trumeau ne débordent plus dans les baies.',M,692,larg,10,'S',muted,1.4,68)
fin()

page('03   /   Chœur','La dentelle de pierre','La galerie du triforium court devant les verrières. Les photographies font apparaître de petits jours sous la main courante et des motifs à trois lobes au-dessus des meneaux.')
paire_et_note('Triforium','Vue depuis le sol. Les grandes verrières conservent leur réseau. Le contraste est atténué pour que les moulures et les meneaux restent lisibles en contre-jour.',166)
paire_et_note('Frise','Vue à hauteur de la galerie. Les 52 jours inférieurs ont été dégagés et les 52 trilobes supérieurs renforcés. Les bases des meneaux rejoignent désormais la balustrade sur 37 socles.',416)
notice('Triforium',654,'Le cliché guide le dessin des ajours. La profondeur des découpes et le profil des socles sont restitués à partir de la maquette. Les détails sculptés restent simplifiés.',125)
fin()

page('04   /   Cloître','Trois ouvertures sur la mer','Les baies occidentales doivent laisser voir le paysage. Sur le mur nord, la lumière passe à travers des jours étroits munis de châssis et de verre dépoli.')
paire_et_note('GalerieOuest','Les tableaux de granite relient les deux parements séparés d’environ 28 cm. Dans les trois ouvertures, les 22 140 rayons latéraux rencontrent la pierre. Les 1 950 rayons centraux passent librement vers la mer.',166)
paire_et_note('CloitreNord','Dans la galerie nord, la maçonnerie recouvrait une partie des vitres. Sur huit châssis, la grille de 7 200 points passe de 2 188 occultations à zéro, hors plomb et menuiserie.',416)
notice('CloitreNord',654,'Le vitrage diffuse le jour derrière un réseau de plomb. Le modèle interprète les diagonales du verre. Les décors des écoinçons restent moins fouillés que sur la photo.',125)
fin()

page('05   /   Chevet','Les appuis des arcs-boutants','Une partie des voûtes restait exposée à l’extérieur. Des fûts débutaient au-dessus du vide et le garde-corps du relevé se confondait avec les petits pinacles.')
paire_et_note('BoutantsSud','Sur la façade sud, la rive de la terrasse rejoint les deux angles de la chapelle. La balustrade est ajourée et les pinacles sont portés par la façade. Leurs crochets sont une interprétation du relief photographié.',166)
paire_et_note('Chevet','Au total, 18 appuis sous les arcs-boutants, quatre raccords sous l’escalier de dentelle et dix pinacles de rive ont été repris. Les dix nouveaux pieds rencontrent la terrasse et le parement du relevé.',416)
notice('BoutantsSud',654,'Les deux volées d’arcs se superposent. Le cliché distingue les pinacles des chapelles et ceux, plus hauts, des grandes culées. Le profil exact des parties cachées demeure incertain.',125)
fin()

page('06   /   Parements','La Merveille et le transept','L’observation depuis la mer révèle des surfaces que la marche à l’intérieur de l’abbaye ne montre pas. Le rendu rapproché aide à distinguer les problèmes de texture des débords de géométrie.')
paire_et_note('GaleriesMer','Le contre-mur de mortier passait devant le granite. Le recul de 100 sommets libère les contreforts. Le nouvel habillage associe 47 289 triangles de pierre et 6 824 triangles de verre en retrait.',166)
paire_et_note('ExtTransept','Sur le bras nord, les extrémités d’arcatures qui dépassaient du mur sont couvertes par un parement en pierre. La petite porte haute et l’appareil sont des restitutions.',416)
notice('GaleriesMer',654,'Observer le rythme des contreforts et les percements de la partie haute. Le détail des petits arcs du retour nord-ouest et quelques contours du relevé demeurent irréguliers.',125)
fin()

page('07   /   Raccords','Le sol et les embrasures','Deux bandes claires traversaient le chevet. À la base des chapelles, le dallage débordait des murs. À l’étage, l’absence de couverture exposait les voûtes au jour.')
paire('Tour090',165,212)
legende('Vue depuis l’est. Les 121 dalles en limite ont été recoupées et 127 dalles hors emprise retirées. Les 47 136 points de marche testés dans le secteur conservent un sol. Ce cadrage serré coupe la flèche.',400,49)
paire_et_note('Passage','Du côté sud, la fenêtre du passage retrouve son plein cintre. Après découpe des deux fragments du relevé, les 4 577 rayons de contrôle de la baie restent libres. L’appui est encastré à hauteur du passage.',485)
rectangle(M,722,larg,58,light)
par('Le contrôle des parcours de l’ensemble du Mont couvre 2 733 080 positions, dont 6 881 sur le trajet de la caméra. Il ne détecte ni obstacle ni sol absent selon les seuils du projet. Il ne mesure pas l’accessibilité réelle du monument.',M+11,731,larg-22,9.2,'S',ink,1.35,45)
fin()

page('08   /   Orbite','Le tour de l’abbaye','Vingt-quatre caméras à 124 m du centre de l’orbite, par intervalles de 15°. La première vue se prend depuis le nord, puis le regard tourne vers l’est. Chaque image provient du dernier fichier Blender.')
for i in range(24):
 w=(larg-15)/4;h=w*.8
 x=M+(i%4)*(w+5);y=153+(i//4)*106
 photo(d/('apres/Large%03d.png'%(i*15)),x,y,w,93)
 etiquette={0:'NORD',6:'EST',12:'SUD',18:'OUEST'}.get(i,'')
 txt(f'{i*15:03d}°   {etiquette}',x+w/2,y+101,7.4,'B',vert,'centre')
fin()

page('09   /   Vérification','Périmètre du contrôle','Les 50 paires ont été recalculées depuis la livraison précédente et la scène révisée. Même position, optique, exposition et échantillonnage dans chaque paire. Les vues archivées dans le dépôt restent documentaires.')
photo(d/'apres/SphereNef.png',M,152,larg,larg/2)
txt('Nef romane    ·    Projection équirectangulaire du panorama complet',M,430,8.5,'S',muted)
for i,(a,t) in enumerate([
 ('Textures et transparence','Les 336 images incorporées conservent leurs empreintes. Sur 1 927 objets de l’abbaye, les neuf matériaux avec transparence ou transmission détectés sont des vitrages. Aucun matériau manquant ni nouveau dépliage UV plat n’a été relevé.'),
 ('Limites','Sur les 3 111 faces du Mont dont les UV étaient déjà plats, 3 069 concernent des affiches et étiquettes. Les deux triangles de la Merveille couvrent 1 mm² en tout. Aucune de leurs arêtes ne dépasse 0,07 pixel dans ces vues. Les sculptures, la lumière du verre et les reliefs fins restent approximatifs.'),
 ('Reproduction','Blender 4.5.17, Cycles, image 398, quatre ou cinq échantillons par pixel, huit au préau. Les poses, mesures, références et scripts accompagnent la scène. Les photographies sont prises à des dates et sous des angles différents. La reconnaissance par des visiteurs reste à mesurer.')]):
 y=459+i*78
 txt(a,M,y,13.7,'L')
 par(t,M,y+8,larg,9,'S',muted,1.37,54)
ligne(688)
lien('Adaptation de Mont-Saint-Michel — La Traversée, par bdubois-builds','https://github.com/bdubois-builds/mont-saint-michel-3d',M,709,8.8)
lien('Géométrie originale sous licence Creative Commons Attribution 4.0','https://creativecommons.org/licenses/by/4.0/',M,725,8.6)
par('Photogrammétrie de Drones-Center pour le Centre des monuments nationaux. Relief et LiDAR © IGN. Cartographie © contributeurs d’OpenStreetMap. Matériaux Poly Haven. Les liens sous les photographies indiquent la licence et la source du cliché.',M,735,larg,8.3,'S',muted,1.35,47)
fin()
c.save()
