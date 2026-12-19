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
vues={q['id']:q for q in lire('vues')}
bilan=lire('verification')
rap=lire('etude')
parcours=bilan['parcours']
traces={r['id']:r['points'] for r in lire('trajets')}
plans={p['id']:p for p in lire('plans')}
base='https://raw.githubusercontent.com/bdubois-builds/mont-saint-michel-3d/main/Films/Archives/V60/'
fond=json.loads(P(__file__).with_name('fond.json').read_text())
fonts={'t':'liberation/LiberationSerif-Regular.ttf','i':'liberation/LiberationSerif-Italic.ttf','s':'open-sans/OpenSans-Regular.ttf','b':'open-sans/OpenSans-Semibold.ttf'}
for k,n in fonts.items():pdfmetrics.registerFont(TTFont(k,'/usr/share/fonts/truetype/'+n))
W,H=1152,798
ink='#152E2A';mid='#3F6057';cream='#F9F7EF';line='#C6CDC2';dark='#102D2B';white='#FFFFFF';red='#9C4729';gold='#F7D29B'
c=Canvas(str(P('Bureau/Essai.pdf') if essai else root/'Carnet.pdf'),pagesize=(W,H),pageCompression=1)
c.setTitle('Mont-Saint-Michel   /   Les seuils du village')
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
    old=k[0]=='R'
    p=(root/'Comparaisons' if old else src)/(k+'.jpg')
    key=(k,round(w/h,4),cadrage)
    if key not in cache:
        im=Image.open(p).convert('RGB')
        a,b=im.size;u,v=cadrage
        l=min(a,b*w/h);d=min(b,a*h/w)
        im=im.crop((round((a-l)*u),round((b-d)*v),round((a-l)*u+l),round((b-d)*v+d)))
        im.thumbnail((2350,1800),Image.Resampling.LANCZOS)
        data=BytesIO();im.save(data,format='JPEG',quality=91,optimize=True,subsampling=0);data.seek(0);cache[key]=ImageReader(data)
    c.drawImage(cache[key],x,H-y-h,w,h)
    lien(x,y,w,h,base+('Comparaisons/' if old else 'Photos/')+k+'.jpg')
def page(chap,titre):
    c.bookmarkPage(chap);c.addOutlineEntry(titre,chap)
    rect(0,0,W,H,cream)
    texte(46,37,'MONT-SAINT-MICHEL     /     LES SEUILS DU VILLAGE',12,'b',mid)
    texte(W-46,37,chap.upper(),12,'b',red,'d')
    ligne(46,54,W-46,54)
    texte(46,117,titre,49,'t',ink,lim=W-95)
def fin():
    ligne(46,743,W-46,743)
    texte(46,769,'ATELIER DE RESTITUTION    /    V60',11,'b',mid)
    texte(W-46,769,str(c.getPageNumber()).zfill(2),13,'b',red,'d')
    c.showPage()
def leg(k,x,y,w):
    texte(x,y,k,12,'b',red)
    texte(x+43,y,vues[k]['titre'],14,'i',ink,lim=w-40)
def carte(x,y,w,h):
    rect(x,y,w,h,'#E8EAE0')
    c.saveState()
    clip=c.beginPath();clip.rect(x,H-y-h,w,h);c.clipPath(clip,stroke=0)
    e=h/175
    def xy(a,b):return (x+w*.5+(a-72)*e,H-y-(46-b)*e)
    for k,col,ep in [('toits','#CCD1C5',.12),('voies','#FFFFFF',1.2),('degres','#F9F9EF',2),('rue','#57746F',2.2)]:
        c.setStrokeColor(HexColor(col));c.setFillColor(HexColor(col));c.setLineWidth(ep)
        for pan in fond[k].split('M')[1:]:
            pts=[tuple(map(float,p.split(',')))for p in re.findall(r'[-0-9.]+,[-0-9.]+',pan)]
            if not pts:continue
            l=c.beginPath();l.moveTo(*xy(*pts[0]))
            for t in pts[1:]:l.lineTo(*xy(*t))
            if k=='toits':l.close()
            c.drawPath(l,stroke=1,fill=int(k=='toits'))
    for k,r in traces.items():
        c.setStrokeColor(HexColor(red));c.setLineWidth(2.3)
        l=c.beginPath();l.moveTo(*xy(*r[0][:2]))
        for t in r[1:]:l.lineTo(*xy(*t[:2]))
        c.drawPath(l)
    for tag,x1,y1 in [('01',34,-109),('02',101,8),('03',89,27),('04',74,-68),('05',94,-58)]:
        a,b=xy(x1,y1)
        c.setFillColor(HexColor(dark));c.circle(a,b,12,fill=1,stroke=0)
        texte(a-6,H-b+4,tag,10,'b',white)
    c.restoreState()
    texte(x+16,y+25,'N',11,'b',ink);ligne(x+20,y+35,x+20,y+60,ink,1.4)
    ligne(x+20,y+35,x+15,y+46,ink,1.4);ligne(x+20,y+35,x+25,y+46,ink,1.4)
    ligne(x+16,y+h-20,x+16+20*e,y+h-20,ink,2);texte(x+16,y+h-29,'20 m',11,'b',ink)
    texte(x+w-12,y+h-14,'© contributeurs OpenStreetMap, ODbL 1.0',10,'s',mid,'d')
    lien(x+w-253,y+h-34,250,30,'https://www.openstreetmap.org/copyright')
rect(0,0,W,H,dark)
img('PO2',0,0,W,522,(.5,.56))
texte(48,576,'MONT-SAINT-MICHEL     /     CARNET DE RESTITUTION     /     V60',14,'b',gold)
texte(44,674,'Les seuils du village',88,'t',white)
texte(48,737,'De la rue aux intérieurs, par les cours et les venelles',26,'i',cream)
texte(1102,737,'19 VUES UHD',13,'b',gold,'d')
c.showPage()
page('Repères','Suivre les passages')
carte(46,146,489,572)
for i,(titre,desc) in enumerate([
 ('La Mère Poulard','Depuis le boulevard de l’Avancée, pousser jusqu’au palier de la salle ou bifurquer vers la cuisine.'),
 ('Saint-Pierre','Franchir les deux volées du parvis et les vantaux rouges, puis longer la nef vers le chœur.'),
 ('Logis Tiphaine','Quitter la Grande Rue pour l’escalier du verger. La porte ouvre sur la chambre et le cabinet.'),
 ('Les arrière-cours','Trois tracés distincts mènent au banc, aux paliers de la cour basse et à la ruelle du Cimetière.'),
 ('Les façades','Retrouver les grilles de la ruelle des Cocus. La deuxième comparaison se situe près de Saint-Pierre.')]):
    y=177+i*103;texte(580,y,str(i+1).zfill(2),14,'b',red)
    texte(625,y,titre,26,'t')
    passage(625,y+25,475,desc,14.5)
texte(579,707,'En rouge, les axes testés. En vert, la Grande Rue.',16,'i',red)
fin()
def planche(chap,titre,codes,note,limite):
    page(chap,titre)
    for i,k in enumerate(codes):
        x=46+539*(i%2);y=144+249*(i//2)
        img(k,x,y,521,213);leg(k,x,y+21+213,521)
    y=passage(46,671,1060,note,15,'s',ink,1.34)
    assert y<717,(y,note)
    texte(46,726,limite,15,'i',mid,lim=1060)
    fin()
planche('01   /   Boulevard de l’Avancée','Une porte dans la devanture',['PO1','PO2','PO3','PO4'],
 'Deux battants ouverts relient la rue au dallage de la salle. La devanture, le seuil et les trois tables épousent la parcelle qui se resserre vers le fond. Le passage se divise devant les cuivres. Une volée mène à un petit palier de service.',
 'Les photos P099 et P104 guident la devanture. La disposition de la salle et le palier restent hypothétiques.')
planche('02   /   Saint-Pierre','Du parvis à la nef',['SP1','SP2','SP3','SP4'],
 'Les bancs et les vantaux d’origine du modèle sont conservés. Au droit de la chapelle, un reste du parement de façade barrait le passage. La découpe reprend l’ouverture du gros œuvre et le dallage rejoint le sanctuaire.',
 'La croix suit les vues du chœur. Le mobilier, les verrières et les veilleuses sont interprétés.')
planche('03   /   Verger','Au bout de l’escalier du logis',['TI1','TI2','TI3','TI4'],
 'Depuis la Grande Rue, la caméra suit le coude de la montée et franchit le perron sous le cintre. Le sol gagne 4,81 m jusqu’au cabinet. La maquette de la chambre a été resserrée pour tenir dans la maison existante.',
 'La parcelle et l’escalier sont repérés sur OpenStreetMap. Le blason, l’armure et la distribution des pièces sont des évocations.')
planche('04   /   Revers des maisons','Des seuils au pied des façades',['CO1','CO2','CO3','CO4'],
 'Le banc et les pots longent la façade de la terrasse. Plus bas, onze marches relient les deux paliers et dégagent le bas de la fenêtre de la maison 008. Dans la ruelle du Cimetière, les plantations laissent libre l’axe de montée.',
 'Les deux cours, la porte de service fermée et les plantations sont proposées à partir des appuis et des photos de venelles.')

page('05   /   Façades','Ruelle des Cocus')
img('R08',46,150,521,293);img('FA1',585,150,521,293)
texte(46,469,'AVANT     /     R08     •     V59',13,'b',mid)
texte(585,469,'APRÈS     /     FA1     •     V60',13,'b',red)
img('FA2',46,499,390,221)
texte(464,529,'Derrière les grilles',31,'t')
y=passage(465,564,630,'Les deux rives avaient le même défaut. À certains endroits, la pierre passait devant le vitrage. Dix baies ont retrouvé des tableaux en profondeur dans les maisons 044 et 061. Le détail à gauche montre la feuillure et le rideau.',16)
passage(465,y+17,629,'Recul du verre mesuré après réouverture du fichier, entre 9,8 et 11,3 cm selon la rive.',16,'i',red)
fin()
page('06   /   Façades','Ruelle de l’Église')
img('R18',46,150,521,293);img('FA3',585,150,521,293)
texte(46,469,'AVANT     /     R18     •     V59',13,'b',mid)
texte(585,469,'APRÈS     /     FA3     •     V60',13,'b',red)
for i,(n,t) in enumerate([('363','baies sondées sur 22 maisons'),('53','baies partiellement masquées'),('0','baie encore masquée au test')]):
    x=46+i*360
    texte(x,563,n,61,'t',red);texte(x,596,t,17,'b')
ligne(46,623,W-46,623)
passage(46,657,W-92,'Les deux comparaisons reprennent les appareils, l’exposition et le ciel de la V59. Sur chaque fond de baie, 247 rayons sondent les 32 derniers millimètres. Le contrôle vise le parement de moellons rapporté, hors auberge. Sur les six maisons reprises, 54 baies ont été dégagées ou approfondies, y compris une baie retravaillée pour sa feuillure.',16)
fin()
etapes={'PO':'Boulevard, salle, palier','PO-C':'Devant la cuisine','SP1':'Rue, parvis, porche','SP2':'Nef et chapelle','TI':'Rue, chambre, cabinet','CO1':'Terrasse de la Poste','CO3':'Paliers de la cour basse','CO4':'Ruelle du Cimetière'}
page('07   /   Vérification','Huit trajectoires dans Blender')
colonnes=[46,117,334,498,599,706,824,953,1104]
for x,t in zip(colonnes,['Code','Parcours','Profil du sol','Distance','Largeur','Z initial','Z final','Appuis','Image']):
    texte(x,166,t,13,'b',mid,'g' if x<498 else 'd')
ligne(46,182,1106,182)
for i,r in enumerate(parcours):
    y=215+i*52;k=r['id']
    texte(46,y,k,15,'b',red)
    texte(117,y,etapes[k],16)
    for x,val in zip(colonnes[3:],[num(r['longueur'])+' m',num(r['largeur']*100,1)+' cm',num(r['depart'])+' m',num(r['arrivee'])+' m',num(r['appuis'],0),plans['Marche '+k]['debut']]):
        texte(x,y,val,15,'b'if x==1104 else 's',red if x==1104 else ink,'d')
    z=lire('route-'+k)['profil']
    bas=min(x[2]for x in z);haut=max(x[2]for x in z)
    courbe=c.beginPath()
    for j,(u,_,v,_)in enumerate(z):
        (courbe.lineTo if j else courbe.moveTo)(334+77*u/z[-1][0],H-y-4+26*(v-bas)/max(.44,haut-bas))
    c.setStrokeColor(HexColor(red));c.setLineWidth(1.25);c.drawPath(courbe)
    ligne(46,y+17,1106,y+17)
passage(46,635,1050,'Dans la chronologie, aller à l’image indiquée pour parcourir le tracé à hauteur de marche. Chaque ligne correspond à une prise continue. Les profils sont ajustés séparément. Les cotes Z sont celles de la maquette.',15.5,'s',ink)
passage(46,692,1051,'Les huit axes totalisent 96,5 m, avec 21 816 appuis testés sur neuf bandes, tous les 4 cm au plus. Aucun obstacle détecté sur les volumes sondés jusqu’à 1,90 m de haut. Ce contrôle par échantillonnage ne vaut pas certification d’accessibilité.',15.5)
fin()
page('08   /   Méthode','Ce que les images permettent de vérifier')
def colonne(x,y,titre,corps):
    texte(x,y,titre,25,'t',red)
    return passage(x,y+33,492,corps,16,'s',ink)
colonne(46,176,'Un seul village','La scène comprend 7 711 objets et huit traversées animées. Les 19 images fixes ont été calculées dans Blender 4.5 LTS avec Cycles, à 3 840 × 2 160 pixels, en échantillonnage adaptatif et jusqu’à 80 échantillons par pixel.')
colonne(46,352,'Portée des contrôles','Les mesures visent le sol, les marches et les obstacles sur les axes retenus. Des rayons verticaux et horizontaux interrogent les maillages évalués. Une branche isolée, un montant mince ou une zone hors tracé peuvent échapper au contrôle.')
colonne(46,531,'Traversées et coupes','Les cheminements des trois édifices partent des rues. Les itinéraires de la cuisine et de la nef sont des prises complémentaires. Les accès privés des cours restent fermés. Les vitrages corrigés ne supposent pas une pièce construite derrière chaque baie.')
colonne(604,176,'Documents du village','P099 et P104 pour l’auberge. P107 à P117 pour le secteur du logis et les objets du musée. P362, P371, P374, P378, P380 et P386 pour l’église. P006, P222 et les vues des venelles et des jardins pour la végétation en pots et la ferronnerie.')
colonne(604,352,'Tracé et échelle','Les repères du village viennent des scènes V58 et V59. Pour le logis, la parcelle 41665649 et l’escalier 50505949 sont identifiés dans OpenStreetMap. Les alignements sont ceux du modèle. Les pièces sont adaptées aux volumes disponibles.')
colonne(604,531,'Consulter les détails','Cliquer sur un rendu pour ouvrir le fichier original sur GitHub. Les réglages, les coordonnées des caméras, les identifiants des baies et les profils de marche sont inclus dans le dossier V60. Les plans sont dérivés des données du projet.')
texte(46,713,'Plan et axes © les contributeurs d’OpenStreetMap, ODbL 1.0. Crédits complets et conditions dans le dossier Droits et le fichier DROITS.md.',13,'i',mid)
lien(46,690,1056,34,'https://www.openstreetmap.org/copyright')
fin()
c.save()

