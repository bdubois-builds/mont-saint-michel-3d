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
axes=variable('taille.py','AXES')
vues=variable('promenoir.py','CADRES')
W=1060;H=700
o=canvas.Canvas(str(p/'Carnet-du-promenoir.pdf'),pagesize=(W,H),pageCompression=1)
o.setTitle('Le promenoir des moines | Mont-Saint-Michel')
o.setAuthor('La Traversée • Études pour le film')
noir='#152b32';off='#f6f3eb';gris='#526469';sable='#e4d7c3';ocre='#93471f';bleu='#176571';trait='#cacbc2';ambre='#ecac71'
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
    mot(42,660,'MONT-SAINT-MICHEL     /     LE PROMENOIR DES MOINES',10,'gras',ocre)
    mot(1018,660,f'ÉTUDE INTÉRIEURE      •      {i:02d}  /  09',10,'gras',gris,2)
    ligne((42,645),(1018,645))
    mot(40,594,titre,35,'roman')
    mot(43,564,detail,13.5,'texte',gris)
    ligne((42,48),(1018,48))
    mot(42,23,'LA TRAVERSÉE     /     ABBAYE     /     ÉTAPE 13',9,'gras',gris)
    mot(1018,23,'Blender 4.5 LTS     •     Cycles',10,'texte',gris,2)
def couverture():
    rect(0,0,W,H,noir)
    image(vue(9),42,160,976,610)
    rect(0,0,W,167,noir)
    mot(42,128,'MONT-SAINT-MICHEL     /     LA TRAVERSÉE     /     ÉTAPE 13',10,'gras',ambre)
    mot(40,68,'Le promenoir des moines',42,'roman',off)
    mot(42,34,'Plan de la salle, rapprochements photographiques et parcours de caméra',13,'texte',sable)
    mot(1017,72,'09   /   DEPUIS LA GALERIE',10,'gras',ambre,2)
    mot(1017,36,'Restitution 3D     •     Niveau intermédiaire',11,'texte',off,2)
    o.showPage()
def plan():
    entete(2,'Deux nefs sur une file de cinq colonnes','La travée courte à l’ouest et le retour oblique de la paroi sud reprennent le tracé de la figure 35.')
    K=31.5
    def P(x,y):return 107+x*K,406+y*K
    def L(a,b,c,d,col=noir,e=1):ligne(P(a,b),P(c,d),col,e)
    def sud(x):return -3.19 if x<=16.82 else -2.76+(x-21.84)*.081
    rect(*P(0,-3.19),K*26.8,K*6.38,'#eee8dc')
    for i,(a,b) in enumerate(zip(axes,axes[1:])):
        for j in range(2):
            y=3.19 if j==0 else 0
            m,n=(0.,0.) if not j else (sud(a),sud(b))
            o.setDash(2,3)
            L(a,y,b,n,'#b6bcb3',.8);L(b,y,a,m,'#b6bcb3',.8)
            o.setDash()
            L(a,y,b,y,trait);L(b,y,b,n,trait)
    o.setLineCap(2)
    L(0,3.19,26.8,3.19,noir,10)
    L(0,-3.19,0,3.19,noir,10);L(26.8,-2.359,26.8,3.19,noir,10)
    x=0
    for u in [4.648,9.53,14.98]:
        a=u-1.427;b=u+1.427
        L(x,-3.19,a,-3.19,noir,9)
        for g in [a,b]:L(g,-3.19,g,-4.92,noir,9)
        L(a,-4.92,b,-4.92,noir,9);x=b
    L(x,-3.19,16.82,-3.19,noir,9);L(16.82,-3.19,26.8,-2.359,noir,9)
    o.setLineCap(0)
    for u,r in [(1.23,.681),(4.78,.545),(9.31,.562),(13.815,.54)]:
        L(u-r,3.19,u+r,3.19,off,12);L(u-r,3.19,u+r,3.19,bleu,3)
    for u in [15.655,17.963,19.614,22.8]:L(u-.43,3.19,u+.43,3.19,'#ae8568',10)
    for u in [-2.265,2.282]:L(0,u-.568,0,u+.568,off,12)
    L(26.8,.816,26.8,2.39,off,12)
    for u in axes[1:-1]:
        rect(*P(u-.316,-.316),.632*K,.632*K,noir)
        o.setFillColor(HexColor(sable));o.circle(*P(u,0),.206*K,stroke=0,fill=1)
    rect(*P(17.965,-2.77),3.855*K,1.24*K,sable)
    for i in range(15):
        x=17.965+i*3.855/14
        L(x,-1.528,x,-2.775,gris,1)
    L(17.91,-1.444,21.82,-1.444,noir,2)
    mot(*P(19.91,-4.18),'Descente grillée',10,'gras',ocre,1)
    mot(*P(9.53,-5.64),'Trois retraits dans le mur sud',10,'gras',ocre,1)
    mot(*P(7.44,3.95),'NORD     /     QUATRE BAIES',10,'gras',bleu,1)
    mot(*P(0,3.95),'OUEST',10,'gras',gris)
    mot(*P(26.8,3.95),'EST',10,'gras',gris,2)
    for i in [1,2,4,7,9,10]:
        _,(x,y,_),(u,v,_),_=vues[i-1]
        a=math.atan2(v-y,u-x)
        L(x,y,x+.68*math.cos(a),y+.68*math.sin(a),ocre,2.2)
        o.setFillColor(HexColor(ocre));o.circle(*P(x,y),10,stroke=0,fill=1)
        xx,yy=P(x,y);mot(xx,yy-3,str(i).zfill(2),8.7,'gras',off,1)
    mot(43,187,'26,80 m',24,'roman',noir);mot(43,165,'Longueur intérieure',11,'gras',gris)
    mot(282,187,'6,38 m',24,'roman',noir);mot(282,165,'Largeur courante',11,'gras',gris)
    mot(527,187,'2,46 m',24,'roman',noir);mot(527,165,'Sommet du tailloir',11,'gras',gris)
    mot(765,187,'5,05 m',24,'roman',noir);mot(765,165,'Sommet des voûtains',11,'gras',gris)
    ligne((42,147),(1018,147))
    bloc(43,123,954,'Cotes de la maquette, estimées d’après les plans et les proportions visibles sur les photographies. Les pointillés suivent les diagonales des voûtes. Les repères ocre indiquent les caméras et leur direction.',12,18)
    lien(43,70,'Édouard Corroyer, Description de l’abbaye du Mont-Saint-Michel et de ses abords, 1877, fig. 16, 35 et 55.','https://archive.org/details/descriptiondelab00corr')
    o.showPage()
def rapprochement(n,titre,txt,a,b,obs,hyp):
    r=refs[a];photo=p.parent/'Mont-Saint-Michel/Traverse/References/par-zone'/r['libpath']
    entete(n,titre,txt)
    portrait=ImageReader(str(photo)).getSize()[1]>ImageReader(str(photo)).getSize()[0]
    k=310 if portrait else 476
    w=976-20-k
    mot(42,520,f'PHOTOGRAPHIE      /      {a:03d}',10,'gras',bleu)
    mot(62+k,520,f'BLENDER      /      VUE {b:02d}      /      '+vues[b-1][0].upper(),10,'gras',ocre)
    h=390 if portrait else 315
    image(photo,42,501-h,k,h);image(vue(b),62+k,501-h,w,h)
    y=501-h-22
    lien(42,y,r['author'].split(' from ')[0]+'   •   source',r['page_url'])
    lien(42+min(k-108,178),y,r['license'],r['license_url'])
    if portrait:
        bloc(62+k,y+1,w,obs+' '+hyp,11.8,17)
    else:
        bloc(42,130,k,obs,12,18)
        bloc(62+k,130,w,hyp,12,18)
    o.showPage()
def matieres():
    entete(8,'Ce que la lumière révèle','La teinte des murs varie du gris au brun en passant des ouvertures du nord à l’éclairage de visite.')
    for x,i in ((42,11),(540,6)):
        mot(x,515,f'VUE  {i:02d}     /     '+vues[i-1][0].upper(),10,'gras',ocre)
        image(vue(i),x,195,478,299)
    bloc(42,163,462,'Les carreaux laissent passer le jour. Les lignes sombres sont les fers du châssis. La bande claire voisine éclaire les pierres de l’embrasure. Le ciel est procédural et le paysage extérieur reste hors champ.',12.8,19)
    bloc(540,163,456,'L’enduit à la chaux et la pierre des nervures ont des matières distinctes. Les lacunes, les joints et les variations du granit sont interprétés. Le motif des dégradations est propre à la maquette.',12.8,19)
    o.showPage()
def plans():
    entete(9,'Trois mouvements dans la galerie','Images d’entrée et de sortie calculées avec Cycles. La scène animée compte 360 images à 24 images par seconde.')
    for j,(a,b,t,st,t2) in enumerate([(1,144,'La nef du nord','0 à 6 secondes','Avancée vers les arcades'),
                                    (145,240,'La corbeille','6 à 10 secondes','Rotation et regard vers le haut'),
                                    (241,360,'Des ocres à la lumière','10 à 15 secondes','Le long de la grille')]):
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
rapprochement(3,'Depuis les bancs du mur nord','Les départs de voûte donnent le rythme de la nef. Deux arcs s’ouvrent en profondeur sur la droite.',67,1,
 'Le premier plan reprend les bancs et les cordons. Le point de vue est élargi pour lire les deux nefs.',
 'La profondeur des retraits et la disposition du mobilier restent estimées.')
rapprochement(4,'Les portes jumelles de l’ouest','La travée courte laisse voir les deux ouvertures de part et d’autre de la dernière colonne.',73,2,
 'Le cliché est légendé « Knight’s Hall » sur Commons. La file unique, les renfoncements et les deux portes concordent avec les vues 066 et 074 du promenoir.',
 'Le cadrage laisse les deux portes visibles. Les battants sont ouverts et la lumière est plus soutenue sur les dalles. La galerie transversale est limitée à un court retour.')
rapprochement(5,'De la colonne aux ogives','Le profil passe du fût circulaire au tailloir carré sur lequel s’appuient les nervures.',75,10,
 'Les lobes, les angles de la corbeille et la moulure supérieure sont modelés en volume.',
 'Leur nombre et leur usure varient selon les supports. Les éclats propres à cette colonne ne sont pas reproduits à l’identique.')
rapprochement(6,'La grille de la galerie basse','Les barreaux verticaux se distinguent de la lisse haute et des traverses du garde-corps.',72,7,
 'La trémie est ouverte dans le sol. Quatorze marches descendent vers la grille et un palier éclairé.',
 'Le nombre de marches et la profondeur sont estimés. La restitution s’arrête derrière la grille.')
rapprochement(7,'Depuis la descente de l’Aquilon','Le contraste du parcours vient du passage entre une extrémité chaude et le jour des fenêtres hautes.',66,4,
 'À gauche, le garde-corps borde la descente. À droite, le mur nord reçoit les fenêtres et les bancs. La caméra se trouve un peu plus près des marches que sur la photographie.',
 'Les ouvertures du fond restent lisibles. La lumière y est volontairement plus douce que sur le cliché pour conserver le détail des pierres du mur ouest.')
matieres();plans();o.save()
