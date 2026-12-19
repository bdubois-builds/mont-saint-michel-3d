"""Carnet de restitution en planches horizontales. Lancer à la racine de l’atelier."""
import csv, json, sys
from pathlib import Path
from reportlab.pdfgen import canvas
from reportlab.lib.colors import HexColor
from reportlab.pdfbase import pdfmetrics as fonts
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.lib.utils import simpleSplit
from PIL import Image
import numpy as np
from vues import vues

W,H=960,612
fontsdir=Path('/usr/share/fonts/truetype/dejavu')
for nom,s in [('texte','Sans'),('fort','Sans-Bold'),('titre','Serif'),('ital','Serif-Italic')]:
    fonts.registerFont(TTFont(nom,str(fontsdir/('DejaVu'+s+'.ttf'))))
c=canvas.Canvas('Mont-V51.pdf',pagesize=(W,H),pageCompression=1)
c.setTitle('Le versant sud de l’abbatiale  /  Mont-Saint-Michel  —  V51')
c.setAuthor('Mont-Saint-Michel 3D')
c.setSubject('Du Saut-Gaultier aux anciennes infirmeries')
data=json.load(open('Mesures/ecarts.json'))
fig=Path('Images')
vert='#173D35';pin='#246153';oranger='#984122';blanc='#FFFFFF';papier='#F8F6EF';regle='#C2C9BA';gris='#455955';pale='#E4EBE2'
def col(s):return HexColor(s)
def texte(x,y,s,f='texte',z=12,couleur=vert,align='left',maxi=None):
    w=fonts.stringWidth(s,f,z)
    if maxi:assert w<maxi+.1,(s,w,maxi)
    c.setFillColor(col(couleur));c.setFont(f,z)
    if align=='right':x-=w
    assert x>0 and x+w<=W and 0<y<H,(s,x,y,w)
    c.drawString(x,H-y,s)
def para(x,y,s,width=388,z=12,h=19,f='texte',couleur=gris):
    for l in simpleSplit(s,f,z,width):
        texte(x,y,l,f,z,couleur,maxi=width);y+=h
    return y
def box(x,y,w,h,fill):
    c.setFillColor(col(fill));c.rect(x,H-y-h,w,h,fill=1,stroke=0)
def line(x,y,X,Y,color=regle,k=.8):
    c.setStrokeColor(col(color));c.setLineWidth(k);c.line(x,H-y,X,H-Y)
def point(x,y,r,fill):
    c.setFillColor(col(fill));c.circle(x,H-y,r,fill=1,stroke=0)
def photo(version,cle,x,y,l,h):
    path=fig/(version+'-'+cle+'.jpg')
    if version=='V51' and (fig/('Grand-'+cle+'.jpg')).is_file():path=fig/('Grand-'+cle+'.jpg')
    assert path.is_file(),path
    with Image.open(path) as im:a,b=im.size
    assert abs(l/h-a/b)<.012,(cle,l,h)
    c.drawImage(str(path),x,H-y-h,l,h)
def page(i,theme,titre,soustitre=''):
    c.bookmarkPage('p'+str(i));c.addOutlineEntry(titre,'p'+str(i),0)
    box(0,0,W,H,papier)
    texte(38,32,'MONT-SAINT-MICHEL     /     RESTITUTION  3D','fort',9,pin)
    texte(922,32,'V51     /     '+theme.upper(),'fort',9,oranger,'right')
    line(38,44,922,44)
    texte(37,91,titre,'titre',31,maxi=885)
    if soustitre:texte(39,118,soustitre,'texte',12,gris,maxi=881)
    line(38,573,922,573)
    texte(38,592,'ATELIER DU RELIEF      •      MONT-SAINT-MICHEL      /      ÉTUDE EN COURS','fort',8,gris)
    texte(922,592,'%02d   /   15'%i,'fort',9,vert,'right')
def label(x,y,s):texte(x,y,s.upper(),'fort',9,oranger)
def fin():c.showPage()
def mesure(x,y,v,t,l=250):
    texte(x,y,v,'titre',26,pin,maxi=l)
    texte(x,y+21,t,'texte',10.5,gris,maxi=l)

from collections import Counter
def lire(n):return json.load(open('Mesures/'+n+'.json'))
def fr(n,k=2):return f'{n:.{k}f}'.replace('.',',')
def nb(v):return f'{v:,}'.replace(',',' ')
def cm(v):return fr(100*v,1)+' cm'
faces=lire('construction')['objets_ajoutes']
controle=lire('controle')

def vignette(i,cle,titre,chapeau,a,b,label1='Avant   /   V50',label2='Après   /   V51',second=None):
    page(i,'Lecture comparée',titre,chapeau)
    label(38,155,label1);label(492,155,label2)
    photo('V51' if second else 'V50',cle,38,167,430,258)
    photo('V51',second or cle,492,167,430,258)
    line(38,449,468,449);line(492,449,922,449)
    assert para(38,478,a,420,12.3,19)<573
    assert para(492,478,b,420,12.3,19)<573
    fin()
sondes=lire('parcours');paires=lire('photos')
reprises=lire('construction')['reprises']
tests=sum(v['rayons']for v in sondes.values())
bons=sum(v['libres_ou_vitrail']for v in sondes.values())
assert tests==450
pieces=sum(o[3]for o in faces)
ardoises=sum(o[3]for o in faces if any(n in o[0]for n in ('Pureau','Ardoises')))
# 01 — ouverture
c.bookmarkPage('p1');c.addOutlineEntry('Le versant sud','p1',0)
box(0,0,W,H,papier);photo('V51','Oratoire',0,-42,W,576)
box(0,449,W,163,vert)
texte(37,484,'MONT-SAINT-MICHEL     /     RESTITUTION ARCHITECTURALE      +      51','fort',10,'#E1C59D')
texte(36,546,'Le versant sud','titre',46,blanc)
texte(39,580,'L’oratoire du Grand Degré, les baies de l’abbatiale et les anciennes infirmeries','texte',13,'#E5E9DD')
texte(922,542,'V50  /  V51','fort',13,'#E1C59D','right')
texte(922,578,'ÉTUDE EN COURS','fort',9.5,blanc,'right')
fin()
# 02
page(2,'Repérage','Trois points de repère','Depuis la baie, suivre le toit cintré à gauche, les deux files de baies, puis la tourelle au pied du transept.')
photo('V51','Baie',38,151,645,387)
label(710,164,'01   /   À l’ouest')
para(710,190,'Le toit bombé des anciennes infirmeries s’achève sur un chéneau. La lucarne et la souche interrompent ses rangs d’ardoises.',207,11.65,17.5)
label(710,310,'02   /   Au centre')
para(710,336,'La pente du toit bas rejoint les quatre fenêtres hautes. Les contreforts marquent le rythme de la nef.',207,11.65,17.5)
label(710,448,'03   /   Au premier plan')
para(710,474,'Les logis cachent une partie du Grand Degré. Il faut gagner la cour pour voir les deux faces de l’oratoire.',207,11.65,17.5)
fin()
# 03
page(3,'Le chantier','Une même échelle pour la pierre et l’ardoise','La vue plongeante permet de comparer les pentes du comble et l’alignement des corniches.')
photo('V51','Panorama',38,148,650,390)
mesure(720,192,nb(pieces),'pièces construites',200)
mesure(720,292,nb(ardoises),'ardoises et éléments de lucarne',200)
mesure(720,392,str(len(faces)),'groupes éditables dans Blender',200)
line(720,447,920,447)
para(720,471,'Les détails sont groupés par ouvrage et par usage. Le verre existant reste en place.',197,11.5,17)
fin()
vignette(4,'Nef','L’épaisseur du mur roman','Les mêmes baies sont vues au soleil rasant, avec la même focale et la même exposition.',
'Sur la V50, le relevé photographique passe devant les verres. Les joints et les contours des fenêtres se confondent avec la surface du mur.',
'Les pierres s’arrêtent au bord des ouvertures. Les claveaux, les tableaux et les appuis prennent chacun la lumière selon leur orientation.')
vignette(5,'Haut','Des appuis jusqu’aux claveaux','Sous les petites arcades de la corniche, observer les jambages et la courbure des vitraux.',
'Le volume du vitrage existait à l’intérieur du bâtiment. Depuis l’extérieur, on distinguait surtout un aplat coloré sur la surface du relevé.',
'Le fond des baies retrouve le vitrage de l’église. Les losanges en plomb suivent son contour. L’appui descend vers le toit pour éloigner le ruissellement du mur.')
vignette(6,'Infirmeries','La courbe des anciennes infirmeries','La lucarne basse et la souche se détachent au-dessus du chéneau. Leur dessin reste interprété.',
'Près de l’égout, plusieurs pans du relevé affleuraient à travers la toiture. Les creux de la façade conservaient la couleur des fenêtres photographiées.',
'La coupe suit quinze intervalles de pente. Les rangs de schiste descendent sur le comble arrondi. Six ouvertures ont reçu des tableaux, des menuiseries et des grilles.')
vignette(7,'Oratoire','La galerie au-dessus du Grand Degré','Le nombre et la forme des baies sont lus sur les photographies de Hermann Junghans et de Jorge Láscar.',
'Deux ouvertures hautes et un petit groupe de baies empiétaient sur la même façade. Sur le retour, la maçonnerie se présentait comme une paroi pleine.',
'Quatre arcades à l’ouest et six au sud encadrent un espace en retrait. La profondeur intérieure et la section des supports restent à confirmer par un relevé accessible.')
vignette(8,'Arcades','Les redents dans l’ombre','Le cadrage bas rend lisibles les retours des arcs et l’appui continu des colonnettes.',
'Les surfaces existantes ont été repérées par ouvrage. Les deux portions à déposer sont masquées sur des copies locales des maillages de la bibliothèque commune.',
'Les fûts portent un petit chapiteau et un tailloir. Les trois lobes et leurs filets sont taillés dans l’épaisseur de la galerie. Le bandeau de pierre se retourne à l’angle.')
vignette(9,'Terrasse','Un seul couronnement à l’angle','Vue plongeante sur le toit de l’oratoire. Le mur du transept ferme le fond de la vue.',
'Des triangles déformés dépassaient du plan de toiture et les couronnements se superposaient. Le relevé aérien renseigne le niveau du toit et les bords.',
'La pente conduit vers un point bas. Les feuilles métalliques et les couvre-joints constituent une hypothèse de mise en œuvre. Les deux rives de pierre se rejoignent en onglet.')
vignette(10,'Verriere','La baie de l’orgue','La verrière du bras sud apparaît à droite de la tourelle d’escalier.',
'La baie de la texture extérieure et le verre du modèle ne coïncidaient pas. Le soubassement de la tour présentait aussi une teinte plus chaude que le fût.',
'La nouvelle embrasure s’aligne sur le verre conservé. Une même matière habille les deux parties du fût. La corniche et les ombres maintiennent une différence de clarté.')
vignette(11,'Nef','Distinguer la matière de l’éclairage','Même état V51 et même point de vue. Seuls l’éclairage et l’exposition varient.',
'Le soleil bas détache chaque ressaut. Les retraits des fenêtres et le dessous des corniches s’assombrissent. La lumière directe réchauffe la pierre.',
'La lumière diffuse réduit le contraste des joints. On peut alors apprécier la variation de couleur des pierres sans que les petites ombres dominent la lecture.',
'Soleil rasant   /   V51','Ciel diffus   /   V51','Diffus')

# 12
v=lire('repere')
page(12,'Photographie','Le regard depuis la cour','La caméra est ajustée sur seize repères du cliché de Hermann Junghans. Le rendu est calculé sans déformer la maquette.')
x0,y0,k=38,145,.603
c.drawImage('Images/Grand-Gaultier.jpg',x0,H-y0-k*675,k*900,k*675)
def marque(x,y,X,Y):
    line(x,y,X,Y,'#211B15',2.5)
    line(x,y,X,Y,blanc,1.)
    for u,w,l in [(x,y,'#FFC453'),(X,Y,'#99EADA')]:
        point(u,w,3.9,'#18322E')
        point(u,w,2.5,l)
for pt in csv.DictReader(open('Mesures/repere.csv')):
    def coord(q):return (x0+k*float(pt['u_'+q]),min(y0+k*675,y0+k*float(pt['v_'+q])))
    marque(*coord('image'),*coord('modele'))
label(611,166,'Position dans l’image')
marque(618,192,641,192)
texte(655,196,'Photo en jaune, modèle en vert','texte',11.3,gris)
mesure(611,248,fr(v['median_px'],1)+' px','écart médian sur une largeur de 900 px',306)
para(611,304,'La perspective et les masques du premier plan compliquent la lecture des appuis. Le plus fort décalage, '+fr(v['max_px'],1)+' px, concerne le pied de l’angle de l’oratoire. Les points hors champ sont ramenés au bord.',307,11.75,17.3)
para(611,418,'Le cadrage d’origine et les paramètres de l’objectif restent inconnus. Le trait indique un écart sur cette vue. Il ne donne pas une distance en mètres.',307,11.75,17.3)
texte(611,529,'Consulter le cliché de référence  ↗','fort',11.25,pin)
c.linkURL(paires[3]['page'],(611,H-535,910,H-511),relative=0,thickness=0)
fin()
# 13
toits=data['toits'];total=sum(v['V51']['n'] for v in toits.values())
page(13,'Mesures','La courbe du comble, point par point',nb(total)+' premiers retours « bâtiment » sur les quatre couvertures. Les distances verticales sont mesurées sur une grille de 5 cm.')
pts=np.array([[float(r[k])for k in ('x_nef','sud','z_ign','z_V50','z_V51')] for r in csv.DictReader(open('Mesures/points.csv')) if r['ouvrage']=='Infirmeries'])
x,d,z,b,a=pts.T;d=d+.0151*(x+35.4)
label(38,162,'Infirmeries    /    Coupe transversale regroupée')
X=lambda v:86+(v-15.50)*79
Y=lambda v:446-(v-85.5)*59
for h in range(86,90):
    line(85,Y(h),382,Y(h))
    texte(72,Y(h)+3,str(h)+' m','texte',9,gris,'right')
for t in (16,17,18,19):
    line(X(t),197,X(t),445,regle,.4)
    texte(X(t)-7,464,str(t),'texte',9,gris)
texte(38,187,'Altitude NGF','texte',9,gris)
texte(386,484,'Distance vers le sud, en mètres','texte',9,gris,'right')
for u,v in zip(d,z):point(X(u),Y(v),.94,'#85958D')
for couleur,z0 in ((oranger,b),(pin,a)):
    pc=None
    for u in np.arange(15.58,19.13,.065):
        m=(d>=u)&(d<u+.065)
        if not np.any(m):continue
        p=(X(float(np.median(d[m]))),Y(float(np.median(z0[m]))))
        if pc:line(*pc,*p,couleur,1.7)
        pc=p
for j,(l,t)in enumerate([('#85958D','IGN'),(oranger,'V50'),(pin,'V51')]):
    u=52+j*116
    if j:line(u,518,u+22,518,l,2)
    else:
        for v in range(3):point(u+v*8,518,1.85,l)
    texte(u+32,521,t,'fort',10,gris)
texte(38,549,'Lignes médianes par bande de 6,5 cm. Échelles distinctes.','texte',10,gris)
label(435,162,'Écarts absolus en cm    /    V50 vers V51')
for x0,t in ((435,'Toiture'),(603,'Points'),(751,'Médiane'),(911,'90ᵉ centile')):
    texte(x0,198,t,'fort',10.5,vert,'left'if x0==435 else 'right')
line(435,211,919,211)
for j,(cle,val) in enumerate(toits.items()):
    yy=236+j*38
    texte(435,yy,cle,'texte',11.7,vert)
    texte(603,yy,nb(val['V51']['n']),'texte',11.2,vert,'right')
    for X0,m in ((751,'mediane_m'),(911,'p90_m')):
        u,v=[val[k][m]*100 for k in ('V50','V51')]
        texte(X0,yy,fr(u,1)+'  →  '+fr(v,1),'fort' if m=='mediane_m' else 'texte',11.5,pin if u>=v else oranger,'right')
    line(435,yy+13,919,yy+13)
para(435,397,'Les écarts médians diminuent sur le comble arrondi et l’oratoire. Sur la nef et le collatéral, le relief des ardoises ajoute respectivement 8 et 6 mm à l’écart médian.',479,12,18)
para(435,477,'Les écarts restent plus forts près des rives. Le 90ᵉ centile couvre neuf points sur dix. Le même nuage a servi au calage et au contrôle. Ce résultat décrit l’ajustement local au relevé.',479,12,18)
fin()
# 13
page(14,'Contrôles','Où reste-t-il du relevé photographique ?','Les couleurs repèrent le matériau issu du relevé. Le gris montre les autres matériaux visibles, toutes versions confondues.')
for xx,ver,f in [(38,'Avant   /   V50','avant'),(492,'Après   /   V51','apres')]:
    label(xx,154,ver)
    c.drawImage(f+'-sud3.jpg',xx,H-168-235.616,430,235.616)
for x0,t,l in [(38,'Abbatiale','#B5461C'),(193,'Tribunes et bâtiments monastiques','#00757B'),(491,'Châtelet et logis','#D89A32'),(697,'Autres ouvrages','#7C6D80')]:
    if x0!=697:
        box(x0,417,9,9,l);texte(x0+15,426,t,'texte',10.5,gris)
line(38,443,922,443)
u,v=map(sum,data['projections_sud'])
para(38,466,'Sur les cinq projections, les pixels du relevé passent de '+nb(u)+' à '+nb(v)+' (−'+fr(100*(1-v/u),1)+' %). Plusieurs vues peuvent compter la même pierre. Les aplats colorés sous les logis indiquent où poursuivre le travail.',422,11.7,17.5)
para(492,466,str(bons)+' rayons sur '+str(tests)+' traversent les ouvertures ou atteignent le verre prévu. La caméra des '+nb(controle['positions'])+' images reste à '+fr(controle['distance_minimale_m'])+' m ou plus des ajouts. Sur les deux visites, en tenant compte des 71 maillages, la distance minimale est de '+fr(lire('extrait')['distance_min_m'])+' m.',425,11.55,17.5)
fin()
# 14
page(15,'Références','Photographies et relevé altimétrique','Les intitulés ouvrent les pages originales et les licences. Le fichier Droits/Midi.md donne les chemins des clichés dans le fonds.')
label(38,158,'Lecture architecturale');label(510,158,'Crédit');label(827,158,'Licence')
line(38,172,922,172)
for j,p in enumerate(paires):
    y=197+j*36
    texte(38,y,p['motif'],'texte',11.35,pin,maxi=462)
    texte(510,y,p['auteur'],'texte',10.9,gris,maxi=303)
    texte(827,y,p['licence'],'fort',10.15,pin,maxi=96)
    for xx,xx2,k in [(38,497,'page'),(827,922,'droits')]:
        c.linkURL(p[k],(xx,H-y-4,xx2,H-y+13),relative=0,thickness=0)
    line(38,y+11,922,y+11)
label(38,455,'© IGN   /   LiDAR HD   /   0367-6847   /   25LHDEE')
para(38,482,'Acquisition du 4 mars 2026, édition du 20 novembre 2026. Lambert-93, altitudes NGF. Extrait redistribué sous Licence Ouverte 2.0. Les photos guident le dessin des formes et des matières.',412,11.7,18)
c.linkURL('https://geoservices.ign.fr/lidarhd',(38,H-462,440,H-441),relative=0,thickness=0)
label(492,455,'Fichiers de consultation')
para(492,482,'Ouvrir Comparer.html après extraction du ZIP. Dans Midi-V51.blend, utiliser les caméras « Le long des baies » et « Autour de l’oratoire ». Le téléchargement du Mont complet est séparé.',425,11.7,18)
fin();c.save()

