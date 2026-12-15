"""Planches de lecture de La Traversée. Utilise les épreuves Blender à leur format natif."""
from pathlib import Path
import csv,sys,json,os
import numpy as np
from PIL import Image
from reportlab.pdfgen.canvas import Canvas
from reportlab.pdfbase import pdfmetrics as ty
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.lib.colors import HexColor
from album import DOSSIER,donnees,lire
W,H=1000,744
bleu='#122f35';vert='#326465';gris='#455e62';roux='#914924';filet='#b8c4bc';ivoire='#f7f5ef'
font=Path(os.getenv('DEJAVU','/usr/share/fonts/truetype/dejavu'))
for cle,f in [('R','Sans'),('B','Sans-Bold'),('T','Serif')]:
    ty.registerFont(TTFont(cle,str(font/('DejaVu'+f+'.ttf'))))

def txt(x,y,text,size=13,f='R',couleur=bleu,fin=False):
    c.setFont(f,size)
    c.setFillColor(HexColor(couleur))
    w=ty.stringWidth(text,f,size)
    assert .1<(x-w if fin else x) and (x if fin else x+w)<W-.1,(x,text)
    (c.drawRightString if fin else c.drawString)(x,H-y,text)
def ligne(x,y,w,col=filet,ep=.75):
    c.setLineWidth(ep);c.setStrokeColor(HexColor(col));c.line(x,H-y,x+w,H-y)
def cadre(x,y,w,h,col):
    c.setFillColor(HexColor(col));c.rect(x,H-y-h,w,h,stroke=0,fill=1)
def par(x,y,w,text,taille=14,inter=20,couleur=bleu):
    l=''
    for a in text.split():
        if ty.stringWidth(l+' '+a,'R',taille)>w and l:
            txt(x,y,l,taille,'R',couleur)
            y+=inter;l=''
        l=(l+' '+a).lstrip()
    txt(x,y,l,taille,'R',couleur)
    assert y<702,(text,y)
    return y
def img(p,x,y,w,h,cn=False):
    with Image.open(p) as im:a,b=im.size
    f=min(w/a,h/b)
    xx=x+(w-a*f)*.5
    yy=y+(h-b*f)*.5 if cn else y
    c.drawImage(str(p),xx,H-yy-b*f,a*f,b*f)
    return yy+b*f
def rubrique(x,y,s):
    txt(x,y,s.upper(),10.4,'B',roux)
def debut(num,theme,titre,sous):
    cadre(0,0,W,H,ivoire)
    c.bookmarkPage(str(num))
    c.addOutlineEntry(titre,str(num),0,False)
    rubrique(34,31,'La Traversée   /   Mont-Saint-Michel')
    txt(966,31,theme.upper(),10.4,'B',vert,True)
    ligne(34,44,932)
    txt(34,88,titre,33,'T')
    txt(34,114,sous,13.3,'R',gris)
    ligne(34,708,932)
    txt(34,729,'Drones-Center pour le CMN, 2022  ·  CC BY 4.0     /     Relief © IGN     /     © contributeurs OpenStreetMap',9.8,'R',gris)
    txt(966,729,'%02d    /    15'%num,10,'B',vert,True)
def paire(v,y,lim):
    for x,statut,lib in [(34,'avant','Avant  /  Pinacles'),(509,'apres','Après  /  Passages')]:
        rubrique(x,y,lib)
        b=img(r/statut/(v['k']+'.png'),x,y+10,457,lim)
    return b
def note(x,y,w,titre,texte,taille=13.7):
    ligne(x,y,w);rubrique(x,y+22,titre)
    return par(x,y+48,w,texte,taille,taille*1.44)
def photo(v,x,y,w,h):
    a,b,lic,url,nom=v['credit']
    img(r/v['source'],x,y,w,h,True)
    c.linkURL(url,(x,H-y-h,x+w,H-y),relative=0)
    txt(x,y+h+16,a+'  ·  '+b,10,'R',gris)
    c.linkURL(lic,(x,H-y-h-21,x+w,H-y-h),relative=0)
def fr(x,n=2):
    return f'{x:.{n}f}'.replace('.',',')
def chevet():
    with (r/'mesures/granite-comparaison.csv').open() as f:co={a['vue']:a for a in csv.DictReader(f)}
    def b(k):return fr(float(co[k]['mur_moins_piles']))
    v=vs[0]
    debut(1,'01    /    Le chevet','La pierre sous les pinacles','Façade sud de l’abbatiale. Deux rendus Cycles à cadrage, exposition et instant identiques.')
    paire(v,146,317)
    photo(v,34,486,278,185)
    note(339,484,305,'Le granit et les lichens',
         'Le mur entre les hautes baies tirait vers l’ocre. La correction porte sur les parements et les encadrements. Les lichens gardent leur couleur sur les surfaces exposées. La photo de gauche a été prise sous un soleil plus chaud.')
    ligne(673,484,293);rubrique(673,506,'Écart de jaune · Mur moins piles')
    txt(673,548,b('avant')+'    →    '+b('apres'),27,'T',vert)
    par(673,576,290,'Différence sur l’axe b* du CIELAB entre les médianes de trois zones du mur et de cinq piles. Plus la valeur est positive, plus le mur paraît jaune. Cet écart dépend de la lumière.',13.5,19)
    c.showPage()
    v=vs[1]
    rac=lire(r/'mesures/raccord-pignon.json')
    debut(2,'01    /    Le chevet','La lumière autour de l’oculus','Transept sud. Le raccord suivait exactement les limites de la pièce insérée autour des trois fenêtres.')
    paire(v,146,349)
    note(34,530,450,'Une seconde source sur une seule pièce',
        'Le pignon et la reprise autour de l’oculus utilisent maintenant le même éclairage extérieur. Les joints des pierres traversent la reprise à la même hauteur. La verrière et le soleil de l’intérieur restent en place.')
    note(509,530,457,'Contrôle sur la vue sud',
        'Sur trois raccords, l’écart médian de clarté passe de '+fr(rac['avant']['ecart_L'])+' à '+fr(rac['apres']['ecart_L'])+' points de L*. La mesure compare deux bandes voisines de part et d’autre de chaque raccord sur le cadrage large de la page 1.')
    c.showPage()
    v=vs[2]
    debut(3,'01    /    Le chevet','Les appuis de la Dentelle','Trois culées au sud. La tour de l’escalier porte le pinacle le plus haut du groupe.')
    paire(v,146,356)
    note(34,536,432,'À la base du pinacle',
         'Les fragments de relevé brouillaient la lecture de la tour. Sa section à cinq pans, les éperons et les gâbles ont été reconstruits. Les petites sculptures sont interprétées à partir des photos.')
    q=lire(r/'mesures/ecarts-culees.json')
    ligne(493,536,473);rubrique(493,558,'Distance médiane au relevé drone')
    for j,(n,a) in enumerate(q.items()):
        x=493+j*158
        txt(x,586,n,12,'B',vert)
        txt(x,613,fr(a['avant']['mediane_m']*100,1)+' → '+fr(a['apres']['mediane_m']*100,1)+' cm',15.4,'T')
    par(493,640,459,'Le même relevé a servi au calage et à la mesure. Les distances radiales indiquent la qualité de cet ajustement local, sans certifier les dimensions réelles.',12.4,17,gris)
    c.showPage()
def plan():
    debut(4,'02    /    Le trajet','De la Grande Rue aux tours','Les numéros du plan renvoient aux six captures de la projection. Le point de vue est celui de la montée.')
    cadre(34,141,546,543,'#e5e9e1')
    def pt(x,y,*_):return 74+(x-47)*7.45,634-(y-10)*7.45
    def trace(q,couleur,ep):
        g=c.beginPath();x,y=pt(*q[0]);g.moveTo(x,H-y)
        for p in q[1:]:
            x,y=pt(*p)
            g.lineTo(x,H-y)
        c.setStrokeColor(HexColor(couleur));c.setLineWidth(ep);c.drawPath(g)
    for i in range(50,111,10):
        trace([(i,8),(i,73)],'#cdd6cb',.5)
    for i in range(10,71,10):
        trace([(44,i),(112,i)],'#cdd6cb',.5)
    c.setLineCap(1)
    route=np.load(r/'scripts/guide.npz')['chemin'][23900:30500:5]
    trace(route,bleu,3.6)
    for a in operations['murets']['objets'].values():
        if a['axe']:trace(a['axe'],roux,3.1)
    poses=lire(r/'mesures/poses-V18.json')
    for v in poses:
        x,y=pt(*v['position'])
        c.setFillColor(HexColor(bleu));c.circle(x,H-y,13,stroke=0,fill=1)
        txt(x-7.6,y+4.2,'%02d'%v['index'],11,'B',ivoire)
    txt(64,161,'N',12,'B');trace([(46.6,68.5),(46.6,72)],bleu,1.5)
    trace([(45.9,71),(46.6,72),(47.3,71)],bleu,1.5)
    for i in (50,60):
        x,y=pt(i,10);ligne(x,y,74.5,bleu if i==50 else '#ffffff',5)
    txt(95,657,'0',11);txt(225,657,'20 m',11)
    txt(66,601,'Châtelet',14,'B');txt(354,618,'Grande Rue',14,'B')
    txt(187,270,'Jardins',14,'B',vert)
    ligne(180,431,26,roux,3);txt(216,435,'Axes des murets repris',12,'R')
    ligne(180,455,26,bleu,3);txt(216,459,'Guide de visite',12,'R')
    x=612
    rubrique(x,158,'Projection V18    /    24 images par seconde')
    for i,v in enumerate(vs[6:12]):
        y=193+i*43
        ligne(x,y-15,354)
        txt(x,y+7,'%02d'%(i+1),12,'B',roux)
        txt(x+31,y+7,v['titre'],13.4,'R')
        txt(966,y+7,v['temps']+' s',12,'B',vert,True)
    note(x,460,353,'Lire les plans suivants','Les deux images du haut sont des rendus de la même caméra. L’extrait de la V18 conserve le flou du film. La photo documente la forme des ouvrages depuis une autre position.',13.6)
    par(x,619,350,'Le trajet couvre environ 139 m en plan. Les axes des murets totalisent 105 m en comptant les deux côtés et les retours.',12.5,18,gris)
    c.showPage()

def vols():
    points=[
      'Suivre l’arête gauche après le coude. Les pierres visibles sous le couronnement sont posées en assises décalées. Les fenêtres et l’enseigne donnent l’échelle à droite.',
      'Le soutènement monte par paliers. Le chemin stabilisé rejoint la pente végétalisée par une lisière irrégulière. La hauteur apparente dépend beaucoup de la position de la caméra.',
      'Le ressaut du mur est distinct de la pente de l’escalier. L’échelle et le dessin du dernier rang viennent des vues au sol t127f à t130f.',
      'La tablette unique suit la forme du mur qui sépare les deux volées. Un retour maçonné arrête le couvre-mur du jardin en amont.',
      'L’ancien chevauchement des rives donnait plusieurs arêtes claires parallèles. Les joints du chaperon traversent maintenant la dalle. Le portillon est replié.',
      'Le relevé drone situe une première porte en avant des tours. La vue de la page suivante montre l’arc, le passage secondaire et les marches dégagées.']
    for i,v in enumerate(vs[6:12]):
        debut(i+5,'02    /    La montée     •     %02d sur 06'%(i+1),v['titre'],
            'Projection V18    /    '+v['temps']+' secondes    /    image '+str(v['frame'])+' depuis zéro. Cadrage reconstitué dans la scène actuelle.')
        paire(v,146,194)
        rubrique(34,383,'Projection V18   /   Extrait original')
        img(r/v['film'],34,394,457,192)
        rubrique(509,383,'Le monument')
        photo(v,509,394,215,180)
        par(742,406,222,points[i],12.2,17.3,gris)
        ligne(34,610,932)
        rubrique(34,638,'Intervention')
        par(168,638,788,v['leg'],15.2,21)
        c.showPage()
def arrivee():
    v=vs[-1]
    debut(11,'03    /    À pied','L’avant-porte du Châtelet','Point de vue rapproché depuis la volée haute. La courtine est distincte des deux tours à l’arrière.')
    paire(v,144,378)
    photo(v,34,552,150,128)
    note(205,552,367,'Deux arcs à des hauteurs différentes',
         'Le relevé montre un premier arc surbaissé et une voussure haute au revers. Les marches se prolongent désormais sous l’ouverture. La desserte à droite reste ouverte.',12.4)
    note(595,552,371,'La hauteur sous les ajouts',
         'Sur l’axe et à 30 cm de chaque côté, les sondes laissent au moins 3,16 m sous les nouveaux volumes. Sur la grille latérale échantillonnée, le minimum est de 2,08 m.',12.4)
    c.showPage()
    for i,titre in enumerate(['Le pavage et le jardin','Le palier et la rampe']):
        debut(12+i,'03    /    À pied',titre,'Vues complémentaires à hauteur de marche dans la scène corrigée.')
        for j,v in enumerate(vs[12+2*i:14+2*i]):
            x=34+j*475
            rubrique(x,151,v['titre'])
            img(r/'apres'/(v['k']+'.png'),x,163,457,309)
            par(x,496,451,v['leg'],14.2,19.5)
        if i==0:
            note(34,595,932,'Grain du granit','La reprise concerne 9 604 pavés et 853 blocs de marche. La grille de fonte est posée dans une légère dépression de la chaussée. Les massifs ont été placés d’après les photos de la montée. Leur hauteur et leur floraison restent indicatives.',13.6)
        else:
            note(34,595,932,'Une marche et deux lisses','Sur une coupe du coude, la différence de niveau de 40 cm se répartit maintenant en deux hauteurs d’environ 23 et 18 cm. Deux lisses à retours cintrés longent le mur et ne disparaissent plus derrière son décrochement.',13.6)
        c.showPage()

def controles():
    debut(14,'04    /    Vérifications','Ce que les contrôles établissent','La Traversée  ·  Passages     /     Blender 4.5 LTS     /     Scène unique, visite et caméra animée conservées.')
    notes=[
    ('17 paires de rendus','Même position, focale, format, instant et exposition à l’intérieur de chaque paire. Les 34 images Cycles utilisent 5 à 7 échantillons et un débruitage. Les très petits joints peuvent être lissés.'),
    ('Deux lectures de la V18','Les six images du film ont été extraites à 24 images par seconde. Les caméras ont été reconstituées à partir de repères. Le premier plan de fenêtre, très proche de l’objectif, conserve un écart de perspective.'),
    ('Les matériaux','Les 337 images incorporées conservent leurs empreintes. Aucun nouveau défaut de dépliage détecté. Les 3 109 faces aux UV plats signalées dans l’état initial restent consignées dans l’inventaire.'),
    ('La marche','Le parcours a été sondé sur 6 600 positions avec un gabarit de 60 cm de large. Les 19 800 contrôles d’appui sont valides. Sur 121 849 points de la grille du bourg, aucun ajout ne coupe la zone testée.'),
    ('Le monument','Les 30 photographies de la montée sont réunies dans le carnet. Deux vues du chevet, par AlSepPhoenix et Zairon, éclairent le choix des nuances. Les volumes reposent aussi sur le relevé Drones-Center de 2022.'),
    ('Les limites','Le modèle représente une visite virtuelle. Les détails sculptés, les joints, les essentes de bois et le profil de la desserte latérale restent interprétés. Ces mesures ne constituent pas un diagnostic du monument réel.')]
    for n,(ti,te) in enumerate(notes):
        note(34+475*(n%2),147+165*(n//2),455,ti,te)
    ligne(34,641,932)
    par(34,663,928,'Les liens sous les photographies donnent leur licence. Cliquer sur une photographie ouvre la fiche d’origine. Les autres crédits, les réglages et les mesures détaillées accompagnent la scène et le comparateur hors ligne.',12.5,18,gris)
    c.showPage()

def annexe():
    debit='Contrôle complémentaire avec le LiDAR HD de l’IGN, dalle 0367-6847. Documents ajoutés le 14 décembre 2026.'
    debut(15,'Annexe    /    Les pointes','La silhouette du chevet',debit)
    d=r/'references/chevet'
    refs=list(csv.DictReader((d/'sources.csv').open()))
    for i,j in enumerate([0,3,4]):
        a=refs[j];x=34+315*i
        photo(dict(source=str(d/Path(a['libpath']).name),credit=[a[k] for k in ['author','license','license_url','page_url','title']]),x,140,300,292)
    q=list(csv.DictReader((r/'mesures/pointes-IGN.csv').open()))
    z=np.array([float(x['dz_modele_moins_IGN_m']) for x in q])
    xy=np.array([float(x['ecart_plan_m']) for x in q])
    note(34,482,448,'19 pointes identifiées',
         'Par rapport aux maxima du nuage IGN, les pointes du modèle sont plus hautes de '+fr(np.median(z)*100,1)+' cm en médiane. Le décalage médian en plan est de '+fr(np.median(xy)*100,1)+' cm. La tour de la Dentelle est repérée C01 dans le relevé et E03 dans Blender. Un point isolé incertain est écarté.')
    note(509,482,457,'Pourquoi conserver la hauteur des fleurons',
         'Les sommets ont été calés sur le relevé drone de 2022. Le laser peut manquer la pointe fine d’un fleuron. Le décalage entre relevés et les écarts de calage ne permettent pas de déduire une correction verticale fiable des sculptures.')
    par(34,678,930,'LiDAR HD © IGN, Licence Ouverte 2.0   /   Repère local Lambert-93, hauteurs NGF   /   Analyse détaillée dans mesures/pointes-IGN.csv',11.7,14,gris)
    c.showPage()

def produire(root):
    global r,c,vs,operations
    r=root
    operations=lire(r/'mesures/operations.json')
    vs=list(donnees(r))
    c=Canvas(str(r/'Passages.pdf'),pagesize=(W,H),pageCompression=1)
    c.setTitle('Pierre et passages · Relecture de la Traversée du Mont-Saint-Michel')
    c.setAuthor('La Traversée · Revue des maçonneries')
    chevet();plan();vols();arrivee();controles();annexe()
    c.save()
if __name__=='__main__':produire(Path(sys.argv[1]).resolve() if len(sys.argv)>1 else DOSSIER)
