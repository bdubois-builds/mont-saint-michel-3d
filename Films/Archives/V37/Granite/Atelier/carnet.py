"""Carnet V37. Les photographies proviennent des prises de vue 4K documentées."""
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
from resultats import ouvrir,elevation,geometrie,d
from teintes import calculer
e=elevation()
g=geometrie()
t=calculer()
assert t==ouvrir('teintes')
r=d if len(sys.argv)==1 else Path(sys.argv[1])
r.mkdir(exist_ok=True,parents=True)
c=Canvas(str(r/'Chevet-V37.pdf'),pagesize=(W,H),pageCompression=1)
c.setTitle('La pierre et l’ombre   /   Le chevet du Mont-Saint-Michel')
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
    taille=1216 if n.startswith('Vue') else 1080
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
    label(36,31,'MONT-SAINT-MICHEL      /      LE CHEVET', 'Demi',8.5,vert)
    label(W-36,31,'37     /     '+a.upper(),'Demi',8.5,vert,True)
    filet(36,43,W-36,43)
    label(36,81,b,'Serif',29)
    filet(36,552,W-36,552)
    label(36,572,'ATELIER DE RESTITUTION     /     GRANITE ET LUMIÈRE','Demi',8,taupe)
    label(W-36,572,'0%d    /    06'%k,'Demi',9,taupe,True)
def pct(x):return ('+' if x>0 else '')+num(x,1).replace('-','−')+' %'
def delta(etat,champ='Y',sujet='pointe_bas'):return pct(e[etat][sujet][champ])
def couleur(etat,zone,mode):
    rgb=ouvrir(etat)['zones'][zone][mode]
    return '#%02x%02x%02x'%tuple(map(int,rgb))
def nuancier(x,y,l,etat,mode='mont'):
    for i,zone in enumerate(['Pointe','Soubassement']):
        rect(x+i*l/2,y,l/2,26,couleur(etat,zone,mode))
    label(x,y+39,'POINTE','Demi',7.8,taupe)
    label(x+l,y+39,'SOUBASSEMENT','Demi',7.8,taupe,True)

rect(0,0,W,H,ink)
vue('apres-Mont',0,0,H*9/16,H)
X=H*9/16+42
label(X,49,'MONT-SAINT-MICHEL    /    ÉTUDE 37','Demi',9,light)
filet(X,66,W-38,66,'#405458')
label(X,145,'La pierre et l’ombre','Serif',47,papier)
label(X,180,'Le pinacle E03, de la pointe à la Dentelle','It',21,'#BFD4CD')
prose(X,236,'Le bas paraissait plus jaune et plus clair. Le fût et son appui utilisaient la même image de granite avec deux réglages de patine. La différence restait visible une fois le soleil coupé.',W-X-53,13,19,papier)
prose(X,334,'Une patine commune rapproche les deux pierres. Les ombres sous les feuilles sculptées et les lichens sur les surfaces exposées restent visibles.',W-X-53,13,19,papier)
filet(X,413,W-38,413,'#405458')
for i,(phase,titre) in enumerate([('avant','AVANT   /   V36'),('apres','APRÈS   /   V37')]):
    x=X+i*211
    label(x,444,titre,'Demi',9,light)
    label(x,485,delta(phase),'Serif',33,papier)
label(X,511,'Écart de luminance du soubassement par rapport à la pointe.','Sans',10.4,'#BFD4CD')
label(X,559,'BLENDER CYCLES    /    4K UHD    /    24 IMAGES PAR SECONDE','Demi',8.5,light)
c.showPage()

tit(2,'Raccord','Le granite au passage de la corniche')
for x,etat,texte in [(36,'avant','V36    /    AVANT'),(243,'apres','V37    /    APRÈS')]:
    label(x,107,texte,'Demi',9,gold)
    vue(etat+'-Mont',x,118,197,356,.5,.5)
    nuancier(x,487,197,etat)
x=472
label(x,115,'Un changement de matériau','Serif',19)
y=prose(x,136,'Sur le modèle initial, la pierre de la façade occidentale remontait le long de l’escalier de Dentelle. Le pinacle avait la patine des arcs-boutants. La corniche soulignait la transition entre les deux.',327,10.7,15)
filet(x,218,W-36,218)
label(x,242,'Couleurs du rendu','Demi',10,vert)
for col,txt in [(648,'Avant'),(719,'Après')]:label(col+20,242,txt,'Demi',9,vert,True)
for j,(desc,k)in enumerate([('Clarté   /   ΔL*','delta_L'),('Axe jaune   /   Δb*','delta_b'),('Écart global   /   ΔE76','deltaE76')]):
    y=268+j*22
    label(x,y,desc,'Sans',10)
    for col,phase in [(668,'avant'),(739,'apres')]:
        label(col,y,num(t[phase]['mont']['pointe_bas'][k]),'Demi',11,ink,True)
filet(x,329,W-36,329)
prose(x,349,'Ces écarts portent sur les deux couleurs représentées sous les photos. Une valeur positive de Δb* indique un bas plus jaune. Les couleurs sont les médianes par canal, converties de sRGB en CIELAB D65.',324,9.4,13)
label(x,427,'Au plus près du joint','Serif',19)
prose(x,450,'Entre le fût et l’appui immédiat, l’écart de luminance passe de '+delta('avant','Y','au_joint')+' à '+delta('apres','Y','au_joint')+'. Le léger assombrissement sous la corniche reste cohérent avec son relief.',326,10.5,15)
prose(x,518,'Même point de vue, même éclairage et même exposition. Les couleurs varient avec la surface visible.',326,9.2,12,taupe,'It')
c.showPage()

tit(3,'Éclairage','Ce qui change quand le soleil disparaît')
for i,(mode,nom,variable,texte) in enumerate([
    ('Mont','Rendu éclairé','Y','Le soleil éclaire les pans de pierre. Le relief assombrit les creux de la sculpture.'),
    ('Ciel','Soleil principal éteint','Ysans','Le ciel et la lumière renvoyée au nord restent actifs. L’écart initial persiste.'),
    ('Pierre','Pierre sans éclairage','Ydiff','La passe diffuse isole la patine. Le ciel noir est normal dans cette vue technique.')]):
    x=36+i*260
    vue('apres-'+mode,x,103,248,167,.5,.063,1.93)
    label(x,294,nom,'Serif',17)
    prose(x,314,texte,240,10,14)
    label(x,374,'V36','Demi',8.6,gold);label(x+99,374,'V37','Demi',8.6,vert)
    label(x,401,delta('avant',variable),'Serif',21,gold)
    label(x+99,401,delta('apres',variable),'Serif',21,vert)
filet(36,416,W-36,416)
prose(36,433,'Les chiffres comparent le soubassement à la pointe sur les vues entières. Les trois agrandissements montrent le fleuron corrigé.',764,10,13,taupe,'It')
rect(36,453,W-72,81,fond)
label(50,476,'Le relief du fleuron','Demi',11,vert)
prose(50,496,'Par rapport à la pointe, la pierre du fleuron présente un écart de '+delta('apres','Ydiff','fleuron')+' en couleur diffuse. Le rendu éclairé donne '+delta('apres','Y','fleuron')+', puis '+delta('apres','Ysans','fleuron')+' sans le soleil principal. Les orientations de surface et les ombres expliquent une grande partie de cette différence.',730,10.3,15,ink)
c.showPage()
tit(4,'Repères','De la pointe au soubassement')
a=ouvrir('apres')['zones']
vue('apres-Mont',36,100,243,432)
zones=[('Fleuron','Fleuron'),('Pointe','Pointe'),('Fut','Bas du fût'),('Appui','Appui'),('Soubassement','Soubassement')]
x=307
for i,(k,titre) in enumerate(zones):
    cx,cy=a[k]['centre']
    u,v=36+cx*243/2160,100+cy*432/3840
    c.setFillColor(HexColor(ink));c.setStrokeColor(HexColor(papier));c.setLineWidth(.95)
    c.circle(u,H-v,7.7,stroke=1,fill=1)
    label(u-2.4,v+3,str(i+1),'Demi',8.5,white)
label(x,119,'Écarts par rapport à la pointe après correction','Serif',19)
cols=[(478,'Rendu'),(565,'Sans soleil'),(658,'Diffuse'),(769,'Pixels')]
for col,txt in cols:label(col,149,txt,'Demi',9,vert,True)
filet(x,158,W-36,158)
for i,(k,titre) in enumerate(zones):
    y=180+i*29
    if k=='Pointe':rect(x-3,y-16,W-x-33,25,fond)
    label(x,y,str(i+1),'Demi',9,gold)
    label(x+18,y,titre,'Demi',9.5)
    for j,champ in enumerate(['Y','Ysans','Ydiff']):
        valeur=100*(a[k][champ]/a['Pointe'][champ]-1)
        signe='+' if valeur>0 else ''
        val=signe+num(valeur,2 if abs(valeur)<.05 else 1).replace('-','−')+' %'
        label(cols[j][0],y,val if k!='Pointe'else 'réf.','Sans',10,taupe,True)
    label(cols[-1][0],y,f"{a[k]['n']:,}".replace(',',' '),'Sans',9.5,taupe,True)
filet(x,313,W-36,313)
label(x,345,'Sur le fût, la lumière prend le relais','Serif',19)
prose(x,366,'Au-dessus de la corniche, le fût reçoit davantage de lumière directe que la pointe. En coupant le soleil principal, les deux luminances se rejoignent presque. La variation naturelle de la pierre reste lisible en couleur diffuse.',473,10.8,15)
label(x,438,'Comment lire les repères','Demi',10,vert)
prose(x,458,'Les disques localisent le centre statistique de chaque zone. Les mesures utilisent les surfaces visibles de face, filtrées par objet, altitude et orientation. Les médianes sont calculées avant le traitement des couleurs. La mesure retient les mêmes critères dans les deux versions.',471,9.8,14)
label(x,532,'Source     Cycles  /  EXR 32 bits  /  position, normales et indice d’objet','It',10,taupe)
c.showPage()

tit(5,'Mouvement','Quatre regards sur le chevet')
for i,(nom,texte) in enumerate([
    ('Le versant sud-est','Les lignes des toitures rejoignent le chevet.'),
    ('Le fleuron E03','Les feuilles se détachent sur le ciel de la baie.'),
    ('La verrière sud','Les plombs passent derrière le contrefort.'),
    ('Le logis et la corniche','La tourelle et les petites arcades restent dans le champ.')]):
    x=36+i%2*390
    y=98+i//2*225
    vue('Vue-%02d'%(i+1),x,y,377,162,.5,[.405,.45,.51,.51][i])
    label(x,y+181,nom,'Serif',15.5)
    label(x+377,y+181,'IMAGE    %03d'%(i*60+30),'Demi',8.4,vert,True)
    label(x,y+199,texte,'Sans',9.5,taupe)
q=ouvrir('glacis')['points']
a1,a2=q['2690,1290'],q['2690,1320']
assert a1['objet']==a2['objet'] and a1['shader']==a2['shader']
label(36,541,'Image 150     /     À droite du verre, le lichen ocre suit un pan taillé à 51°. La face inférieure, à 84°, reçoit le même matériau.', 'It',10,vert)
c.showPage()

if '--epreuve' in sys.argv:
    c.save();sys.exit(0)
b=ouvrir('bilan')
assert b['elevation']==e and b['geometrie']==g
movie=ouvrir('film')
assert movie['images_verifiees']==240
tit(6,'Contrôles','Ce que vérifie la passe 4K')
vue('Vue-03',36,108,357,200.81)
label(36,333,'La lumière dans la verrière','Serif',18)
v=b['plans'][2]['verre']
prose(36,356,'Dans une bande de verre de 50 × 240 pixels, la plus forte variation de luminosité moyenne entre deux images vaut '+num(v['difference_max'])+' sur 255, entre les images '+str(v['image']-1)+' et '+str(v['image'])+'. La variation médiane vaut '+num(v['difference_mediane'])+'. La mesure se fait sur les PNG avant compression.',343,10.5,15)
prose(36,446,'Le reflet et la parallaxe font partie du mouvement. Un détail très fin peut scintiller localement sans modifier la moyenne de la bande.',347,10.5,15)
label(36,531,'UHD    /    3 840 × 2 160    /    24 I/S    /    10 S    /    SANS SON','Demi',8.7,vert)
x=423
label(x,120,'Géométrie et matière','Serif',18.5)
prose(x,144,'Les 40 pinacles rencontrent leurs 11 supports. Sur E03 et son appui, les surfaces sont fermées et l’échelle de la texture reste voisine de 1 m par motif. Les sommets de 83 maillages contrôlés sont inchangés.',370,10.6,15)
prose(x,225,'Neuf autres arcs-boutants ont des bords ouverts déjà présents en V36. Les différences de profondeur près de ces contours restent à examiner avant un vol au ras des revers. E03 repose sur l’escalier de Dentelle, distinct de ces pièces.',370,10.6,15)
filet(x,301,W-36,301)
label(x,330,'Lecture du film','Serif',18.5)
prose(x,352,'Les 240 images ont été comparées aux huit segments décodés. Les quatre plans conservent les trajectoires prévues, le ciel et l’exposition de contrôle. Le seul changement de lumière intervient dans les photographies de diagnostic.',370,10.6,15)
label(x,445,'Pour prolonger le contrôle','Demi',10,vert)
prose(x,466,'Ouvrir Comparer.html dans le dossier extrait pour faire glisser la séparation sur les images originales. Les mesures et les réglages de caméra sont joints au dossier Blender.',372,10,14)
label(x,531,'V37    /    BLENDER 4.5.17 LTS    /    CYCLES OPTIX','Demi',8.7,vert)
c.showPage()
c.save()
