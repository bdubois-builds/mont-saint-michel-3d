"""Construire le carnet de comparaison. Exécuter depuis le dossier de l'atelier."""
from pathlib import Path
import numpy as np
import csv,json
from reportlab.pdfgen import canvas
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.lib.colors import HexColor as col
from reportlab.lib.utils import simpleSplit
D=Path(__file__).resolve().parents[1]
def read(n):return json.loads((D/'Mesures'/(n+'.json')).read_text())
m=read('mesures')
lib=read('liberte')
data=list(csv.DictReader((D/'Mesures/residus.csv').open()))
def group(k):return [a for a in data if a['zone']==k]
def stat(rows):
    a,b=[np.abs([float(d[k])for d in rows])for k in ('delta40','delta41')]
    return [len(a),np.median(a),np.median(b),np.percentile(b,90),np.mean(b<.2)]
def fr(x,n=2):return f'{x:.{n}f}'.replace('.',',')
W,H=920,680
p=canvas.Canvas(str(D/'Mont-V41.pdf'),pagesize=(W,H))
p.setTitle('Mont-Saint-Michel   /   Recalage LiDAR de la maquette V41')
for n,f in [('R','DejaVuSans'),('B','DejaVuSans-Bold'),('S','DejaVuSerif')]:
    pdfmetrics.registerFont(TTFont(n,'/usr/share/fonts/truetype/dejavu/'+f+'.ttf'))
creme='#faf9f4';encre='#163733';vert='#13685b';sable='#ccdfd6';gris='#475f5a';rose='#984426'
def txt(x,y,s,size=12,font='R',c=encre,right=False):
    p.setFillColor(col(c));p.setFont(font,size)
    assert x+(0 if right else pdfmetrics.stringWidth(s,font,size))<W-22,(s,x)
    (p.drawRightString if right else p.drawString)(x,H-y,str(s))
def line(y,x=40,X=880,c=sable):
    p.setStrokeColor(col(c));p.line(x,H-y,X,H-y)
def par(x,y,s,w=402,size=12,d=18,limit=617):
    for l in simpleSplit(s,'R',size,w):
        assert y<limit,(s,y)
        txt(x,y,l,size);y+=d
def page(i,theme,title,sub):
    p.setFillColor(col(creme));p.rect(0,0,W,H,fill=1,stroke=0)
    txt(40,34,'MONT-SAINT-MICHEL     /     RELEVÉ ET RESTITUTION     •     V41',10,'B',vert)
    txt(880,34,theme.upper(),10,'B',gris,True)
    line(49);txt(40,93,title,32,'S');txt(40,120,sub,13,'R',gris)
    line(633)
    txt(40,655,'© IGN   •   LiDAR HD 0367-6847   /   04.03.2026   •   IGN69      /      Étude du modèle, consultation interne',10,'R',gris)
    txt(880,655,'%02d   /   08'%i,10,'B',vert,True)
def paire(n):
    for x,label,k in [(40,'V40    /    ÉTAT DE DÉPART','avant'),(470,'V41    /    APRÈS RECALAGE','apres')]:
        txt(x,155,label,10,'B',vert if x>40 else gris)
        p.drawImage(str(D/'Images'/(n+'-'+k+'.jpg')),x,H-412,width=410,height=246)
def notes(chiffre,leg,desc,second,exp):
    txt(40,455,chiffre,23,'S',vert)
    txt(40,479,leg,11,'B',gris)
    par(40,509,desc)
    txt(470,456,second,17,'B',encre)
    par(470,487,exp)
    p.showPage()
page(1,'Front est   /   Bilan','Les altitudes du front est','Comparaison sur les mêmes échos du nuage IGN, avant et après correction dans Blender 4.5.')
heads=['Ouvrage','Échos','V40 · méd.','V41 · méd.','V41 · P90','V41 < 20 cm']
X=[40,384,507,624,747,878]
def row(y,vs,head=False):
    for j,(x,s) in enumerate(zip(X,vs)):
        txt(x,y,s,10.6 if head else 12.2,'B'if head or j==3 else 'R',vert if j==3 else gris if head else encre,j!=0)
    line(y+11)
row(166,heads,True)
def serie(k):
    t=m[k];a,b=t['avant'],t['apres']
    return [a['n'],a['abs'],b['abs'],b['p90'],b['moins20']]
rows=[('Basse   /   plateforme et bords',stat(group('L01'))),('Nouvelle Terrasse   /   L02',stat(group('L02'))),('Maison 035   /   L03',stat(group('L03'))),('Verger   /   L06',stat(group('L06'))),('Boucle   /   parapet',serie('parapet')),('Boucle   /   guérite',serie('guérite')),('Boucle   /   toit du logis',serie('toit du logis')),('Boucle   /   chemin de ronde',serie('ronde')),('Liberté   /   fond de cour',[142,1.67,lib['apres']['mediane_absolue_m'],lib['apres']['p90_absolu_m'],None])]
for j,(titre,(n,a,b,q,r))in enumerate(rows):
    row(199+j*33,[titre,f'{n:,}'.replace(',',' '),fr(a,3)+' m',fr(b,3)+' m',fr(q,3)+' m',fr(100*r,1)+' %' if r!=None else 'n. c.'])
txt(40,512,'Comment lire les chiffres',14,'B')
par(40,536,'Chaque écart est la distance verticale absolue entre le modèle et le retour laser. La médiane partage les valeurs en deux. Le P90 indique la limite sous laquelle se trouvent 90 % des écarts. La part sous 20 cm n’a pas été calculée pour la Liberté.',404,11.4,16)
txt(470,512,'Ce que le contrôle établit',14,'B')
par(470,536,'Le relevé sert au calage et au contrôle. Les petits écarts mesurent la concordance avec ces points. Ils ne donnent pas la précision absolue de la restitution. Les images comparent la géométrie isolée en lumière fixe, avec des matériaux de lecture.',406,11.4,16)
p.showPage()
page(2,'Remparts   /   Boucle','Tour Boucle, côté baie','La reconstruction de la PR 40 a été reprise sur le master des murets de la PR 41.')
paire('Boucle')
notes('18,00 → 17,93 m IGN69','Niveau de référence du bastion de la PR 40','La première reconstruction plaçait le parapet environ 7 cm trop haut en médiane. Le niveau du bastion baisse de 7 cm. Le faîte du logis reste à 28,30 m et les souches conservent leurs cotes absolues.','Deux retours contrôlés en coupe','À 11,14 m, le nouveau mur rejoint les deux courtines existantes. Les anciens supports du pavage et de la guérite sont masqués localement. Le P90 de la guérite reste élevé aux ruptures de hauteur. Sa forme et ses rives demandent une vue oblique plus proche.')
page(3,'Remparts   /   L01','Tour Basse, deux niveaux distincts','La grande anomalie de 4,18 m se trouvait ici. La tour Boucle est située plus au nord.')
paire('Basse')
notes('4,18 m → 1,5 cm','Erreur absolue médiane sur 2 437 échos','Le pavage à 16,76 m traversait toute la tour. La nouvelle plateforme suit la légère pente du relevé autour de 12,56 m. Le parapet, ses six ouvertures et les grilles sont des ouvrages distincts.','Le bord reste le point sensible','Sur 786 premiers retours au centre, la médiane tombe à 1 cm. Le P90 atteint encore 92 cm sur l’ensemble de la zone. Le décalage d’un rayon près d’un merlon ou du mur haut peut changer de plusieurs mètres la hauteur rencontrée.')
page(4,'Remparts   /   Circulation','Le chemin de ronde derrière la tour','Le passage haut reste du côté de la ville. La caméra des remparts suit ce niveau.')
paire('Retour')
notes('17,34 m','Longueur de la courtine haute reconstruite','Sur 1 740 sondages de crête, le plus grand saut vertical entre deux voisins est de 2,2 cm. Les 283 positions de caméra contrôlées à la tour Basse ont un sol sous elles et gardent au moins 82 cm de recul.','Trajet alternatif dans Blender','À la tour Boucle, les 471 positions ont un appui sous la caméra. Sur 1 881 échantillons, la marge minimale est de 50 cm. La caméra V41 est disponible dans la scène. La caméra active du master et le film existant restent inchangés.')
page(5,'Bourg   /   L02 et L03','Rives de toiture et palier','Les faisceaux traversaient les lacunes du bâti jusqu’au terrain, plusieurs mètres plus bas.')
paire('Toits')
notes('6,70 m → 3,5 cm','Erreur absolue médiane à la Nouvelle Terrasse','Les premières reprises laissaient 195 écarts supérieurs à 2 m. Le prolongement des pans aux extrémités en laisse neuf sur 726 retours. Le retrait près des baies préserve les ouvertures.','Maison 035','Sur 199 échos, l’erreur absolue médiane passe de 11,74 m à 7,1 cm. Deux niveaux restituent le palier et la couverture. Les appuis et les assemblages cachés relèvent de l’interprétation. Les rues voisines restent à leur niveau.')
page(6,'Bourg   /   L06','Un toit au-dessus du verger','Les deux bandes de vol dessinent des rampants qui se rejoignent près de 43 m IGN69.')
paire('Verger')
notes('5,26 m → 8,4 cm','Erreur absolue médiane sur 355 échos de L06','L’axe du toit est ajusté sur 1 429 retours de l’emprise élargie. Les ruptures de pente se retrouvent des deux côtés du faîte. Les murs, ouvertures et ferrures sont une hypothèse à vérifier sur photos.','Une assise en retrait','En plan, les parties basses restent à 86 cm des pavés et des marches et à 20 cm du muret le plus proche dans l’extrait contrôlé. Les trois objets L06 peuvent être isolés pour relire les élévations sans déplacer le jardin.')
page(7,'Remparts   /   Liberté','Tour de la Liberté, fond de cour','Les deux niveaux apparaissent dans le relevé. Leur moyenne aurait déplacé la coursive à tort.')
paire('Liberte')
notes('1,67 m → 1,2 cm','Erreur absolue médiane sur 142 retours bas','Les bandes 21 et 22 donnent respectivement 7,72 m et 7,71 m au fond de la cour. Le dallage ajouté compte 124 pierres sur une emprise de 31,8 m². Le tracé des joints est interprété.','Coursive conservée','Aux 284 emplacements mesurés sur la coursive, le niveau de la maquette est identique avant et après intervention. La valeur médiane du modèle est de 16,16 m, pour 16,17 m au laser.')
page(8,'Contrôle   /   Écarts résiduels','Où regarder ensuite','Chaque point représente un premier retour classé bâti. Le nord est en haut, les deux fenêtres ont la même échelle.')
for j,(titre,tag,X0,Y0)in enumerate([('Tour Basse et toitures',['L01','L02','L03'],134,-28),('Nord-est de la Merveille',['L08','L14'],42,47)]):
    x=40+430*j;txt(x,165,titre,14,'B')
    p.setFillColor(col('#e9efea'));p.rect(x,H-449,410,266,stroke=0,fill=1)
    g=[d for d in data if d['zone']in tag]
    for d in sorted(g,key=lambda d:abs(float(d['delta41']))):
        u=x+205+(float(d['x'])-X0)*8.55;v=316-(float(d['y'])-Y0)*8.55
        e=abs(float(d['delta41']))
        p.setFillColor(col(vert if e<.2 else '#cd912e' if e<2 else rose))
        p.circle(u,H-v,1.05 if e<2 else 1.4,stroke=0,fill=1)
    for k,i,jj in ([('L01',302,385),('L02',65,238),('L03',225,213)]if not j else [('L08',136,300),('L14',250,334)]):
        txt(x+i,jj,k,11,'B')
    line(429,x+14,x+56.75,gris);txt(x+14,423,'5 m',9,c=gris)
for x,t,k in [(40,'Moins de 20 cm',vert),(207,'De 20 cm à moins de 2 m','#9e6917'),(485,'2 m ou plus',rose)]:
    txt(x,475,'●  '+t,11,'B',k)
txt(40,515,'Priorité aux changements de niveau',14,'B')
par(40,539,'Les points rouges de L01 se concentrent en bordure de la plateforme. Une coupe transversale et des vues latérales permettront de séparer les effets de position des écarts réels de hauteur. L02 et L03 gardent respectivement neuf et quatre écarts de plus de 2 m.',407,11.3,16)
txt(470,515,'Deux zones laissées en place',14,'B')
par(470,539,'L08 et L14 gardent des médianes de 8,27 m et 5,37 m. Plusieurs rayons aboutissent sur des marches ou sur le terrain sous un retour haut. Il faut relever la structure au-dessus du passage avant de décider de la forme du raccord. Les groupes de l’audit complet figurent dans ecarts.csv.',409,11.3,16)
p.showPage();p.save()
