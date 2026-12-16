"""Carnet A3 à taille réelle. Les dimensions graphiques sont en millimètres."""
from calage import *
E=lire('Etude.json');G=lire('Grilles.json');B=lire('Portes.json')
import reportlab.rl_config as cfg
cfg.useA85=0
from reportlab.pdfgen.canvas import Canvas
from reportlab.lib.colors import HexColor
from reportlab.lib.units import mm
from reportlab.pdfbase import pdfmetrics as fm
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.lib.utils import simpleSplit, ImageReader
from os import environ
for name,font in [('R','Sans-Regular'),('B','Sans-Bold'),('S','Serif-Regular'),('T','Serif-Bold')]:
    fm.registerFont(TTFont(name,environ.get('NOTO','/usr/share/fonts/truetype/noto')+'/Noto'+font+'.ttf'))
fm.registerFont(TTFont('M',environ.get('DEJAVU','/usr/share/fonts/truetype/dejavu')+'/DejaVuSans.ttf'))
P=Canvas(str(D/'Transept.pdf'),pagesize=(420*mm,297*mm),pageCompression=1,invariant=True)
P.setTitle('Le transept et ses cryptes • Étude des raccords');P.setAuthor('Mont-Saint-Michel • Atelier de restitution')
ink='#132F38';teal='#056760';bg='#F8F6F0';w='#FFFFFF';slate='#445F64';line='#C4CBC5';clay='#9A4127';ocher='#C37424'
color=dict(PM=ink,MV=teal,TC=clay)
def box(x,y,a,b,c=w):
    P.setFillColor(HexColor(c));P.rect(x*mm,(297-y-b)*mm,a*mm,b*mm,stroke=0,fill=1)
def txt(x,y,s,pt=10,font='R',c=ink,align='l',mx=None):
    s=str(s)
    if '−' in s:font='M'
    assert all(fm.getFont(font).face.charToGlyph.get(ord(c)) for c in s),s
    if mx:pt=min(pt,pt*mx*mm/fm.stringWidth(s,font,pt))
    P.setFillColor(HexColor(c));P.setFont(font,pt)
    {'l':P.drawString,'c':P.drawCentredString,'r':P.drawRightString}[align](x*mm,(297-y)*mm,s)
def para(x,y,s,a,pt=11,dy=5.5,c=ink,font='R'):
    for v in simpleSplit(s,font,pt,a*mm):
        txt(x,y,v,pt,font,c);y+=dy
    return y
def trace(pts,c=ink,ep=.22,dash=()):
    P.setDash([i*mm for i in dash]);P.setStrokeColor(HexColor(c));P.setLineWidth(ep*mm)
    p=P.beginPath()
    for i,(x,y) in enumerate(pts):(p.lineTo if i else p.moveTo)(x*mm,(297-y)*mm)
    P.drawPath(p,stroke=1,fill=0);P.setDash([])
def seg(x,y,X,Y,*a):trace([(x,y),(X,Y)],*a)
def rond(x,y,r,fill=ink,border=None,ep=.25):
    P.setLineWidth(ep*mm)
    if fill:P.setFillColor(HexColor(fill))
    if border:P.setStrokeColor(HexColor(border))
    P.circle(x*mm,(297-y)*mm,r*mm,stroke=int(bool(border)),fill=int(bool(fill)))
def fenetre(x,y,a,b):
    P.saveState();p=P.beginPath();p.rect(x*mm,(297-y-b)*mm,a*mm,b*mm);P.clipPath(p,stroke=0)
def image(path,x,y,a,h,reg=None):
    f=str(D/path);W,H=ImageReader(f).getSize()
    u,v,s,t=reg or (0,0,W,H);k=max(a/s,h/t);X=x+a/2-(u+s/2)*k;Y=y+h/2-(v+t/2)*k
    fenetre(x,y,a,h);P.drawImage(f,X*mm,(297-Y-H*k)*mm,k*W*mm,k*H*mm);P.restoreState()
    return lambda i,j:(X+i*k,Y+j*k)
def debut(j,titre,tag,fold=''):
    P.bookmarkPage(str(j));P.addOutlineEntry(titre,str(j))
    box(0,0,420,297,bg);box(16,11,8,1.3,clay)
    txt(28,13,'LE MONT-SAINT-MICHEL     /     RESTITUTION DE L’ABBAYE',9,'B',teal)
    txt(404,13,tag.upper(),9,'B',teal,'r')
    txt(16,28,titre,28,'S')
    txt(404,27,fold,10,'B',slate,'r')
    seg(16,279,404,279,line,.25);txt(16,286,'ATELIER DE RESTITUTION    /    TRANSEPT ET CRYPTES',8,'B',slate)
    txt(206,286,'Blender 4.5 LTS     •     Z du modèle en mètres     •     Sans rattachement au NGF',8.5,'R',slate,'c')
    txt(404,286,f'{j:02}    /    08',9,'B',ink,'r')
def echelle(x,y,t=75,n=5):
    for k in range(n):box(x+k*1000/t,y,1000/t,1.05,ink if k%2==0 else line)
    txt(x,y-1.4,'0',7.5,'B');txt(x+n*1000/t,y-1.4,str(n)+' m',7.5,'B',ink,'r')
def past(x,y,k,c=ink,r=3):
    rond(x,y,r,c);txt(x,y+1.08,k,8.5,'B',w,'c')

bleu='#2E5D8B'
def leg(x,y,s,a=120):
    txt(x,y,s,9,'B',slate,'l',a)
def titre(x,y,s,a=200):
    txt(x,y,s,17,'S',ink,'l',a)
def note(x,y,t,s,a,cc=teal):
    txt(x,y,t,11,'B',cc,'l',a)
    return para(x,y+6.6,s,a,10.7,5.15)

rouge='#AE2141';C=dict(TC=teal,SM=clay,Dalle=rouge,Bati=ink,Peau='#6D7165',Gros='#6D5B42')
def fm2(x):return ('%.2f'%x).replace('.',',').replace('-','−')
def end():P.showPage()
def zoom(k,x,y,a,h,u,v,t,photo=None,alpha=.55,details=True):
    sc=1000/t
    def xy(i,j):return x+a/2+(i-u)*sc,y+h/2-(j-v)*sc
    fenetre(x,y,a,h);box(x,y,a,h)
    if photo:
        M=np.array(E['plans'][photo]['local'] if photo!='T478' else E['coupes']['T478']['matrice'])
        path=str(D/'Documents'/(photo+'.jpg'));W,H=Image.open(path).size
        l,b=xy(0,0);s=sc*mm
        P.saveState();P.setFillAlpha(alpha)
        P.transform(M[0,0]*s,M[1,0]*s,-M[0,1]*s,-M[1,1]*s,l*mm+s*(M[0,1]*H+M[0,2]),(297-b)*mm+s*(M[1,1]*H+M[1,2]))
        P.drawImage(path,0,0,W,H);P.restoreState()
    if k:
        for g,n,pol in R['traces'][k]:
            if g=='Peau' and not details:continue
            P.setLineWidth((.12 if g=='Peau' else .185 if photo else .16)*mm);P.setStrokeColor(HexColor(C[g]))
            q=P.beginPath()
            for poly in pol:
                for j,pt0 in enumerate(poly):
                    i,r=xy(*pt0);(q.lineTo if j else q.moveTo)(i*mm,(297-r)*mm)
            P.drawPath(q,stroke=1,fill=0)
        if photo and photo!='T478':
            for name,r,z in E['plans'][photo]['points']:
                i,j=xy(*pt(M@np.linalg.inv(rotation(photo)),r))
                rond(i,j,1.3,rouge,w,.28)
    P.restoreState()
    return xy
def code(x,y,i,s,c=teal):
    txt(x,y,i,23,'S',c);leg(x,y+7,s)
def section(l,s):
    txt(16,l,s,10.5,'B',teal)
def ligne(x,y,n,t,a=85):
    seg(x,y,x+a,y,line,.22);txt(x,y+6,n,9.7,'B',ink);txt(x+a,y+6,t,10,'B',teal,'r')
def enTete(x,y,cols,ls):
    for (k,t) in enumerate(ls):
        xx=x;yy=y+8.3*k
        if k==0:box(x,yy,sum(cols),8.3,ink)
        elif k%2:box(x,yy,sum(cols),8.3,w)
        for j,(a,str0) in enumerate(zip(cols,t)):
            txt(xx+2 if not j else xx+a-2,yy+5.7,str0,9.35,'B' if not k or not j else 'R',w if k==0 else ink,'r' if j else 'l',a-4);xx+=a
def guide(y,a,b,value,color):
    seg(a,y,b,y,color,.23)
    for x in (a,b):seg(x-.84,y+.84,x+.84,y-.84,color,.29)
    box((a+b)/2-10,y-3.4,20,6.2,bg);txt((a+b)/2,y+1.1,value,9,'B',color,'c')

debut(1,'Le transept et ses cryptes','Architecture   /   Cahier de restitution','Étude de la croisée et de ses deux bras')
image('Rendus/Coupe-1.png',16,39,263,186,(223,0,1532,1080))
leg(16,233,'NORD   /   NOTRE-DAME DES TRENTE-CIERGES');txt(279,233,'SUD   /   SAINT-MARTIN',9,'B',slate,'r')
txt(293,49,'Deux écarts à distinguer',18,'S',ink)
para(293,61,'Les plans aident à situer les chapelles sous les bras de l’église. La coupe précise les hauteurs. Ces deux lectures conduisent à reprendre les raccords avec les salles voisines.',109,11.5,5.9)
code(293,104,'1,44 m','ÉCART SUR LA DIFFÉRENCE DE NIVEAU')
para(293,119,'Dans la maquette, le sol nord est plus bas de 70 cm. Sur la coupe de Corroyer, il est plus haut d’environ 74 cm.',108,11,5.4)
code(293,156,'24,16 m','ENTRE LES AXES DES ABSIDES EN 3D',clay)
para(293,171,'Les trois dessins donnent de 28,24 à 29,08 m. Cet écart en plan persiste quand on change de point de calage.',108)
seg(293,196,404,196,line)
note(293,206,'Décision pour la visite','Conserver les parcours du master Nord. Tester les déplacements dans un fichier Blender indépendant et vérifier les niveaux sur place.',108)
box(16,245,388,24,ink)
txt(23,255,'Lire l’écorché',13,'S',w)
para(81,254,'Les couleurs distinguent les mailles de chaque crypte. Les parties blanches entre les voûtes et la dalle indiquent les endroits sans maillage dans cet extrait. Elles ne représentent pas des salles attestées.',310,10.5,5.4,w)
end()
debut(2,'Quel sol est le plus haut ?','01   /   Lecture des coupes','Deux éditions de Corroyer')
box(16,40,254,99)
a=image('Documents/T478.jpg',16,40,254,99,(1237,1145,557,217))
for x,y,label,c in [(1329,1302.5,'N',teal),(1714,1310.5,'S',clay),(1522,1223.5,'H',rouge)]:
    i,j=a(x,y);seg(i-6,j,i+6,j,c,.38);seg(i,j+1,i,j+7,c);past(i,j+10,label,c)
leg(16,146,'T478    /    Archives de la Manche, 1 Fi 5-478    •    Édouard Corroyer, vers 1873',250)
# Reproduction tournée d'un quart de tour, restituée sans correction anisotrope.
P.saveState();fenetre(16,155,254,94);box(16,155,254,94)
file=str(D/'Documents/G341.jpg');W,H=Image.open(file).size
k=254/655;P.transform(0,-k*mm,k*mm,0,(16-1730*k)*mm,(297-155+1028*k)*mm);P.drawImage(file,0,0,W,H);P.restoreState();P.restoreState()
leg(16,256,'G341    /    Dessin de Corroyer de 1875 reproduit par Paul Gout en 1910, tome II, p. 341',253)
txt(16,267,'Même auteur. Le second dessin permet de vérifier le sens du dénivelé.',10,'R',slate)
titre(282,46,'Une référence commune')
para(282,56,'H indique le sol des bras du transept. Pour chaque crypte, on lit la verticale entre ce sol et le bas du trait de sol intérieur. La barre de 30 m de T478 mesure 323 pixels.',120)
enTete(282,86,[60,30,32],[['T478','Pixels','Distance'],['H vers N','79','7,34 m'],['H vers S','87','8,08 m'],['N moins S','+8','+0,74 m']])
note(282,132,'Pourquoi relire G341 localement ?','La photographie est inclinée. Le trait du sol supérieur varie de neuf pixels entre les deux bras. Les hauteurs relevées de part et d’autre valent 90 et 101 pixels. La différence de 11 pixels confirme l’ordre des sols. On ne lui attribue pas d’échelle métrique indépendante.',122)
note(282,190,'Précision de lecture','En déplaçant chacun des deux traits de T478 de deux pixels, une différence peut varier de 0,37 m. Cette sensibilité graphique ne couvre ni les déformations du document ni les changements d’état du monument.',122,clay)
note(282,239,'Ce que les cotes permettent','Les chiffres manuscrits sont peu nets. Les résultats proviennent du profil de luminance des traits. Les fenêtres de mesure sont conservées dans Profils.csv.',122)
end()
debut(3,'Une coupe dans l’axe de l’église','02   /   Maillage du master','Axe   •   1/125 à 100 % sur A3')
f=zoom('Axe',16,39,388,152,0,77.6,125)
for z,name,col in [(80.61,'80,61',rouge),(71.05,'71,05',clay),(70.35,'70,35',teal)]:
    a,b=f(0,z);i,j=(-19.4,19.4) if z>80 else ((0,18.1) if z>71 else (-18.1,0))
    seg(f(i,z)[0],b,f(j,z)[0],b,col,.15,(1.6,1.5))
    xx=f(-20 if z<71 else 18.5,z)[0];box(xx-6,b-5.6,12,4.8,w);txt(xx,b-1.8,name,9.8,'B',col,'c')
seg(210,40,210,189,slate,.18,(3,1))
txt(210,53,'E = 0',9,'B',slate,'c')
for key,loc in [('TC',-12.726),('SM',12.303)]:
    x,y=f(loc,76.86938 if key=='TC' else 79.116);_,z=f(loc,80.31)
    seg(x,y,x,z,C[key],.25)
    for yy in (y,z):seg(x-1.6,yy,x+1.6,yy,C[key],.25)
    txt(x+2,(y+z)/2+1.1,'3,44 m' if key=='TC' else '1,19 m',8.5,'B',C[key])
echelle(190,185,125)
leg(16,199,'NORD    /    TRENTE-CIERGES');txt(404,199,'SUD    /    SAINT-MARTIN',9,'B',slate,'r')
titre(16,215,'Choisir le bon repère')
para(16,225,'L’œil de cloches de la croisée donne le centre du repère. Les deux arcs situés à 5,775 m de chaque côté en confirment le milieu. La rotation de 9,282° par rapport au repère des Hôtes replace les sondages dans l’axe du monument.',118)
titre(149,215,'Distinguer les dallages')
para(149,225,'La nef est à 80,08 m. Le sol de la croisée est à 80,61 m et sa sous-face à 80,31 m. Les deux intervalles cotés se mesurent du sommet des mailles de voûte à cette sous-face, dans la section centrale.',117)
titre(281,215,'Comparer les profils')
para(281,225,'Les coupes parallèles passent à 2,65 m à l’ouest et à 2,55 m à l’est. Elles évitent le grand doubleau nord et retrouvent le sommet de la voûte sud. Les deux profils longitudinaux complètent cette coupe.',120)
txt(16,269,'Tracés en mètres    /    Plans/Axe.dxf    •    Ouest.dxf    •    Est.dxf    •    Baies.dxf    •    TC.dxf    •    SM.dxf',9,'B',slate)
end()

debut(4,'La croisée et les pignons','03   /   Église haute','Plan haut   •   1/125 à 100 % sur A3')
z=zoom('Haut',16,39,388,133,0,.40,125,'D137',.54,False)
guide(180,z(-17.777,0)[0],z(19.26,0)[0],'37,04 m',ink)
leg(16,191,'ÉDOUARD CORROYER    /    AD50, 28 Fi 137, 1873     •     Pignons et centre de croisée en rouge     •     Tracé du modèle en bleu à Z = 82,142 m',336)
echelle(364,191,125)
zoom('Haut',16,202,129,60,0,0,350,'B1',.72,False)
txt(16,269,'Desquesmes    /    Étages supérieurs, 1833    •    BnF',8.9,'B',slate)
titre(155,209,'Des portées voisines')
enTete(155,216,[45,37,29],[['Plan','Entre nus','Écart'],['Desquesmes','37,78 m','+0,74 m'],['AD50, 137','37,68 m','+0,64 m'],['Fig. 17','37,29 m','+0,26 m']])
para(155,258,'Le nord est à gauche. Les points des pignons visent le parement intérieur, à distance des baies.',111,9.9,4.6,slate)
titre(278,209,'Ce qui fixe l’échelle')
para(278,219,'Le dessin de 1833 montre les aménagements de la prison. L’échelle relative reprend les 10 m entre les files de piles de la croisée dans le modèle. Cette vérification porte sur les proportions.',124,10.5,5.15)
para(278,251,'Les deux autres plans conservent les échelles de l’Atlas. Un calage local sur le chœur écarte les effets d’un décalage de la Merveille.',123,10.5,5.15)
end()
debut(5,'Les absides sont plus proches dans Blender','04   /   Église basse','Plan bas   •   1/125 à 100 % sur A3')
z=zoom('Bas',16,37,388,133,0,.17,125,'D148',.59,False)
for v,q in [(-11.548,teal),(12.614,clay)]:
 a=z(v,0)[0];seg(a,41,a,172,q,.24,(1.4,1.6))
guide(178,z(-11.548,0)[0],z(12.614,0)[0],'24,16 m',ink)
leg(16,189,'CORROYER    /    AD50, 28 Fi 148    •    Points rouges sur le dessin    •    Axes en tirets et sections de Blender à Z = 73,042 m',336)
echelle(364,189,125)
zoom('Bas',16,199,129,62,0,0,350,'G392',.52,False)
txt(16,268,'Paul Gout    /    Pl. XXXV    •    État après restauration',8.9,'B',slate)
titre(155,206,'Entre les axes')
enTete(155,213,[40,36,33],[['Plan','Portée','Écart'],['AD50, 148','28,56 m','+4,40 m'],['Fig. 16','29,08 m','+4,91 m'],['Pl. XXXV','28,24 m','+4,07 m']])
para(155,256,'Arrondis séparés. Les deux plans de Corroyer sont apparentés. Gout représente un autre état.',109,10.1,4.8,slate)
titre(276,206,'Une distance à vérifier')
para(276,215,'Dans Blender, l’axe de chaque abside passe au milieu d’une corde de son vide intérieur, à 5,85 m à l’est de la croisée. Sur le papier, le pointé vise le milieu de l’ouverture de l’abside.',126,10.4,5.05)
para(276,245,'Sur treize cordes espacées de 5 cm, la distance dans Blender varie de moins de 1 cm. Translater la feuille déplace les deux repères ensemble et conserve leur écart.',126,10.4,5.05)
end()

debut(6,'Les deux portes de raccord','05   /   Seuils de visite','Coupes de principe   •   1/50')
for i,k in enumerate(['TC','SM']):
    x=16+199*i;q=B[k];s=q['ecarts']['D148'];z=q['Z'];xx=q['S']+s*.42;col=C[k]
    txt(x,44,['Promenoir et Trente-Cierges','Gros Piliers et Saint-Martin'][i],16,'S',col)
    txt(x,52,['Coupe à 4,82 m à l’ouest, Z = 71,85 m','Coupe à 4,30 m à l’est, Z = 73,04 m'][i],9.5,'R',slate)
    fenetre(x,58,189,105);box(x,58,189,105)
    def f(u,v):return (x+94.5+(u-xx)*20,112-(v-z)*20)
    for a,c,d in [(s,rouge,(1.1,1.05)),(0,col,())]:
        for name,L in q['traits']:
            for path in L:trace([f(m+a,t) for m,t in path],c,.19,d)
    l,h=q['gauche'][0],q['droite'][0]
    seg(x+2,112,x+187,112,slate,.19,(1,1))
    for a,c in [(0,col),(s,rouge)]:
        seg(f(l+a,z)[0],112,f(h+a,z)[0],112,c,1.12)
    P.restoreState()
    guide(170,f(l,z)[0],f(h,z)[0],fm2(h-l)+' m',col)
    txt(x,171,'Coupe 3D',9,'B',col)
    ligne(x,179,'Translation latérale dans l’essai D148',fm2(abs(s))+' m vers le '+['nord','sud'][i],189)
    ligne(x,189,'Distance résiduelle entre les ouvertures',fm2(abs(s)-(h-l))+' m',189)
leg(16,208,'TRAIT PLEIN   /   Porte actuelle dans la maquette');txt(214,208,'TIRETS ROUGES   /   Même porte décalée suivant le plan 148',9.2,'B',rouge)
echelle(363,208,50,2)
note(16,222,'Quel test a été fait ?','On compare la largeur entre les tableaux à la même hauteur, avant et après la translation de la crypte. Le passage reste à sa place. Avec le calage sur le chœur, aucun des trois essais ne garde de recouvrement à cette hauteur.',118)
note(149,222,'Si l’on garde le calage de l’Atlas','Sur le plan 148, le recouvrement nord passe à 0,76 m. Au sud, les deux ouvertures restent disjointes. L’écart entre les absides est plus robuste que la correction à attribuer à chaque chapelle.',118)
note(282,222,'Conséquence pour la caméra','Reprendre les embrasures, les paliers et les volées avec les salles. Ce test sur un profil ne simule ni une circulation complète ni le passage d’une personne. Les parcours 24 et 28 restent inchangés.',120)
end()

debut(7,'Si l’on fixe le sol du transept','06   /   Essai de hauteur','Voûte sud   •   Images 3 et 4 de l’écorché')
for i in (0,1):
    x=16+i*199
    image('Rendus/Coupe-%d.png'%(i+3),x,38,189,92,(0,25,1920,935))
    txt(x,138,['État du master    /    1,19 m au point le plus proche','Essai T478    /    0,29 m de pénétration en rouge'][i],10,'B',teal if not i else rouge)
titre(16,157,'Du profil à la surface')
enTete(16,164,[80,47,54],[['Sur la grille de 5 cm','Nord','Sud'],['Sol du master','70,35 m','71,05 m'],['Translation testée','+2,92 m','+1,48 m'],['Intervalle minimal initial','3,42 m','1,19 m'],['Intervalle après translation','+0,50 m','−0,29 m'],['Sondages en conflit','0 / 14 645','9 119 / 14 645']])
para(16,225,'Deux rectangles de 7,20 × 5,00 m, centrés sur les berceaux, sont échantillonnés tous les 10 puis 5 cm. Chaque rayon mesure l’intervalle entre le haut du maillage de voûte et la sous-face à 80,31 m. Les minima sur les deux grilles concordent au centimètre.',182,10.8,5.25)
para(16,258,'Les extrados historiques et les couches de remplissage ne sont pas connus. Les sondages portent sur les coques modélisées.',183,9.8,4.9,slate)
titre(215,157,'Jusqu’où peut-on conclure ?')
para(215,167,'En ne faisant varier que la lecture graphique de T478, l’intervalle nord reste positif. Au sud, l’intervalle va d’une pénétration de 66 cm à un jour de 9 cm. La coupe justifie un contrôle de la voûte, sans fixer sa nouvelle hauteur.',183,11,5.5)
# Variation du jeu au point le plus contraint, en mètres.
def jeu(x):return 305+x*99
seg(jeu(0),193,jeu(0),232,slate,.25,(1,1))
for y,tag,lo,mid,hi in [(201,'Nord',.125,.497,.868),(220,'Sud',-.657,-.285,.086)]:
    txt(216,y+1,tag,10,'B',ink)
    if lo<0:seg(jeu(lo),y,jeu(0),y,rouge,1.4)
    seg(jeu(max(0,lo)),y,jeu(hi),y,teal,1.4)
    rond(jeu(mid),y,1.75,ink,w,.24)
    for x in [lo,hi]:txt(jeu(x),y+6,fm2(x),8,'B',slate,'c')
txt(305,238,'0 m   /   contact',9,'B',slate,'c')
para(215,252,'Les points marquent la lecture centrale. Les segments montrent l’effet d’un déplacement de deux pixels par trait. Chaque hauteur est testée indépendamment à partir du même dallage.',185,10.3,5.15,slate)
end()
debut(8,'Relever les appuis et fermer le cheminement','07   /   Fiche de terrain','À imprimer   •   Conserver une copie par relevé')
def blank(x,y,a,label):
    txt(x,y,label,9.4,'B',slate)
    seg(x,y+10,x+a,y+10,line,.3)
for x,y,a,tag in [(16,43,80,'Date et opérateur'),(104,43,90,'Instrument et précision'),(204,43,92,'Repère stable commun'),(305,43,99,'Photographies / dossier')]:blank(x,y,a,tag)
titre(16,69,'1. Contrôler les niveaux')
para(16,78,'Reporter la même référence au sol des bras de l’église, puis dans chaque crypte. Revenir au premier point par une seconde série de visées. Photographier la station et distinguer le dallage des marches d’autel.',185,10.5)
titre(215,69,'2. Rattacher les deux extrémités')
para(215,78,'Relever les quatre piles de croisée, les tableaux des deux portes et des points homologues sur les deux absides. Ajuster chaque cercle sur plusieurs points et garder le résidu de l’ajustement.',185,10.5)
for i,(rows,heads) in enumerate([(['H   /   Croisée, départ','N   /   Trente-Cierges','S   /   Saint-Martin','C   /   Chevaliers','H   /   Retour','Erreur de fermeture'],['Station','Z mesuré','Cliché']),(['File nord des piles','File sud des piles','Abside des Trente-Cierges','Abside de Saint-Martin','Bords de porte nord','Bords de porte sud'],['Position / paire de points','Est','Nord'])]):
    x=16+i*199
    enTete(x,102,[90,48,51],[heads])
    for j,s in enumerate(rows):
        y=110.4+14*j
        box(x,y,189,13.5,w);txt(x+2,y+8.4,s,10,'R')
        for shift in [90,138]:seg(x+shift,y,x+shift,y+13.5,line)
note(16,207,'3. Reprendre les seuils avec les circulations','Associer le raccord nord au vestibule du promenoir et le retour sud au passage des Gros Piliers. Sur une copie du master, vérifier les marches, les hauteurs libres et les trajectoires 24 et 28 après le recalage.',185)
note(215,207,'Rattachement du dossier','Modèle Nord, scène 00. Les feuilles 28 Fi 137, 28 Fi 148 et 1 Fi 5-478 viennent des Archives de la Manche. Les deux photographies de Joubert datées de 1966 reproduisent Corroyer. Notices POP AP66N00019 et AP66N00020.',186)
box(16,244,388,26,ink)
txt(23,254,'Sources du dossier',13,'S',w)
para(84,254,'Desquesmes, BnF, ark:/12148/btv1b53027695g. Corroyer, 1877, fig. 16 à 19. Paul Gout, 1910, pl. XXXV et tome II, p. 341. Détails dans Sources.csv et Notices-POP.csv. Modèle et dessins dérivés de Mont-Saint-Michel — La Traversée, CC BY 4.0.',306,10.25,5.35,w)
end()

P.save()
import fitz
with fitz.open(D/'Transept.pdf') as carnet, fitz.open() as fiche:
    fiche.insert_pdf(carnet,from_page=7,to_page=7);fiche.save(D/'Fiche-terrain.pdf',garbage=4,deflate=True,no_new_id=True)
