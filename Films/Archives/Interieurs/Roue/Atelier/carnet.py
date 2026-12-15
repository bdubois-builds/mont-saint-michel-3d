"""Dossier de lecture à reconstruire avec Python, ReportLab et le fonds du Mont."""
from pathlib import Path
import ast,math,csv
from reportlab.pdfgen import canvas
from reportlab.lib.colors import HexColor
from reportlab.pdfbase import pdfmetrics as pm
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.lib.utils import ImageReader
from reportlab.lib.utils import simpleSplit
p=Path(__file__).resolve().parent.parent
refs={int(r['libpath'][-7:-4]):r for r in csv.DictReader(open(p/'References.csv'))}
for nom,police in [('roman','NotoSerif-Regular'),('gras','NotoSans-Bold'),('texte','NotoSans-Regular')]:
    pm.registerFont(TTFont(nom,f'/usr/share/fonts/truetype/noto/{police}.ttf'))
def variable(src,nom):
    return ast.literal_eval(next(a.value for a in ast.parse((p/'Atelier'/src).read_text()).body if isinstance(a,ast.Assign) and a.targets[0].id==nom))
vues=variable('roue.py','CADRES')
W=1060;H=700
o=canvas.Canvas(str(p/'Carnet-de-la-Roue.pdf'),pagesize=(W,H),pageCompression=1)
o.setTitle('La salle de la Roue | Mont-Saint-Michel')
o.setAuthor('La Traversée • Études pour le film')
noir='#182623';off='#f6f3eb';gris='#526469';sable='#e4d7c3';ocre='#954221';bleu='#26675d';trait='#cacbc2';ambre='#ecac71'
def rect(x,y,w,h,cl):
    o.setFillColor(HexColor(cl));o.rect(x,y,w,h,stroke=0,fill=1)
def mot(x,y,t,taille=12,face='texte',cl=noir,align=0):
    o.setFont(face,taille);o.setFillColor(HexColor(cl))
    (o.drawString,o.drawCentredString,o.drawRightString)[align](x,y,t)
def ligne(a,b,k=trait,ep=1):
    o.setStrokeColor(HexColor(k));o.setLineWidth(ep);o.line(*a,*b)
def lien(x,y,t,url,sz=10):
    mot(x,y,t,sz,'gras',bleu)
    o.linkURL(url,(x,y-3,x+pm.stringWidth(t,'gras',sz),y+sz+3),relative=0,thickness=0)
def bloc(x,y,largeur,t,taille=13,inter=19,cl=gris):
    lignes=simpleSplit(t,'texte',taille,largeur)
    for i,l in enumerate(lignes):mot(x,y-i*inter,l,taille,'texte',cl)
    return y-len(lignes)*inter
def vue(i):return p/'Rendus'/f'Vue-{i:02d}.jpg'
def image(f,x,y,w,h):
    a,b=ImageReader(str(f)).getSize()
    e=min(w/a,h/b)
    v,w2=a*e,b*e
    o.drawImage(str(f),x+(w-v)/2,y+(h-w2)/2,v,w2)
def entete(i,titre,detail):
    rect(0,0,W,H,off)
    mot(42,660,'MONT-SAINT-MICHEL     /     LA SALLE DE LA ROUE',10,'gras',ocre)
    mot(1018,660,f'ÉTUDE INTÉRIEURE      •      {i:02d}  /  10',10,'gras',gris,2)
    ligne((42,645),(1018,645))
    mot(40,594,titre,35,'roman')
    mot(43,564,detail,13.5,'texte',gris)
    ligne((42,48),(1018,48))
    mot(42,23,'LA TRAVERSÉE     /     ABBAYE     /     ÉTAPE 10',9,'gras',gris)
    mot(1018,23,'Blender 4.5 LTS     •     Cycles',10,'texte',gris,2)
def couverture():
    rect(0,0,W,H,noir)
    image(vue(1),42,166,976,551)
    rect(0,0,W,167,noir)
    mot(42,128,'MONT-SAINT-MICHEL     /     LA TRAVERSÉE     /     ÉTAPE 10',10,'gras',ambre)
    mot(40,68,'La salle de la Roue',42,'roman',off)
    mot(42,34,'Plan de la salle, rapprochements photographiques et parcours de caméra',13,'texte',sable)
    mot(1017,72,'01   /   SOUS LE SAUT-GAULTIER',10,'gras',ambre,2)
    mot(1017,36,'Restitution 3D     •     Niveau intermédiaire',11,'texte',off,2)
    o.showPage()
def rond(x,y,r,teinte,remplir=True,ep=1):
    o.setFillColor(HexColor(teinte));o.setStrokeColor(HexColor(teinte))
    o.setLineWidth(ep)
    o.circle(x,y,r,stroke=not remplir,fill=remplir)
def plan():
    entete(2,'Sous la plateforme du Saut-Gaultier','Le treuil est calé sur la rampe du décor. Deux galeries permettent de voir ses deux faces.')
    k=31.4
    def P(x,y):return 254+x*k,85+y*k
    def B(x,y,w,h,col=noir):rect(*P(x,y),w*k,h*k,col)
    def L(x,y,X,Y,col=gris,e=1):ligne(P(x,y),P(X,Y),col,e)
    rect(42,68,454,465,'#ede8dd')
    B(-5.1,2,11.18,10.6,'#faf8f3')
    B(-1.15,4.71,3.225,6.463,'#a9bcb8');B(2.073,6.464,1.496,2.972,'#a9bcb8')
    for y in (2,12.6):
        B(-5.412,y-(.52 if y==2 else 0),11.91,.52)
    for x,w in [(-3.894,.982),(0,1.65),(4.891,.986)]:
        B(x-w/2,1.468,w,.552,'#b2d5ce');L(x-w/2,1.711,x+w/2,1.711,bleu,1.3)
    for x,w in [(-3.848,1.308),(4.836,1.479)]:B(x-w/2,12.591,w,.56,off)
    B(-5.41,2,.31,10.6);B(6.084,2,.41,10.6)
    for x,l,intervalles in [(-2.65,1.49,[(2,2.794),(6.04,9.146),(11.574,12.6)]),
                             (2.08,1.514,[(2,2.466),(4.83,6.457),(9.443,10.654),(12.218,12.6)])]:
        for a,b in intervalles:B(x,a,l,b-a)
    for x in [-3.873,4.837]:
        for y in (6.195,9.999):
            o.setDash(3,2);L(x-1.25,y,x+1.25,y,gris,.8);o.setDash()
    B(.26,4.95,1.34,6.,'#c58b5c')
    for j in range(25):L(.26,4.95+j*.25,1.6,4.95+j*.25,'#96603c',.65)
    for x in (.315,1.543):L(x,4.95,x,10.95,ocre,1.8)
    B(-1.198,7.72,3.871,.46,ocre)
    B(2.527,6.54,.284,2.82,ocre)
    B(2.273,4.47,1.124,.305,ocre)
    L(.019,.484,.107,7.95,bleu,2.2)
    for j in range(9):L(-.79+j*.111,7.62,-.79+j*.111,8.28,sable,2.35)
    for y in (4.77,11.138):L(-1.16,y,.147,y,ocre,2)
    L(3.655,6.443,3.655,9.466,gris,1.7)
    for j in (1,2,4,7,9,10):
        _,u,v,_=vues[j-1];x,y=P(*u[:2]);h=math.atan2(v[1]-u[1],v[0]-u[0])
        ligne((x,y),(x+20*math.cos(h),y+20*math.sin(h)),bleu,1.8)
        rond(x,y,9,bleu);mot(x,y-3.2,'%02d'%j,8.5,'gras',off,1)
    mot(67,500,'N',11,'gras',gris,1);ligne((67,462),(67,490),gris,1.4)
    for x in (62,72):ligne((67,490),(x,482),gris,1.4)
    mot(71,82,'0',9,'gras',gris);mot(71+2*k,82,'2 m',9,'gras',gris,1)
    for j in range(2):rect(71+k*j,96,k,4,gris if j else ocre)
    mot(266,80,'VERS LE POULAIN',9,'gras',bleu)
    mot(522,514,'LE PLAN DE 1877     /     FIGURE 16',10,'gras',ocre)
    image(p/'Corroyer-fig16-detail.jpg',522,302,239,200)
    bloc(776,475,236,'Dans cet extrait du plan de Corroyer, le nord est à gauche. Le repère C″ désigne les soubassements de la plateforme. Le plan incliné part vers la droite.',12.1,18)
    lien(776,332,'Consulter l’ouvrage en ligne','https://archive.org/details/descriptiondelab00corr')
    ligne((524,279),(1018,279))
    mot(523,251,'LA MAQUETTE     /     NORD EN HAUT',10,'gras',ocre)
    bloc(523,222,482,'Le plan de gauche donne la position des piles et de la trémie. Le rectangle ocre correspond au tambour, le gris-vert au vide de la fosse. Les pastilles numérotées situent six des douze prises de vue.',12.2,18)
    bloc(523,149,480,'Les trois berceaux sont parallèles dans la maquette. Le relevé ancien présente un léger biais. Les largeurs des passages et les débouchés au nord restent approximatifs.',12.2,18)
    o.showPage()

def elevation():
    entete(3,'Du tambour au plan incliné','Coupe schématique de la maquette vue depuis l’ouest. Toutes les cotes sont indicatives et exprimées en mètres.')
    K=57
    def P(y,z):return 165+(12.6-y)*K,185+z*K
    def B(y,z,large,haut,col):rect(*P(y,z),large*K,haut*K,col)
    def L(y,z,y1,z1,col=noir,e=1):ligne(P(y,z),P(y1,z1),col,e)
    B(12.6,0,10.6,5.537,'#e8e4da')
    B(11.173,-1.398,6.463,1.398,'#bfcdc6')
    B(12.845,0,.245,5.77,noir);B(12.845,5.537,11.156,.233,noir)
    B(2,3.465,.961,2.305,noir)
    for y,z,w,h in [(12.845,-.204,1.673,.204),(11.398,-1.619,.228,1.421),(11.398,-1.619,6.905,.224),(4.71,-1.595,.219,1.485),(4.71,-.204,3.662,.204)]:
        B(y,z,w,h,noir)
    x,z=P(7.95,2.03)
    for d,ep,col in [(3,3.8,ocre),(2.86,6,'#a17149'),(1.527,5,'#956339')]:
        rond(x,z,K*d,col,False,ep)
    for i in range(16):
        a=i*math.tau/16
        def Q(d,u=a):return (x+d*K*math.cos(u),z+d*K*math.sin(u))
        ligne(Q(1.53 if i%2 else 0),Q(2.86),ocre,5.3 if i%2 else 6.6)
        if i%4==0:ligne(Q(1.454),Q(1.454,a+math.pi/2),'#906744',3.6)
        rond(*Q(2.844),1.55,noir)
    rond(x,z,.368*K,gris);rond(x,z,.272*K,sable);rond(x,z,.117*K,noir)
    rond(*P(1.31,2.013),.294*K,gris)
    rond(*P(1.31,2.013),.105*K,sable)
    L(7.95,2.36,1.31,2.326,bleu,4.3)
    L(1.31,2.326,1.05,2.213,bleu,4.3);L(1.05,2.213,.21,.108,bleu,4.3)
    mot(*P(3.791,2.69),'Câble de chanvre',11,'gras',bleu)
    mot(877,235,'Vers la rampe',11,'gras',bleu)
    ligne((856,226),(867,235),bleu,1)
    for y,h,h1,texte,cote in [(12.035,-.97,5.03,'Ø 6,00',0),(4.17,0,2.03,'Axe à 2,03',1)]:
        L(y,h,y,h1,ocre,.95)
        for zz in (h,h1):L(y-.11,zz,y+.11,zz,ocre,1.3)
        xx,zz=P(y,(h+h1)/2)
        mot(xx+10,zz-4,texte,11,'gras',ocre)
    L(11.783,5.03,7.93,5.03,ocre,.66)
    L(11.783,-.97,7.93,-.97,ocre,.66)
    mot(120,160,'Dallage',10,'gras',gris,2)
    mot(120,144,'± 0,00',11,'gras',gris,2)
    mot(668,107,'Fond de la fosse à –1,40',11,'gras',gris)
    mot(840,456,'Berceau',11,'gras',gris)
    mot(840,437,'+ 5,54 au faîte',11,'texte',gris)
    mot(43,66,'Caractéristiques du modèle     /     120 planches, 60 tasseaux de marche, 16 rayons par joue et 9 tours de corde. Le mécanisme est fixe.',10.5,'texte',gris)
    o.showPage()

def pagePhoto(n,titre,txt,a,b,obs,hyp):
    r=refs[a]
    photo=p.parent/'Mont-Saint-Michel/Traverse/References/par-zone'/r['libpath']
    entete(n,titre,txt)
    portrait=b in (11,12)
    k,w=(346,352) if portrait else ((309,645) if a==41 else (452,502))
    mot(42,517,f'PHOTOGRAPHIE     /     {a:03d}',10,'gras',bleu)
    mot(64+k,517,f'BLENDER     /     VUE {b:02d}     /     '+vues[b-1][0].upper(),10,'gras',ocre)
    h=404 if portrait or a==41 else 317
    image(photo,42,501-h,k,h);image(vue(b),64+k,501-h,w,h)
    y=501-h-21
    lien(42,y,r['author'].split(' from ')[0]+'   •   source',r['page_url'])
    lien(42+k-93,y,r['license'],r['license_url'])
    if portrait:
        mot(783,455,'REPÈRES VISUELS',10,'gras',bleu)
        bas=bloc(783,420,225,obs,12.3,18.8)
        ligne((783,bas-11),(1014,bas-11))
        mot(783,bas-42,'PART D’INTERPRÉTATION',10,'gras',ocre)
        bloc(783,bas-74,225,hyp,12.3,18.8)
    elif a==41:
        bloc(64+k,y,w,obs+' '+hyp,11.2,16)
    else:
        bloc(42,126,k,obs,12,17.5)
        bloc(64+k,126,w,hyp,12,17.5)
    o.showPage()
def matieres():
    entete(9,'Chanvre, fer et chêne','Le câble est modélisé jusqu’au renvoi qui surplombe le seuil. La lumière rasante en sépare les torons.')
    for x,i in ((42,7),(540,5)):
        mot(x,514,f'VUE  {i:02d}     /     '+vues[i-1][0].upper(),10,'gras',ocre)
        image(vue(i),x,195,478,299)
    bloc(42,163,461,'Le câble comporte trois torons et neuf tours sur la bobine. Le pas de la torsade, le diamètre et le cheminement hors du champ des photos sont estimés. Le câble s’arrête au départ de la rampe.',12.6,19.2)
    bloc(540,163,465,'Les deux chaînes du traîneau retiennent ses longerons. Les quatre galets et les axes sont distincts. Les marques d’usure sont procédurales et le fil du bois suit chaque pièce.',12.6,19.2)
    o.showPage()
def plans():
    entete(10,'Trois regards sur le treuil','Six images de contrôle tirées des trois mouvements de caméra. Les 15 secondes du parcours restent à rendre en vidéo.')
    for j,(a,b,t,st,t2) in enumerate([(1,144,'Le long de la fosse','0 à 6 secondes','Approche du tambour'),
                                    (145,240,'Trois torons','6 à 10 secondes','Gros plan sur le chanvre'),
                                    (241,360,'Au revers du treuil','10 à 15 secondes','Déplacement derrière la grille')]):
        y=381-158*j
        mot(42,y+118,f'0{j+1}    /    {st.upper()}',10,'gras',ocre)
        mot(42,y+78,t,18,'roman')
        mot(42,y+48,t2,11,'texte',gris)
        mot(42,y+19,f'Images {a:03d} à {b:03d}',10,'texte',gris)
        for f,x in [(a,300),(b,667)]:
            image(p/'Cadrages'/f'Image-{f:03d}.jpg',x,y,351,147)
    o.showPage()

couverture()
plan()
elevation()
pagePhoto(4,'Au seuil du poulain','Le câble en diagonale guide le regard vers la bobine. À droite, le traîneau est suspendu contre une pile.',40,11,
 'Le portillon ne couvre qu’une partie de la fosse. Le cerclage suit les deux rives du tambour et le bas de la roue disparaît sous le sol.',
 'Le point de vue et l’angle du câble diffèrent légèrement. La pierre reçoit un jour plus diffus et les traces claires sur la jante sont atténuées.')
pagePhoto(5,'L’autre côté du tambour','Le contre-jour fait ressortir la silhouette des rayons et les deux cercles de liaison.',41,10,
 'Le cadre élargi montre la voûte et le portillon nord.','La lumière sur les planches est plus douce que sur la photographie.')
pagePhoto(6,'La galerie et la porte basse','Deux arcades successives conduisent vers le seuil éclairé. Une lunette sombre occupe le haut du mur.',42,4,
 'Le passage latéral longe la grille et le revers de la roue. À droite, les assises du mur restent visibles jusque dans la pénombre.',
 'La caméra se place dans la galerie, plus près de la roue que sur la photo. Le traîneau entre dans le cadre. Les panneaux de visite et le public sont hors de la restitution.')
pagePhoto(7,'Derrière la grille','La grande pièce de bois verticale vient sous la traverse, au milieu des rayons.',47,12,
 'La grille est en avant du bâti. Le modèle reprend les deux montants, le poteau central, les fers et la traverse au-dessus de l’arbre.',
 'Les dimensions des assemblages, les mortaises et la profondeur de la fosse sont déduites des vues. La lumière de visite est plus chaude que sur la photo.')
pagePhoto(8,'L’arche du palier','Les claveaux de l’arcade encadrent le bâti du treuil. La jante remonte au-delà du sommet de l’ouverture.',43,2,
 'Le jour latéral fait apparaître les renforts entre les cercles et les rayons. Le bois de l’appui ancien est très irrégulier, avec des entailles nettes et des arrachements.',
 'La caméra recule pour garder l’ouverture complète. La maquette simplifie la déformation de la traverse et les fissures du bois. Le point lumineux au sommet provient de l’éclairage de visite.')
matieres()
plans()
o.save()
