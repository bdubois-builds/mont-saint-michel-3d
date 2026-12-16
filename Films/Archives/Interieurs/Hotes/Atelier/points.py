"""Photogrammes et positions du lecteur. Une entrée correspond à une pose vérifiable."""
from pathlib import Path
import math,json,ast
R=Path(__file__).resolve().parents[1]
q=json.loads((R/'Coupe.json').read_text())
camera=q['camera']
plans=q['plans']
groupes=['Les Hôtes','Les cryptes','Le promenoir','Les Chevaliers','L’Aumônerie']
intitules=['Des Hôtes aux Gros Piliers','Des Gros Piliers à la Roue','De Saint-Étienne au promenoir',
           'Des Chevaliers à la vis','Du Cellier à l’Aumônerie']
photos={
1:('La lumière du midi','Au fond, les cheminées jumelles. Le premier mouvement longe le banc et les deux paires de lancettes du mur sud.'),
55:('Les verres verts','La couleur reste attachée au verre. Les losanges de plomb se dessinent sur les deux lancettes.'),
132:('Le seuil en retrait','La colonne passe au premier plan et découvre la porte en chêne, entre la verrière et le foyer mural.'),
222:('La première nef','Les bancs et les appliques suivent le grand mur sud. La file de colonnes partage le volume en deux.'),
303:('À travers les colonnes','La caméra glisse vers les fenêtres du nord. Le décalage des fûts donne la profondeur de la salle.'),
399:('Les retombées','Le regard monte vers les nervures des voûtes avant de rejoindre le second vaisseau.'),
478:('Les foyers','Le massif commun aux deux grandes cheminées occupe le mur occidental.'),
547:('Le mur des départs','Les marches se découvrent sur la gauche. La dernière volée est la plus proche des foyers.'),
606:('Trois ouvertures','Le troisième départ s’arrête dans le retour visible. La visite emprunte la volée ouest.'),
641:('Le refend','Un mince mur à tranche appareillée sépare les deux premiers départs sur la gauche. On le retrouve sur la photographie H031.'),
727:('La porte ouest','Le vantail se rabat contre le tableau. La première marche avance sur le dallage devant la baie.'),
814:('Entre les deux mains courantes','Quatorze hauteurs permettent de gagner le palier. Les balises et leur lumière rasante sont des choix de mise en scène.'),
884:('Le haut du degré','Les lignes de la rampe convergent vers le seuil. La volée voisine arrive au même palier.'),
944:('Le palier commun','Le grand escalier en retour se poursuit sur le côté. La caméra prend le passage face à la volée ouest.'),
1004:('La porte du passage','Les pierres en saillie marquent la naissance du cintre. Au-delà, les deux axes se décalent.'),
1068:('Les deux doubleaux','Les assises du berceau suivent le biais entre les arcs. La porte des Gros Piliers apparaît au fond.'),
1138:('La porte nord','Le passage se resserre au seuil du bas-chœur. Les supports du déambulatoire se distinguent dans la pénombre.'),
1218:('La profondeur du bas-chœur','Le mouvement tourne vers les chapelles. Les colonnes et les piles massives se détachent les unes des autres.'),
1372:('Le déambulatoire','Le jour des chapelles latérales révèle la courbe des voûtes.'),
1512:('Les piles du chœur','Le regard se tourne vers le centre pendant que la caméra longe le chevet.'),
1585:('Le point de reprise','Cette pose est la première de la scène 24. La suite du mouvement conserve toutes les positions et rotations du parcours antérieur.')}
hautes={1,303,641,1068,1218}
def precedentes(nom,script):
    for n in ast.parse((R.parent/nom/'Atelier'/script).read_text()).body:
        if isinstance(n,ast.Assign) and any(getattr(t,'id','')=='photos' for t in n.targets):
            return ast.literal_eval(n.value)
    raise ValueError(nom)
def temps(n):
    a,b=divmod(n-1,24)
    return '%02d:%02d.%02d'%(a//60,a%60,b)
def image(n):
    if n in photos:return R/'Rendus'/f'Film-25-{n}.jpg'
    if n<=3409:return R.parent/'Cryptes/Rendus'/f'Film-24-{n-1584}.jpg'
    return R.parent/'Merveille/Rendus'/f'Film-23-{n-3408}.jpg'
def zone(n):
    return sum(1 for p in plans[:-1] if n>=p['fin'])
def galerie():
    vues=photos.copy()
    for n,(k,t,a) in precedentes('Cryptes','points.py').items():
        if n>1:vues[n+1584]=(t,a)
    for n,(t,a) in precedentes('Merveille','lecteur.py').items():
        vues[n+3408]=(t,a.replace('La visite 23','La visite'))
    return vues
def limites(k):
    plan=plans[k]
    xy=[q[:2] for q in camera[plan['debut']-1:plan['fin']]]
    xy.extend(q for poly in plan['section'] for q in poly)
    X,Y=zip(*xy)
    return min(X),min(Y),max(X),max(Y)
