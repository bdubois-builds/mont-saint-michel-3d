"""Plan et rapprochements. Exécuter avec Python, ReportLab et les aperçus du fonds photographique."""
from pathlib import Path
import csv,math,ast
from reportlab.pdfgen import canvas
from reportlab.lib.colors import HexColor
from reportlab.pdfbase import pdfmetrics as pm
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.lib.utils import ImageReader

rep=Path(__file__).resolve().parent.parent
images=rep.parent/'Mont-Saint-Michel/Traverse/References/photos/previews/merveille-salle-des-chevaliers'
ref={int(r['libpath'][-7:-4]):r for r in csv.DictReader(open(rep/'References.csv'))}
for nom,police in [('roman','NotoSerif-Regular'),('gras','NotoSans-Bold'),('texte','NotoSans-Regular')]:
    pm.registerFont(TTFont(nom,f'/usr/share/fonts/truetype/noto/{police}.ttf'))
def extraire(f,name):
    src=ast.parse((rep/'Atelier'/f).read_text())
    return next(a.value for a in src.body if isinstance(a,ast.Assign) and a.targets[0].id==name)
cam=ast.literal_eval(extraire('construire.py','CADRAGES'))
ax=[v*math.hypot(1,.104) for v in ast.literal_eval(extraire('metier.py','AX').generators[0].iter)]
x=[-.38]+ax[1:]
y=ast.literal_eval(extraire('metier.py','Y'))
def sud(u):return -19.42+(u+7.94)*.116
W,H=1000,680
c=canvas.Canvas(str(rep/'Salle-des-Chevaliers.pdf'),pagesize=(W,H))
c.setTitle('Salle des Chevaliers | Plan de la maquette et trois comparaisons')
c.setAuthor('Mont-Saint-Michel • La Traversée')
ink='#202e31';pale='#f7f5ef';brown='#944e2c';gris='#4e5f61';bleu='#286175';filet='#c7c9bd';clair='#e1e9e9'
def txt(X,Y,t,sz=13,font='texte',color=ink,cent=0):
    c.setFont(font,sz);c.setFillColor(HexColor(color))
    (c.drawString,c.drawCentredString,c.drawRightString)[cent](X,Y,t)
def lien(X,Y,t,url,sz=10):
    txt(X,Y,t,sz,'texte',bleu)
    c.linkURL(url,(X,Y-3,X+pm.stringWidth(t,'texte',sz),Y+sz+2),relative=0,thickness=0)
def ligne(a,b,k=filet,e=1.):
    c.setStrokeColor(HexColor(k));c.setLineWidth(e);c.line(*a,*b)
def poly(pts,color):
    c.setFillColor(HexColor(color));p=c.beginPath();p.moveTo(*pts[0])
    for pt in pts[1:]:p.lineTo(*pt)
    p.close();c.drawPath(p,fill=1,stroke=0)
def fond(n,titre,sous):
    c.setFillColor(HexColor(pale));c.rect(0,0,W,H,fill=1,stroke=0)
    txt(42,642,'MONT-SAINT-MICHEL     /     LA MERVEILLE     /     SALLE DES CHEVALIERS',10,'gras',brown)
    txt(958,642,'MODÈLE BLENDER     •     0%d  /  04'%n,10,'gras',gris,2)
    ligne((42,628),(958,628))
    txt(40,577,titre,36,'roman')
    txt(43,547,sous,14,'texte',gris)
    ligne((42,48),(958,48))
    txt(42,23,'La Traversée     •     Restitution architecturale     /     Blender 4.5 LTS',10,'texte',gris)
    txt(958,23,'Salle-des-Chevaliers.blend',10,'gras',gris,2)
def bloc(X,Y,lignes,sz=12,step=19,col=ink):
    for j,t in enumerate(lignes):txt(X,Y-j*step,t,sz,'texte',col)

def plan():
    fond(1,'Sous le cloître, la salle des Chevaliers','Plan de la maquette au niveau de la salle. Les diagonales en pointillé indiquent les croisées d’ogives.')
    K=19.1
    def P(u,v):return (586+K*u,535+K*v)
    def L(u,v,w,z,col=ink,ep=1):ligne(P(u,v),P(w,z),col,ep)
    ring=[(x[7],y[0]),(x[0],y[0]),(x[0],y[3]),(x[2],y[3]),(x[2],sud(x[2])),(x[6],sud(x[6])),(x[6],y[3]),(x[7],y[3])]
    poly([P(*a) for a in ring],'#f0ebe1')
    c.setLineCap(2)
    for i,j in zip(ring,ring[1:]+ring[:1]):
        L(*i,*j,ink,9)
    c.setLineCap(0)
    for j in range(4):
        for i in range(7):
            if j==3 and not 2<=i<=5:continue
            a,b=x[i],x[i+1];v=y[j]
            w,u=(y[j+1],)*2 if j!=3 else (sud(a),sud(b))
            c.setDash(2,2)
            L(a,v,b,u,'#babcb2',.73);L(b,v,a,w,'#babcb2',.73)
            c.setDash()
            if j and (j<3 or 2<=i<=5):L(a,v,b,v,'#cecabc',.75)
            if i and (j<3 or 2<i<=5):L(a,v,a,w,'#cecabc',.75)
    for i in range(7):
        u=(ax[i]+ax[i+1])/2-(.664 if i==0 else 0)
        L(u-1,y[0],u+1,y[0],clair,10);L(u-1,y[0],u+1,y[0],bleu,2)
        txt(*P(u,-.97),str(i+1),10,'gras',gris,1)
    for j,v in enumerate(y):
        for i,u in enumerate(x):
            libre=(j in (1,2) and 0<i<7) or (j==3 and 3<=i<=5)
            if j==0 and i in [2,6]:
                L(u-1.66,v-.75,u+1.66,v-.75,brown,22)
                L(u-1.28,v-1.03,u+1.28,v-1.03,'#f0ebe1',12)
            else:
                c.setFillColor(HexColor(ink))
                c.circle(*P(u,v),7.1 if libre else 4.8,fill=1,stroke=0)
    for v,r in ((-8.515,1.996),(-14.07,.434)):
        L(x[7],v-r,x[7],v+r,clair,10);L(x[7],v-r,x[7],v+r,bleu,2)
    for j,v in [(7,-15.96),(7,-4.01),(0,-4.04),(2,-18.62)]:
        L(x[j],v-.47,x[j],v+.47,'#cc9974',9)
    for a,b,v in [(-23.33,-22.15,-17.86),(-22.15,-18.04,-19.2),(-18.04,-7.94,-17.86)]:
        poly([P(a,v),P(b,v),P(b,sud(b)+.23),P(a,sud(a)+.23)],'#ddd1bd')
        L(a,v,b,v,gris,1.4)
    for i in range(10):
        L(-22.15+.29*i,-19.2,-22.15+.29*i,-17.86,gris,.9)
    # Légende incluse sous le retour est
    for a,t,k in [(448,'Baie',bleu),(505,'Porte','#cc9974')]:
        ligne((a,165),(a+10,165),k,5)
        txt(a+15,162,t,9.5,'texte',gris)
    ligne((448,143),(458,143),brown,5)
    txt(463,140,'Cheminée',9.5,'texte',gris)
    txt(67,516,'N',10,'gras',ink)
    for i in [1,3,9]:
        nom,(px,py,_),(vx,vy,_),_=cam[i-1]
        phi=math.atan2(vy-py,vx-px)
        poly([P(px+rr*math.cos(phi+delta),py+rr*math.sin(phi+delta)) for rr,delta in [(0,0),(1.62,-.24),(1.62,.24)]],brown)
        c.setFillColor(HexColor(brown));c.circle(*P(px,py),11,fill=1,stroke=0)
        X,Y=P(px,py);txt(X,Y-3.4,f'{i:02d}',9,'gras',pale,1)
    txt(66,93,'OUEST',9,'gras',gris);txt(579,93,'EST',9,'gras',gris,2)
    ligne((242,95),(242+5*K,95),ink,2)
    for i in range(6):ligne((242+i*K,90),(242+i*K,100),ink,1)
    txt(235,91,'0',10,'texte',gris,2);txt(349,91,'5 m',10,'texte',gris)
    ligne((610,78),(610,518))
    for Y,lab,ss in [(495,'Sept travées au nord',['Les deux cheminées se placent sur les axes','qui séparent les travées 2 et 3, puis 6 et 7.','Les baies 4 et 5 sont des oculi.']),
                    (382,'Quatre vaisseaux inégaux',['Les trois files comptent 6, 6 et 3 piles libres.','Les autres supports sont engagés dans les','murs ou intégrés aux départs des voûtes.']),
                    (268,'Galerie méridionale',['La volée ouest mène au passage en biais,','à 1,86 m au-dessus du sol. Les bancs et la','balustrade suivent les vues contemporaines.'])]:
        txt(637,Y,lab,17,'roman',ink)
        bloc(637,Y-25,ss,12.2,18,gris)
    txt(637,158,'REPÈRES DE PRISE DE VUE',10,'gras',brown)
    for j,(num,lib) in enumerate([('01','Cheminée et grand jour'),('09','Vers la lancette ouest'),('03','Depuis la galerie sud')]):
        v=136-j*19
        txt(637,v,num,11.5,'gras',brown)
        txt(666,v,lib,12,'texte',ink)
        txt(928,v,'p. '+str(j+2),11.5,'texte',gris,2)
    lien(66,64,'Édouard Corroyer, Description de l’abbaye du Mont-Saint-Michel (1877), fig. 16, 59, 63 et 65.','https://archive.org/details/descriptiondelab00corr',9.4)
    txt(637,65,'Les cotes de la restitution restent estimatives.',10,'texte',gris)
    c.showPage()

def montrer(path,x,y,w,h):
    im=ImageReader(str(path));p,q=im.getSize()
    a=min(w/p,h/q)
    c.drawImage(str(path),x+(w-a*p)*.5,y+h-a*q,p*a,q*a)
    return y+h-a*q

def rapprochement(n,idx,r,titre,intro,texte,ecart):
    fond(n,titre,intro)
    txt(43,498,f'BLENDER     /     CAMÉRA  {idx:02d}',11,'gras',brown)
    txt(644,498,f'PHOTOGRAPHIE     /     RÉFÉRENCE  {r:03d}',11,'gras',brown)
    photo=ref[r]
    montrer(rep/'Rendus'/f'Vue-{idx:02d}.jpg',42,120,581,363)
    v=montrer(images/Path(photo['libpath']).name,644,209,314,274)
    lien(644,v-18,f"{photo['author']}  •  Wikimedia Commons",photo['page_url'])
    lien(644,v-33,photo['license'],photo['license_url'],9)
    txt(644,v-64,'DANS LA MAQUETTE',10,'gras',brown)
    bloc(644,v-84,texte,12,18,ink)
    ligne((42,103),(958,103))
    txt(42,77,'INTERPRÉTATION',10,'gras',brown)
    txt(160,76,ecart,11.4,'texte',gris)
    c.showPage()

plan()
rapprochement(2,1,19,'La cheminée du mur nord',
   'Le regard suit les piles jusqu’à la grande baie ouest. À droite, la hotte remonte entre deux fenêtres.',
   ['Le manteau repose sur deux consoles','courbes. Les petits chapiteaux en haut de','la hotte reçoivent les départs des ogives.','La suie assombrit les pierres du foyer.'],
   'Le profil des moulures et les assises du conduit sont restitués. L’éclairage simule une fin de journée.')
rapprochement(3,9,32,'La perspective de la lancette',
   'Le troisième vaisseau se termine par une fenêtre étroite, au-dessus et à droite de la petite porte.',
   ['Les fûts sont composés de tambours sur','un socle octogonal. Trois dessins de','feuillage alternent sous les tailloirs.','On distingue les joints des voussoirs.'],
   'Les proportions suivent la coupe et la photographie. La hauteur exacte des ouvertures ouest reste à confirmer.')
rapprochement(4,3,3,'Depuis la galerie sud',
   'Ce point de vue en hauteur montre l’écart entre les files de colonnes et la géométrie des voûtes.',
   ['Le passage suit le mur oblique. La rampe','en fer à croisillons revient sur la trémie.','Une porte ferme le passage haut à l’est.','Les bancs sont adossés au soubassement.'],
   'Le nombre de marches et les ferrures sont estimés. Le mobilier d’exposition temporaire a été omis.')
c.save()
