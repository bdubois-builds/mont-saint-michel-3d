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
base='https://raw.githubusercontent.com/bdubois-builds/mont-saint-michel-3d/main/Films/Archives/V62/'
fond=json.loads(P(__file__).with_name('fond.json').read_text())
fonts={'t':'liberation/LiberationSerif-Regular.ttf','i':'liberation/LiberationSerif-Italic.ttf','s':'open-sans/OpenSans-Regular.ttf','b':'open-sans/OpenSans-Semibold.ttf'}
for k,n in fonts.items():pdfmetrics.registerFont(TTFont(k,'/usr/share/fonts/truetype/'+n))
W,H=1152,798
ink='#152E2A';mid='#3F6057';cream='#F9F7EF';line='#C6CDC2';dark='#102D2B';white='#FFFFFF';red='#9C4729';gold='#F7D29B'
c=Canvas(str(P('Bureau/Essai.pdf') if essai else root/'Carnet.pdf'),pagesize=(W,H),pageCompression=1)
c.setTitle('Mont-Saint-Michel   /   Les chemins et les murets')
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
    texte(46,37,'MONT-SAINT-MICHEL     /     VOIES ET MURETS',12,'b',mid)
    texte(W-46,37,chap.upper(),12,'b',red,'d')
    ligne(46,54,W-46,54)
    texte(46,117,titre,49,'t',ink,lim=W-95)
def fin():
    ligne(46,743,W-46,743)
    texte(46,769,'ATELIER DE RESTITUTION    /    V62',11,'b',mid)
    texte(W-46,769,str(c.getPageNumber()).zfill(2),13,'b',red,'d')
    c.showPage()
an=lire('reseau-avant')['bilan']
lignes=lire('reseau-apres')
ap=lignes['bilan']
lat1=lire('laterales-avant')['bilan']
lat2=lire('laterales-apres')['bilan']
racc=lire('raccords-apres')['bilan']
limites=lire('limites')['limites']
reperes=lire('atlas')['interventions']
def sous(x,y,t):
    texte(x,y,t,12,'b',red)
def stat(x,y,val,leg):
    texte(x,y,str(val),41,'t',ink)
    texte(x,y+26,leg,14,'s',mid)
def carte():
    # Unités métriques identiques sur les deux axes.
    def xy(pt):
        return (52+(pt[0]+143)*2.31,H-144-(111-pt[1])*2.31)
    def trait(seq,col,w,plein=False):
        if len(seq)<2:return
        f=c.beginPath();f.moveTo(*xy(seq[0]))
        for p in seq[1:]:f.lineTo(*xy(p))
        if plein:f.close()
        c.setFillColor(HexColor(col));c.setStrokeColor(HexColor(col));c.setLineWidth(w)
        c.drawPath(f,fill=plein,stroke=not plein)
    rect(46,148,687,555,'#F2EFE3')
    c.saveState()
    cadre=c.beginPath();cadre.rect(46,H-703,687,555);c.clipPath(cadre,0,0)
    for group in lire('relief')['courbes'].values():
        for chain in group:trait(chain,'#DCD8C7',.75)
    for group in fond['toits'].split('Z'):
        t=re.findall(r'(-?[0-9.]+),(-?[0-9.]+)',group)
        trait([(float(x),float(y)) for x,y in t],'#D0CBB8',0,True)
    for group in lire('toitures')['hauteurs'].values():
        for seq in group:trait(seq,'#C3BAA5',.8)
    for r in lignes['voies']:
        trait(r['xyz'],dict(footway='#587B71',steps='#BD744D',service=ink)[r['type']],1.65 if r['type']=='service' else 1.1)
    for n,r in enumerate(reperes[:8],1):
        x,y=xy(r['xyz'])
        a,b=[(21,-16),(20,16),(-21,-18),(-15,-19),(17,17),(22,5),(-18,-20),(15,23)][n-1]
        c.setStrokeColor(HexColor(ink));c.setLineWidth(.75);c.line(x,y,x+a,y+b)
        c.setFillColor(HexColor(ink));c.circle(x,y,2,fill=1,stroke=0)
        c.setLineWidth(1.2);c.setStrokeColor(HexColor(cream))
        c.circle(x+a,y+b,10,fill=1,stroke=1)
        c.setFillColor(HexColor(white));c.setFont('b',11);c.drawCentredString(x+a,y+b-3.9,str(n))
    c.restoreState()
    rect(61,655,154,35,cream)
    ligne(71,680,186.5,680,ink,1.8)
    for x in [71,128.75,186.5]:ligne(x,675,x,683,ink,1)
    texte(70,671,'0',10);texte(185,671,'50 m',10,align='d')
    texte(63,176,'N  /  Nord en haut',11,'b',ink)
page('01   /   V62','Les chemins et les murets du Mont')
img('VR08',46,143,667,548,(.51,.55))
sous(750,163,'DE LA GRÈVE AUX JARDINS')
passage(750,208,335,'La visite suit le sol au fil des marches, des portes et des changements de niveau.',25,'t',ink,1.22)
stat(750,354,ap['voies'],'tronçons contrôlés')
stat(934,354,racc['raccords'],'raccords')
ligne(750,407,1106,407)
stat(750,464,'1 958','joints de couronnement repris')
passage(750,548,346,'Huit points de vue rapprochés permettent de vérifier le travail sur la pierre et le passage libre. Un clic sur une image ouvre le rendu original en 4K.',16)
texte(750,684,'BLENDER 4.5 LTS     /     CYCLES     /     3 840 × 2 160',12,'b',red)
fin()
page('02   /   Repérage','Du chemin de ronde à la terrasse haute')
carte()
sous(764,171,'HUIT COMPARAISONS')
for i,r in enumerate(reperes[:8]):
    y=209+i*36
    texte(765,y,'0'+str(i+1),13,'b',red)
    texte(800,y,r['titre'],14,'s',ink,lim=315)
    c.linkRect('',r['photo'],(762,H-y-6,1102,H-y+16),relative=0,thickness=0)
ligne(764,499,1106,499)
for i,(lab,col) in enumerate([('209 chemins et rues piétonnes','#587B71'),('121 escaliers','#BD744D'),('18 voies de service',ink)]):
    y=530+i*28;ligne(765,y-5,790,y-5,col,2)
    texte(804,y,lab,14,'s',ink)
passage(765,632,322,'Le plan montre les axes du modèle en projection horizontale. L’atlas joint permet de suivre chaque voie et ses raccords.',14)
texte(46,724,'Plan de la maquette   /   Axes adaptés de données © contributeurs OpenStreetMap, ODbL 1.0',11,'s',mid)
lien(46,707,660,23,'https://www.openstreetmap.org/copyright')
fin()
notes=[
('La rive du chemin de ronde','La bande sombre entre les pavés et la courtine était un vide dans le tablier.','Un lit continu porte 42 dalles de schiste. La largeur varie avec le mur et se resserre au-delà du coude.','Le changement de calepinage indique où commence la reprise.'),
('Le palier oriental','Le pavage s’arrêtait avant le jambage, au-dessus de la première marche.','Quinze pierres ferment la rive. Une assise sous le retour du mur reprend le chant au droit des marches.','La volée conserve sa hauteur et son sens de montée.'),
('L’escalier de Gabriel','Une dalle de la promenade recouvrait une moitié de marche sur le côté droit.','La découpe dégage le giron existant. La nouvelle contremarche suit le front du palier et rejoint la joue.','Plus haut, le bord des dalles du moulin a également été raccourci.'),
('Les deux niveaux du Tripot','Deux couronnements se croisaient. Les carrés gris qui dépassaient dans la pelouse appartenaient au terrain.','Les parties communes ont été retaillées. Neuf cellules retrouvent l’herbe voisine. Une petite bande plantée remplit le vide entre les deux soutènements.','Les plantations entre ces murs sont une proposition de restitution.'),
('L’angle de la venelle','Au premier plan, les abouts droits des deux chaperons ne se rejoignaient pas à la pointe du virage.','Une coupe d’onglet et des sommets communs ferment le joint. La texture de chaque pan accompagne sa nouvelle limite.','Les différents niveaux des propriétés voisines restent distincts.'),
('Au pied du calvaire','Quatre pots empiétaient sur le cheminement au pied de la croix.','Les bouquets suivent leurs pots sur le plateau de granite. Le tracé de visite laisse le socle en place.','Les éléments de mobilier déplacés sont identifiés dans le dossier de contrôle.'),
('La montée aux Poulains','Le décroché du parapet laissait apparaître une fente à la jonction des deux bras du mur.','La tête du mur épouse le changement de direction. Les hauteurs des deux pans et la pente de la montée restent lisibles.','La jonction se lit à la lumière rasante sur la face supérieure.'),
('Le portillon du jardin','La grille fermée et le tracé de visite se croisaient. La grille et les ferrures venaient de deux versions différentes.','Les deux vantaux ouvrent de 88° vers la pelouse. Les gonds, les traverses et le verrou reprennent les matériaux de la grille. Le trajet passe entre les piles.','La position ouverte et le détail des vantaux sont proposés pour la visite.')]
for k,(titre,ancien,neuf,contexte) in zip(vues,notes,strict=True):
    page(k,titre)
    for i,(lab,numvue,v) in enumerate([('V61    /    AVANT','avant-'+k,ancien),('V62    /    APRÈS',k,neuf)]):
        x=46+i*538
        sous(x,163,lab)
        img(numvue,x,179,522,293.625)
        passage(x,514,508,v,17,'s',ink,1.4)
    ligne(46,630,1106,630)
    passage(46,666,970,contexte,20,'i',mid)
    texte(46,718,'POINT DE VUE FIXE    /    '+str(vues[k]['mm'])+' MM    /    MÊMES CIEL, SOLEIL ET EXPOSITION',11,'b',mid)
    texte(1106,718,'Ouvrir les originaux en cliquant sur les images',12,'s',red,'d')
    fin()

page('11   /   Mesures','Ce que la visite permet de vérifier')
sous(46,169,'CONTRÔLES SUR LES MAILLAGES BLENDER')
mesures=[
    ('Longueur en plan',num(an['longueur'],2)+' m',num(ap['longueur'],2)+' m'),
    ('Stations espacées de 10 cm au plus',num(an['stations'],0),num(ap['stations'],0)),
    ('Sondages verticaux sur cinq lignes',num(an['sondages'],0),num(ap['sondages'],0)),
    ('Signalements verticaux groupés',an['alertes'],ap['alertes']),
    ('Dont signalements prioritaires',an['prioritaires'],ap['prioritaires']),
    ('Rayons horizontaux avec contact',lat1['rayons_avec_contact'],lat2['rayons_avec_contact']),
    ('Raccords continus sur l’axe',355,racc['etats']['continu'])]
for i,(x,v) in enumerate([(481,'V61'),(605,'V62')]):texte(x,169,v,14,'b',red,'d')
for i,(k,u,v) in enumerate(mesures):
    y=216+i*49
    if not i%2: rect(46,y-27,574,42,'#EBEDE2')
    texte(56,y,k,14)
    texte(481,y,u,15,'s',mid,'d')
    texte(605,y,v,15,'b',ink,'d')
sous(656,169,'LE PASSAGE CENTRAL')
y=passage(656,209,440,'Chaque station est sondée sur l’axe et à 30 cm de chaque côté. Trois traversées horizontales à 50 cm, 1,05 m et 1,65 m complètent la vérification. Un dernier rayon relie deux stations à hauteur de taille.',15)
y=passage(656,y+16,440,'Dans la version V62, '+str(ap['alertes'])+' groupes restent à examiner. Ils correspondent à 29 pentes locales, quatre ressauts et deux contacts hauts isolés. Le fichier reprises.csv donne leurs coordonnées.',15)
sous(656,y+25,'LES BORDS EXTÉRIEURS')
n=sum(t['classe']=='vide'for t in limites)
passage(656,y+59,440,'Deux sondes supplémentaires se placent à 42 % de la largeur théorique de part et d’autre de l’axe. À Gabriel et sur le chemin des Remparts, '+str(n)+' points ne rencontrent pas de sol dans les 56 cm sous l’axe. Plusieurs se situent de l’autre côté d’une paroi ou au-dessus d’une volée basse. Le détail est dans rives.csv.',15)
sous(46,573,'PARCOURS DE VISITE EXISTANTS')
passage(46,608,553,'Les neuf trajets animés disposent d’un contrôle plus fin. Les '+num(sum(v['appuis'] for v in parcours),0)+' points d’appui ont été retrouvés. La scène rouverte depuis un autre emplacement retrouve ses sept bibliothèques.',15)
texte(46,720,'Portée des mesures    /    Les sondages décrivent la maquette. Ils ne certifient ni l’accessibilité du site ni la largeur utile sur toute la voie.',13,'i',mid)
fin()
page('12   /   Ouvrages','Quand deux murs se rencontrent')
img('VR05',46,152,505,280)
img('VR04',569,152,537,280)
sous(46,472,'UN JOINT UNIQUE AU VIRAGE')
sous(569,472,'DEUX NIVEAUX À CONSERVER')
passage(46,511,500,'Sur les murets et les courtines, 1 958 paires de tronçons compatibles partagent désormais leur section de raccord. Parmi les 233 angles repris, 194 laissaient apparaître un jour en plan. Les angles aigus ou proches des voies sont exclus du traitement automatique.',15)
passage(569,511,520,'Quatorze raccords en T ont été retaillés. Dans le jardin sud, deux recouvrements ont été corrigés en préservant les soubassements. Un mur de soutènement et un parapet peuvent rester parallèles lorsqu’ils desservent des niveaux différents.',15)
ligne(46,651,1106,651)
passage(46,686,1044,'Les matériaux, les raccords, la végétation et les ferrures sont des choix de restitution à partir du modèle antérieur. Les hauteurs indiquées sont locales à la scène. Aucun nouveau relevé LiDAR n’a été réalisé pour cette version.',14,'i',mid)
fin()
c.save()

