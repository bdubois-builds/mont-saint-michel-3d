"""Composer le carnet A3 et son tiré à part de plans, avec coupes métriques."""
from pathlib import Path
import csv,json,math,os
from reportlab.pdfgen.canvas import Canvas
from reportlab.lib.colors import HexColor as C
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.pdfbase.pdfmetrics import registerFont,stringWidth
from reportlab.lib.utils import simpleSplit
from reportlab.lib.pagesizes import A3, landscape
from reportlab.lib.units import mm
from PIL import Image
from io import BytesIO
import fitz
r=Path(__file__).resolve().parents[1];w,h=landscape(A3)
data=json.loads((r/'Sections.json').read_text())
with (r/'Trajectoire.csv').open(encoding='utf-8-sig') as f:route=[(float(i['X']),float(i['Y'])) for i in csv.DictReader(f)]
creme='#f7f5ee';ink='#193830';warm='#a24e28';grey='#52675f';fin='#d5d7c9';clair='#ebeade';blanc='#ffffff'
fonts=Path(os.environ.get('NOTO','/usr/share/fonts/truetype/noto'))
for n,x in [('s','Sans-Regular'),('b','Sans-Bold'),('r','Serif-Regular'),('i','Serif-Italic')]:registerFont(TTFont(n,str(fonts/('Noto'+x+'.ttf'))))
def t(x,y,s,k=14,f='s',c=ink,align='left'):
    if align=='right':x-=stringWidth(s,f,k)
    if align=='center':x-=stringWidth(s,f,k)/2
    assert x>=0 and x+stringWidth(s,f,k)<=w,(x,y,s)
    pdf.setFillColor(C(c));pdf.setFont(f,k);pdf.drawString(x,h-y,s)
def block(x,y,W,H,c=creme):
    pdf.setFillColor(C(c));pdf.rect(x,h-y-H,W,H,stroke=0,fill=1)
def line(x,y,X,Y,c=fin,k=.95):
    pdf.setLineWidth(k);pdf.setStrokeColor(C(c));pdf.line(x,h-y,X,h-Y)
def par(x,y,W,s,k=14,dy=21,c=grey,end=774):
    for l in simpleSplit(s,'s',k,W):
        assert y<end,(s,y,end)
        t(x,y,l,k,'s',c);y+=dy
    return y
def top(num,cat,titre):
    block(0,0,w,h)
    t(48,41,'MONT-SAINT-MICHEL     /     ÉTUDE  28',11,'b',warm)
    t(w-48,41,cat.upper(),11,'b',grey,'right')
    line(48,57,w-48,57)
    t(48,111,titre,31,'r')
    line(48,787,w-48,787)
    t(48,811,'Notre-Dame des Trente-Cierges     /     Restitution de travail     •     Scènes 00 et 28',10,'s',grey)
    t(w-48,811,str(num).zfill(2),11,'b',warm,'right')
def label(x,y,s):t(x,y,s.upper(),11,'b',warm)
def photo(n,x,y,W):
    H=W*9/16
    pdf.drawImage(str(r/'Rendus'/('TC-'+n+'.jpg')),x,h-y-H,W,H)
    return y+H
def note(x,y,W,titre,texte):
    t(x,y,titre,20,'r')
    return par(x,y+27,W,texte,13,19)
def ech(x,y,k,nb=2):
    for i in range(nb):
        line(x+i*k,y,x+(i+1)*k,y,ink if i%2==0 else warm,4)
    for i in (0,nb):
        line(x+i*k,y-5,x+i*k,y+4,ink,.8)
    t(x+nb*k+9,y+4,str(nb)+' m',11,'b',ink)
def draw(n,x,y,k,fond=None,guide=False,route0=False):
    a,b,c,d=data['axes'][n][3]
    if fond:
        a,b,c,d=-5.8,-6,19.8,5.2
    H=(d-b)*k;W=(c-a)*k
    def pt(i,j):return x+(i-a)*k,y+(d-j)*k
    if fond:
        pdf.drawImage(str(r/'Plans'/(fond+'.jpg')),x,h-y-H,W,H)
        pdf.saveState();pdf.setFillColor(C(creme));pdf.setFillAlpha(.48);pdf.rect(x,h-y-H,W,H,stroke=0,fill=1);pdf.restoreState()
    else:block(x,y,W,H,clair)
    if guide:
        for u in range(math.ceil(a),math.ceil(c)):
            line(*pt(u,b),*pt(u,d),fin,.35)
        for v in range(math.ceil(b),math.ceil(d)):
            line(*pt(a,v),*pt(c,v),fin,.35)
    pdf.saveState()
    q=pdf.beginPath();q.rect(x,h-y-H,W,H);pdf.clipPath(q,stroke=0)
    def trait(lines,z,ep):
        p=pdf.beginPath();pdf.setLineWidth(ep);pdf.setStrokeColor(C(z))
        for arr in lines:
            for j,u in enumerate(arr):
                X,Y=pt(*u)
                if not j:p.moveTo(X,h-Y)
                else:p.lineTo(X,h-Y)
        pdf.drawPath(p)
    for cat,nom,ls in data['sections'][n]:
        v={'00':'#546964','07':warm}.get(cat,ink)
        if fond:v='#912e0a' if cat!='00' else '#34555a'
        trait(ls,v,.83 if fond else (.52 if k>29 else .42))
    if route0:
        trait([route],warm,2.2)
    pdf.restoreState()
    return pt
def point(pt,u,v,s,c=warm):
    x,y=pt(u,v)
    pdf.setFillColor(C(c));pdf.setStrokeColor(C(creme));pdf.setLineWidth(1.4)
    pdf.circle(x,h-y,11,fill=1,stroke=1);t(x,y+3.9,s,11,'b',creme,'center')
def debut():
    top(1,'Du vestibule au sanctuaire','Notre-Dame des Trente-Cierges')
    photo('01',48,137,854)
    x=931
    label(x,160,'Chapelle basse')
    t(x,196,'Du jour à l’ombre',19,'r')
    par(x,229,207,'Le chemin traverse une salle basse, contourne la colonne et se resserre sous un arc. La chapelle s’ouvre ensuite sur deux travées plus hautes. Son abside se décale à droite.',14,21)
    label(x,469,'Restitution en volume')
    par(x,500,207,'Les vues du carnet sont des rendus Cycles. Le montage du mobilier évoque l’état photographié de la chapelle.',13,19)
    line(48,645,w-48,645)
    for j,(s,q) in enumerate([('4 voûtes','sur une colonne dans l’avant-salle'),('19,23 m','de trajectoire dans la scène 28'),('32 secondes','de caméra animée à 24 images/s')]):
        x=48+j*372;t(x,700,s,26,'r');t(x,729,q,13,'s',grey)
    pdf.showPage()
def plan():
    top(2,'Implantation     /     1/75 sur A3','Le parcours dans la maquette')
    k=1000*mm/75
    p=draw('Plan',93,145,k,guide=True,route0=True)
    for i,(a,b) in enumerate([(-3.82,2.05),(.16,.11),(3.96,.989),(8.612,2.59),(10.98,-2.783),(16.41,-2.08)]):point(p,a,b,str(i+1))
    ech(96,592,k,4)
    t(370,596,'Le trait roux suit la caméra. Le quadrillage a un pas de 1 m.',12,'s',grey)
    t(1058,596,'EST   →',12,'b',warm,'right')
    for j,(titre,s) in enumerate([('01   Le vestibule','Le vantail pivote côté promenoir.'),('02   La colonne','Le trajet passe au nord de l’appui.'),('03   Le passage','L’inflexion du couloir est supposée.'),('04   Les jours nord','Deux baies profondément ébrasées.'),('05   Le doubleau','Arc en plein cintre entre les travées.'),('06   Le chevet','Une marche donne accès à l’autel.')]):
        x=53+j%3*371;y=644+68*(j//3)
        t(x,y,titre,15,'b');t(x,y+21,s,12.4,'s',grey)
    t(53,768,'Plan coupé à 1,211 m au-dessus du sol local. La position du mobilier bas figure dans le dessin Sol.dxf. Impression à 100 %.',11,'s',grey)
    pdf.showPage()
def archives():
    top(3,'Contrôle documentaire','Un même emplacement, trois lectures')
    for j,(rep,tit,s) in enumerate([('C16','Corroyer, 1877','Le demi-cercle du chevet et le mur méridional offrent de bons repères. L’appui de la petite salle se lit plus à l’ouest que dans la maquette.'),('G392','Gout, 1910','Le plan après restauration place la salle plus à l’est. Son pli passe près de la communication. Le franchissement de la maquette privilégie le seuil existant du promenoir.')]):
        x=48+j*559
        draw('Plan',x,146,20.85,rep)
        label(x,409,rep+'    /    '+tit)
        par(x,439,526,s,13.5,20,end=544)
    line(48,534,w-48,534)
    draw('Plan',48,555,18.35,'D148')
    label(548,576,'D148    /    Corroyer, 1873')
    par(548,605,577,'Le retour au sud de l’abside se lit sur le plan 28 Fi 148. Seul son départ est évoqué en volume. La liaison avec les autres cryptes reste à documenter.',13.5,19.5)
    par(548,684,577,'Le trait roux est une intersection du modèle. Le gris-vert désigne le vestibule antérieur. Les trois images utilisent le calage global de l’atlas, sans déplacement local pour faire coïncider la colonne.',13.5,19.5)
    pdf.showPage()
def col():
    top(4,'Avant-salle     /     coupes au 1/60 sur A3','Quatre voûtes et une colonne')
    photo('02',48,139,534);photo('07',608,139,534)
    k=1000*mm/60
    draw('Colonne',48,461,k,guide=True);draw('Passage',545,454,k,guide=True)
    label(48,740,'Dans l’axe du fût  •  x = 0,162 m')
    label(545,740,'Dans le passage  •  y = 1,315 m')
    t(48,763,'Les ogives retombent sur la corbeille et les consoles.',12.6,'s',grey)
    t(545,763,'Le passage oblique quitte progressivement le plan de coupe.',12.6,'s',grey)
    ech(1004,737,k)
    pdf.showPage()
def chevet():
    top(5,'Chapelle     /     coupes au 1/65 sur A3','Le profil des voûtes et la baie nord')
    k=1000*mm/65
    draw('Abside',48,145,k,guide=True);draw('Baie',687,145,k,guide=True)
    label(48,495,'Longueur   •   y = −2,084 m')
    label(687,495,'Traversée   •   x = 13,28 m')
    ech(980,493,k)
    photo('04',48,526,425)
    t(501,552,'Du grand arc à l’autel',20,'r')
    par(501,580,614,'La coupe longitudinale suit l’axe de l’abside, à 1,185 m au sud de celui de la nef. La voûte s’abaisse vers le sanctuaire, où un court berceau précède le cul-de-four. L’autel repose sur une marche de 18,7 cm dans la maquette.',13.5,19.5)
    par(501,684,614,'À droite, l’ébrasement du mur nord aboutit à une paroi en retrait qui renvoie la lumière. Le volume entre les deux salles attend encore un relevé pour confirmer les cotes du second jour.',13.5,19.5)
    pdf.showPage()
def duo(n,tit,cat,a,b,c,d,e,f,foot):
    top(n,cat,tit)
    for j,(num,head,txt) in enumerate([(a,b,c),(d,e,f)]):
        x=48+j*559
        photo(num,x,145,534)
        label(x,478,'Vue TC '+num)
        note(x,519,521,head,txt)
    line(48,658,w-48,658)
    t(48,697,'Repère',16,'i',warm)
    par(166,696,951,foot,14.2,21)
    pdf.showPage()
def indices():
    top(8,'Sources et limites','Ce que la maquette permet de vérifier')
    textes=[
    ('Plans de référence','Édouard Corroyer, plan au niveau de la crypte, 1873, Archives de la Manche, 28 Fi 148. Même auteur, Description de l’abbaye, 1877, fig. 16. Paul Gout, Le Mont-Saint-Michel, 1910, planche XXXV du tome II. Voir les trois extraits en page 3.'),
    ('Voûtes et décor','Gout, tome II, p. 479–480 et fig. 311 pour la petite salle, le soupirail et le degré condamné. Tome I, planche VIII pour les peintures. La trace du second soupirail signalé par Gout reste à localiser précisément.'),
    ('Photographies de travail','Photographies Commons des séries 050 à 055 et WCE, dont Ptyx, AlSepPhoenix et Crochet.david. Le registre References.csv contient les notices, les licences déclarées et les liens vers le fonds. Les vues en perspective sont des rendus originaux.'),
    ('Contrôle de circulation','La caméra parcourt 19,23 m. Pour les 768 poses, le test examine le sol et le plafond en cinq points, puis seize directions à quatre hauteurs dans un rayon de 25 cm. Hauteur libre minimale mesurée sur ces axes, 2,285 m. Aucun obstacle détecté sur les mailles avant biseau.'),
    ('Contrôle de présence','Dans la scène 00, les rayons verticaux de l’atlas passent de 0 à 81 impacts sur 81 pour la chapelle et de 6 à 81 pour la petite salle. Un rayon peut rencontrer un mur ou une voûte. Le test repère les vides de la maquette, sans valider les dimensions historiques.'),
    ('Hypothèses à vérifier','La cote du sol à 70,35 m vient du vestibule existant. Les hauteurs, le couloir, le traitement des jours nord, la position de l’ancien escalier, les motifs et le mobilier sont des hypothèses. Priorité à un relevé en coupe entre le promenoir, la petite salle et la chapelle.')]
    for i,(s,q) in enumerate(textes):
        x=48+(i//3)*559;y=164+(i%3)*186
        label(x,y,str(i+1).zfill(2)+'    /    '+s)
        par(x,y+31,518,q,13,18.5,end=y+168)
    line(48,715,w-48,715)
    t(48,744,'Projet Mont-Saint-Michel 3D, bdubois-builds. Contributions originales sous CC BY 4.0 dans la limite des droits détenus.',12,'s',grey)
    t(48,764,'Le dossier contient les six DXF, les cotes du modèle, les comparaisons de plans et les détails des tests. Voir Credits-modele.md.',12,'s',grey)
    pdf.showPage()
def produire():
    global pdf
    dst=r/'Carnet-Trente-Cierges.pdf'
    pdf=Canvas(str(dst),pagesize=(w,h),pageCompression=1)
    pdf.setTitle('Notre-Dame des Trente-Cierges et son avant-salle')
    pdf.setAuthor('Projet Mont-Saint-Michel 3D, bdubois-builds')
    debut();plan();archives();col();chevet()
    duo(6,'Du vestibule à la chapelle','Passage et ancien degré',
        '09','Le vantail réouvert','Dans le vestibule du promenoir, le vantail bascule vers l’ouest sur son gond méridional. Le couloir s’éclaire au-delà de la colonne. Les neuf bibliothèques du projet conservent leurs objets d’origine.',
        '10','Le changement d’axe','Le passage s’infléchit et se resserre vers le seuil occidental de la chapelle. L’arc rampant démarre à deux hauteurs différentes. Une reprise de maçonnerie arrondie évoque le bouchage de l’ancien escalier.',
        'Le passage est utilisable dans les scènes 00 et 28. Les scènes antérieures conservent le vantail fermé. Les volées d’escalier aperçues de côté appartiennent au vestibule du promenoir. Le trajet animé dans cette étude reste au même niveau.')
    duo(7,'Peindre la pierre, laisser filtrer le jour','Décor et lumière',
        '03','Le grand doubleau','Deux filets d’ocre suivent le plein cintre. Les volutes et les traits sombres sont construits sur la douelle. La répartition des pertes de peinture reste une interprétation des photographies.',
        '08','Le réseau de plomb','Le vitrage se limite à l’ouverture cintrée. Les barres horizontales et les plombs minces sont des objets en relief devant le verre clair. Au-delà de la baie, un ciel simulé donne la lumière de fond.',
        'La lumière orientale se mêle aux deux sources indirectes du mur nord. Des renvois discrets soulignent la corbeille et la statuaire. Cet éclairage est une proposition de mise en scène, sans reconstitution d’un ensoleillement daté.')
    indices()
    pdf.save()
    with fitz.open(dst) as a,fitz.open() as q:
        q.insert_pdf(a,from_page=1,to_page=4)
        q.set_metadata({'title':'Plans et coupes de la chapelle • Extrait du carnet 28, p. 2–5'})
        q.save(str(r/'Plan-et-coupes.pdf'),deflate=True,garbage=4)
        for i,p in enumerate(a):
            for b in p.get_text('blocks'):
                assert b[0]>=0 and b[1]>=0 and b[2]<w+.01 and b[3]<h+.01
            print(i+1,len(p.get_text()))
if __name__=='__main__':produire()
