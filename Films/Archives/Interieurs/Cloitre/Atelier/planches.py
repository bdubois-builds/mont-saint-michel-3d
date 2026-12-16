"""Plan et deux coupes métriques imprimables au format A3 horizontal."""
from pathlib import Path
import json,os,math
from reportlab.pdfgen.canvas import Canvas
from reportlab.lib.colors import HexColor
from reportlab.pdfbase.pdfmetrics import registerFont,stringWidth
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.lib.units import mm
p=Path(__file__).resolve().parents[1]
r=json.loads((p/'Releve-HT.json').read_text())
traits=r['lignes']
for n,f in [('s','Sans-Regular'),('b','Sans-Bold'),('r','Serif-Regular')]:
    registerFont(TTFont(n,str(Path(os.environ.get('NOTO','/usr/share/fonts/truetype/noto'))/('Noto'+f+'.ttf'))))
out=p/'Plan-et-coupes.pdf'
c=Canvas(str(out),pagesize=(420*mm,297*mm),pageCompression=1)
c.setTitle('Cloître et réfectoire • plan et coupes de la scène 27')
c.setAuthor('Projet Mont-Saint-Michel 3D')
encre='#183940';gris='#516760';ocre='#A84821';fond='#FAF8F2';filet='#C5CEC7'
def point(x,y):return x*mm,(297-y)*mm
def trait(a,b,couleur=filet,w=.20):
    c.setStrokeColor(HexColor(couleur));c.setLineWidth(w*mm);c.line(*point(*a),*point(*b))
def texte(x,y,m,f='s',s=10,color=encre,ancrage=0):
    longueur=stringWidth(m,f,s)/mm
    xx=x-longueur*ancrage
    assert xx>=5 and xx+longueur<415,(m,xx,longueur)
    c.setFont(f,s);c.setFillColor(HexColor(color));c.drawString(*point(xx,y),m)
def feuille(i,t,a):
    c.setFillColor(HexColor(fond));c.rect(0,0,420*mm,297*mm,stroke=0,fill=1)
    texte(16,14,'MONT-SAINT-MICHEL     /     LA MERVEILLE      /      CLOÎTRE ET RÉFECTOIRE','b',10,ocre)
    texte(404,14,'RELEVÉ DU MODÈLE     /     V05–06     /     0'+str(i),'b',10,ocre,1)
    trait((16,19),(404,19));texte(15.6,33,t,'r',26);texte(16,42,a,'s',11,gris)
    trait((16,276),(404,276))
    texte(16,285,'BLENDER 4.5 LTS     /     SCÈNE 27      •      Mesures du modèle en mètres. Imprimer en A3 à 100 %, sans ajustement.','s',9,gris)
    texte(404,285,'PROJET MONT-SAINT-MICHEL 3D     /     CC BY 4.0','b',9,gris,1)
def echelle(x,y,n,s):
    for j in range(2):
        a=x+j*n*s*.5;b=a+n*s*.5
        trait((a,y),(b,y),encre if not j else gris,1)
        trait((a,y),(a,y-2),encre)
    trait((b,y),(b,y-2),encre)
    texte(x,y-4,'0','s',8);texte(b,y-4,f'{n} m','s',8,encre,1)
def trace(vues,proj,col,w):
    c.setLineJoin(1);c.setLineCap(1);c.setLineWidth(w*mm);c.setStrokeColor(HexColor(col))
    path=c.beginPath()
    for l in vues:
        path.moveTo(*point(*proj(*l[0])))
        for a in l[1:]:path.lineTo(*point(*proj(*a)))
    c.drawPath(path)
def axe(a,b,n):
    c.saveState();c.setDash(4,2);trait(a,b,ocre,.35);c.restoreState()
    for pos in (a,b):
        c.setFillColor(HexColor(ocre));c.circle(*point(*pos),2.5*mm,stroke=0,fill=1)
        texte(pos[0],pos[1]+1.1,n,'b',9,'#FFFFFF',.5)
def cote(a,b,t,vertical=False):
    trait(a,b,ocre,.27)
    for x,y in [a,b]:
        trait((x-1.1,y+1.1),(x+1.1,y-1.1),ocre,.29)
    x=(a[0]+b[0])/2;y=(a[1]+b[1])/2
    if vertical:texte(x+2.3,y,t,'b',10,ocre)
    else:texte(x,y-2.5,t,'b',10,ocre,.5)
def notes(x,titre,lignes):
    texte(x,241,titre,'r',15)
    for i,m in enumerate(lignes):texte(x,250+i*6.2,m,'s',10,gris)
feuille(1,'La galerie orientale et les tables','Coupe du niveau haut à 1,20 m au-dessus du sol. Les tables et les bancs sont représentés sur deux calques distincts.')
proj=lambda x,y,*_: (113+5*x,141-5*y)
for x in range(-10,51,10):
    a,y=proj(x,0);trait((a,69),(a,211),'#E4E4DA',.13);texte(a,66,str(x),'s',8,gris,.5)
for y in [-10,0,10]:
    x,b=proj(0,y);trait((33,b),(383,b),'#E4E4DA',.13);texte(29,b+1,str(y),'s',8,gris,1)
trace(traits['plan'],proj,encre,.22)
for k in ('table','banc'):trace(traits[k],proj,'#819791',.18)
trace([r['trajet_HT']],proj,fond,1.35);trace([r['trajet_HT']],proj,ocre,.59)
for f in [1,397,529,1297]:
    xy=proj(*r['trajet_HT'][f-1]);c.setFillColor(HexColor(ocre));c.circle(*point(*xy),1.04*mm,stroke=0,fill=1)
axe(proj(10.28,3.49),proj(19.90,3.49),'A')
axe(proj(15.45,1.20),proj(15.45,5.78),'B')
texte(112,146,'Préau','r',13,gris,.5);texte(280,136,'Réfectoire','r',13,gris,.5)
texte(16,55,'PLAN XY    /    1:200','b',10,ocre);echelle(348,222,10,5)
trait((16,230),(404,230))
notes(16,'01    Le parcours',['Le trait ocre suit les 40 m du raccord.','Le départ longe le bord est du préau.','Le demi-tour reprend la visite des Hôtes.'])
notes(151,'02    Le repère des Hôtes',['Origine verticale HT à 69,36 m dans le modèle.','Sol à +9,00 m. Plan à +10,20 m.','Le haut du dessin suit l’axe Y local.'])
notes(286,'03    Pour la superposition',['Plan-XY.dxf conserve les axes A–A et B–B.','Les tables sont coupées à +9,744 m.','Les bancs sont coupés à +9,430 m.'])
c.showPage()
feuille(2,'La traversée du pignon ouest','Deux coupes orthogonales du passage. Les niveaux indiqués sont relatifs aux dalles de la salle des Hôtes.')
texte(16,57,'A–A     /     COUPE LONGITUDINALE     /     1:50','b',10,ocre)
texte(245,57,'B–B     /     COUPE TRANSVERSALE     /     1:25','b',10,ocre)
trait((227,53),(227,223))
A=lambda x,z:(20+(x-10.28)*20,192-(z-9)*20)
B=lambda y,z:(322+(y-3.49)*40,201-(z-9)*40)
for z in [9,10,11,12,13,14]:
    y=A(12,z)[1];trait((18,y),(213,y),'#E1E1D8',.13);texte(214,y+1,'+'+str(z),'s',8,gris)
    if z<13:
        y=B(3,z)[1];trait((254,y),(397,y),'#E1E1D8',.13);texte(400,y+1,'+'+str(z),'s',8,gris)
trace(traits['long'],A,encre,.218);trace(traits['travers'],B,encre,.21)
cote(B(2.722,10.2),B(4.2595,10.2),'1,54 m')
cote(B(4.97,9),B(4.97,11.784),'2,78 m',True)
for z in (9,11.784):trait(B(3.49,z),B(5.06,z),ocre,.13)
texte(68,158,'Galerie','r',12,gris,.5);texte(190,158,'Réfectoire','r',12,gris,.5)
axe(A(15.45,8.58),A(15.45,13.25),'B')
echelle(19,220,2,20);echelle(248,220,1,40)
trait((16,230),(404,230))
notes(16,'A–A    À travers le mur',['Plan vertical à Y = 3,49 m.','Le sol est continu. La sous-face de la voûte','descend à la traversée du pignon.'])
notes(151,'B–B    Sous les claveaux',['Plan vertical à X = 15,45 m.','La largeur à +10,20 m inclut les deux','parements. Les cotes sont arrondies.'])
notes(286,'Limite de la restitution',['Les traits proviennent des maillages de base,','avant arrondi des arêtes. Profondeur des','joints et appareillage sont interprétés.'])
c.showPage();c.save()
