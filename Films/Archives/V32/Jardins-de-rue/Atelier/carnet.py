"""Carnet de comparaison paysagère au format paysage, crédits reliés aux photos."""
from dessin import *
from urllib.parse import quote
W,H=1060,672
c=Canvas(str(D/'Carnet-Jardins.pdf'),pagesize=(W,H))
c.setTitle('Mont-Saint-Michel  /  Jardins de rue, carnet de restitution')
c.setAuthor('Mont-Saint-Michel 3D')
def page(num,epigraphe):
    boite(c,0,0,W,H,paille)
    texte(c,39,635,'MONT-SAINT-MICHEL     /     JARDINS DE RUE',11,'fort')
    texte(c,W-39,635,epigraphe.upper(),11,'fort',roux,'d')
    ligne(c,39,617,W-39,617)
    ligne(c,39,44,W-39,44)
    texte(c,39,20,'ÉTUDE DE RESTITUTION     /     V.32                                       17.12.2026',10,'fort',gris)
    texte(c,W-39,20,'%02d     /     16'%num,10,'fort',gris,'d')
def link(ref,licence,x,y,w):
    q=photos[ref];s=(q['conditions'] or q['url']) if licence else q['url']
    assert s.startswith('https://'),(ref,s)
    c.linkURL(quote(s,safe=':/%?#=&,()_-.'),(x,y-2,x+w,y+12),relative=0,thickness=0)
def credit(ref,x,y,w):
    q=photos[ref]
    texte(c,x,y,ref+'   /   '+q['auteur'],10,'fort',gris,maxi=w-83)
    texte(c,x+w,y,q['licence'],9,'fort',roux,'d')
    link(ref,False,x,y,w-76);link(ref,True,x+w-75,y,75)
boite(c,0,0,W,H,encre)
image(c,png('Apres',2),348,111,676,380.25)
texte(c,40,624,'MONT-SAINT-MICHEL    /    LE VILLAGE',12,'fort',tilleul)
texte(c,W-39,624,'RESTITUTION     /     V.32',12,'fort',tilleul,'d')
ligne(c,40,595,W-40,595,'#688577')
texte(c,40,492,'Jardins',73,'titre',paille)
texte(c,40,424,'de rue',73,'ital',tilleul)
bloc(c,42,344,'De la Grande Rue aux jardins de la Croix de Jérusalem',255,24,31,'titre',paille)
bloc(c,42,226,'Douze vues pour suivre la végétation depuis le pied des murs jusque dans les parcelles en retrait.',255,15,22,'texte',paille)
ligne(c,40,79,W-40,79,'#688577')
texte(c,40,43,'BLENDER    /    CYCLES                                         CARNET DE TERRAIN    +    CONTRÔLES',11,'fort',tilleul)
texte(c,W-40,43,'17.12.2026',11,'fort',tilleul,'d')
c.showPage()
for pageid,(i,t,ids,s) in enumerate(stations,2):
    page(pageid,'CAMÉRA %02d    /    16:9'%i)
    texte(c,39,561,t,36,'titre')
    p=poses[i-1]
    texte(c,W-39,563,('%.1f mm    /    EV %+.2f    /    Z %.2f m'%(float(p['focale']),float(p['exposition']),float(p['z']))).replace('.',','),12,'fort',gris,'d')
    for k,ver in enumerate(['Avant','Apres']):
        x=39+500*k
        image(c,png(ver,i),x,263,482,271.125)
        boite(c,x+10,499,101,25,encre)
        texte(c,x+60,507,['AVANT','V.32'][k],11,'fort',paille,'c')
    texte(c,39,225,'LECTURE DE LA SCÈNE',11,'fort',roux)
    bloc(c,39,194,s,386,17,23,'texte',encre)
    texte(c,39,69,'Références de lieu ou d’ambiance. Auteurs et licences cliquables.',11,'texte',gris)
    for k,ref in enumerate(ids.split()):
        x=448+292*k
        boite(c,x,88,281,155,'#e2e6d9')
        image(c,photo(ref),x,88,281,155)
        credit(ref,x,66,281)
    c.showPage()
for j in range(2):
    page(14+j,'Sources photographiques     /     %d sur 2'%(j+1))
    texte(c,39,564,'Les photographies de travail',31,'titre')
    texte(c,39,534,'Cliquer sur le nom pour la source et sur la licence pour ses conditions. Les photos restent sous leurs droits respectifs.',12,'texte',gris)
    for k,ref in enumerate(sorted(photos)[j*12:(j+1)*12]):
        x=39+(k%4)*250;y=397-(k//4)*154
        boite(c,x,y,232,118,'#e2e6d9');image(c,photo(ref),x,y,232,118)
        credit(ref,x,y-17,232)
    c.showPage()
ctrl=table('Controle-Mont-V32');q=table('Comptages')
page(16,'Blender    /    Contrôles')
texte(c,39,563,'Ce que la maquette restitue',35,'titre')
total=sum(r['nombre'] for r in ctrl['contacts'].values())
for x,n,t in [(39,'4','plates-bandes en retrait'),(295,'24','retombées de lierre'),(551,str(q['moellons de la Croix']),'moellons du parement'),(807,f'{total:,}'.replace(',',' '),'contacts mesurés')]:
    texte(c,x,493,n,38,'titre',roux);texte(c,x,466,t,14)
ligne(c,39,439,W-39,439)
for x,titre,note in [
 (39,'Ce que montrent les références','Les photographies documentent les murets, le couvert des jardins et les abords du palier. Les vues J014, J015 et J021 renseignent le parement, le gazon et les marches de la Croix de Jérusalem. La vue R03 situe les boutiques dans la montée.'),
 (553,'Les choix de restitution','Les essences, le nombre de plants, les floraisons simultanées et la disposition des pierres sont interprétés. Le calvaire est prévu pour les vues d’ensemble. Toutes les mesures indiquées proviennent de la maquette. Elles ne constituent pas un relevé sur le site.')]:
    texte(c,x,404,titre,22,'titre');bloc(c,x,375,note,458,14,20)
ligne(c,39,273,W-39,273)
texte(c,39,239,'Passage des caméras',22,'titre')
for j,(k,r)in enumerate(ctrl['vols'].items()):
    dec=('%.2f'%r['minimum_plafonne_5m']).replace('.',',')
    texte(c,39,206-j*24,k+'    /    %d poses    /    %d traversée    /    %s m'%(r['poses'],len(r['intersections']),dec),13,'fort',roux)
bloc(c,39,148,'Distance minimale du centre de la caméra aux seuls ajouts V32, mesurée aux images clés. Les segments rectilignes entre poses ont été testés contre les triangles.',455,13,18)
texte(c,553,239,'Lecture des images',22,'titre')
bloc(c,553,206,'Les deux séries utilisent le secteur autonome de la montée, la même exposition par paire et un éclairage figé à l’image 39. Les vues de contrôle sont calculées dans Cycles à 896 × 504 pixels avec sept échantillons et débruitage. Les photos servent à la comparaison et ne sont pas projetées sur le décor.',453,13,18)
c.showPage();c.save()
