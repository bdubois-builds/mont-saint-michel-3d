"""Légendes, projection et points d’arrêt de la visite."""
from pathlib import Path
import json,math
R=Path(__file__).resolve().parents[1]
q=json.loads((R/'Coupe.json').read_text())
camera=q['camera']
contours=q['section']
noms=['Les Gros Piliers','Le passage sud','Saint-Martin','Le palier haut','La descente','La Roue']
photos={
    1:(0,'Entre les piles','Le premier décalage découvre les deux files de supports sous le chœur.'),
    136:(0,'L’oculus','Le regard remonte la courbe des nervures vers le jour circulaire de la voûte.'),
    210:(0,'Au-delà des colonnes','Après les deux colonnes, la baie éclairée se détache sur la gauche. Le mouvement longe les dernières piles.'),
    305:(0,'Le bas-chœur','Le banc reste sur la gauche du passage. La porte de Saint-Martin se découvre à droite.'),
    391:(1,'La porte du déambulatoire','Un arc en granit marque le départ du passage. Les deux lampes basses guident le regard.'),
    454:(1,'Le coude dans le massif','Les assises restent horizontales sous le berceau. Le passage tourne à gauche au fond.'),
    570:(1,'La lumière du retour','Le second virage ouvre la vue sur la nef de Saint-Martin.'),
    638:(1,'Les cinq marches','La caméra descend de 76 cm entre le sanctuaire et la nef dans la maquette.'),
    742:(2,'Le mur sud','Deux baies éclairent les bancs. À droite, le battant ouvert marque le départ des marches vers la Roue.'),
    846:(2,'Le chevet de Saint-Martin','Le regard revient vers la baie axiale et l’autel. Les marches d’arrivée sont visibles à gauche.'),
    1021:(3,'La porte ouest','Le battant de bois est rabattu dans l’ouverture. Les premières marches montent vers le palier.'),
    1123:(3,'Le repos','Au-delà des neuf hauteurs, une porte fermée termine la perspective. La visite tourne à droite.'),
    1193:(3,'Le passage latéral','Le départ du passage latéral s’inscrit entre deux arcs. Sa largeur est restituée.'),
    1322:(4,'Sous la voûte rampante','Le berceau suit les quinze marches. Les balises alternent sur les deux murs.'),
    1408:(4,'Le palier bas','La dernière marche débouche sur un repos en biais. L’axe de la Roue change la direction du passage.'),
    1521:(4,'Les deux arcs','Une première ouverture cadre la petite porte nord de la salle de la Roue.'),
    1600:(5,'La travée orientale','Le jour du pignon éclaire les dalles. Le tambour apparaît à droite derrière la pile.'),
    1675:(5,'Au revers du bois','Le passage longe la face extérieure du tambour puis contourne la fosse.'),
    1736:(5,'La corde et le moyeu','Un regard en arrière révèle les rayons du treuil et le départ de la corde.'),
    1825:(5,'Vers Saint-Étienne','La scène 24 rejoint ici la première position de la scène 23 et poursuit la visite pendant 3 min 32 s.')
}
def image(n):return R/'Rendus'/f'Film-24-{n}.jpg'
def temps(n):
    a,b=divmod(n-1,24)
    return '%02d:%02d.%02d'%(a//60,a%60,b)
def point(x,y,*autres):return (340+10*x,266-10*y)
def ligne(a,b,inc=5):return [point(*camera[i-1]) for i in [*range(a,b,inc),b]]
pieces=[(1,431,'#116760'),(431,675,'#b25225'),(675,1027,'#116760'),(1027,1585,'#b25225'),(1585,1825,'#116760')]
def unite(u,v):
    return str(round(u,2))+' '+str(round(v,2))
def chemin(points):return 'M'+'L'.join(unite(*p) for p in points)
def schema():
    fond=''.join(chemin([point(*p) for p in polygone])+'Z' for polygone in contours)
    contenu=['<path d="'+fond+'" fill="#536762" fill-rule="evenodd" stroke="#536762" stroke-width="0.7"/>']
    contenu.append('<path d="'+chemin(ligne(1,1825))+'" stroke="#fcfaf3" stroke-width="8" fill="none"/>')
    for a,b,c in pieces:
        contenu.append('<path d="'+chemin(ligne(a,b))+'" fill="none" stroke="'+c+'" stroke-linecap="round" stroke-width="4.5"/>')
    for n in photos:
        x,y=point(*camera[n-1])
        contenu.append(f'<g class="station" data-n="{n}"><title>{temps(n)} · {photos[n][1]}</title><circle cx="{x:.1f}" cy="{y:.1f}" r="3.6" fill="#173d39" stroke="#fff" stroke-width="1.4"/><circle cx="{x:.1f}" cy="{y:.1f}" r="9" fill="transparent"/></g>')
    return ''.join(contenu)

