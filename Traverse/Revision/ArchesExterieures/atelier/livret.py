"""Carnet de lecture de la maquette. Conserve les proportions de chaque photographie."""
from reportlab.pdfgen import canvas
from reportlab.lib.colors import HexColor
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.lib.utils import simpleSplit,ImageReader
from album import R,S,D,lire,programme
from pathlib import Path
import sys
F=Path('/usr/share/fonts/truetype/liberation')
for n,sty in [('s','Sans-Regular'),('b','Sans-Bold'),('r','Serif-Regular'),('i','Serif-Italic')]:
    pdfmetrics.registerFont(TTFont(n,str(F/('Liberation'+sty+'.ttf'))))
W,H=960,665
bg='#f6f4ee';ink='#132e35';slate='#435c61';gold='#e8c788';terr='#9a481c';paper='#ffffff';faint='#d3dad5'
v={q['id']:q for q in programme()}
refs=lire(D/'photos.json');cal=lire(D/'calage.json');op=lire(D/'operations.json')
def titre_url(url,x,y,w,h):c.linkURL(url,(x,H-y-h,x+w,H-y),relative=0,thickness=0)
def rect(x,y,w,h,color):
    c.setFillColor(HexColor(color));c.rect(x,H-y-h,w,h,fill=1,stroke=0)
def trait(x,y,w,color=faint):rect(x,y,w,.8,color)
def tx(x,y,t,sz=13,face='s',co=ink,align='g',lim=None):
    w=pdfmetrics.stringWidth(t,face,sz)
    if lim and w>lim:raise AssertionError((t,w,lim))
    if align=='d':x-=w
    if align=='c':x-=w/2
    assert x>=-1 and x+w<=W+1 and 0<y<H-2,(t,x,y,w)
    c.setFont(face,sz);c.setFillColor(HexColor(co));c.drawString(x,H-y,t)
    return w
def para(x,y,w,t,sz=14,dy=20,co=ink,face='s',maxy=615):
    for ligne in simpleSplit(t,face,sz,w):
        assert y<=maxy,(c.getPageNumber(),y,ligne)
        tx(x,y,ligne,sz,face,co,lim=w+1)
        y+=dy
    return y
def image(f,x,y,w,h,mode='fit'):
    iw,ih=ImageReader(str(f)).getSize()
    s=(min if mode=='fit'else max)(w/iw,h/ih)
    x0,y0=x+(w-iw*s)/2,y+(h-ih*s)/2
    c.saveState();b=c.beginPath();b.rect(x,H-y-h,w,h);c.clipPath(b,stroke=0)
    c.drawImage(str(f),x0,H-y0-ih*s,width=iw*s,height=ih*s)
    c.restoreState()
def crop(f,x,y,w,h,source):
    u,b,l,q=source
    iw,ih=ImageReader(str(f)).getSize()
    s=min(w/l,h/q)
    x0=x+(w-s*l)/2-u*s;y0=y+(h-s*q)/2-b*s
    c.saveState();p=c.beginPath();p.rect(x,H-y-h,w,h);c.clipPath(p,stroke=0)
    c.drawImage(str(f),x0,H-y0-ih*s,width=iw*s,height=ih*s);c.restoreState()
    return lambda a,b:(x0+s*a,y0+s*b)
def im(n,k='apres'):
    return R/k/(v[n]['cle']+'.png')
def photo(k):return R/'photos'/(k+'.jpg')
def plan(k):return R/'plans'/('corroyer-1877-fig-%d.jpg'%k)
def start(z,t,ref=''):
    c.bookmarkPage('p'+str(c.getPageNumber()));c.addOutlineEntry(t,'p'+str(c.getPageNumber()))
    rect(0,0,W,H,bg)
    tx(42,35,z.upper(),11,'b',terr)
    tx(918,35,ref.upper(),10,'b',slate,'d')
    tx(41,85,t,38,'r',lim=876)
def fin(leg='',credits=()):
    trait(42,624,876)
    tx(42,645,'MONT-SAINT-MICHEL    /    ARCHES EXTÉRIEURES',9.3,'b',slate)
    tx(918,646,'%02d'%c.getPageNumber(),13,'b',slate,'d')
    x=298
    if leg:
        x+=tx(x,645,leg,10.2,'s',slate)+14
    for k in credits:
        p=refs[k]
        w=tx(x,645,k+'   '+p['author'].split(' (')[0],10.2,'s',slate)
        titre_url(p['source_url'],x,632,w,17);x+=w+9
        w=tx(x,645,p['license'].split(' (')[0],10,'b',terr);titre_url(p['license_url'],x,632,w,17);x+=w+18
    assert x<908,x
    c.showPage()
def plaque(f,x,y,w,h,t,leg='',contour=True):
    if contour:rect(x,y,w,h,'#12232a')
    image(f,x,y,w,h)
    tx(x,y+h+20,t.upper(),10.2,'b',terr,lim=w+1)
    if leg:para(x,y+h+41,w,leg,13,17,slate,maxy=609)
def no(x,y,t):tx(x,y,t.upper(),10,'b',terr)
def couverture():
    c.bookmarkPage('couverture');c.addOutlineEntry('Les arches extérieures','couverture')
    rect(0,0,W,H,ink)
    tx(42,41,'MONT-SAINT-MICHEL     /     LA TRAVERSÉE',12,'b',gold)
    tx(918,41,'ÉTUDE DE FAÇADES      14.12.2026',11,'b',gold,'d')
    tx(40,108,'Les arches extérieures de l’abbaye',49,'r',bg)
    tx(43,143,'Du plan incliné aux douze baies du beffroi',21,'i',bg)
    image(im(23),42,173,876,354,'fill')
    for i,(lettre,titre,sub) in enumerate([('01','La silhouette','24 points de vue comparés'),('02','Les profils','7 secteurs repris en volume'),('03','La lumière','4 contre-épreuves au nord-est')]):
        x=42+i*297
        tx(x,568,lettre,12,'b',gold)
        tx(x+32,570,titre,20,'r',bg)
        tx(x+32,597,sub,13,'s',bg)
    trait(42,622,876,'#426267')
    tx(42,645,'BLENDER 4.5 LTS      /      CYCLES',10,'b',gold)
    tx(918,645,'Vue 23     ·     Façade sud après intervention',11,'s',bg,'d')
    c.showPage()

def paire(n,titre,tag,mes,detail,second='',cle=None):
    k=cle or v[n]['photo']
    start(tag,titre,'Vue %02d    /    Cycles'%n)
    for i,etat in enumerate(('avant','apres')):
        x=42+445*i
        plaque(im(n,etat),x,110,431,278,'Avant    /    Arches et verrières' if i==0 else 'Après    /    Arches extérieures')
    image(photo(k),42,433,243,164)
    no(42,611,'Référence  ·  '+k)
    tx(313,452,mes,21,'r',lim=605)
    y=para(314,480,591,detail,14.6,19.3,ink,maxy=566)
    if second:para(314,y+7,589,second,13.1,17.5,slate,maxy=609)
    fin('',[k])

def reperes():
    start('Saut-Gaultier    /    Relevé photographique','Où passe le bord des arches ?','D064    /    Prise 24')
    prof=lire(D/'profils.json')
    assert prof['sha256_blend']==op['sha256']
    proj=crop(photo('D064'),42,111,876,232,[270,177,252,66.8])
    for g in prof['profils']:
        line=[proj(*p)for p in g['contour']]
        for co,largeur in [(ink,3.3),('#5cf7ef',1.55)]:
            c.setLineWidth(largeur);c.setStrokeColor(HexColor(co))
            c.lines([(a,H-b,d,H-e)for (a,b),(d,e)in zip(line,line[1:])])
        c.setStrokeColor(HexColor('#652916'));c.setLineWidth(.98);c.setFillColor(HexColor(paper))
        for a,b in g['lectures']:
            x,y=proj(a,b)
            c.circle(x,H-y,3.6,stroke=1,fill=1)
    no(42,362,'Détail annoté de D064    /    Cercles blancs   ·   Bord lu sur la photo      Trait turquoise   ·   Arête des claveaux')
    plaque(im(24),42,385,346,206,'Caméra ajustée sur la photographie')
    tx(415,412,'Dix repères pour placer la caméra',21,'r')
    para(415,438,491,'Les sommets, les retombées et les bandeaux fixent la perspective sur le cliché de 800 × 600 pixels. L’écart médian de ces dix repères vaut 1,21 pixel. La position du photographe reste estimée.',14,18.5)
    tx(415,516,'Dix-huit autres points pour lire la courbe',21,'r')
    para(415,540,491,'La distance au profil projeté est de 0,34 pixel en médiane, avec un maximum de 1,25 pixel. Le flou limite la précision de lecture. Cette mesure sur une seule photo ne vérifie ni la profondeur ni le retour du logis, qui masque davantage l’arc droit dans le rendu.',14,18.3,maxy=608)
    fin('Recadrage et annotations sous licence du cliché', ['D064'])

def lumiere():
    start('Contrôle de rendu','Changer la lumière, garder la pierre','Soleil    /    2 directions')
    for i,n in enumerate([13,19]):
        y=108+i*233
        for j,e in enumerate(['apres','soleil']):
            x=42+j*445
            plaque(im(n,e),x,y,431,206,('Cloître ouest' if n==13 else 'Beffroi')+'    /    '+('Soleil du projet' if j==0 else 'Soleil au nord-est'))
    para(42,589,876,'L’angle et la puissance du soleil sont fixes. Seule sa direction change pour faire ressortir les moulures. Les ouvertures du beffroi restent traversantes. Le comparateur propose aussi ce test sur les vues 16 et 21.',13,17,slate)
    fin()
def controles():
    a,b=(lire(D/('inventaire-'+k+'.json')) for k in ('avant','apres'))
    p=lire(D/'pierres.json')
    serie=lire(D/'rendus.json')
    assert p['sha256']==op['sha256'] and not p['alertes'] and len(serie)==24
    assert all(not m['magenta'] for q in serie.values()for m in q.values())
    start('Lecture des résultats','Ce que vérifient les contrôles','Maquette    /    4.5.17')
    tx(42,133,'Dans le fichier rouvert',23,'r')
    for i,(titre,val) in enumerate([('Nouveaux objets de maçonnerie','8'),('Volumes fermés de ces objets','4 182'),('Faces de ces huit maillages','150 194'),('Variation nette du nombre de faces','+147 746'),('Images incorporées identiques','337 / 337'),('Caméras d’étude ajoutées','24'),('Paires de rendus et autres éclairages','24 + 4'),('Nouvelles faces à UV aplatis détectées','0')]):
        y=158+40*i
        trait(42,y,395);tx(42,y+26,titre,13.3,'s',lim=310);tx(437,y+26,val,15,'b',ink,'d')
    assert b['faces']-a['faces']==147746
    assert b['faces_uv_plats']==a['faces_uv_plats']==3111
    for y,t,s in [
        (133,'Géométrie','Les huit maillages ajoutés ont été extraits du fichier enregistré. Chaque pièce a un volume signé positif. Le test ne couvre pas toutes les intersections entre ouvrages. Les logis sont repris dans un maillage existant.'),
        (267,'Textures et verre','Aucune image manquante ni nouveau défaut UV détecté. L’inventaire conserve 3 111 faces signalées dans des objets antérieurs. Les fenêtres des logis et la grande baie des Chevaliers ont un fond fermé.'),
        (401,'Portée de la restitution','Les retraits, les joints et les ornements sont estimés. Le relevé reste peu détaillé au pied des murs et dans les vestiges de la terrasse. Les épreuves débruitées à quatre ou cinq échantillons servent à comparer les versions.')]:
        tx(481,y,t,21,'r')
        para(481,y+26,428,s,13.6,18,slate)
    rect(42,533,876,70,ink)
    tx(58,558,'Dans Blender',17,'r',gold)
    tx(58,584,'À l’image 398, ouvrir « Abbaye • arches extérieures ». Les caméras Extérieur reprennent les 24 vues du comparateur.',13.3,'s',bg,lim=840)
    fin('Sources et licences détaillées dans Sources.md')
def livre():
    couverture()
    paire(1,'Un arc dissymétrique et deux ogives','01    /    Saut-Gaultier','69 claveaux au-dessus du plan incliné',
          'Le mur du relevé portait déjà la courbure générale. La reprise donne un retour aux pierres dans l’épaisseur du mur et différencie les joints. Les deux piles s’élargissent jusqu’à retrouver la pente.',
          'Vues 02 et 03 du comparateur. Du pied du mur, vérifiez la jonction des assises avec la pente. De biais, regardez les deux profils se rejoindre sur le même tailloir.')
    reperes()
    paire(4,'Deux étages sous la terrasse','02    /    Soubassement occidental','Six encadrements à trois profondeurs',
          'Les deux arcs bas sont proches du plein cintre. Au-dessus, les deux arcs brisés encadrent des baies plus petites. Les joints suivent la rotation des 110 claveaux.',
          'Sur la photo, cherchez les vestiges à gauche du Mont. Les largeurs sont calées sur le relevé 3D. Le flou des pierres effondrées limite la précision du niveau intermédiaire.')
    paire(7,'Le retour des grandes arcatures','03    /    Logis abbatiaux','Quatre travées sur le front sud, deux en retour',
          'Sur le front oriental, deux niches aveugles encadrent deux paires de lancettes. Leurs fonds reculent de 47,5 cm. Le retour visible en vue 08 reçoit deux fenêtres simples sous des arcs de 54 cm de profondeur.',
          'Les deux profondeurs sont des estimations. Les appuis et les fers sont repris sur neuf fenêtres, dont trois à l’étage inférieur.')
    paire(11,'Du linteau à la pointe du portail','04    /    Grand Degré','Quatre voussures à profils distincts',
          'Un arc de décharge surbaissé surmonte le linteau. Les 136 claveaux des voussures et les 44 pierres du larmier redonnent de la profondeur au portail. Les huit chapiteaux relient les profils aux colonnettes.',
          'Le portail est ouvert pour la visite. Sur les 14 865 rayons testés depuis les vitrages proches, aucune occultation supplémentaire n’est due à la nouvelle pierre.')
    paire(14,'Les trois ouvertures côté mer','05    /    Cloître occidental','Du triplet à la verrière des Chevaliers',
          'Les trois arcs du haut reçoivent des rouleaux appareillés et des supports distincts. La grande baie en dessous garde son vitrage et retrouve un encadrement qui se prolonge jusqu’aux piédroits.',
          'Les 25 600 sondes lancées devant les quatre baies évitent les ajouts. La grande fenêtre conserve le fond opaque du modèle. Les vues 13 et 15 détaillent le triplet.')
    paire(16,'Autour des quatre lancettes','06    /    Transept nord','Trois rouleaux pour dégager le grand oculus',
          'Deux boudins figuraient dans le modèle de départ. Le cliché E033 en montre trois. Le nouveau profil répartit 146 claveaux sur trois arcs légèrement surhaussés et six colonnettes.',
          'La comparaison porte sur les pierres. Les sept verres et leurs fers restent en place. Les contrôles sur sept angles conservent les 3 145 points de verre initialement visibles.')
    paire(21,'La profondeur des pleins cintres','07    /    Beffroi','Douze jours répartis sur les quatre faces',
          'La tour conserve ses triplets et ses abat-sons. Les quatre rouleaux de chaque ouverture sont divisés en pierres rayonnantes. Chaque groupe de colonnettes rejoint les arcs par des corbeilles et des tailloirs.',
          'Les 72 lignes de visée entre ouvertures opposées restent dégagées sur l’extrait contrôlé. La vue 20 montre deux faces et le bandeau qui les relie.')
    lumiere()
    controles()
    c.save()
if __name__=='__main__':
    c=canvas.Canvas(str(R/'Arches-exterieures.pdf'),pagesize=(W,H),pageCompression=1)
    c.setTitle('Mont-Saint-Michel · Les arches extérieures de l’abbaye')
    c.setAuthor('La Traversée · Atelier de restitution')
    livre()
