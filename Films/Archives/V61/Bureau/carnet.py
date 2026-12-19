"""Éditer le carnet hors ligne avec Python, Pillow et ReportLab."""
from pathlib import Path as P
from io import BytesIO
import json, math, sys, re
from PIL import Image
from reportlab.pdfgen.canvas import Canvas
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.lib.colors import HexColor
from reportlab.lib.utils import ImageReader

root=P(sys.argv[1]) if len(sys.argv)>1 else P('.')
essai='--epreuve' in sys.argv
src=P('Essais') if essai else root/'Photos'
def lire(nom):return json.loads((root/'Controle'/(nom+'.json')).read_text())
vues={q['id']:q for q in lire('tirages')}
bilan=lire('verification')
rap=lire('etude')
parcours=bilan['parcours']
traces={r['id']:r['points'] for r in lire('trajets')}
plans={p['id']:p for p in lire('plans')}
base='https://raw.githubusercontent.com/bdubois-builds/mont-saint-michel-3d/main/Films/Archives/V61/'
fond=json.loads(P(__file__).with_name('fond.json').read_text())
fonts={'t':'liberation/LiberationSerif-Regular.ttf','i':'liberation/LiberationSerif-Italic.ttf','s':'open-sans/OpenSans-Regular.ttf','b':'open-sans/OpenSans-Semibold.ttf'}
for k,n in fonts.items():pdfmetrics.registerFont(TTFont(k,'/usr/share/fonts/truetype/'+n))
W,H=1152,798
ink='#152E2A';mid='#3F6057';cream='#F9F7EF';line='#C6CDC2';dark='#102D2B';white='#FFFFFF';red='#9C4729';gold='#F7D29B'
c=Canvas(str(P('Bureau/Essai.pdf') if essai else root/'Carnet.pdf'),pagesize=(W,H),pageCompression=1)
c.setTitle('Mont-Saint-Michel   /   D’une cour à l’autre')
c.setAuthor('Atelier du Mont-Saint-Michel  •  Restitution 3D')
def num(x,k=2):return f'{x:,.{k}f}'.replace(',',' ').replace('.',',')
def texte(x,y,v,size=15,f='s',col=ink,align='g',lim=0):
    v=str(v)
    if lim:assert pdfmetrics.stringWidth(v,f,size)<lim,(v,lim)
    c.setFont(f,size);c.setFillColor(HexColor(col))
    (c.drawRightString if align=='d' else c.drawString)(x,H-y,v)
def rect(x,y,w,h,col):
    c.setFillColor(HexColor(col));c.rect(x,H-y-h,w,h,stroke=0,fill=1)
def ligne(x,y,X,Y,col=line,e=.7):
    c.setStrokeColor(HexColor(col));c.setLineWidth(e);c.line(x,H-y,X,H-Y)
def lien(x,y,w,h,url):c.linkURL(url,(x,H-y-h,x+w,H-y),relative=0,thickness=0)
def passage(x,y,w,v,taille=16,f='s',col=mid,inter=1.48):
    morceaux=[];t=''
    for mot in v.split():
        a=(t+' '+mot).strip()
        if t and pdfmetrics.stringWidth(a,f,taille)>w:morceaux.append(t);t=mot
        else:t=a
    morceaux.append(t)
    for mot in morceaux:
        texte(x,y,mot,taille,f,col);y+=taille*inter
    return y
cache={}
def img(k,x,y,w,h,cadrage=(.5,.5)):
    old=k.startswith('avant-')
    k=k.removeprefix('avant-')
    p=(root/'Comparaisons' if old else src)/(k+'.jpg')
    key=(old,k,round(w/h,4),cadrage)
    if key not in cache:
        im=Image.open(p).convert('RGB')
        a,b=im.size;u,v=cadrage
        l=min(a,b*w/h);d=min(b,a*h/w)
        im=im.crop((round((a-l)*u),round((b-d)*v),round((a-l)*u+l),round((b-d)*v+d)))
        im.thumbnail((min(2150,round(w*1.9)),1550),Image.Resampling.LANCZOS)
        data=BytesIO();im.save(data,format='JPEG',quality=89,optimize=True,subsampling=0);data.seek(0);cache[key]=ImageReader(data)
    c.drawImage(cache[key],x,H-y-h,w,h)
    lien(x,y,w,h,base+('Comparaisons/' if old else 'Photos/')+k+'.jpg')
def page(chap,titre):
    c.bookmarkPage(chap);c.addOutlineEntry(titre,chap)
    rect(0,0,W,H,cream)
    texte(46,37,'MONT-SAINT-MICHEL     /     LES VENELLES ET LES MAISONS',12,'b',mid)
    texte(W-46,37,chap.upper(),12,'b',red,'d')
    ligne(46,54,W-46,54)
    texte(46,117,titre,49,'t',ink,lim=W-95)
def fin():
    ligne(46,743,W-46,743)
    texte(46,769,'ATELIER DE RESTITUTION    /    V61',11,'b',mid)
    texte(W-46,769,str(c.getPageNumber()).zfill(2),13,'b',red,'d')
    c.showPage()
def leg(k,x,y,w):
    texte(x,y,k,12,'b',red)
    texte(x+43,y,vues[k]['titre'],14,'i',ink,lim=w-41)

# Le plan suit le même repère métrique que les maisons et les caméras.
def plan():
    x,y,w,h=46,157,652,545
    e=21.7
    def xy(p):return (x+w*.5+(p[0]-73)*e,H-y-h*.5+(p[1]+69.5)*e)
    def chemin(points,col,ep,plein=False):
        l=c.beginPath();l.moveTo(*xy(points[0]))
        for p in points[1:]:l.lineTo(*xy(p))
        if plein:l.close()
        c.setStrokeColor(HexColor(col));c.setFillColor(HexColor(col));c.setLineWidth(ep)
        c.drawPath(l,stroke=1,fill=int(plein))
    rect(x,y,w,h,'#E8EAE0')
    c.saveState()
    clip=c.beginPath();clip.rect(x,H-y-h,w,h);c.clipPath(clip,stroke=0)
    for k,col,ep in [('toits','#CDD2C7',.15),('voies','#FFFDF3',4),('degres','#FFFDF3',5),('rue','#819E92',4)]:
        for pan in fond[k].split('M')[1:]:
            pts=[tuple(map(float,p.split(',')))for p in re.findall(r'[-0-9.]+,[-0-9.]+',pan)]
            if not pts or max(t[0] for t in pts)<56 or min(t[1] for t in pts)>-55:continue
            chemin(pts,col,ep,k=='toits')
    for zone in ('office','maison'):chemin(rap[zone]['details']['contour'],'#F0C78E',1,True)
    for k,col in [('CO4','#58766A'),('CO1','#206764'),('CO5',red),('CO3',red)]:
        chemin(traces[k],cream,6)
        chemin(traces[k],col,3.3)
        for p in (traces[k][0],traces[k][-1]):
            c.setFillColor(HexColor(col));c.setStrokeColor(HexColor(cream));c.setLineWidth(1.8)
            c.circle(*xy(p),5.1,stroke=1,fill=1)
    for zone,label,dx,dy in [('portillon','Portillon',18,10),('maison','057',-51,39),('office','041',-26,35)]:
        a,b=xy(rap[zone]['details']['seuil'])
        wi=pdfmetrics.stringWidth(label,'b',13)+18
        rect(a+dx,H-b+dy-16,wi,23,dark)
        texte(a+dx+9,H-b+dy,label,13,'b',white)
    c.restoreState()
    rect(59,169,33,76,cream);texte(70,190,'N',13,'b')
    ligne(75,201,75,233,ink,1.4);ligne(75,201,69,211,ink,1.4);ligne(75,201,81,211,ink,1.4)
    rect(59,646,145,43,cream);ligne(75,677,75+e*5,677,dark,2)
    texte(75,669,'5 m',12,'b')
    texte(46,723,'Toits et voies du modèle  •  © contributeurs OpenStreetMap, ODbL 1.0',11,'s',mid)
    lien(44,705,465,24,'https://www.openstreetmap.org/copyright')


# Couverture
rect(0,0,W,H,dark)
img('MH2',0,0,W,545,(.54,.44))
texte(49,591,'MONT-SAINT-MICHEL     /     CARNET DE RESTITUTION     /     V61',14,'b',gold)
texte(45,679,'D’une cour à l’autre',83,'t',white)
texte(48,737,'Deux maisons du village, du seuil à la pièce habitée',26,'i',cream)
c.showPage()
page('01   /   Implantation','Un portillon sur la ruelle, un cellier en contrebas')
plan()
def bloc(y,ident,titre,corps):
    x=727
    texte(x,y,ident,12,'b',red)
    texte(x,y+35,titre,29,'t',ink,lim=383)
    assert passage(x,y+65,366,corps,15.4)<y+202
bloc(174,'01    /    COUR HAUTE','La maison 057','Le portillon débouche sur la terrasse au-dessus de l’escalier de la Poste. En suivant la façade jusqu’à la porte cintrée, on entre dans le séjour. Le tracé ocre rejoint ici le chemin vert de la cour.')
bloc(381,'02    /    COUR BASSE','La maison 041','Plus bas, un escalier de onze marches dessert un second seuil. Sous la pente du toit, le cellier occupe un peu moins de douze mètres carrés. Les deux maisons ont des entrées indépendantes.')
bloc(568,'LECTURE DU PLAN','Hypothèses et repères','Les plages dorées situent les deux intérieurs. Les contours suivent les volumes du modèle. Les usages et le nouveau passage privé restent des propositions.')
fin()
def scene(chap,titre,k,accroche,commentaire):
    page(chap,titre)
    img(k,46,149,780,438.75)
    leg(k,46,616,780)
    nom='Photos/'+k+'.json'
    q=json.loads((root/nom).read_text()) if (root/nom).exists() else vues[k]
    texte(852,181,'POINT DE VUE    /    '+k,12,'b',red)
    texte(852,232,accroche,25,'i',ink,lim=260)
    assert passage(852,269,247,commentaire,15.2)<555
    ligne(852,564,1100,564)
    texte(852,591,'Focale de '+num(q['mm'],1)+' mm',14,'b',mid)
    texte(852,615,'Capteur virtuel de 36 mm',13,'s',mid)
    texte(47,709,'Cliquer sur la photographie pour ouvrir le rendu 4K.',16,'i',mid)
    fin()
scene('02   /   Rue','L’entrée de la cour haute','CO5','Deux degrés de pierre','La dalle amont épouse le biais des pavés. Le vantail, ouvert vers la terrasse, vient longer le garde-corps. Ses gonds restent en dehors de la ligne de marche. Le portillon et la forme des volutes sont une proposition de restitution.')
def diptyque(chap,titre,paires):
    page(chap,titre)
    for j,(k,a,txt) in enumerate(paires):
        x=46+542*j
        img(k,x,153,518,291.375)
        leg(k,x,472,518)
        texte(x,534,a,29,'t',lim=515)
        assert passage(x,573,499,txt,16)<719
    fin()
diptyque('03   /   Maison 057','La terrasse vue dans les deux sens',[
 ('MH1','Entrer sous le cintre','Le dormant suit les pierres du cintre. Le battant en bois conservé pivote à l’intérieur. Au fond, le regard arrive sur le manteau de cheminée, ses pichets et son miroir.'),
 ('MH3','Retrouver le jour','Les tomettes s’arrêtent au seuil. Le banc, les patères et le vantail ouvert laissent le passage libre vers le pavage extérieur. Deux fenêtres donnent également sur cette terrasse.')])
scene('04   /   Maison 057','Le séjour aux tomettes','MH2','Le long de la table','Dans le volume disponible de 36,5 m², les poutres portent au-dessus du foyer et de la table. On distingue le vaisselier, les chenets et la crémaillère en fer. Le jour de la terrasse se mêle à la lumière chaude des suspensions.')
diptyque('05   /   Maison 041','Passer sous le toit de la cour basse',[
 ('OF1','Au dernier palier','Le battant vert réemploie celui de la cour basse. Le rayonnage commence après le débattement de la porte. Le linteau et le soupirail rappellent la hauteur limitée sous la pente.'),
 ('OF3','Face à la porte','La charpente suit la pente déjà présente en V60. Le fond sombre au-delà du seuil est le mur de la cour. La vue CO3 montre cet accès en sens inverse.')])
scene('06   /   Maison 041','La réserve de cidre','OF2','À l’abri de la pente','Le fût repose sur un bâti de bois face à l’entrée. La tireuse, les cercles de fer, les rangées de bols et la corbeille tressée se lisent à hauteur d’œil. L’emplacement des objets et la fonction de cette pièce sont imaginés.')


def comparer(n,titre,paire):
    chap=f'{n:02}   /   Comparaison'
    c.bookmarkPage(chap);c.addOutlineEntry(titre,chap)
    rect(0,0,W,H,cream)
    texte(46,47,titre,35,'t',ink)
    texte(1107,45,'V60   /   V61       •       MÊME POINT DE VUE',12,'b',mid,'d')
    ligne(46,65,W-46,65)
    for j,(k,legende) in enumerate(paire):
        y=83+331*j
        for ancien,x in [(True,46),(False,590)]:
            img(('avant-' if ancien else '')+k,x,y,516,290.25)
            rect(x,y,64,25,dark if ancien else red)
            texte(x+17,y+17,'V60' if ancien else 'V61',11,'b',cream)
        texte(46,y+315,k,13,'b',red)
        texte(97,y+315,legende,15,'s',ink,lim=1008)
    fin()
comparer(7,'Les ouvertures sur la terrasse',[
 ('CO1','La lumière franchit les deux fenêtres. Au bout du dallage, la rampe rejoint le nouveau passage.'),
 ('CO2','Le cintre et ses joints restent en place. Le vantail en bois s’ouvre vers le séjour.')])
comparer(8,'Les deux escaliers',[
 ('CO3','Au dernier palier de la cour basse, le soupirail surmonte désormais un accès praticable.'),
 ('CO4','La reprise de deux sections de parapet supprime les parements superposés. Les appuis suivent la montée.')])
comparer(9,'Autour de Saint-Pierre',[
 ('SP1','Le socle du bronze est chanfreiné. Le porte-affiches et le petit panonceau prennent place au pied du porche.'),
 ('FA3','Les fougères suivent le talus. Au fond, les pierres du glacis soulignent la base des lancettes.')])
comparer(10,'Sur le palier du logis Tiphaine',[
 ('TI1','Les pièces articulées de l’armure, la bannière et les écus reprennent les silhouettes du fonds photographique.'),
 ('TI2','Le second écu se lit à droite de la porte. La vue sur le lit à baldaquin est conservée.')])
page('11   /   Coupes du modèle','Les traces de marche entre les meubles')
coupes=lire('coupes')
assert coupes['scene']==bilan['scene']
def section_piece(n,x,w,nom):
    reg=coupes[n]
    (g,y0),(d,_),(_,y1),_=reg['contour']
    h=y1-y0
    s=74.
    centre=x+w/2
    def xy(u,v):return (centre+(u-(g+d)*.5)*s, H-564+v*s)
    def trait(ax,ay,bx,by,ep,col):
        c.setStrokeColor(HexColor(col));c.setLineWidth(ep)
        c.line(*xy(ax,ay),*xy(bx,by))
    texte(x,165,n+'    /    '+nom.upper(),14,'b',red)
    texte(x+w-2,165,num(d-g)+' × '+num(h)+' m',15,'s',ink,'d')
    rect(x,184,w,420,'#F0EDE2')
    a,b=xy(g,y1);rect(a,H-b,(d-g)*s,h*s,'#FFFCF2')
    c.saveState()
    clip=c.beginPath();clip.rect(x,H-604,w,420);c.clipPath(clip,stroke=0)
    for k,levels in reg['pieces'].items():
        mur=('Maison' in k or 'charpente' in k or 'Seuil' in k or k.startswith('V60'))
        for z,traits in levels.items():
            if mur and z!='1.21':continue
            if not mur and z=='1.21' and 'Baies' not in k:continue
            col=dark if mur else ('#6F715E' if z in ('0.436','0.938') else '#936133')
            path=c.beginPath()
            for u,v,m,l in traits:
                path.moveTo(*xy(u,v));path.lineTo(*xy(m,l))
            c.setStrokeColor(HexColor(col));c.setLineWidth(1.7 if mur else .67)
            c.drawPath(path)
    chemin=reg['axe']
    for eps,coul in [(4.2,'#FFFBEC'),(2.35,red)]:
        path=c.beginPath();path.moveTo(*xy(*chemin[0]))
        for p in chemin[1:]:path.lineTo(*xy(*p))
        c.setStrokeColor(HexColor(coul));c.setLineWidth(eps);c.drawPath(path)
    for p in [chemin[-1],(0,0)]:
        c.setFillColor(HexColor(red));c.setStrokeColor(HexColor(white));c.setLineWidth(1.4)
        c.circle(*xy(*p),4.8,fill=1,stroke=1)
    c.restoreState()
    texte(x,633,'Seuil et parcours '+reg['id'],12,'b',mid)
    ligne(x+w-s-8,630,x+w-8,630,ink,1.6)
    for X1 in [x+w-s-8,x+w-8]:ligne(X1,626,X1,633,ink,1)
    texte(x+w-s-39,633,'1 m',12,'b',ink)
section_piece('057',46,723,'Séjour')
section_piece('041',790,316,'Cellier')
passage(46,679,1050,'Les deux pièces sont à la même échelle, avec les entrées vers le bas du dessin. Les traits foncés indiquent les parois coupées à 1,21 m du sol. Les contours fins superposent des coupes de mobilier à 44, 76 et 94 cm. Le tracé ocre suit le centre de la marche.',15.4)
fin()
page('12   /   Contrôles','Neuf parcours à hauteur d’œil')
titres={'CO1':'Terrasse et séjour','CO3':'Cour et cellier','CO4':'Ruelle du Cimetière','CO5':'Ruelle et séjour',
'PO':'Auberge','PO-C':'Cuisine','SP1':'Porche et nef','SP2':'Saint-Pierre','TI':'Logis Tiphaine'}
colonnes=[(47,'CODE'),(130,'TRAJET'),(490,'LONGUEUR'),(649,'LARGEUR'),(787,'APPUIS'),(952,'DÉNIVELÉ'),(1104,'IMAGES BLENDER')]
for x,label in colonnes:texte(x,170,label,11,'b',mid,'d' if x>134 else 'g')
for j,r in enumerate(sorted(parcours,key=lambda r:r['id'])):
    k=r['id'];p=plans['Marche '+k];y=206+37*j
    ligne(46,y-24,1106,y-24)
    if k in ('CO1','CO3','CO5'):rect(46,y-23,1060,36,'#EEE4D3')
    vals=[k,titres[k],num(r['longueur'])+' m',num(100*r['largeur'],0)+' cm',num(r['appuis'],0),
          ('+' if r['arrivee']>=r['depart'] else '')+num(r['arrivee']-r['depart'])+' m',str(p['debut'])+' – '+str(p['fin'])]
    for (x,_),v in zip(colonnes,vals):texte(x+(3 if x==47 else 0),y,v,14,'s' if x>47 else 'b',ink if x>47 else red,'d' if x>134 else 'g')
ligne(46,516,1106,516)
texte(46,568,'Le passage',27,'t')
texte(593,568,'La caméra',27,'t')
assert passage(46,603,480,'Les neuf tracés totalisent '+num(sum(r['longueur'] for r in parcours))+' m, tronçons communs compris. Le test sonde le sol tous les 4 cm au maximum sur neuf lignes par trajet, avec 1,90 m de hauteur libre. Les marches et les différents niveaux restent présents.',15)<726
assert passage(593,603,504,'La caméra du parcours CO5 commence à l’image 3 685. Elle rejoint la porte de la maison 057 puis entre dans le séjour sans coupe. Le test des trajectoires porte sur les maillages visibles dans le modèle. Il ne certifie pas les accès du site réel.',15)<727
fin()
page('13   /   Sources','Ce qui est observé et ce qui est proposé')
def section(x,y,nom,texte1):
    texte(x,y,nom,27,'t',ink)
    return passage(x,y+34,494,texte1,15.2)
section(46,179,'Ouvrir la maquette','Le fichier Venelles.blend se superpose par liens aux six bibliothèques du projet. Les points de vue et les parcours se retrouvent dans la chronologie. Les archives V60 et antérieures restent inchangées.')
section(46,373,'Les limites de la restitution','Les seuils et les cotes sont ceux du modèle. Le portillon, la distribution, les meubles et les luminaires des deux maisons sont des hypothèses. Aucun relevé intérieur privé ni nouveau calage LiDAR ne vient les confirmer.')
section(46,572,'Comparaison des images','Les huit paires gardent le même cadrage, le même soleil, le même ciel et la même exposition. Les autres vues sont nouvelles. Les images de ce carnet ouvrent les fichiers 3 840 × 2 160 en ligne.')
texte(600,179,'Les documents de terrain',27,'t')
passage(600,213,496,'Les identifiants renvoient au catalogue du village. Les détails de la porte, de l’armure et des baies s’appuient sur les photographies ci-dessous. Les petits motifs et les affiches sont interprétés.',15.2)
sources={x['id']:x for x in lire('sources')}
for j,k in enumerate(('P107','P108','P111','P316','P320','P321','P330')):
    q=sources[k];y=332+36*j
    ligne(598,y-23,1100,y-23)
    texte(600,y,k,13,'b',red);texte(666,y,q['auteur'],14,'s',ink,lim=279)
    texte(1100,y,q['licence'],13,'s',mid,'d')
    lien(598,y-21,502,32,q['source'])
ligne(598,562,1100,562)
texte(600,612,'Retrouver le dossier',24,'i',ink)
for j,(q,u) in enumerate([('Visite interactive','Visite.html'),('Sources','Controle/sources.json'),('Droits','DROITS.md')]):
    x=600+[0,211,365][j]
    texte(x,656,q,15,'b',red);lien(x,631,125,39,base+u)
texte(600,704,'Ciels HDRI de Poly Haven, CC0. Rendus Blender Cycles.',13,'s',mid)
fin()
c.save()
