"""Index des vues commentées de la visite 27 et de ses quatre séquences d’origine."""
from pathlib import Path
import math,json,ast
R=Path(__file__).resolve().parents[1]
q=json.loads((R/'Coupe.json').read_text())
camera=q['camera']
plans=q['plans']
groupes=['Le cloître','Réfectoire','Les Hôtes','Les cryptes','Le promenoir','Les Chevaliers','L’Aumônerie']
intitules=['De la galerie aux tables','Le degré du réfectoire','Du palier aux Gros Piliers','Des Gros Piliers à la Roue',
           'De Saint-Étienne au promenoir','Des Chevaliers à la vis','Du Cellier à l’Aumônerie']
photos={
1:('Au bord du préau','La visite commence sous la galerie orientale. Les deux rangs de colonnettes séparent la circulation couverte de la pelouse.'),
65:('Deux files en quinconce','D’un rang à l’autre, les fûts décalés se croisent à mesure que le regard glisse le long du jardin.'),
145:('Sous les écoinçons','Feuilles, palmes et fleurons occupent les petits triangles entre les retombées des arcs.'),
217:('La galerie du réfectoire','Sur la droite, les arcatures aveugles reprennent le rythme du côté ouvert. Le berceau de bois assombrit le fond de la galerie.'),
313:('Le tournant','La caméra quitte l’axe de la galerie. Le portail s’ouvre du côté des banquettes.'),
397:('Face au passage','L’arc brisé cadre les deux grandes baies du réfectoire. Le regard porte jusqu’au mur de la croix.'),
441:('La naissance de l’arc','La moulure du portail se retourne sur les piédroits. La caméra avance de plain-pied vers l’embrasure.'),
481:('Dans l’épaisseur du mur','La coupe B–B traverse ce passage. À 1,20 m au-dessus du sol, la largeur entre les parements approche 1,54 m dans la maquette.'),
529:('Du granit à la terre cuite','Le pavement à motifs prend la suite des dalles du seuil. La lumière vient à présent des longs murs latéraux.'),
625:('Sous les entraits','Le plafond s’élève au-delà de l’arc. Les pièces transversales rythment le berceau en bois.'),
769:('Le mur de la chaire','La caméra s’oriente du côté sud. Entre les bancs et les fenêtres, la chaire de lecture s’inscrit dans l’épaisseur du mur.'),
889:('Le jour oblique','En vue rasante, les trumeaux masquent une partie des ouvertures. Les arêtes de pierre restent éclairées.'),
961:('L’approche du pignon','Le regard se relève vers les hautes fenêtres. Le dessin de la charpente s’interrompt sur le mur de la croix.'),
1069:('Au bout des bancs','La caméra ralentit et prépare le demi-tour avant la première des tables centrales.'),
1153:('Le mouvement du retour','La trajectoire s’incurve au bord du mobilier. Les verrières latérales se découvrent de face.'),
1213:('D’un côté à l’autre','Le déplacement se resserre. Le point de reprise se trouve dans l’allée, au bord des bancs.'),
1297:('Reprise de la scène 26','À 54 secondes, la vue retrouve le départ du parcours du réfectoire. La caméra va rejoindre les Hôtes par l’escalier au sud.')}
hautes={65,217,397,529}
archives=[('Refectoire','points.py',26,1296),('Hotes','points.py',25,3504),
          ('Cryptes','points.py',24,5088),('Merveille','lecteur.py',23,6912)]
def origine(n):
    if n in photos:return ('Cloitre',27,n)
    for nom,_,src,dec in reversed(archives):
        if n>dec+1:return nom,src,n-dec
    raise ValueError(n)
def image(n):
    nom,src,f=origine(n)
    return R.parent/nom/'Rendus'/f'Film-{src}-{f}.jpg'
def galerie():
    vues=photos.copy()
    for nom,script,src,dec in archives:
        for n,(t,a) in ((k,val[-2:]) for k,val in precedentes(nom,script).items()):
            if n>1 or src==23:
                assert n+dec not in vues
                vues[n+dec]=t,a.replace('La visite 23','La visite')
    return vues

def precedentes(nom,script):
    for n in ast.parse((R.parent/nom/'Atelier'/script).read_text()).body:
        if isinstance(n,ast.Assign) and any(getattr(t,'id','')=='photos' for t in n.targets):
            return ast.literal_eval(n.value)
    raise ValueError(nom)
def temps(n):
    a,b=divmod(n-1,24)
    return '%02d:%02d.%02d'%(a//60,a%60,b)
def zone(n):
    return sum(1 for p in plans[:-1] if n>=p['fin'])
def limites(k):
    plan=plans[k]
    xy=[q[:2] for q in camera[plan['debut']-1:plan['fin']]]
    xy.extend(q for poly in plan['section'] for q in poly)
    X,Y=zip(*xy)
    return min(X),min(Y),max(X),max(Y)
