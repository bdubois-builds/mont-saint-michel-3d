"""Photogrammes et positions du lecteur. Une entrée correspond à une pose vérifiable."""
from pathlib import Path
import math,json,ast
R=Path(__file__).resolve().parents[1]
q=json.loads((R/'Coupe.json').read_text())
camera=q['camera']
plans=q['plans']
groupes=['Réfectoire','Les Hôtes','Les cryptes','Le promenoir','Les Chevaliers','L’Aumônerie']
intitules=['Le degré du réfectoire','Du palier aux Gros Piliers','Des Gros Piliers à la Roue','De Saint-Étienne au promenoir',
           'Des Chevaliers à la vis','Du Cellier à l’Aumônerie']
photos={
1:('Le berceau de chêne','Le passage entre les longues tables mène vers la galerie du cloître. La caméra se détourne de cette porte pour rejoindre l’escalier au sud.'),
145:('Au rythme des entraits','Les pièces de bois qui traversent le volume relient les deux retombées du berceau lambrissé.'),
313:('La porte occidentale','Au-delà des bandes du pavement, la porte ouverte cadre les arcades du cloître. L’accès au degré des Hôtes se dessine à gauche.'),
433:('Le portail sud','À la fin de la rangée de bancs, les voussoirs du portail encadrent le passage vers le premier palier.'),
521:('Le seuil du réfectoire','Le passage traverse l’épaisseur du mur sud. Le niveau des dalles se trouve neuf mètres au-dessus de la salle des Hôtes.'),
649:('Le palier haut','L’escalier tourne vers l’est. La lumière froide de la baie remonte le long de la main courante.'),
721:('La première volée','Vingt hauteurs de 17,25 cm conduisent au palier éclairé par les deux lancettes. Ces cotes appartiennent au modèle.'),
817:('Les rampants de granit','Les joints de la plinthe suivent deux girons à la fois. La main courante accompagne la pente.'),
929:('Les jours du retour','À la cote +5,55 m, le regard passe près de la première baie. Des barres de fer traversent l’ouverture.'),
1033:('Le noyau de l’escalier','Après le demi-tour, la seconde volée repart vers l’ouest de l’autre côté du mur central.'),
1117:('Dix-huit marches','Le palier commun se trouve 3,11 m plus bas. Les petites lumières de la plinthe sont une interprétation de mise en scène.'),
1237:('Le choix des deux portes','Le trajet tourne vers la volée orientale des deux grandes portes. Plus tard, la caméra remonte par la volée voisine vers les cryptes.'),
1313:('Le dernier degré','Quatorze hauteurs franchissent les 2,44 m qui séparent le palier des dalles de la salle des Hôtes.'),
1393:('Dans l’embrasure','La vue s’ouvre sur les baies du nord. La porte reste rabattue dans l’embrasure.'),
1465:('Sous la première ogive','Au pied de la volée, la caméra tourne vers l’est pour suivre le vaisseau sud.'),
1609:('Le vaisseau sud','Le mouvement longe les colonnes depuis le côté opposé aux grandes baies.'),
1789:('La file des supports','En avançant vers le pignon, les piles se détachent successivement sur les verrières.'),
1873:('Entre les deux vaisseaux','La caméra franchit la file des colonnes pour gagner le côté de la baie.'),
2041:('L’angle du levant','La caméra passe près du réseau de plomb et des appliques du mur est avant de se retourner vers les foyers.'),
2209:('Reprise de la scène 25','À cette image, la caméra retrouve exactement la position et la rotation de départ de la visite des Hôtes.')}
hautes={1,721,1393,1873}
def precedentes(nom,script):
    for n in ast.parse((R.parent/nom/'Atelier'/script).read_text()).body:
        if isinstance(n,ast.Assign) and any(getattr(t,'id','')=='photos' for t in n.targets):
            return ast.literal_eval(n.value)
    raise ValueError(nom)
def temps(n):
    a,b=divmod(n-1,24)
    return '%02d:%02d.%02d'%(a//60,a%60,b)
def image(n):
    if n in photos:return R/'Rendus'/f'Film-26-{n}.jpg'
    n-=2208
    if n<=1585:return R.parent/'Hotes/Rendus'/f'Film-25-{n}.jpg'
    if n<=3409:return R.parent/'Cryptes/Rendus'/f'Film-24-{n-1584}.jpg'
    return R.parent/'Merveille/Rendus'/f'Film-23-{n-3408}.jpg'
def zone(n):
    return sum(1 for p in plans[:-1] if n>=p['fin'])
def galerie():
    vues=photos.copy()
    for n,(t,a) in precedentes('Hotes','points.py').items():
        if n>1:vues[n+2208]=(t,a)
    for n,(k,t,a) in precedentes('Cryptes','points.py').items():
        if n>1:vues[n+3792]=(t,a)
    for n,(t,a) in precedentes('Merveille','lecteur.py').items():
        vues[n+5616]=(t,a.replace('La visite 23','La visite'))
    return vues
def limites(k):
    plan=plans[k]
    xy=[q[:2] for q in camera[plan['debut']-1:plan['fin']]]
    xy.extend(q for poly in plan['section'] for q in poly)
    X,Y=zip(*xy)
    return min(X),min(Y),max(X),max(Y)
