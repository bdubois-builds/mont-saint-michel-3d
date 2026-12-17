"""Carnet V36 à partir des photogrammes et des mesures de rendu du lot."""
from bilan import *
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
b=donnees('bilan')
assert b==lecture()
v=b['verre']
papier='#F7F5EF';ink='#15272C';taupe='#545F60';gold='#92532A';light='#F0C38E';rule='#C8CECA';fond='#E8ECE8';white='#FFFFFF';vert='#226D70'
c=Canvas(str(r/'Chevet-V36.pdf'),pagesize=(W,H),pageCompression=1)
c.setTitle('Le chevet en mouvement  /  Mont-Saint-Michel, étude 36')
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
def vue(nom,n,x,y,w,h,cx=768,cy=432,largeur=1536):
    src=str(r/'Images'/f'{nom}-{n:02d}.jpg')
    scale=max(w/largeur,h/864)
    left=min(x,max(x+w-1536*scale,x+w/2-cx*scale))
    haut=min(y,max(y+h-864*scale,y+h/2-cy*scale))
    c.saveState()
    p=c.beginPath();p.rect(x,H-y-h,w,h);c.clipPath(p,stroke=0)
    c.drawImage(src,left,H-haut-864*scale,1536*scale,864*scale)
    c.restoreState()
def titre(n,section,s):
    rect(0,0,W,H,papier)
    label(34,27,'MONT-SAINT-MICHEL    /    LE CHEVET EN MOUVEMENT','Demi',8.6,gold)
    label(W-34,27,section,'Demi',8.6,taupe,True)
    filet(34,40,W-34,40)
    label(34,79,s,'Serif',31)
    filet(34,561,W-34,561)
    label(34,580,'MONT-SAINT-MICHEL 3D      /      ÉTUDE 36      •      CYCLES      /      PHOTOGRAMMES ET MESURES','Demi',7.6,taupe)
    label(W-34,580,'0%d     /     05'%n,'Demi',8.5,gold,True)
def graphe(val,x,y,w,h,lo,hi,color):
    assert lo<=min(val)<=max(val)<=hi
    p=c.beginPath()
    for j,a in enumerate(val):
        (p.lineTo if j else p.moveTo)(x+j*w/(len(val)-1),H-y-h*(hi-a)/(hi-lo))
    c.setLineWidth(1.45);c.setStrokeColor(HexColor(color));c.drawPath(p)
def pastille(x,y,k):
    c.setFillColor(HexColor(ink));c.setStrokeColor(HexColor(white));c.setLineWidth(.9)
    c.circle(x,H-y,7.6,fill=1,stroke=1)
    label(x-2.4,y+3,str(k),'Demi',8.3,white)
# 1
rect(0,0,W,H,ink)
vue('Vue',1,0,0,W,442,768,410)
label(33,471,'MONT-SAINT-MICHEL     /     CARNET DE RESTITUTION     •     36','Demi',9.2,light)
label(32,519,'Le chevet en mouvement','Serif',39,white)
label(34,551,'Les pinacles, les verrières et les couvertures des logis sous une même lumière.','Sans',12,'#D2DEDB')
filet(621,472,621,551,'#658083',.6)
label(646,488,'QUATRE TRAVELLINGS','Demi',9.1,light)
label(646,516,'10 secondes','Serif',23,white)
label(646,539,'1 536 × 864   /   24 images par seconde','Sans',9.1,'#D2DEDB')
label(646,555,'Blender 4.5.17   /   Cycles   /   AgX','Sans',9.1,'#D2DEDB')
c.showPage()
# 2
titre(2,'COMPARAISON    /    V35 ET V36','Raccorder les ardoises au droit des cheminées')
label(34,107,'V35    /    TÉMOIN','Demi',9,gold);label(429,107,'V36    /    APRÈS REPRISE','Demi',9,vert)
for j,(n,x,y,w,txt) in enumerate([(1,172,595,338,'01     Croupe du logis. Le gris des ardoises se prolonge sous la souche, sur un pan auparavant bleuté.'),(4,1186,348,406,'04     Retour du châtelet. Le petit versant retrouve un ton d’ardoise, à côté du cône de la tourelle.')]):
    top=118+196*j
    for pos,nom in [(34,'Avant'),(429,'Vue')]:
        vue(nom,n,pos,top,379,151,x,y,w)
    label(34,top+169,txt,'Demi',9.8)
a=b['bleus'][0]
m,n=[num(100*k/a['pixels'],1)for k in a['15']]
filet(34,503,808,503)
label(34,532,f'{m} %   →   {n} %','Serif',24,gold)
prose(244,521,'Pixels à dominante bleue dans la zone de 92 × 94 px du premier détail. Sur la passe diffuse, le canal bleu dépasse le rouge de plus de 15 niveaux sur 255. Ce repère local indique la baisse du bleu parasite. Il ne mesure pas la fidélité à une pierre réelle.',559,9.5,13)
c.showPage()
# 3
titre(3,'COULEURS    /    IMAGE 30','La même ardoise sous trois angles')
label(34,105,'COULEUR DIFFUSE    /    ÉCLAIRAGE ET REFLETS EXCLUS','Demi',8.4,gold)
largeur=471
vue('Diffus',1,34,117,largeur,largeur*9/16)
for j,zone in enumerate(b['couleurs']):
    x,y,w,h=zone['cadre']
    pastille(34+(x+w/2)*largeur/1536,117+(y+h/2)*largeur/1536,1+j)
label(34,415,'La lumière explique une partie des écarts','Serif',20)
prose(34,438,'Les trois toits du premier plan diffèrent de deux niveaux au plus par canal dans la passe diffuse. Sur le rendu éclairé, le pan droit reçoit moins de ciel et paraît plus sombre. Les joints, le grain du granite et les lichens gardent leurs différences locales.',459,10.6,15)
prose(34,509,'Les points indiquent le centre des zones mesurées. Le ciel noir de cette passe est normal. Les valeurs sont les médianes RVB des tirages sRGB, sur une échelle de 0 à 255.',457,9.5,13.5,taupe)
label(526,105,'REPÈRE','Demi',8.4,gold)
label(704,105,'DIFFUS','Demi',8.4,gold,True)
label(807,105,'ÉCLAIRÉ','Demi',8.4,gold,True)
for j,motif in enumerate(b['couleurs']):
    y=117+j*47
    filet(526,y,807,y)
    label(526,y+17,f"{j+1}   {motif['titre']}",'Demi',9.6)
    for k,triplet in enumerate(motif['mediane']):
        x=597+102*k
        c.setFillColor(Color(*(a/255 for a in triplet)));c.rect(x,H-y-39,20,13,fill=1,stroke=0)
        label(x+27,y+37,'  '.join(map(str,triplet)),'Sans',9.6)
c.showPage()
# 4
titre(4,'DÉTAILS    /    IMAGES 90 ET 150','Du fleuron à la verrière')
vue('Vue',2,34,104,379,235,768,421,1110)
vue('Vue',3,429,104,379,235,768,420,1320)
label(34,364,'02    /    Le fleuron du pinacle E03','Serif',18)
label(429,364,'03    /    La baie sud','Serif',18)
prose(34,387,'Les lobes de pierre se détachent sur la baie. La patine ocre reste concentrée sur les arêtes et le sommet. Les coordonnées des sommets des 40 pinacles ont été comparées avant et après enregistrement.',369,10.4,15)
prose(429,387,'Les losanges restent perceptibles dans l’ombre. En fin de plan, le contrefort masque une partie du vitrage. La mesure suit une bande de verre de 20 × 96 pixels qui reste visible durant le déplacement.',371,10.4,15)
rect(34,454,774,93,fond)
label(47,475,'LUMINOSITÉ MOYENNE DU VERRE    /    60 IMAGES','Demi',8.1,vert)
for i,k in enumerate([82,78,74]):
    y=487+i*20;filet(70,y,394,y,'#BFCBC6');label(47,y+3,str(k),'Sans',8.4)
graphe([t[3]for t in donnees('Verre')['valeurs']],70,487,324,40,74,82,vert)
label(70,540,'121','Sans',7.8);label(394,540,'180','Sans',7.8,ink,True)
prose(430,479,'La plus forte variation entre deux images successives est de '+num(v['ecart_max'])+' sur 255. Aucun flash global apparent sur ce trajet. Les très fines lignes du réseau peuvent encore vibrer à une autre définition.',364,10.6,15,ink)
c.showPage()
# 5
titre(5,'CONTRÔLE    /    240 IMAGES','Ce qui change entre deux images')
prose(34,106,'Sur chaque plan, 59 transitions sont examinées. La courbe retrace le 95e centile de l’écart absolu de luminosité entre des détails suivis par mouvement optique. Même échelle de 0 à 6 pour les quatre courbes. Les coupes sont exclues.',765,10.5,15)
titres=['Ensemble','Fleuron E03','Verrières','Logis']
for x,nom in [(34,'SÉQUENCE'),(278,'ÉCART SUR 255'),(576,'SUIVIS'),(667,'MÉDIANE'),(755,'PIC DU P95')]:
    label(x,151,nom,'Demi',8,gold)
for j,t in enumerate(b['plans']):
    y=160+65*j
    filet(34,y,808,y)
    vue('Vue',j+1,34,y+7,90,51)
    label(137,y+28,titres[j],'Demi',10.8)
    label(137,y+45,f'{1+60*j} – {60*(j+1)}','Sans',9,taupe)
    for a in [0,3,6]:filet(278,y+12+7*a,539,y+12+7*a,rule,.42)
    graphe([z[5] for z in donnees(f'Plan-0{j+1}')['paires']],278,y+12,261,42,0,6,vert)
    label(612,y+39,f"{t['suivis']:,}".replace(',',' '),'Sans',10.5,ink,True)
    label(711,y+39,num(t['mediane']),'Sans',11.3,ink,True)
    label(803,y+39,num(t['p95_pic']),'Demi',11.3,gold,True)
filet(34,420,808,420)
label(34,448,'Lecture des résultats','Serif',18)
label(429,448,'À revoir à la définition de diffusion','Serif',18)
prose(34,469,'La médiane résume le changement typique après recalage et léger lissage, avant compression. Le pic du P95 retient la transition la plus marquée. Sur la verrière, elle correspond au passage de la pierre devant le verre, à l’image 164.',367,10.2,14.6)
prose(429,469,'Le contrôle couvre quatre angles sous un seul ciel. De petites marques claires persistent près des arêtiers. Vérifier ces zones, les bords sculptés et les plombs fins lors du prochain essai à la résolution du film.',367,10.2,14.6)
c.showPage()
c.save()
