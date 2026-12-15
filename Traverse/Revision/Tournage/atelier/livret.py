"""Livret de contrôle des plans de la Traversée. Utilise directement les PNG de Cycles."""
from pathlib import Path
import os, json, csv, textwrap
from PIL import Image
from reportlab.pdfgen.canvas import Canvas
from reportlab.pdfbase import pdfmetrics as fonts
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.lib.colors import HexColor
from comparer import D,TR,V18
W,H=1120,800
PRE=bool(os.getenv('ESSAI'))
def csvs(k):return {r['cadre']:r for r in csv.DictReader((D/f'mesures/{k}.csv').open())}
def doc(k):return json.loads((D/f'mesures/{k}.json').read_text())
brut=csvs('avant')
fin=csvs('apres')
A=doc('inventaire-apres')
sources=doc('poses-films-tournage')
c=Canvas(str(D/'Tournage.pdf')if not PRE else '/tmp/epreuve-tournage.pdf',pagesize=(W,H),pageCompression=1)
c.setTitle('Mont-Saint-Michel  /  Revue avant tournage')
c.setAuthor('Projet Mont-Saint-Michel 3D · bdubois-builds / révision de tournage')
for k,f in [('r','Sans'),('b','Sans-Bold'),('t','Serif'),('i','Serif-Italic')]:
    fonts.registerFont(TTFont(k,'/usr/share/fonts/truetype/dejavu/DejaVu'+f+'.ttf'))
encre='#142f32'; orge='#d9a569'; fond='#f7f5ef'; filet='#bac9c4'; gris='#475e5f'; rouille='#955127'
page=0
def rect(x,y,w,h,teinte):
    c.setFillColor(HexColor(teinte));c.rect(x,H-y-h,w,h,stroke=0,fill=1)
def txt(x,y,texte,taille=14,font='r',couleur=encre,fin=False):
    largeur=fonts.stringWidth(texte,font,taille)
    if x+largeur>W-23 and not fin:print('DÉBORDEMENT',page,texte)
    c.setFillColor(HexColor(couleur));c.setFont(font,taille)
    (c.drawRightString if fin else c.drawString)(x,H-y,texte)
def para(x,y,texte,largeur=478,taille=15,hauteur=22,font='r',couleur=gris):
    ligne=''
    for mot in texte.split():
        bloc=ligne+' '+mot if ligne else mot
        if fonts.stringWidth(bloc,font,taille)>largeur:
            txt(x,y,ligne,taille,font,couleur);ligne=mot;y+=hauteur
        else:ligne=bloc
    txt(x,y,ligne,taille,font,couleur)
    return y
def photo(nom,x,y,w,h,align='c'):
    f=D/nom
    if not f.exists() and PRE:
        f=Path(str(f).replace('/apres/','/avant/').replace('details-apres','details-avant'))
        if not f.exists():f=D/'avant/VM01-A.png'
    with Image.open(f) as im:
        a,b=im.size
    e=min(w/a,h/b)
    c.drawImage(str(f),x+((w-a*e)/2 if align=='c' else 0),H-y-(h+b*e)/2,a*e,b*e)
def entete(rubrique,titre):
    global page
    page+=1
    rect(0,0,W,H,fond)
    txt(48,36,'LE MONT-SAINT-MICHEL     /     REVUE DE TOURNAGE',12,'b')
    txt(1072,36,rubrique.upper(),12,'b',rouille,True)
    rect(48,51,1024,1,filet)
    txt(48,98,titre,34,'t')
    rect(48,747,1024,1,filet)
    txt(48,774,'LA TRAVERSÉE     /     BLENDER 4.5 LTS     /     CYCLES',11,'b',gris)
    txt(1072,774,f'{page:02}',13,'b',rouille,True)
def leg(x,y,t):txt(x,y,t,12,'b',gris)
def note(x,y,t,d,w=488):
    txt(x,y,t,19,'b')
    return para(x,y+28,d,w)
def valeur(k,champ,d=1):
    return f"{float(fin.get(k,brut[k])[champ]):.{d}f}".replace('.',',')
def paire(k,y,h,detail=False):
    for j,profil in enumerate(('avant','apres')):
        nom=('details-' if detail else '')+profil+'/'+k+'.png'
        if k=='cadre':nom='details/cadre-'+profil+'.png'
        photo(nom,48+j*520,y,504,h)
        leg(48+j*520,y+h+19,['AVANT    /    Passages','APRÈS    /    Tournage'][j])

def couverture():
    global page
    page=1
    rect(0,0,W,H,encre)
    txt(52,50,'MONT-SAINT-MICHEL     /     ÉDITION DE TOURNAGE',13,'b',orge)
    txt(1068,50,'BLENDER   4.5   LTS',13,'b',fond,True)
    txt(48,129,'Dernière revue avant tournage',52,'t',fond)
    txt(52,177,'La Traversée     ·     Vol sacré     ·     Sous le chœur     ·     La Veille',21,'t',filet)
    photo('details-apres/TR-0840.png',48,221,650,366)
    for j,k in enumerate(['VM01-B','VM04-B']):photo('apres/'+k+'.png',718,221+j*189,354,177)
    txt(48,621,'Le triforium et les verrières hautes',15,'i',fond)
    txt(1068,621,'La baie et l’auberge',15,'i',fond,True)
    rect(48,652,1024,1,'#506b6a')
    for j,(t,d) in enumerate([('13 plans','des deux films à 24 i/s'),('1 721 images','de la caméra de visite'),('68 paires','de rendus à comparer')]):
        txt(50+j*350,708,t,31,'t',orge);txt(52+j*350,743,d,15,'r',fond)
    c.showPage()

def synthese():
    entete('01   /   Décisions','Ce qui change pour la prise de vues')
    photo('apres/VM03-B.png',48,132,490,276)
    photo('apres/SC06-B.png',582,132,490,276)
    leg(48,432,'VM03    /    Le porche de la Grande Rue')
    leg(582,432,'SC06    /    La crypte des Gros Piliers')
    note(48,480,'Exposition et couleur',f"Dans le porche, les pixels très sombres passent de 33,8 % à {valeur('VM03-B','noirs_pct')} %. Le renvoi du ciel est plus neutre. Le contre-jour des verrières et de la crypte est atténué.")
    note(582,480,'Échelle et supports','Deux assises du palier ont été reconstruites sur un socle de pierre. Au fournil, quatre pains et un lot de douze baguettes retrouvent leur appui.')
    note(48,616,'Matières et textures','Les 337 images intégrées sont intactes. Le contrôle a relevé 3 109 faces aux UV aplatis avant intervention, puis aucune au seuil retenu après réouverture.')
    note(582,616,'Trajectoires','Les trois raccords continus du vol sont adoucis. Les durées et les coupes franches sont conservées. La caméra de La Traversée garde toutes ses clés.')
    c.showPage()

def lumiere():
    entete('02   /   Lumière','Passer de la rue sombre à l’auberge')
    paire('VM03-B',125,283)
    txt(48,473,'Grande Rue    /    image 589',20,'b')
    para(48,504,"Dans la zone couverte, les façades perdaient leurs détails. Une correction progressive atteint +1,10 IL sous le porche, puis redescend à +0,55 IL près de l’auberge. Le retour au niveau intérieur accompagne l’entrée.",475)
    para(48,627,"Les valeurs proviennent des PNG après AgX. Le seuil de 10 sur 255 signale des ombres profondes. La proportion dépend du cadrage et ne constitue pas une mesure d’éclairement.",472,13,19,'r',gris)
    txt(570,472,'Part des pixels très sombres',18,'b')
    for j,(k,n) in enumerate([('VM03-B','Porche'),('VM03-C','Entrée'),('VM05-C','Sortie'),('SC02-C','Pavés')]):
        y=508+55*j
        txt(570,y+9,n,14,'b')
        for a,v in enumerate((float(brut[k]['noirs_pct']),float(fin.get(k,brut[k])['noirs_pct']))):
            rect(660,y-10+a*14,8.4*v,9,orge if not a else encre)
            txt(1040,y-2+a*14,f'{v:.1f} %'.replace('.',','),12,'b',rouille if not a else encre,True)
    txt(660,723,'Avant',12,'b',rouille);txt(786,723,'Après',12,'b',encre)
    c.showPage()

def appuis():
    entete('03   /   Échelle','Un banc à hauteur d’assise')
    paire('Palier',126,284,True)
    photo('photos/1190.jpg',48,464,338,253)
    leg(410,480,'PALIER    /    Photo 1190 • thosam • Panoramax • CC BY-SA 4.0')
    para(410,518,"Sur la photographie, l’assise repose sur un soubassement maçonné. Dans la scène initiale, certains pieds du banc étaient suspendus à 38 cm du sol. Les quatre dalles suivent maintenant le ressaut du chemin.",640)
    txt(410,620,'45,7 à 49,4 cm',28,'t',rouille)
    para(410,657,"Hauteur côté passage, sur 68 sondages du sol de base. Les pavés peuvent réduire cette cote de 1 à 2 cm. Aucun nouvel obstacle sur les 2 173 positions de marche contrôlées. L’implantation des dalles reste interprétée.",640,14,20)
    c.showPage()

def boutique():
    entete('04   /   Matières','Le filet blanc de la boutique')
    paire('cadre',129,338)
    note(48,537,'Impression limitée au recto','Les biseaux de dix cadres recevaient l’image du recto. Sur 3 300 faces, le bois ou le métal du cadre reprend sa place. Les dix rectos, les coordonnées des affiches et la géométrie sont inchangés.')
    note(578,537,'Petits accessoires','Les coordonnées de 46 triangles ont été dépliées sur 22 maillages. Le déplacement maximal vaut 0,24 pixel à la résolution de 1 024 pixels. Les tangentes restent finies et aucune face voisine n’a été retournée.')
    para(48,708,'Témoin de studio isolé sur l’objet « Affiche • 0 ». Les deux images sont calculées avec le même éclairage.',1000,13,19,'i')
    c.showPage()

def pont():
    entete('05   /   Maçonneries','La patine au pied du pont')
    paire('SC03-A',124,284)
    photo('photos/Machicoulis.jpg',48,453,198,264)
    photo('apres/SC03-C.png',268,468,344,194)
    leg(268,686,'SC03    /    Contre-plongée sous l’arche')
    txt(644,477,'Une limite moins régulière',19,'b')
    para(644,509,"L’humidité se lit sur plusieurs assises. La teinte passe désormais du gris brun au vert sourd. La limite des dépôts et le grain sont calculés dans le repère de la pierre pour rester fixes pendant le travelling.",420,15,22)
    para(644,649,"Photo du Grand Degré par GoginkLobabi, Wikimedia Commons, CC BY-SA 4.0. La distribution précise des taches est une interprétation.",424,13,19)
    c.showPage()

def verre():
    entete('06   /   Contre-jour','Les verrières du chœur et de la crypte')
    paire('TR-0840',123,283,True)
    photo('photos/A041.jpg',48,463,325,224)
    leg(48,708,'A041    /    Triforium, vue intérieure')
    note(404,489,'Chœur et triforium','Le jour diffus du verre passe de 2,08 à 1,67. À l’image 840, le 95ᵉ centile de la luminance codée passe de 201 à 196 sur 255. La médiane reste à 119,7. Les plombs et l’éclairage indirect du verre sont conservés.',649)
    note(404,617,'Cinq chapelles de la crypte','Le verre reçoit son propre matériau. L’émission visible et réfléchie passe de 4,10 à 1,69. Le flux des rebonds diffus reste à 4,10. Les fers fins demandent un contrôle à la définition du master.',642)
    c.showPage()

def planches():
    pages=[('Vol sacré',['VM01','VM02','VM03']),('Vol sacré',['VM04','VM05','VM06']),('Du chœur à la baie',['VM07','SC01','SC02']),('Sous le chœur',['SC03','SC04','SC05'])]
    for i,(titre,cles) in enumerate(pages,1):
        entete(f'07   /   Planches des films   ·   {i} sur 5',titre)
        for j,k in enumerate(cles):
            y=134+j*207
            x=sources[k]
            titre=x[0]['photo'].split(' • ')[-1]
            txt(48,y,f'{k}    /    {titre}',14,'b')
            txt(1072,y,f"Images {x[0]['image']} – {x[-1]['image']}     ·     début, milieu, fin     /     {len(x)//24} s",12,'r',gris,True)
            for l,h in enumerate('ABC'):photo(f'apres/{k}-{h}.png',48+l*345,y+9,334,178)
        c.showPage()
    entete('07   /   Planches des films   ·   5 sur 5','La crypte et la baie de nuit')
    txt(48,143,'SC06    /    Sous le chœur',15,'b')
    txt(1072,143,'Images 1 561 – 2 016     ·     19 s',13,'r',gris,True)
    for l,h in enumerate('ABC'):photo(f'apres/SC06-{h}.png',48+l*345,158,334,187)
    para(48,381,'Le dernier mouvement traverse les Gros Piliers. Le cadre arrêté laisse quatre secondes au carton final. Les baies latérales restent les points les plus clairs de l’image.',1000)
    rect(48,437,1024,1,filet)
    txt(48,473,'La Veille    /    Axe nord indépendant',15,'b')
    txt(1072,473,'Images 1, 145 et 288     ·     12 s',13,'r',gris,True)
    for l,n in enumerate([1,145,288]):photo(f'nuit/veille-{n:04}.png',48+l*345,486,334,140)
    para(48,666,"La scène nocturne utilise un extérieur allégé pour cette trajectoire. Ses trois épreuves sont recalculées avec le flou de caméra et la lumière de lune du projet. Ce plan reste indépendant de la scène de jour.",1000)
    c.showPage()

def montage():
    entete('08   /   Mouvement','Trois raccords du vol')
    for j,(f,n,d) in enumerate([(337,'Fin de l’orbite','L’écart de focale à la coupe passe de 0,97 à 0,05 mm. La caméra freine à la fin de son tour. Cette correction avance légèrement le mouvement qui précède.'),
         (697,'Le seuil de l’auberge','La rotation entre les deux images passe de 5,60° à 0,59°. Le mouvement reste sur le tracé de la rue, sans marche arrière.'),
         (1273,'De la nef aux voûtes','La marche verticale est réduite de 26,2 à 3,2 cm. La courbe s’écarte au maximum de 18,2 cm du tracé initial. Le changement d’exposition passe de 0,12 à moins de 0,01 IL.')]):
        y=125+204*j
        for l,i in enumerate((f-1,f)):
            photo(f'mouvement/VM-{i:04}.png',48+301*l,y,294,165)
            leg(48+301*l,y+181,f'VM    /    image {i}')
        txt(674,y+25,n,19,'b')
        para(674,y+54,d,393,14,20)
    c.showPage()
def visite():
    entete('09   /   Plan-séquence','La Traversée en quinze regards')
    clefs=sorted(k for k in brut if k.startswith('TR-'))
    for i,k in enumerate(clefs):
        x=48+i%5*206;y=126+i//5*165
        photo(f'apres/{k}.png',x,y,199,112)
        txt(x,y+134,f"{int(k[3:])}    {TR[i]}",12,'b',gris)
    note(48,643,'Mouvement d’origine','Les 1 721 positions, rotations, focales et expositions ont été relues et comparées à la scène Passages.',487)
    note(580,643,'Sortie de la scène principale','2 560 × 1 440 pixels, 20 images par seconde. La caméra de visite conserve son réglage sans flou de mouvement.',488)
    c.showPage()
def v18():
    entete('10   /   Version 18','De la Grande Rue au Châtelet')
    for j,numero in enumerate([1279,1300,1339,1368,1379,1417]):
        y=130+194*(j//2);x=48+522*(j%2)
        leg(x,y,f'{j+1:02}   {V18[j]}     /     {numero/24:.2f} s'.replace('.',','))
        photo(f'photos/V18/ref{numero}.jpg',x,y+17,248,105)
        photo(f'apres/V18-{j+1:02}.png',x+255,y+17,248,105)
        txt(x,y+143,'Archive V18',12,'r',gris);txt(x+255,y+143,'Tournage',12,'r',gris)
    para(48,697,'Les axes sont reconstitués d’après la vidéo. Le soleil, le flou et les déformations de bord diffèrent. Ces images permettent de contrôler les volumes des murets et la continuité des passages.',1000,14,20)
    c.showPage()

def cadres():
    entete('11   /   Définition','Quatre détails à l’échelle du film')
    for i,(code,nom,note) in enumerate([
        ('VM03-589','Sous le porche','Colombages et vitrage en sortie d’ombre'),
        ('VM07-1357','Verrières hautes','Contraste entre la pierre et les vitrages'),
        ('SC03-553','Le pied du pont','Granite humide, taille des blocs et joints'),
        ('SC06-1789','Les Gros Piliers','Contre-jour dans la crypte')]):
        x=48+i%2*527
        y=118+i//2*294
        photo('extraits-1080/'+code+'.png',x,y,482,228)
        txt(x+62,y+250,code+'    /    '+nom,14,'b')
        txt(x+62,y+270,note,13,'r',gris)
    para(48,729,'Fenêtres de rendu sur le cadre 1 920 × 1 080, PNG 16 bits et huit échantillons. Fichiers originaux dans extraits-1080.',1024,13,18,'i')
    c.showPage()

def conclusion():
    entete('12   /   Utilisation','Préparer le tournage dans Blender')
    note(48,152,'La caméra active','Ouvrir Traverse-Tournage.blend avec Blender 4.5 LTS. Le plan-séquence de La Traversée reste actif et toutes les textures sont embarquées. F12 calcule l’image courante.')
    note(578,152,'Les deux films à 24 i/s','Dans l’éditeur de texte de Blender, ouvrir « Tournage • choisir un plan.py ». Choisir le code VM01 à VM07 ou SC01 à SC06 puis appuyer sur Alt + P. Enregistrer le plan séparément. Rouvrir le maître pour le suivant.')
    rect(48,303,1024,1,filet)
    txt(48,339,'Contrôles effectués',20,'b')
    txt(578,339,'Limites de cette revue',20,'b')
    para(48,372,'Les 5 177 poses animées et six repères V18 ont été sondés à hauteur de caméra. Aucune intersection détectée avec les maillages testés sur les 5 166 segments. Les cinq rayons vers le plan proche couvrent son centre et ses coins.',482)
    para(578,372,'Les contrôles de collision utilisent le décor à l’image 398, avec les instances de collections. Les instances générées par nœuds et les déplacements entre les échantillons restent à surveiller.',480)
    para(48,504,'Épreuves fixes en 400 px de large à 3 échantillons et détails en 624 px à 6 échantillons, sauf le cadre en studio. Raccords en 448 px avec obturateur de 0,34 image. AgX et débruitage activés.',482)
    para(578,504,'Les épreuves de travail ne permettent pas de conclure sur le scintillement des plombs ou des feuillages en pleine définition. Pour le master, contrôler en priorité les virages aux images 746 et 954 de Vol sacré, les flammes et les baies de la crypte à la cadence cible.',482)
    rect(48,633,1024,1,filet)
    para(48,656,"Maquette et films du projet Mont-Saint-Michel 3D, bdubois-builds, CC BY 4.0. Extérieur dérivé de Drones-Center pour le CMN. Photo A041 par Hyppolyte de Saint-Rambert, Wikimedia Commons, CC BY-SA 4.0. Les liens vers les originaux et les autres crédits figurent dans le dossier de tournage. Épreuves de révision calculées à partir de la maquette modifiée.",1020,12,18)
    c.showPage()

if __name__=='__main__':
    for bloc in [couverture,synthese,lumiere,appuis,boutique,pont,verre,planches,montage,visite,v18,cadres,conclusion]:bloc()
    c.save()
    print(page,'pages')
