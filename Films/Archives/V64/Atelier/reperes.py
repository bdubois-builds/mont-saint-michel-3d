"""Plan de localisation et points de contrôle du réseau, en coordonnées du modèle."""
from edition import *

import csv

CHEMINS = 'Controle/chemins-v64.json'
ORIGINE = (367760,6846810)
CODES = {'haut':'Saillie','ressaut':'Ressaut','pente':'Face raide'}

def points(routes):
    source = lire('Controle/details-v64.json')
    plans = lire(CHEMINS)['plans']
    resultats=[]
    for voie in routes:
        for a in voie['alertes']:
            d,=[q for q in source['details'] if q['id']==voie['id'] and
                all(a[k]==q[k] for k in ('station','classe','bande'))]
            z,nz,objet=d['coupe'][source['bandes'].index(a['bande'])]
            x,y,zref=d['point']
            assert objet==a['objet'] and d['ecart']==a['ecart']
            trajets=[p['id'] for p in plans if voie['id'] in p['axes']]
            resultats.append(dict(classe=a['classe'],voie=voie['id'],nom=voie['nom'],
                bande=a['bande'],station=a['station'],debut=a['debut'],fin=a['fin'],
                x_m=x,y_m=y,z_contact_m=z,z_axe_m=zref,
                x_L93_m=round(ORIGINE[0]+x,4),y_L93_m=round(ORIGINE[1]+y,4),
                saut_m=a['ecart'] if a['classe']=='ressaut' else '',
                hauteur_relative_m=round(z-zref,4),normale_z_abs=nz,
                objet=objet,plans_meme_voie=' '.join(trajets)))
    return sorted(resultats,key=lambda q:(list(CODES).index(q['classe']),q['voie']))

def plan(routes,pts):
    c=Canvas('Voirie.pdf',pagesize=(W,H))
    c.setTitle('Les voies du Mont • Contrôles de la V64')
    c.setAuthor('Mont-Saint-Michel 3D')
    def cadre(x,y,w,h,couleur):
        c.setFillColor(HexColor(couleur))
        c.rect(x,H-y-h,w,h,fill=1,stroke=0)
    def mot(x,y,s,t=16,police=SANS,couleur=ENCRE):
        c.setFillColor(HexColor(couleur))
        c.setFont(police,t)
        c.drawString(x,H-y,str(s))
    def trait(ligne,col=GRIS,w=1):
        c.setStrokeColor(HexColor(col))
        c.setLineWidth(w)
        chemin=c.beginPath()
        chemin.moveTo(ligne[0][0],H-ligne[0][1])
        for x,y in ligne[1:]:chemin.lineTo(x,H-y)
        c.drawPath(chemin)
    def pastille(x,y,col,r):
        c.setFillColor(HexColor(col))
        c.circle(x,H-y,r,stroke=0,fill=1)
    cadre(0,0,W,H,PAPIER)
    mot(43,42,'MONT-SAINT-MICHEL     /     V64      •      CONTRÔLE DU MODÈLE',14,GRAS,ROUILLE)
    mot(43,100,'Les voies du Mont',49,SERIF)
    mot(742,88,'348 voies    /    355 raccords continus    /    2,74 km d’axes',18,GRAS)
    cadre(42,135,641,595,'#e9efe6')
    coords=[(x,y) for v in routes for x,y,z in v['xyz']]
    X,Y=zip(*coords)
    f=min(574/(max(X)-min(X)),520/(max(Y)-min(Y)))
    def xy(x,y):return (360+f*(x-(min(X)+max(X))/2),426-f*(y-(min(Y)+max(Y))/2))
    c.setLineCap(1);c.setLineJoin(1)
    for v in routes:
        trait([xy(x,y) for x,y,z in v['xyz']],PIN,1.6)
    for p in pts:
        if p['classe']=='pente':
            x,y=xy(p['x_m'],p['y_m'])
            pastille(x,y,PAPIER,4.9)
            pastille(x,y,'#aa761d',3.6)
    # Deux signalements contigus aux mêmes marches partagent un seul repère.
    labels=[('A',[0],34,12),('B',[1],22,-28),('C',[2,3],50,-33),('D',[4],-48,-20)]
    assert [p['voie']for p in pts[:5]]==['w948635360','w949028513','w949681037','w949712892','w949713956']
    for code,ids,dx,dy in labels:
        a=pts[ids[0]]
        x,y=xy(a['x_m'],a['y_m'])
        for j in ids:
            p=pts[j]
            px,py=xy(p['x_m'],p['y_m'])
            trait([(px,py),(x+dx,y+dy)],ROUILLE,1.6)
            pastille(px,py,ROUILLE,4)
        pastille(x+dx,y+dy,ROUILLE,13)
        mot(x+dx-5,y+dy+5,code,14,GRAS,PAPIER)
    mot(71,173,'N',14,GRAS)
    trait([(69,195),(76,182),(83,195)],ENCRE,2)
    trait([(76,182),(76,209)],ENCRE,2)
    trait([(70,684),(70,691),(70+25*f,691),(70+25*f,684)],ENCRE,1.6)
    mot(70,678,'25 m',14,GRAS)
    pastille(329,693,'#aa761d',4)
    mot(343,698,'Face raide',14)
    pastille(468,693,ROUILLE,4)
    mot(482,698,'Ressaut ou saillie',14)
    mot(720,164,'Cinq écarts à contrôler sur place',29,SERIF)
    sections=[
        ('Croix et emmarchement','La bande de droite passe près du socle. Le premier contact est à 46,7 cm au-dessus de la cote de référence.'),
        ('Ruelle de l’Église','Entre deux stations, le niveau baisse de 27,2 cm à droite. Vérifier le raccord entre les pavés et la marche.'),
        ('Marches du jardin haut','Deux axes voisins signalent des baisses de 27,9 et 26,5 cm. Les sondages sont distants de 13 cm en plan.'),
        ('Parement sous la promenade','Le bord droit rencontre une remontée de 25,0 cm près de la maçonnerie. Vérifier le dégagement de la marche.')]
    for i,((code,ids,dx,dy),(titre,txt)) in enumerate(zip(labels,sections)):
        y=200+i*102
        trait([(720,y-15),(1216,y-15)],CRAIE)
        mot(720,y+10,code,18,GRAS,ROUILLE)
        mot(755,y+10,titre,21,SERIF)
        for j,l in enumerate(lignes(txt,457,SANS,15.8)):mot(755,y+34+19*j,l,15.8,SANS,GRIS)
    cadre(720,600,496,130,ENCRE)
    mot(738,628,'Des faces raides sur 29 autres voies',19,GRAS,PAPIER)
    for i,l in enumerate(lignes('Le sondage peut toucher le nez d’une marche ou le biseau d’un pavé. La pente de cette face ne donne pas celle de la rue. Les 34 repères et leurs coordonnées figurent dans le fichier CSV.',451,SANS,15.5)):
        mot(738,654+19*i,l,15.5,SANS,PAPIER)
    mot(42,767,COPYRIGHT,13,SANS,GRIS)
    c.linkURL(DROITS,(40,H-777,555,H-748),relative=0)
    mot(720,767,'Sondages tous les 10 cm au plus, sur l’axe et à 30 cm de chaque côté.',14,SANS,GRIS)
    c.showPage()
    c.save()

if __name__=='__main__':
    reseau=lire('Controle/reseau-v64.json')
    routes=reseau['voies']
    pts=points(routes)
    assert len(pts)==34==len(set(p['voie'] for p in pts))
    with open('Controle/reperes.csv','w',encoding='utf-8-sig',newline='')as sortie:
        doc=csv.DictWriter(sortie,list(pts[0]),delimiter=';')
        doc.writeheader()
        doc.writerows(pts)
    polices()
    plan(routes,pts)
