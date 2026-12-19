"""Carnet de contrôle à partir des dix rendus et des tableaux du chantier."""
from prepare import *
import base64
from reportlab.pdfgen import canvas
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.lib.colors import HexColor as col
from reportlab.lib.utils import simpleSplit
vues=[
('Saint-Pierre','Saint-Pierre','M12','Les deux rangées se recoupaient sur les cinq paires mesurées. Le dessus suit désormais le virage en une seule largeur. Le parement en relief reste en place côté chemin.'),
('Grande-Rue','Grande Rue','M63','Le raccord en T, à droite, est plein. Les deux lignes qui se croisaient ont une couverture commune. La maçonnerie plus basse au premier plan reste indépendante.'),
('Jardin','Jardin sud, côté baie','M57','La fente longitudinale entre les dalles disparaît. Les joints transversaux sont un relief de surface. Le mur en retour rejoint le parement sous le couronnement.'),
('Chatelet','Escalier du nord-est','M03','Le doublon longeait le bord supérieur de l’escalier, à gauche. La reprise conserve les deux rives du passage et les marches existantes.'),
('Passage','Passage au sud du bourg','M02','Les deux couvertures décalées formaient une arête le long de la pente. La nouvelle tablette suit les changements de direction et rejoint le retour haut.')]
for n,f in [('R','DejaVuSans'),('B','DejaVuSans-Bold'),('S','DejaVuSerif')]:
    pdfmetrics.registerFont(TTFont(n,'/usr/share/fonts/truetype/dejavu/'+f+'.ttf'))
W,H=760,900
p=canvas.Canvas(str(root/'Murs-V40.pdf'),pagesize=(W,H))
p.setTitle('Mont-Saint-Michel • Murs et raccords • V40')
fond='#F8F6EF';encre='#172F30';acier='#46605C';or1='#A04324';vert='#00695B';gris='#C7CCC1'
def txt(x,y,t,s=11,f='R',color=encre):
    p.setFillColor(col(color));p.setFont(f,s);p.drawString(x,H-y,t)
def filet(x,y,X,Y,c=gris,w=.6):
    p.setLineWidth(w);p.setStrokeColor(col(c));p.line(x,H-y,X,H-Y)
def bloc(x,y,t,l,s=11,c=acier):
    for i,a in enumerate(simpleSplit(t,'R',s,l)):txt(x,y+1.48*s*i,a,s,'R',c)
def page(i,t):
    p.setFillColor(col(fond));p.rect(0,0,W,H,fill=1,stroke=0)
    txt(36,35,'MONT-SAINT-MICHEL    /    ATELIER DE RESTITUTION',10,'B',vert)
    txt(624,35,'BLENDER    V40',10,'B',vert);filet(36,49,724,49)
    txt(36,90,t,29,'S')
    filet(36,855,724,855);txt(36,879,'MAÇONNERIES EXTÉRIEURES     /     DOSSIER DE CONTRÔLE',9,'B',acier);txt(681,879,'%02d / 04'%i,9,'B',acier)
def image(nom,mode,x,y,w):
    p.drawImage(str(root/'Images'/(nom+'-'+mode+'.jpg')),x,H-y-w*9/16,w,w*9/16)
page(1,'Murs doubles et raccords')
bloc(36,120,'Les 87 intersections parallèles confirmées dans le diagnostic initial ont été reprises. Le contrôle sur le fichier rouvert distingue les raccords de bout, les ressauts et les murs qui bordent des niveaux différents.',683,12)
for i,(n,v) in enumerate([('182','secteurs examinés'),('126','volumes fermés'),('313','liaisons contrôlées'),('17','ressauts conservés')]):
    x=36+i*175;txt(x,204,n,31,'S',vert);txt(x,224,v,10,'B')
filet(36,242,724,242)
txt(36,271,'Emprise des reprises',18,'S')
K={int(x) for r in table('lots.csv') for x in r['sources'].split()}
T=np.vstack(list(ends.values()))[:,:2];lo,hi=T.min(0),T.max(0);scale=min(395/(hi-lo)[0],331/(hi-lo)[1])
def pt(x,y):return 238+(x-(lo+hi)[0]*.5)*scale,470-(y-(lo+hi)[1]*.5)*scale
for sel in [False,True]:
    for i,(a,b) in ends.items():
        if (i in K)==sel:filet(*pt(*a[:2]),*pt(*b[:2]),vert if sel else '#BCBEB4',1.5 if sel else 1.1)
for j,(_,title,z,_) in enumerate(vues):
    a=zones[z];x,y=pt(float(a['x']),float(a['y']))
    dx,dy=[(16,-8),(18,8),(-8,18),(0,-15),(6,14)][j];filet(x,y,x+dx,y+dy,or1,1);x+=dx;y+=dy
    p.setFillColor(col(or1));p.circle(x,H-y,9,fill=1,stroke=0);txt(x-3.2,y+3.3,str(j+1),9,'B',fond)
    txt(462,315+38*j,'%02d'%(j+1),10,'B',or1);txt(488,315+38*j,title,11,'B')
    txt(488,329+38*j,z+'   /   '+str(a['collisions'])+' intersections',9,'R',acier)
filet(460,506,722,506)
for n,(a,b) in enumerate([('Axes repris',vert),('Axes conservés','#A3A599')]):
    filet(463,535+n*22,483,535+n*22,b,2.5);txt(494,539+n*22,a,10,'R')
bloc(462,594,'Nord en haut. Les repères indiquent les secteurs des cinq comparaisons. Le plan montre le réseau de murets initial.',248,10)
filet(36,668,724,668);txt(36,704,'Ce que vérifie la V40',18,'S')
bloc(36,731,'Sur 4 282 tronçons du réseau initial, 1 475 sont masqués de manière réversible. Les 2 807 autres ont été comparés sommet par sommet. Les 126 volumes de remplacement ont été testés séparément. Les 17 ressauts atteignent 1,44 m et restent à confronter aux vues sur place.',685,11)
bloc(36,806,'Base de comparaison • V39 avec la variante du jardin sud. Les images suivantes montrent la géométrie isolée sous éclairage constant. Les matériaux de contrôle facilitent la lecture des joints.',685,10)
p.showPage()
for i in range(3):
    page(i+2,['Saint-Pierre et la Grande Rue','Du jardin à l’escalier','La pente et les retours'][i])
    for j,(nom,t,z,leg) in enumerate(vues[2*i:2*i+2]):
        y=137+366*j
        txt(36,y,'%02d'%(2*i+j+1),11,'B',or1);txt(63,y,t,17,'S');txt(680,y,z,11,'B',vert)
        for x,mode,label in [(36,'avant','AVANT'),(386,'apres','APRÈS')]:
            txt(x,y+23,label,9,'B',acier if x<100 else vert)
            image(nom,mode,x,y+33,338)
        bloc(36,y+248,leg,678,11)
        if not j:filet(36,y+310,724,y+310)
    if i==2:
        txt(36,503,'Lecture des raccords',18,'S')
        for j,(a,b)in enumerate([('296 raccords de niveau','Le contrôle a retrouvé la cote du mur voisin à l’axe de jonction. Les 17 autres appuis forment des ressauts verticaux. Aucun des 313 raccords ne présente de vide en plan.'),
        ('292 contacts résiduels','Les 290 emboîtements de bout et deux retours transversaux dépassent 50 cm² de contact projeté. Les deux retours concernent M10522 et M38717. Aucun contact de cette taille entre volumes neufs.'),
        ('Deux passages contrôlés','Aucun ajout ne coupe les segments témoins de 0,99 m au perron et de 1,80 m dans la galerie. Le contrôle porte sur le tracé de ces deux segments.'),
        ('Portée du contrôle','Les cotes sont celles du modèle. Cette reprise ne valide ni les altitudes IGN ni la restitution historique. Le dossier de mesures permet de reprendre chaque décision.')]):
            y=536+j*76;txt(36,y,a,11,'B',vert);bloc(36,y+18,b,681,10.3)
    p.showPage()
p.save()

def img(k,m):
    return 'data:image/jpeg;base64,'+base64.b64encode((root/'Images'/(k+'-'+m+'.jpg')).read_bytes()).decode()
doc="""<!doctype html><html lang="fr"><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">
<title>Raccords du Mont · V40</title>
<style>
*{box-sizing:border-box}body{background:#f8f6ef;color:#172f30;margin:0 auto;max-width:1100px;padding:3vw 4vw;font:16px/1.45 system-ui}h1{font:normal clamp(31px,4vw,50px) Georgia;margin:12px 0 22px}header,small{color:#00695b;letter-spacing:2px;font:bold 11px system-ui}
nav{display:flex;gap:7px;flex-wrap:wrap}button{cursor:pointer;font:inherit;font-size:14px;border:1px solid #b9c9c3;background:transparent;color:#173d35;padding:8px 12px;border-radius:4px}button[aria-pressed=true]{color:white;background:#00695b;border-color:#00695b}
figure{margin:20px 0 0}section{position:relative;aspect-ratio:16/9;background:#e6e4df;--pos:50%;overflow:hidden}
img{position:absolute;width:100%;height:100%;inset:0}#avant{clip-path:inset(0 calc(100% - var(--pos)) 0 0)}
i{position:absolute;top:0;bottom:0;width:2px;left:var(--pos);background:white;box-shadow:0 0 3px #202020}
b{position:absolute;top:10px;left:10px;padding:6px 9px;background:#102e2bcc;color:white;letter-spacing:1.5px;font-size:11px}b+b{left:auto;right:10px}
input{cursor:ew-resize;width:100%;accent-color:#00695b;margin:14px 0}p{margin:.3em 0 1em;max-width:82ch}footer{border-top:1px solid #c7ccc1;color:#46605c;padding-top:.8em;font-size:13px}</style>
<header>MONT-SAINT-MICHEL &nbsp; / &nbsp; BLENDER V40</header><h1>Murs et raccords</h1><nav aria-label="Secteur"></nav>
<figure><section><img id="apres" alt="Après la reprise"><img id="avant" alt="Avant la reprise"><i></i><b>AVANT</b><b>APRÈS</b></section>
<input type="range" aria-label="Proportion de la vue avant travaux" value="50" min="0" max="100">
<figcaption aria-live="polite"><small></small><p></p></figcaption></figure>
<footer>Déplacez le curseur pour comparer les maçonneries au même cadrage. Vues de contrôle Cycles, matériaux de lecture communs. Le terrain est simplifié, les autres bâtiments et les plantations sont masqués.</footer>
<script>const serie="""+json.dumps([[t,z,l,img(n,'avant'),img(n,'apres')]for n,t,z,l in vues],ensure_ascii=False)+""";
const q=s=>document.querySelector(s);
function choisir(i){let [t,z,l,a,b]=serie[i];q('#avant').src=a;q('#apres').src=b;q('small').textContent=z+'  /  '+t.toUpperCase();q('p').textContent=l;Array.from(q('nav').children).forEach((m,j)=>m.setAttribute('aria-pressed',String(i===j)))}
serie.forEach(([t],i)=>{let b=document.createElement('button');b.textContent=t;b.onclick=()=>choisir(i);q('nav').appendChild(b)});
q('input').oninput=e=>q('section').style.setProperty('--pos',e.target.value+'%');choisir(0);
</script></html>"""
(root/'Comparer.html').write_text(doc)
