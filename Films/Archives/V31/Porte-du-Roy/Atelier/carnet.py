from papier import *
import papier
d=Livre('Carnet-Descente','La Grande Rue • Jusqu’à la porte du Roy',(W,H),10);t=d.texte
papier.d=d;papier.t=t
d.n=1;d.box(0,0,W,H,foret)
d.image(vue(6),0,0,695,H,mode='plein')
d.box(689,0,7,H,sauge)
d.leg(733,63,'LE MONT-SAINT-MICHEL    /    31',sauge)
t(730,165,'La Grande Rue',47,'titre',blanc)
t(730,215,'en descente',47,'it',blanc)
d.ligne(734,254,1074,254,'#737f74',.77)
d.bloc(733,296,337,'De la Vieille Auberge à la porte du Roy, douze vues montrent comment les boutiques se répondent de part et d’autre de la rue.',19.3,27,'#ede4cd','titre')
for i,(a,b)in enumerate([('12','comparaisons à cadrage fixe'),('22','photographies documentées'),('40 s','de trajectoire dans Blender')]):
    y=456+i*54;t(734,y,a,24,'titre',sauge);t(811,y-1,b,13.5,'texte',blanc)
d.ligne(734,615,1074,615,'#737f74',.75)
d.bloc(733,645,334,'Carnet de restitution visuelle  /  V31\n'.strip(),12,16,sauge,'fort')
t(733,673,'Rendu Cycles    ·    La Sirène et la maison aux clés',12,'texte',blanc)
page('01   PARCOURS','Une rue, deux sens de lecture')
d.bloc(42,110,1000,'Le plan suit la descente. Les contrechamps permettent de comparer les façades aux vues prises en montant. Le trait rouille situe l’extrait vidéo.',14,18)
dessiner_plan(d,82,416,6.49)
d.ligne(42,482,1078,482)
d.leg(42,514,'PROFIL DU PAVÉ   /   ALTITUDE DANS LA MAQUETTE, EN MÈTRES')
coupe(d,66,531,610,97)
t(65,671,'Distance depuis le départ sur le tracé de référence, en mètres',11,'texte',gris)
d.bloc(736,531,329,'Le point bas se trouve près des Lutins. Les derniers mètres remontent légèrement en direction de la porte. Cette inflexion explique la succession de seuils décalés.',15,20,foret,'titre')
d.bloc(736,627,329,'Les traits courts indiquent les plans de façade. Le profil utilise l’axe du projet et ne constitue pas un relevé topographique.',12.4,15.8)
titres=['De la Vieille Auberge au Mouton Blanc','De l’auberge à la maison aux clés','La Sirène et la maison aux clés','Le coude et la passerelle','Entre l’hôtel et la Poste','Au débouché du châtelet']
for j in range(6):
    page(f'{j+2:02}   PHOTOGRAPHIES ET MODÈLE',titres[j])
    for i,(n,nom,k,leg)in enumerate(stations[2*j:2*j+2]):
        y=106+290*i
        t(42,y+15,'%02d'%(j*2+i+1),11,'fort',argile);t(73,y+17,nom,18,'titre',foret)
        illustration(n,42,y+30,283,159.2,False)
        illustration(n,333,y+30,421,236.8,True)
        photo(k,768,y+30,309,174)
        d.bloc(42,y+209,282,leg,11.75,14.6)
        t(768,y+244,'SOURCE  /  '+('VUE DE CONTEXTE' if n==12 else 'PHOTOGRAPHIE'),9.4,'fort',argile)
        t(768,y+261,'Ouvrir la notice en cliquant sur la photographie.',10.9,'texte',gris)
        if not i:d.ligne(42,y+280,1078,y+280)
page('08   INTERPRÉTATION','Ce que la photographie permet de restituer')
for i,(k,nom,texte)in enumerate([('R209','Le mouton en fer forgé','Le cercle ajouré et la silhouette claire se lisent sur la photographie. La section des fers et l’épaisseur des lettres restent estimées.'),('R217','La crêperie','Le store, les cartes et le bandeau s’inspirent de cette vue. Elle témoigne d’un état différent de celui de la photographie R136.'),('R196','La boutique d’angle','Les vitrines en retour suivent les deux plans de bois de la maquette. Les motifs des pulls et les profondeurs de vitrine sont reconstitués.')]):
    x=42+351*i;photo(k,x,110,333,195);t(x,359,nom,21,'titre',foret);d.bloc(x,388,326,texte,13.3,17.4)
d.box(42,487,1036,174,foret)
d.leg(62,516,'ÉTAT DU MODÈLE',sauge)
d.bloc(62,548,470,'Les teintes suivent des vues prises à des heures et des saisons différentes. Les dimensions sont ajustées à la maquette. Les vitrines sont traitées en façade, sans création de pièces visitables.',14.3,20,blanc)
d.leg(575,516,'CONTRÔLE DU PASSAGE',sauge)
q=J/'Controle-Descente.json'
if q.exists():
    rep=lire(q.name);ch=f"Le centre de la caméra reste à au moins {fr(rep['marge_min'])} m des surfaces contrôlées. Les 959 segments entre les 960 poses ne coupent aucun maillage testé. Ce résultat ne valide pas le gabarit d’un drone réel."
    assert not rep['intersections']
else:ch='Le contrôle géométrique parcourt 960 positions et les segments intermédiaires. Les résultats restent à vérifier avant la livraison.'
d.bloc(575,548,469,ch,14.3,20,blanc)
page('09   CRÉDITS','Les photographies de référence')
t(42,110,'Sélection du lot Git 55bf89d1. Les copies sont réorientées, réduites et compressées. Les titres et les licences ci-dessous sont cliquables.',13,'texte',gris)
for j,(r,q)in enumerate(refs.items()):
    y=149+j*22.64
    if j%2==0:d.box(42,y-14,1036,21.3,sable)
    t(51,y,r,10.7,'fort',argile);t(105,y,q['auteur'],11.3,'texte',foret,maxi=199)
    t(319,y,re.sub(r'<[^>]*>','',html.unescape(q['titre'])),11.2,'texte',froid,maxi=523);d.lien(q['url'],319,y-15,520,19)
    t(862,y,q['licence'],11.15,'fort',foret,maxi=209);d.lien(q['conditions']or q['url'],860,y-15,211,19)
d.bloc(42,663,1002,'Chaque photographie conserve ses propres conditions. Les notices, adresses et empreintes des originaux figurent dans Etudes/Reperes.csv.',12,16)
d.fin()
