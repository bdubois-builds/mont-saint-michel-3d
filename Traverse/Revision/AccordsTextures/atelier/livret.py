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
refs=lire(D/'photos.json');op=lire(D/'operations.json')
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
    tx(42,645,'MONT-SAINT-MICHEL    /    TEXTURES DE L’ABBAYE',9.3,'b',slate)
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
    c.bookmarkPage('couv');c.addOutlineEntry('Les textures de l’abbaye','couv')
    rect(0,0,W,H,ink)
    tx(42,41,'MONT-SAINT-MICHEL     /     LA TRAVERSÉE',12,'b',gold)
    tx(918,41,'REVUE DES MATÉRIAUX      14.12.2026',11,'b',gold,'d')
    tx(40,108,'Les textures de l’abbaye',51,'r',bg)
    tx(43,143,'La pierre des arches, les joints et les toitures vues depuis la baie',21,'i',bg)
    crop(im(13),42,172,876,355,(0,34,648,263))
    for i,(lettre,titre,sub) in enumerate([('01','La pierre','34 vues avant et après'),('02','La lumière','4 vues avec un second soleil'),('03','Les références','25 photos dans le comparateur')]):
        x=42+i*297
        tx(x,568,lettre,12,'b',gold)
        tx(x+32,570,titre,20,'r',bg)
        tx(x+32,597,sub,13,'s',bg)
    rect(42,622,876,.7,'#4d686a')
    tx(42,645,'BLENDER 4.5 LTS      /      CYCLES',10,'b',gold)
    tx(918,645,'Vue 13     ·     Le triplet sur la mer, après intervention',11,'s',bg,'d')
    c.showPage()

def paire(n,titre,mes,detail,second,reg=None,soleil=False):
    k=v[n]['photo']
    start(v[n]['lieu'],titre,'Vue %02d    /    '%n+('Soleil nord-est'if soleil else 'Soleil du projet'))
    for i,etat in enumerate(('temoin-nord','soleil') if soleil else ('avant','apres')):
        x=42+445*i
        f=im(n,etat)
        a='Avant    /    Arches extérieures' if i==0 else 'Après    /    Textures harmonisées'
        if reg:
            crop(f,x,110,431,278,reg)
            no(x,407,a)
        else:
            plaque(f,x,110,431,278,a)
    rect(42,433,243,164,'#12232a')
    image(photo(k),42,433,243,164)
    no(42,613,'Référence  ·  '+k)
    tx(313,451,mes,21,'r',lim=604)
    y=para(314,479,593,detail,14.3,19.2,ink,maxy=566)
    para(314,y+6,595,second,13.1,17.5,slate,maxy=611)
    fin('',[k])

def lumiere():
    start('Beffroi    /    Contre-épreuve','L’effet de l’ombre sur la patine','Vue 19    /    Deux lumières')
    for i,dr in enumerate(('avant','apres','temoin-nord','soleil')):
        x=42+445*(i%2);y=102+229*(i//2)
        crop(im(19,dr),x,y,431,193,(0,0,648,290))
        no(x,y+17+193,('Avant' if i%2==0 else 'Après')+'   /   '+('Sud-ouest' if i<2 else 'Nord-est'))
    p=lire(D/'plages.json')['plages']['front du beffroi']
    vals=' et de '.join(' à '.join(('%0.1f'%p[u]['chroma']).replace('.',',') for u in duo)for duo in [('avant','apres'),('temoin-nord','soleil')])
    para(42,576,871,'Au-dessus des arcs, l’écart moyen entre la composante la plus forte et la plus faible de chaque pixel passe de '+vals+' sur 255, respectivement à l’ombre et au soleil. Le test déplace uniquement la direction du soleil dans une copie en mémoire.',13.7,17.2,maxy=613)
    fin('Même focale, même exposition, énergie et couleur du soleil inchangées.')

def coupes():
    start('Beffroi    /    Dépliage','La jonction des deux arcs','Vue 21   /   Détails agrandis')
    data=lire(D/'visibilite-avant.json')['vues']['21-Arcature']
    source=(195,106,252,162)
    for x,mode,nom in [(42,'avant','Avant   /   Zones étirées en turquoise'),(487,'apres','Après   /   Même échelle et même lumière')]:
        point=crop(im(21,mode),x,111,431,277,source)
        if mode=='avant':
            c.saveState()
            c.setFillAlpha(.76)
            for u,b in data['pixels']:
                px,py=point(u,b)
                rect(px,py,1.73,1.73,'#3affe0')
            c.restoreState()
        no(x,408,nom)
    tx(42,461,'Seize pierres en coupe oblique',23,'r')
    para(42,490,408,'Le motif se comprimait près du raccord des deux arcs. Le nouveau dépliage conserve un seul morceau de texture par pierre. Les bords communs partagent les mêmes coordonnées sur les six rangées de facettes.',14,18.3,maxy=580)
    tx(487,461,'1 500 triangles corrigés',23,'r')
    para(487,490,422,'Sur les 206 000 triangles du granite de ces profils, 1 500 dépassaient le rapport d’étirement de 1,5. Après reprise, le maximum est de 1,37 sur l’ensemble et de 1,10 sur les seize pierres.',14,18.3,maxy=580)
    para(42,602,876,'Un rayon au centre de chaque pixel sur sept objets isolés de la tour repère 812 points au-dessus du seuil avant reprise, aucun après.',12,16,slate,maxy=612)
    fin('Le rapport compare les échelles de la texture dans deux directions perpendiculaires.')

def mesures():
    start('Méthode    /    Contrôles','Ce qui a été vérifié','Image 398   /   Cycles')
    image(im(34),42,107,445,211)
    no(42,339,'Vue 34    /    Depuis la baie')
    tx(512,131,'Deux zones du mur ouest',23,'r')
    para(512,158,391,'Sur la vue 14, les deux rectangles échantillonnés restent fixes d’un rendu à l’autre.',13,17,maxy=192)
    for j,txt in enumerate(['SURFACE','AVANT','APRÈS']):
        tx([512,734,842][j],204,txt,10,'b',terr)
    for i,(nom,a,b) in enumerate([('Grandes assises','0,139','0,208'),('Moellons','0,251','0,222'),('Écart absolu','0,111','0,013')]):
        y=230+i*33
        trait(512,y-18,400)
        for x,t in zip([512,734,842],[nom,a,b]):tx(x,y,t,14,'b' if i==2 else 's')
    para(512,321,390,'Luminance relative des pixels sRVB linéarisés, sur une échelle de 0 à 1. Voir mesures/plages.json.',12.2,15.4,slate,maxy=350)
    trait(42,364,876)
    for x,t,para1,para2 in [
        (42,'Le fichier Blender','Les 337 images intégrées ont la même empreinte qu’avant la reprise. Les sommets et la topologie des 1 633 maillages ont aussi été comparés après réouverture. La caméra du film et les lumières sont conservées.',
         'Les deux faces signalées sur la Merveille ont été reprises. Les 3 109 faces restantes concernent les enseignes, les imprimés et les accessoires du bourg.'),
        (493,'Les limites des images','Les 76 images de comparaison sont des contrôles de 515 à 648 pixels sur le grand côté, à quatre ou cinq échantillons débruités. Les photos ont d’autres expositions. Elles guident le choix des nuances.',
         'Le relevé reste flou par endroits. La grande baie sous le triplet garde son fond opaque. Les jours ronds de la vue 27 demandent une vérification de forme. Les grisailles du réfectoire restent indépendantes du verre des fenêtres basses.')]:
        tx(x,401,t,22,'r')
        y=para(x,432,409,para1,13.8,18.2,maxy=530)
        para(x,y+9,405,para2,13.4,17.9,slate,maxy=606)
    fin('Crédits et licences des photos dans Sources.md. Détails des essais dans le dossier mesures.')

def fabriquer():
    global c
    c=canvas.Canvas(str(R/'Revue-textures.pdf'),pagesize=(W,H),pageCompression=1)
    c.setTitle('Les textures de l’abbaye · Mont-Saint-Michel')
    c.setAuthor('La Traversée · Revue Blender')
    couverture()
    paire(14,'Un mur, deux tailles de pierre','Le raccord sous les trois baies',
          'Au-dessus de la grande baie, la différence de teinte entre les rangs de granite et les petits moellons attirait davantage l’œil que le changement de taille des pierres. La patine est plus claire en haut et le mortier moins blanc en bas.',
          'Les quatre retours des contreforts suivent leurs arêtes. Les deux glacis reprennent leur longueur réelle. La verrière à l’étage inférieur conserve son fond opaque.',(26,44,479,309))
    paire(19,'Des assises lisibles sur la tour','Des dépôts plus ponctuels',
          'La pierre de la tour cumulait plusieurs couches de jaune et de brun. Le nouveau mélange retient ces nuances sur quelques blocs. Les marques d’humidité se poursuivent d’un fût à l’autre, sans repartir à chaque pierre.',
          'Les joints verticaux se décalent selon le rang et le pan de la tour. Le verre des baies voisines et les abat-sons gardent leur place. Les deux pages suivantes isolent la lumière et les raccords des arcs.',(71,0,505,326))
    lumiere()
    coupes()
    paire(16,'Le granite autour des verrières','Les sept verres gardent leurs matériaux',
          'Les coulures traversent désormais les assises entre les trois oculi. La pierre de chaque bloc prend une nuance propre. Les taches blanches sont plus fines sur le pignon, plus rares sur les encadrements.',
          'Sur les 2 080 triangles texturés du remplage, le rapport maximal entre les deux échelles de projection passe de 1,1760 à 1,0089. Le dépliage de 249 faces a été repris.',(0,18,515,332))
    paire(25,'Le toit du réfectoire et les lancettes','Une ardoise moins bleue',
          'Le gris du versant rejoint celui des autres couvertures. Sur une plage du toit, l’écart moyen entre bleu et rouge passe de 25,2 à 20,6 niveaux sur 255. Les joints des murs se lisent mieux dans les retraits entre les fenêtres.',
          'La photo prise du sol documente les pierres et les lancettes. Le choix du gris de la couverture s’appuie sur le survol fourni. Les quatre versants en bardeaux du cloître se comparent séparément en vue 28.',(14,0,392,253))
    paire(29,'Des lichens sur les reliefs du chevet','La pente guide la répartition des ocres',
          'Sur les piles du premier plan, le granite est moins roux. La patine dorée est plus soutenue sur les surfaces exposées au ciel. Une coloration chaude reste visible au fond, sur la chapelle axiale.',
          'Le cliché E009 est pris du côté sud. Il documente les variations de couleur sur les ressauts. Le cadrage plongeant se rapproche de la neuvième capture du survol.',(53,0,394,254))
    paire(7,'Les joints au fond des logis','Le grain se prolonge jusqu’à la clé',
          'Sur les six grands arcs du front sud et de son retour, 144 facettes se partagent douze bandes continues. Le motif se prolonge sur chaque demi-arc. L’ombre des niches reste visible sur les moellons.',
          'Sur 5 030 faces de pierre, 113 présentaient un écart de longueur supérieur à 1,5 % entre maillage et dépliage. Après reprise, aucune face de cette sélection ne dépasse le seuil.')
    paire(1,'Les trois arcs du Saut-Gaultier','Un seul déroulé pour chaque bloc',
          'La teinte des claveaux se rapproche du mur adjacent. Le grain tourne sur les chanfreins et sous les arches. Sur les 125 blocs, les interruptions du motif sont reportées côté mur.',
          'Le mélange de granite et de photographie se prolonge sur 8 491 faces voisines. Il diminue dans les embrasures sombres et sur les bords du relevé.')
    paire(4,'Les arcades de la terrasse ouest','La transition au niveau des vestiges',
          'L’assise intermédiaire coupait le dessin des pierres. Le mélange se prolonge maintenant sur les retours, avec une transition progressive autour de la végétation et des jours.',
          'Les deux arcades hautes et les vides de l’étage intermédiaire conservent des contours adoucis par le relevé. La vue lointaine de référence sert surtout à situer les deux niveaux.')
    paire(11,'La pierre fine du Grand Degré','Le grain du linteau et du tympan',
          'Les grandes plages lisses du portail reçoivent de fines inclusions minérales. La patine brune se renforce vers le pied des colonnettes. Le piquetage suit le plan du tympan.',
          'Un relief de matériau rend les petits creux visibles à la lumière. Les joints et les profils gardent leur géométrie. La visite conserve les portes ouvertes.')
    paire(27,'Les jours de la façade nord','Un écart de forme à distinguer de la couleur',
          'Sur les baies basses, le verre très métallique assombrissait les ouvertures. Les 822 faces de vitrage des salles des Chevaliers et des Hôtes reprennent les reflets du retour ouest. Les fers se détachent du gris bleuté.',
          'Le fond reste opaque. M008 montre des baies divisées sous des arcs. L’angle et la hauteur diffèrent. L’identification précise de chaque travée reste à confirmer avant de modifier sa forme.',(98,0,394,254))
    mesures()
    c.save()
if __name__=='__main__':fabriquer()
