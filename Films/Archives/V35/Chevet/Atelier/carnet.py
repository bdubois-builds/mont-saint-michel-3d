"""Carnet photographique. Les comparaisons utilisent des rayons identiques pour les deux passes."""
from visite import *
import csv,math,collections
from reportlab.pdfgen.canvas import Canvas
from reportlab.pdfbase import pdfmetrics as fm
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.lib.utils import ImageReader
from reportlab.lib.colors import HexColor
from reportlab.lib.pagesizes import A4,landscape
from pathlib import Path
for key,path in [('Texte','open-sans/OpenSans-Regular'),('Gras','open-sans/OpenSans-Semibold'),('Titre','liberation/LiberationSerif-Regular'),('It','liberation/LiberationSerif-Italic')]:
    file=Path('/usr/share/fonts/truetype/'+path+'.ttf')
    if not file.exists():file=Path(str(file).replace('Semibold','SemiBold'))
    fm.registerFont(TTFont(key,str(file)))
W,H=landscape(A4)
fond='#F8F6F0'; encre='#162527'; bronze='#905B32'; clair='#E6C493';gris='#53605F';ligne='#C9C9BE';blanc='#FFFFFF'
c=Canvas(str(sortie()/'Chevet-V35.pdf'),pagesize=(W,H),pageCompression=1)
c.setTitle('Le Mont-Saint-Michel  |  Le chevet à 360° • V35')
c.setAuthor('Mont-Saint-Michel 3D')
def box(x,y,w,h,color):
    c.setFillColor(HexColor(color));c.rect(x,H-y-h,w,h,stroke=0,fill=1)
def trait(x,y,r,s,color=ligne,ep=.55):
    c.setLineWidth(ep);c.setStrokeColor(HexColor(color));c.line(x,H-y,r,H-s)
def t(x,y,text,font='Texte',size=10,color=encre,right=False):
    c.setFillColor(HexColor(color));c.setFont(font,size)
    (c.drawRightString if right else c.drawString)(x,H-y,str(text))
def parag(x,y,text,width,size=11,esp=16,color=encre,font='Texte'):
    phrase=''
    for mot in text.split():
        if fm.stringWidth((phrase+' '+mot).strip(),font,size)>width:
            t(x,y,phrase,font,size,color);y+=esp;phrase=mot
        else:phrase=(phrase+' '+mot).strip()
    if phrase:t(x,y,phrase,font,size,color)
    return y+esp
def pc(x):return ('%.2f'%x).replace('.',',')
def img(a,x,y,w,h):
    c.drawImage(ImageReader(io.BytesIO(jpeg(a,91))),x,H-y-h,w,h)
def top(titre,numero,section='POSTES D’OBSERVATION'):
    box(0,0,W,H,fond)
    t(34,29,'MONT-SAINT-MICHEL     /     LE CHEVET À 360°','Gras',8.7,bronze)
    t(W-34,29,section,'Gras',8.7,gris,True)
    trait(34,41,W-34,41)
    t(34,83,titre,'Titre',33)
    trait(34,H-36,W-34,H-36)
    t(34,H-17,'MONT-SAINT-MICHEL 3D     /     DU RELEVÉ À LA V35     •     B L E N D E R    4.5    /    C Y C L E S','Gras',7.4,gris)
    t(W-34,H-17,'%02d    /    06'%numero,'Gras',8.1,bronze,True)
q=json.loads((root/'Mesures/lecture.json').read_text())
tailles=json.loads((root/'Mesures/tailles.json').read_text())
def stat(u,v='luminance_affichee'):
    return '  →  '.join(str(u[k][v]).replace('.',',')for k in ('avant','apres'))
def echelle(a):return ' / '.join(str(int(i))for i in a['mediane_RVB'])
def legende(x,y,titre,txt,wi=366):
    t(x,y,titre,'Gras',9,bronze)
    bas=parag(x,y+21,txt,wi,10.8,15.4,encre)
    assert bas<551,(bas,txt)
def debut():
    box(0,0,W,H,encre)
    img(projection(10,1,1952,964,(0,26,103)),0,0,W,416)
    t(34,447,'MONT-SAINT-MICHEL    /    ATELIER DE RESTITUTION                                     V34   À   V35','Gras',8.5,clair)
    t(34,498,'Le chevet, de la corniche aux fleurons','Titre',37,blanc)
    t(34,528,'Trois vues à 360° et un contrôle en contre-jour dans le chœur.','Texte',12,blanc)
    trait(34,551,W-34,551,'#48615F')
    t(34,573,'BLENDER 4.5.17 LTS     /     CYCLES     /     IMAGE 398 DU VOL','Gras',8.1,clair)
    t(W-34,573,'01    /    06','Gras',8.1,clair,True)
    c.showPage()
def duo(page,poste,titre,vue,colonnes):
    nom=f'VUE {poste:02d}' if poste else 'CONTRE-JOUR'
    top(titre,page,nom)
    wi=(W-80)/2;ha=291
    for ver,x in enumerate([34,46+wi]):
        t(x,111,'APRÈS    /    V35' if ver else 'AVANT    /    V34','Gras',8.4,gris if not ver else bronze)
        if poste:
            w=1080;h=round(ha*w/wi)
            image=projection(poste,ver,w,h,vue)
        else:
            nomi='12-Apres' if ver else '11-Avant'
            with Image.open(root/'Photos'/(nomi+'.jpg'))as im:
                w=round(im.height*wi/ha);x0=(im.width-w)//2
                image=np.asarray(im)[0:im.height,x0:x0+w]
        img(image,x,121,wi,ha)
        legende(x,438,*colonnes[ver])
    c.showPage()
debut()
duo(2,10,'Une frise qui projette ses propres ombres',(-8,13,53),[
    ('SOUS LE TOIT DU LOGIS','Dans la V34, les petites arcades et les consoles se lisent surtout dans la photographie du relevé. Les ombres imprimées se mêlent à celles que produit la scène.'),
    ('31 ARCATURES EN RELIEF','Les voussoirs, les fonds en retrait et les consoles accrochent le soleil. Sur une même bande de la corniche, le contraste entre les centiles 10 et 90 passe de 59 à 119 niveaux sur 255.')])
duo(3,10,'Le retour du mur et la tourelle',(29,19,43),[
    ('PIERRE ET TOITURE','Sur le mur droit, la texture froide atténue les joints. L’ancien relevé garde la profondeur des percements, mais le matériau ne distingue guère les assises du couronnement.'),
    ('GRANITE DU LOGIS VOISIN','Le parement reprend le motif de 2,30 m du logis sud. Les consoles se prolongent au retour et le pureau des ardoises diminue vers le sommet de la tourelle. Le raccord au toit voisin reste à observer en mouvement.')])
duo(4,3,'Les cinq feuilles au sommet de la tour',(0,-.5,25),[
    ('FLEURON E03','La lumière découpe les facettes des extrémités. Les lobes latéraux se confondent avec la corolle, particulièrement sur la feuille centrale vue de face.'),
    ('MÊMES AXES, MÊMES HAUTEURS','Les courbes des lobes et leurs nervures sont reprises en volume. Le sommet E03 reste à 112,804 m dans le repère du projet. Les sculptures fines sont une interprétation du relevé.')])
duo(5,6,'Les verrières sous les arcs-boutants',(-15.9,1,27),[
    ('DEPUIS LE SUD','Sous les arcs-boutants, les panneaux très sombres masquent les différences entre les carreaux. Le réseau de plomb et la position des baies servent de repères.'),
    ('VERRE ET REFLETS','La baie garde l’ombre des culées. Un verre moins rugueux et une transmission plus forte font ressortir les nuances du ciel entre les plombs. La médiane du témoin passe de '+stat(q['baie']).split('  →  ')[0]+' à '+stat(q['baie']).split('  →  ')[1]+' sur 255.')])
duo(6,0,'Dans le chœur, face au jour',None,[
    ('CAMÉRA DE CONTRÔLE INTÉRIEURE','Les deux vues sont calculées en 1 920 × 1 080, avec un champ horizontal de 73°. Les montants, le remplage et le réseau de plomb doivent rester distincts sur le fond lumineux.'),
    ('EFFET DE LA RETOUCHE','L’écart absolu moyen est de '+pc(q['interieur']['ecart_absolu_moyen_sur_255'])+' sur 255 par canal. Aucun rectangle lumineux ne se détache sur cette vue. Une vérification en mouvement reste nécessaire pour le scintillement.')])
c.save()
print('Carnet de six pages enregistré')

