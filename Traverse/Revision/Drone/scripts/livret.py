"""Livret A4 paysage. Les épreuves et les photographies sont insérées sans retouche."""
from reportlab.pdfgen.canvas import Canvas
from reportlab.lib.colors import HexColor
from reportlab.pdfbase import pdfmetrics as pm
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.lib.utils import simpleSplit
from reportlab.lib.pagesizes import A4,landscape
from PIL import Image
from pathlib import Path
import sys
from album import R,S,D,lire
dst=R/'Revue-Abbaye.pdf'
P=R/'apres'
def final(k):
    return P/(k+'.png')
W,H=landscape(A4)
doc=Canvas(str(dst),pagesize=(W,H),pageCompression=1,invariant=True)
doc.setAuthor('Révision du modèle Traverse · Mont-Saint-Michel 3D')
doc.setTitle('Le Mont-Saint-Michel • Les élévations de l’abbaye')
for key,nom in [('r','DejaVuSans'),('b','DejaVuSans-Bold'),('s','DejaVuSerif'),('sb','DejaVuSerif-Bold')]:
    pm.registerFont(TTFont(key,'/usr/share/fonts/truetype/dejavu/'+nom+'.ttf'))
vert='#113841';encre='#182f34';gris='#4c6264';ocre='#9d561c';papier='#f8f7f2';filet='#ccd6d1';blanc='#ffffff'
refs=lire(D/'references.json')
textes={v[0]:v[1:] for l in (S/'legendes.txt').read_text().splitlines() if (v:=l.split('|'))}
M=35;L=W-2*M
def cadre(x,y,w,h,couleur):
    doc.setFillColor(HexColor(couleur));doc.rect(x,H-y-h,w,h,stroke=0,fill=1)
def mot(x,y,msg,size=10,fonte='r',c=encre,lim=None,lien=None):
    if lim:
        while pm.stringWidth(msg,fonte,size)>lim and size>6.25:size-=.2
        assert pm.stringWidth(msg,fonte,size)<lim+.1,(msg,lim)
    doc.setFillColor(HexColor(c));doc.setFont(fonte,size);doc.drawString(x,H-y,msg)
    if lien:doc.linkURL(lien,(x,H-y-3,x+pm.stringWidth(msg,fonte,size),H-y+size),relative=0)
def para(x,y,txt,w,sz=10,pas=14,fonte='r',c=gris,fin=557):
    for l in simpleSplit(txt,fonte,sz,w):
        assert y<fin,(doc.getPageNumber(),l,y)
        mot(x,y,l,sz,fonte,c)
        y+=pas
    return y
def image(f,x,y,w,h,couleur=None):
    if couleur:cadre(x,y,w,h,couleur)
    with Image.open(f)as im:a,b=im.size
    t=min(w/a,h/b)
    doc.drawImage(str(f),x+(w-a*t)*.5,H-y-h+(h-b*t)*.5,a*t,b*t)
def page(sujet,titre):
    cadre(0,0,W,H,papier)
    mot(M,31,'LE MONT-SAINT-MICHEL      /      REVUE DE L’ABBAYE',8.7,'b',vert)
    mot(W-255,31,sujet.upper(),8,'b',ocre,219)
    cadre(M,43,L,.65,filet)
    mot(M,78,titre,24,'s',vert,L)
def fin():
    cadre(M,566,L,.6,filet)
    mot(M,582,'Projet Mont-Saint-Michel 3D, bdubois-builds    ·    Relevé Drones-Center    ·    Reprises de la maquette Traverse',7.4,'r',gris)
    mot(W-75,582,'%02d'%doc.getPageNumber(),9,'b',vert)
    doc.showPage()
def etiquette(x,y,texte):
    mot(x,y,texte.upper(),8.1,'b',ocre)
def fiche(k,titre,indice,constat,choix,limite):
    page('Signalement   /   '+k[:2],titre)
    larg=505;haut=221
    for i,(statut,chemin) in enumerate([('Avant',R/'avant'/(k+'.png')),('Après',final(k))]):
        y=99+i*(haut+10);image(chemin,M,y,larg,haut,'#142c32')
        cadre(M+7,y+7,46,17,vert);mot(M+13,y+19,statut.upper(),8,'b',blanc)
    x=M+larg+24;w=W-x-M
    mot(x,122,indice,16,'s',vert,w)
    y=143
    for t,txt in [('Diagnostic',constat),('Reprise',choix),('Ce que montre la vue',limite)]:
        etiquette(x,y+12,t)
        y=para(x,y+30,txt,w,10.4,15.2)+12
    m=lire(R/'avant'/(k+'.json'))
    mot(x,544,f"Caméra {k}   ·   {m['focale']:.1f} mm   ·   {m['taille'][0]} × {m['taille'][1]} px".replace('.',','),8.1,'b',gris,w)
    fin()
def double(titre,duo):
    page('Détails de construction',titre)
    w=(L-10)/2
    for i,k in enumerate(duo):
        y=103+233*i
        etiquette(M,y,'Avant     /     '+k);etiquette(M+w+10,y,'Après     /     '+textes[k][1])
        image(R/'avant'/(k+'.png'),M,y+9,w,170,vert);image(final(k),M+w+10,y+9,w,170,vert)
        para(M,y+195,textes[k][2],L,9.7,13)
    fin()
def credits(x,y,w,ref):
    mot(x,y,('Bluetrain (attribution présumée)' if ref['id']=='079' else ref['auteur'])+'   ·   '+ref['licence'],7.6,'b',gris,w,ref['url_licence'])
    mot(x,y+12,'Source Wikimedia Commons  ↗',7.5,'r',ocre,w,ref['url'])
def triptyque(titre,ids):
    page('Tirage photographique',titre)
    w=(L-24)/3
    for j,s in enumerate(['Photographie','Témoin Blender','Après reprise']):etiquette(M+j*(w+12),104,s)
    for i,k in enumerate(ids):
        ref=refs[k[1:4]];y=114+221*i
        for j,p in enumerate([R/ref['photo'],R/'avant'/(k+'.png'),final(k)]):
            image(p,M+j*(w+12),y,w,146,'#e1e7e2')
        credits(M,y+163,w,ref)
        mot(M+w+12,y+162,k+'   /   '+textes[k][1],11,'b',vert,w*2+12)
        para(M+w+12,y+177,textes[k][2],w*2+12,9,12)
    fin()
def couverture():
    page('Blender 4.5    /    Cycles','Du réfectoire à la flèche')
    nord=R/'details/Detail-01-mer.png'
    image(nord,M,99,L,348,vert)
    for i,(entete,txt) in enumerate([('31 ouvertures au nord','Les lancettes suivent le mur intérieur. Les appuis et la couverture sont repris à la même échelle.'),('61 paires à caméra fixe','Quatre angles signalés, dix cadrages inspirés du drone et 47 vues de détail ou de contrôle.'),('23 photographies revues','Les 17 écarts localisés du tirage et six vues complémentaires. Deux cadrages pour la photo 053.')]):
        x=M+i*(L+16)/3
        mot(x,477,entete,13.8,'s',vert,241)
        para(x,499,txt,237,10,14)
    fin()
def orbite():
    page('Contrôle de silhouette','Un tour de l’abbaye en douze vues')
    para(M,101,'L’angle indique la position de la caméra autour de l’abbaye, depuis le nord vers l’est. La hauteur reste à 111 m dans la scène.',L,9.25,12)
    w=(L-24)/4;h=139
    for i in range(12):
        x=M+i%4*(w+8);y=117+i//4*148
        p=R/'orbite'/('Large%03d.png'%(i*30))
        image(p,x,y,w,h,vert)
        cadre(x+5,y+6,43,15,vert)
        mot(x+11,y+17,f'{30*i:03}°',8,'b',blanc)
    fin()

def eclairage():
    page('Test de lumière','Les vitrages face au soleil')
    w=(L-10)/2
    for j,(titre,chemin) in enumerate([('Sud-ouest  /  scène enregistrée','apres'),('Nord-est  /  essai séparé','eclairage')]):
        x=M+j*(w+10)
        etiquette(x,103,titre)
        image(R/chemin/'24-lancettes.png',x,114,w,182,vert)
    para(M,315,'Le premier rendu regarde le côté ombragé. Dans le second, le soleil éclaire la façade de face. Seule la direction du soleil extérieur change. Le ciel, la caméra, le verre et l’exposition restent les mêmes.',L,10.1,14.4)
    results=lire(D/'lumiere.json')['verre']
    pos=[M+10, M+289, M+422, M+542, M+659]
    cadre(M,347,L,26,vert)
    for x,t in zip(pos,['Cadre contrôlé','Pixels de verre','Sud-ouest','Nord-est','Blancs SO / NE']):
        mot(x,364,t,8.75,'b',blanc)
    for j,(k,t) in enumerate(zip(['01-mer','24-lancettes','03-haut','19-est'],['01   Réfectoire depuis la baie','24   Détail des lancettes','03   Transept nord','19   Pignon est du réfectoire'])):
        y=373+j*28
        if not j%2:cadre(M,y,L,28,'#e0e9e6')
        r=results[k];a,b=r['maquette'],r['nord_est']
        def médiane(d):return str(round(d['p05_p50_p95_p99'][1],1)).replace('.',',')
        for x,v in zip(pos,[t,f"{r['pixels']:,}".replace(',',' '),médiane(a),médiane(b),f"{a['presque_blancs']}  /  {b['presque_blancs']}"]):
            mot(x,y+18,v,9.7,'r',encre)
    para(M,508,'Les colonnes Sud-ouest et Nord-est donnent la luminosité médiane des pixels projetés sur le verre, sur une échelle de 0 à 255. Un pixel est compté comme blanc lorsque chacun de ses canaux atteint 235. Les bords incluent le lissage des joints. Ce test sur quatre cadres ne permet pas d’exclure un reflet plus fort sous un autre angle.',L,9.5,13.5)
    fin()

def methode():
    page('Méthode et limites','Ce qui a été vérifié')
    maillage=lire(D/'inventaire-apres.json')
    film=lire(D/'film.json')
    marges=film['film']['garde_minimale_segments_m']
    nombre=len(maillage['empreintes_images_incorporees'])
    def groupe(x,y,titre,txt):
        mot(x,y,titre,15,'s',vert,365)
        return para(x,y+21,txt,359,9.9,14.4)+23
    x=M;y=121
    y=groupe(x,y,'Les sources','La copie du contrôle 150 conserve la clé de forme de la lancette est. Les onze branches GitHub et les quatre têtes de demandes de fusion sont consignées. Le témoin et la copie révisée sont rendus à nouveau dans Blender 4.5.17.')
    y=groupe(x,y,'Le cadrage','Les quatre captures et les dix vues du drone guident la position des caméras 01 à 14. Les focales, les altitudes et les conditions solaires sont estimées. Les photos de la série P proviennent du tirage précédent. Leurs crédits renvoient aux sources et aux licences.')
    y=groupe(x,y,'La lumière','Les paires utilisent le temps 398, de 4 à 5 échantillons par pixel et le débruitage de Cycles. Le verre mince et certains fonds sombres sont des approximations. La scène conserve la lumière indirecte intérieure. Le chevet compense un soleil lié à l’église. Un nouvel éclairage peut nécessiter un autre étalonnage.')
    x=W/2+13;y=121
    y=groupe(x,y,'Les surfaces',f'Les {nombre} images incorporées conservent leur empreinte après réouverture. Sur les 1 940 objets inspectés dans les collections de l’abbaye, aucun matériau ne manque. Les 3 111 faces à dépliage UV plat déjà recensées restent identiques. Elles figurent dans les mesures.')
    y=groupe(x,y,'Le passage de la lumière','Les 20 325 sondes du côté mer atteignent le vitrage des 31 lancettes nord. L’intérieur du réfectoire reste dégagé sur les 64 panneaux testés. Au sud et à l’ouest, des ouvrages limitent encore la traversée depuis l’extérieur. Les salles non modélisées gardent un fond opaque.')
    y=groupe(x,y,'La caméra et la visite',f'Le contrôle porte sur les 1 721 positions du plan-séquence et les 61 ouvrages répertoriés. La marge calculée sur les segments entre images vaut au moins {marges:.2f} m. La trajectoire ne survole pas le réfectoire. Les contrôles en vol utilisent des caméras fixes. La séquence animée complète reste à apprécier en mouvement.'.replace(f'{marges:.2f}',f'{marges:.2f}'.replace('.',',')))
    fin()

def produire():
    couverture()
    fiche('01-mer','La façade du réfectoire côté mer','Les deux rangs de baies',
          'Une paroi de 28 panneaux de façade recouvrait les 31 fenêtres de la salle. Sur la copie récente, les bandes blanches de la capture ne se reproduisaient déjà plus sous cet angle. Les vitres formaient des fentes sombres.',
          'Les fenêtres de la salle fournissent maintenant le verre et les fers. Les cadres extérieurs, les six contreforts intermédiaires, le crénelage et le toit d’ardoise suivent cette nouvelle façade.',
          'Les baies ont une profondeur visible. La vue 24 montre le profil des tableaux. La luminosité d’une vitre dépend encore de l’angle et du fond.')
    fiche('02-ouest','Le pignon et les baies du cloître','Deux zones entourées',
          'Entre le petit pignon et les anciens versants, la différence de hauteur atteignait près de 1,5 m. Une plaque claire du relevé coupait le retour du mur. À droite, la grande baie paraissait presque noire.',
          'Deux versants rejoignent la pierre de rive. Le retour et les souches reprennent le granite. Les fenêtres du bas reçoivent un verre fumé non émissif.',
          'La cour se voit encore à travers les trois baies hautes. Le contrechamp depuis la galerie est présenté dans le comparateur. Sous les baies, le verre reste sur fond sombre.')
    fiche('03-haut','Les quatre lancettes du transept','Pierre, plomb et verre',
          'Le mur sous la verrière était déjà en partie repris. À sa jonction avec les ardoises, un retrait subsistait. Les vitres du haut absorbaient presque tout détail vu depuis l’extérieur.',
          'Les assises descendent au toit. Les jambages, les anneaux et les rouleaux suivent les sept baies. Les cames de plomb et les variations du verre apparaissent sur le revers avec une transmission filtrée.',
          'La pierre de rive est continue au pied du mur sur la vue 31. Les losanges changent avec la distance. Un échantillonnage plus élevé est préférable pour le film.')
    fiche('04-degre','Les anciennes infirmeries','Le haut du Grand Degré',
          'À gauche du portail, un pan de la surface relevée se confondait avec la maçonnerie et laissait une limite dentelée au-dessus de la porte.',
          'Un habillage continu suit la courbe du toit et reçoit un jour grillé. Le soubassement s’arrête à distance du passage. Le portail conserve son ouverture et ses moulures.',
          'La reprise restitue la continuité du pignon. La niche de comble reste interprétée. Le cadrage 29 permet aussi de vérifier la souche au sommet du bâtiment.')
    for titre,duo in [
        ('Le réfectoire de part et d’autre du toit',('24-lancettes','18-sud')),
        ('La pierre du cloître et les trois ouvertures',('27-mur','20-baies')),
        ('Le pignon et le pied du transept',('06-rose','31-raccord')),
        ('Le clocher vu en biais puis dans l’axe',('05-vol','30-croisee')),
        ('Le chevet et les arcs-boutants',('09-chevet','07-arcs')),
        ('Les ouvertures du transept sud',('11-portail','08-sud')),
        ('La tourelle et la toiture de la Merveille',('10-est','12-nord'))]:
        double(titre,duo)
    for titre,ids in [
        ('Le pignon est depuis le chemin',('P014','P015')),
        ('Les bas-côtés de la nef',('P008','P009')),
        ('Les accès à l’église',('P016','P072')),
        ('Deux écoinçons sculptés',('P033','P034')),
        ('La lumière du réfectoire',('P044','P045')),
        ('La salle des Hôtes, deux points de vue',('P053','P053b')),
        ('La Merveille et les deux foyers',('P001','P052')),
        ('Le socle au-dessus des jardins',('P130','P133')),
        ('Les chemins et les massifs',('P132','P134')),
        ('Depuis le jardin et le rempart',('P135','P079')),
        ('Le couronnement de la tour de la Reine',('P080','P081')),
        ('Le portail de Saint-Pierre',('P141','P144'))]:
        triptyque(titre,ids)
    eclairage()
    orbite()
    methode()
    doc.save()
if __name__=='__main__':produire()
