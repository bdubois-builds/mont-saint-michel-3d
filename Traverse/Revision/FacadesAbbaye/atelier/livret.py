"""Carnet de lecture de la maquette. Conserve les proportions de chaque photographie."""
from reportlab.pdfgen import canvas
from reportlab.lib.colors import HexColor
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.lib.utils import simpleSplit,ImageReader
from album import R,S,D,lire,programme,sha as hash_fichier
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
    tx(42,645,'MONT-SAINT-MICHEL    /    LES FAÇADES',9.3,'b',slate)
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

def note(x,y,w,titre,texte,stop=609):
    tx(x,y,titre.upper(),10.6,'b',terr,lim=w)
    return para(x,y+24,w,texte,14,18.6,ink,maxy=stop)

def duo(n,y,h,zone=None):
    for x,cle,leg in [(42,'avant','Avant'),(486,'apres','Après')]:
        if zone:crop(im(n,cle),x,y,432,h,zone)
        else:image(im(n,cle),x,y,432,h)
        tx(x,y-9,leg.upper(),10.5,'b',slate)

def source_drones():
    tx(42,605,'Drones-Center pour le Centre des monuments nationaux, 2022  /  CC BY 4.0  /  Recalage et projection orthographique',10,'s',slate)
    titre_url('https://sketchfab.com/3d-models/le-mont-saint-michel-1ee28153b0954635999a2c897c0fad59',42,590,305,18)
    titre_url('https://creativecommons.org/licenses/by/4.0/',352,590,85,18)

def couverture():
    c.bookmarkPage('entree')
    c.addOutlineEntry('Le front nord','entree')
    rect(0,0,W,H,ink)
    tx(42,35,'MONT-SAINT-MICHEL      /      LA TRAVERSÉE',11,'b',gold)
    tx(918,35,'REVUE DU MODÈLE      /      BLENDER 4.5 LTS',10,'b',gold,'d')
    tx(40,98,'Les façades de l’abbaye',50,'r',bg)
    tx(42,135,'Les baies de la Merveille et les arcades de la terrasse ouest',21,'i',bg)
    image(im(35),42,162,876,412)
    tx(42,606,'35    /    SALLE DES CHEVALIERS',11,'b',gold)
    tx(918,606,'Rendu corrigé depuis le nord',14,'i',bg,'d')
    rect(42,624,876,.7,'#496267')
    tx(42,646,'12 vues avant et après     ·     16 vues autour du Mont     ·     4 essais de lumière',11,'s',bg)
    tx(918,646,'CYCLES     /     IMAGE 398',10,'b',gold,'d')
    c.showPage()

def situation():
    start('Repères  /  La Merveille','Lire la façade depuis la baie','Est à gauche    ·    Ouest à droite')
    crop(D/'corroyer-1877-fig-73.jpg',42,111,448,300,(407,282,1940,1300))
    tx(42,432,'FIG. 73    /    ÉDOUARD CORROYER, 1877',10.5,'b',terr)
    titre_url('https://archive.org/download/descriptiondelab00corr/descriptiondelab00corr.pdf#page=214',42,416,300,20)
    image(photo('M009'),506,111,412,300)
    tx(506,432,'M009    /    DEPUIS LES JARDINS',10.5,'b',terr)
    note(42,476,404,'Deux salles sous les toits','À gauche se trouve la salle des Hôtes sous le réfectoire. À droite, la salle des Chevaliers porte le cloître. Chacune présente sept travées. Elles sont numérotées de gauche à droite pour chaque salle.')
    note(506,476,412,'Ce que montre la gravure','Corroyer dessine un projet de restauration. Les photos récentes et le relevé 3D précisent la forme des ouvertures actuelles, particulièrement près des cheminées et du massif des latrines.')
    fin('La gravure et les crédits renvoient aux originaux.',('M009',))

def nord():
    start('Merveille  /  Les Chevaliers','Deux cercles et cinq verrières cintrées','Vue 35')
    duo(35,125,204)
    crop(D/'zone1.jpg',42,347,876,188,(45,140,1416,304))
    tx(42,555,'RELEVÉ    /    ENTRE LES CONTREFORTS',10.5,'b',terr)
    tx(42,581,'Les deux oculi restent au-dessus du massif. Les quatre pans coupés suivent les conduits. La patine est plus discrète dans le rendu.',13.6)
    source_drones()
    fin('Comparaison des silhouettes, à des angles de vue différents.')

def detail(n,titre,salle,ref,texte,leg,bloc=None):
    start('La Merveille  /  '+salle,titre,'Vue %02d'%n)
    for x,cle,nom in [(42,'avant','Avant'),(336,'apres','Après')]:
        tx(x,124,nom.upper(),11,'b',slate)
        if bloc:crop(im(n,cle),x,136,282,313,bloc)
        else:image(im(n,cle),x,136,282,313)
    tx(630,124,'PHOTO    /    '+ref,11,'b',slate)
    image(photo(ref),630,136,288,205)
    para(630,365,288,leg,13.8,18,slate,'i',maxy=455)
    trait(42,471,876)
    for i,(titre,explication) in enumerate(texte):
        note(42+i*446,500,430,titre,explication)
    fin('Crédit de la photographie', (ref,))

def baie():
    detail(36,'Une baie contre la cheminée','Les Chevaliers','C009',[
        ('Le pan coupé','Sur le côté droit de la verrière, la maçonnerie s’incline devant le conduit. La baie se termine sur un appui horizontal. L’encadrement comporte deux rangs de pierre décalés.'),
        ('Les fenêtres basses','Les châssis étroits descendent sur un appui biseauté. Son bord dépasse le pied du meneau pour éviter que celui-ci paraisse suspendu en contre-plongée.')],
        'Depuis l’intérieur, la cheminée explique le biais de la vitre. L’orientation est inversée depuis les jardins.')
    detail(37,'Les deux galeries de petits jours','Les Chevaliers','M006',[
        ('Le dessin des arcatures','De part et d’autre du mur à deux fentes, chaque galerie comprend deux rangées de cinq ouvertures. La pente des dalles suit les mesures prises dans le relevé.'),
        ('La profondeur reste incertaine','Sur un petit jour sombre, la photogrammétrie peut restituer le fond, le montant ou un pan de mur plein. Les fonds de la maquette sont volontairement dans l’ombre.')],
        'Les deux grandes arcades se prolongent vers le bas. La photo confirme les deux étages de petites ouvertures, plus difficiles à lire dans le relevé.',(91,48,798,738))

def contreforts():
    start('La Merveille  /  Les Chevaliers','Les contreforts se resserrent','Vue 35    /    Détail')
    for x,t,f,zone in [
            (42,'Avant',im(35,'avant'),(69,46,294,250)),
            (338,'Après',im(35),(69,46,294,250)),
            (634,'Relevé  /  Élévation nord',D/'zone1.jpg',(131,149,374,318))]:
        tx(x,119,t.upper(),10.5,'b',slate)
        crop(f,x,130,284,241,zone)
    note(42,396,405,'Les deux premières travées',
        'Le premier contrefort empiétait sur la deuxième paire de fenêtres. Les angles du ressaut et les positions des deux meneaux ont été repris. La première paire de fenêtres est plus large que la suivante.')
    note(492,396,426,'Six contreforts mesurés à 71 hauteurs',
        'Les coupes vont de 74,50 à 78,00 m par pas de 5 cm. On mesure la largeur de la partie qui avance de plus de 50 cm sur le mur. Les deux extrémités de la façade sont exclues.')
    rect(42,496,876,90,'#e5eae4')
    chiffres=lire(D/'largeurs.json')['ensemble']
    for i,(lab,mesure) in enumerate(zip(('Écart médian avant','Écart médian après','Écart maximal après'),
            [*chiffres['mediane_erreur_absolue_m'],chiffres['maximum_erreur_absolue_m'][1]])):
        from decimal import Decimal, ROUND_HALF_UP
        x=63+292*i
        tx(x,521,lab.upper(),11,'b',slate)
        valeur=str((100*Decimal(str(mesure))).quantize(Decimal('0.1'),rounding=ROUND_HALF_UP)).replace('.',',')
        tx(x,565,valeur+' cm',37,'r',terr if not i else '#155a54')
    source_drones()
    fin('Écarts absolus de largeur dans 426 coupes du modèle et du relevé.')

def angle():
    start('Merveille  /  Les Chevaliers','Du jardin au pignon ouest','Vues 38 et 27')
    image(im(38),42,110,496,282)
    image(photo('M008'),554,110,364,282)
    tx(42,412,'38   /   CONTRE-PLONGÉE',10.5,'b',terr)
    tx(554,412,'M008   /   LES APPUIS VUS D’EN BAS',10.5,'b',terr)
    crop(im(27),42,433,366,170,(487,160,492,229))
    note(432,463,472,'27   /   Le retour du mur','Sous le petit pignon, deux paires de baies portent chacune un trèfle. Une arcade en retrait les prolonge vers le bas. Le dessin des trèfles et les profondeurs de la niche sont interprétés à partir des vues obliques et du relevé.')
    fin('',('M008',))

def hotes():
    start('Merveille  /  Les Hôtes','La cinquième travée retrouve sa baie','Vues 39 et 40')
    duo(39,126,196)
    for i,k in enumerate(['avant','apres']):
        crop(im(40,k),42+i*240,345,230,244,(315,63,528,560))
    image(photo('M012'),528,345,390,244)
    tx(42,607,'40    /    MUR PLEIN',10.3,'b',terr)
    tx(282,607,'40    /    LANCETTES HAUTES',10.3,'b',terr)
    tx(528,607,'M012    /    LE MASSIF SOUS LES DEUX JOURS',10.3,'b',terr)
    fin('',('M012',))
    detail(41,'Les assises du tympan et les plombs','Les Hôtes','M010',[
        ('Un grand arc de décharge','Le parement clair se prolonge entre les deux lancettes. Les rangées de pierres alternent les joints verticaux. Leur hauteur et la division des blocs sont estimées.'),
        ('Le verre sous le réfectoire','Les losanges sont tracés à l’échelle du modèle. Les barres horizontales restent en relief. Le rouge sombre des châssis inférieurs se voit surtout de près.')],
        'Les deux jours sous l’arc se distinguent du rang serré des lancettes du réfectoire à l’étage supérieur.')

def terrasse():
    start('Terrasse ouest  /  Les vestiges','Les ouvertures sous les grands arcs','Vue 04')
    duo(4,124,315)
    note(42,475,431,'Une crête de mur plus lisible','La couvertine suit la pente du relevé. Les dalles sur la plateforme et les pierres de rive reprennent le granit des claveaux. Les appuis des petits jours restent à des hauteurs différentes.')
    note(486,475,431,'Ce qui reste flou','Les ruines à droite du ressaut, la végétation et une partie du recul sous les arcs conservent les surfaces lissées de la photogrammétrie. La reprise se limite aux bords identifiables.')
    fin('278 blocs de pierre ajoutés sur la terrasse.')
    start('Terrasse ouest  /  Les vestiges','Les seuils et le retour incliné','Vues 05 et 06')
    duo(5,126,278)
    crop(im(6),42,421,346,175,(181,126,559,283))
    image(photo('B059'),403,421,250,175)
    image(photo('B086'),668,421,250,175)
    for x,lab in [(42,'06   /   PIERRES DE RIVE'),(403,'B059   /   LA TERRASSE'),(668,'B086   /   DEPUIS LA BAIE')]:
        tx(x,611,lab,10,'b',terr)
    fin('',('B059','B086'))

def lumiere():
    start('Contrôle des matériaux','Les reflets sous deux éclairages','Vues 35, 37, 40 et 41')
    tx(42,122,'LUMIÈRE DU PROJET',10.7,'b',slate)
    tx(486,122,'ESSAI    /    SOLEIL AU NORD-EST',10.7,'b',slate)
    for x,cle in [(42,'apres'),(486,'soleil')]:
        image(im(35,cle),x,134,432,203)
        for i,n in enumerate([37,40,41]):
            f=im(n,cle)
            w,h=ImageReader(str(f)).getSize()
            u,v0,q=[(.22,.08,.875),(.34,.018,.75),(.18,.072,.74)][i]
            h1=min(h*q,w*(1-u)*1.16)
            crop(f,x+i*146,346,140,163,(u*w,v0*h,h1/1.16,h1))
            tx(x+i*146,525,'%02d'%n,10,'b',slate)
    para(42,558,876,'Dans chaque paire, la caméra et l’exposition restent fixes. Le soleil est déplacé au nord-est pour vérifier les creux, les barres et les reflets. Ce second calcul utilise une définition réduite. Le fichier livré conserve son éclairage animé.',14.2,20)
    fin('Vues de contrôle agrandies. Les quatre paires sont consultables dans Tour-360.html.')

def verre():
    start('Contrôle des matériaux','La luminosité des vitres','Quatre vues de la Merveille')
    chiffres=lire(D/'reflets.json')
    assert all(chiffres[v[n]['cle']][cle]['sha256']==hash_fichier(im(n,cle))
               for cle in ('avant','apres','soleil') for n in [35,37,40,41])
    for x,k,t in [(42,'apres','Lumière du projet'),(258,'soleil','Soleil au nord-est')]:
        tx(x,128,t.upper(),10.5,'b',slate)
        iw,ih=ImageReader(str(im(41,k))).getSize()
        crop(im(41,k),x,140,207,328,(iw*.17,ih*.105,iw*.66,ih*.90))
    rect(487,140,431,328,'#e5eae4')
    tx(504,170,'NIVEAU MÉDIAN DU VERRE SUR 255',11.3,'b',slate)
    tx(504,195,'Vue',12,'b',slate)
    tx(789,195,'Projet',12,'b',slate,'d')
    tx(897,195,'Nord-est',12,'b',slate,'d')
    for i,(n,lab) in enumerate([(35,'Les Chevaliers'),(37,'Les oculi'),(40,'Le massif'),(41,'Les lancettes')]):
        y=225+42*i
        trait(504,y-21,394,'#c4cecb')
        tx(504,y,str(n),12.2,'b',terr)
        tx(538,y,lab,16,'r')
        for x,k in [(789,'apres'),(897,'soleil')]:
            val=chiffres[v[n]['cle']][k]['luma_mediane_p99_max'][0]
            tx(x,y,f'{val:.1f}'.replace('.',','),14,'b',ink,'d')
    for i,k in enumerate(['apres','soleil']):
        total=sum(r[k]['pixels'] for r in chiffres.values())
        blancs=sum(r[k]['quasi_blancs'] for r in chiffres.values())
        tx(504,410+26*i,('Projet','Nord-est')[i],12,'b',slate)
        txt=f'{blancs:,} sur {total:,} pixels proches du blanc'.replace(',',' ')
        tx(897,410+26*i,txt,12.3,'s',ink,'d',lim=303)
    note(42,510,420,'Ce que mesure ce contrôle','Dans les rendus des deux murs, on écarte les bords des vitres et les fers en relief. Un pixel est proche du blanc si ses trois composantes atteignent au moins 248 sur 255. Les deux séries ont des définitions différentes.')
    note(490,510,428,'Ce que l’on voit','Le soleil modifie le reflet sur les carreaux et l’ombre du meneau. Les plombs en losange restent visibles. La mesure décrit les images à ces angles. Le fond opaque du verre limite la restitution des vues de l’intérieur vers la baie.')
    fin('Mesure sur les images affichées après AgX. Les valeurs détaillées figurent dans reflets.json.')

def quantifier():
    start('Contrôle des profondeurs','Comment les façades suivent le relevé','14 travées    /    Face nord')
    para(42,122,876,'Pour chaque point, on mesure la distance entre la première surface du mur modélisé et celle du relevé. La médiane est l’écart qui sépare les deux moitiés de la série. Les mesures portent sur la profondeur depuis le nord.',14.6,20.2)
    donnees=[lire(D/s)['ensemble']for s in ('ecarts.json','ecarts-decales.json')]
    fmt=lambda n:f'{100*n:.1f}'.replace('.',',')
    rect(42,168,876,213,'#e5eae4')
    tx(59,194,'ÉCART MÉDIAN ABSOLU EN CENTIMÈTRES',11,'b',slate)
    for i,d in enumerate(donnees):
        y=221+81*i
        tx(59,y+5,('Points de réglage','Coupes décalées')[i],16.6,'r')
        tx(59,y+26,f"{d['n']:,} points".replace(',',' '),12,'s',slate)
        for k in [0,1]:
            cl=(terr,'#155a54')[k]
            tx(260,y+4+k*25,('Avant','Après')[k],12.4,'b',cl,'d')
            n=d['mediane_absolue_m'][k]
            rect(278,y-7+k*25,2100*n,12,cl)
            tx(287+2100*n,y+4+k*25,fmt(n)+' cm',12.2,'b',cl)
        if i==0:trait(59,y+50,841,'#c8d3ce')
    note(42,421,410,'Où subsistent les différences','Sur les 3 486 points de réglage, 67 écarts dépassent 50 cm. Sur les 6 888 points décalés, il en reste 126. Les plus grands concernent les petites ouvertures proches des latrines, avec un maximum de 2,11 m. Un changement de quelques centimètres peut faire passer du bord d’une pierre au fond sombre du jour.')
    note(491,421,427,'Portée de la mesure','Les coupes décalées ont aidé à repérer le problème de largeur des contreforts. Elles utilisent le même relevé de drone. Elles ne mesurent ni la couleur ni la fidélité du reste du Mont. À la terrasse, les vues lointaines ne permettent pas de confirmer le détail de chaque pierre.')
    fin('Comparaison du modèle à la grille du relevé de Drones-Center, au pas de 2,5 cm.')

def localiser():
    """Report des 6 888 sondes décalées sur des colonnes en élévation."""
    import csv
    from collections import defaultdict
    start('Contrôle des profondeurs','Où restent les écarts de relief','Face nord    /    Coupes décalées')
    tx(42,118,'Chaque travée réunit six coupes de 82 points. Les couleurs indiquent la distance absolue au relevé.',14,'s')
    palette=['#d3e5df','#79b2ad','#2c6866','#e6a24b','#a24328']
    for i,t in enumerate(['0 à 5 cm','5 à 10 cm','10 à 25 cm','25 à 50 cm','Plus de 50 cm']):
        x=42+i*177
        rect(x,135,14,14,palette[i])
        tx(x+21,146,t,12,'b',slate)
    data=defaultdict(list)
    with (D/'profils-decales.csv').open() as fl:
        for l in csv.DictReader(fl):
            data[l['salle'],int(l['travee_depuis_est'])].append(l)
    assert len(data)==14
    for j,salle in enumerate(['Hôtes','Chevaliers']):
        x=126+400*j
        tx(x,177,'SALLE DES '+salle.upper(),11.2,'b',terr)
        for k in range(7):
            col=x+56*k
            tx(col+24,196,str(k+1),12,'b',slate,'c')
            tab=data[salle,k+1]
            assert len(tab)==492
            tab.sort(key=lambda l:(-float(l['z']),-float(l['x'])))
            for i,cle in enumerate(['avant_m','apres_m']):
                num=0
                for a,l in enumerate(tab):
                    delta=round(abs(float(l[cle])-float(l['releve_m'])),5)
                    cat=sum(delta>c for c in (.05,.10,.25,.50))
                    num+=int(cat==4)
                    rect(col+a%6*8,203+i*158+(a//6)*1.64,8.04,1.68,palette[cat])
                tx(col+24,348+i*158,str(num),10.2,'b',terr if num else slate,'c')
    for i,t in enumerate(['AVANT','APRÈS']):
        y=203+i*158
        tx(42,y+11,t,11.4,'b',terr)
        tx(42,y+33,'78,18 m',10.7,'s',slate)
        tx(42,y+131,'68,05 m',10.7,'s',slate)
        tx(42,y+145,'> 50 cm',10.2,'b',slate)
    trait(42,521,876)
    note(42,545,417,'Lire la carte','Les numéros vont de l’est vers l’ouest pour chaque salle. Les nombres sous les bandes comptent les écarts supérieurs à 50 cm. L’espacement horizontal des points est schématique.',stop=610)
    note(490,545,428,'Les petits arcs à contrôler','Les travées 4 et 6 des Chevaliers regroupent 61 des 126 écarts supérieurs à 50 cm. La deuxième travée en conserve 27 près du contrefort et de la fenêtre.',stop=610)
    fin('Positions et valeurs en mètres dans mesures/profils-decales.csv.')


def resultat():
    start('Le tour de l’abbaye','Quatre points de vue sur le Mont','16 positions dans Tour-360.html')
    for j,k in enumerate([0,4,8,12]):
        f=R/'orbite'/f'{k:02d}.png'
        x=42+220*j
        image(f,x,115,215,178)
        tx(x,314,['NORD','EST','SUD','OUEST'][j],11,'b',terr)
    trait(42,337,876)
    note(42,369,420,'Le fichier livré','Les 337 images du projet sont incorporées. Les 70 points de contrôle sur la façade nord atteignent le matériau prévu. Les tests de la terrasse trouvent les centres des huit ouvertures libres de tout nouveau bloc. Les essais de lumière ne changent pas la visite.')
    note(488,369,430,'Limites de la restitution','Le verre bleu des baies basses représente un reflet sur un fond opaque. On ne voit pas les salles à travers ce verre. Les vitraux de l’abbatiale et les grisailles hautes du réfectoire conservent leurs réglages. La patine et les motifs des plombs sont interprétés.')
    trait(42,498,876)
    tx(42,528,'Scène de référence',16,'r')
    tx(237,528,'Traverse-Textures.blend     /     '+op['empreinte'][:16],13,'b',slate)
    tx(42,554,'Scène corrigée',16,'r')
    tx(237,554,'Traverse-Facades.blend     /     '+op['sha256'][:16],13,'b',slate)
    para(42,587,870,'Relevé du Mont Saint-Michel par Drones-Center pour le Centre des monuments nationaux, 2022, CC BY 4.0. Les crédits du modèle, les notices et les licences photographiques accompagnent l’archive.',12.2,16,slate)
    titre_url('https://sketchfab.com/3d-models/le-mont-saint-michel-1ee28153b0954635999a2c897c0fad59',42,574,535,18)
    titre_url('https://creativecommons.org/licenses/by/4.0/',579,574,94,18)
    fin('Blender 4.5.17   /   Cycles   /   AgX')

def fabriquer(destination):
    global c
    c=canvas.Canvas(str(destination),pagesize=(W,H),pageCompression=1)
    c.setTitle('Mont-Saint-Michel · Les façades de l’abbaye')
    c.setAuthor('La Traversée du Mont-Saint-Michel')
    for page in (couverture,situation,nord,baie,contreforts,angle,hotes,terrasse,lumiere,verre,quantifier,localiser,resultat):
        page()
    c.save()
if __name__=='__main__':fabriquer(R/'Revue-facades.pdf')
