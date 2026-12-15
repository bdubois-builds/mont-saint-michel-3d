"""Galerie locale autonome. Les images sont reprises octet pour octet."""
from pathlib import Path
import sys, json, base64, hashlib
ICI=Path(__file__).resolve().parent
VISITES={
    'SphereCloitre':('Galerie du cloître',9,'Depuis la galerie ouest, suivre les deux rangées de colonnettes et leur décalage. Se retourner vers les trois grandes baies vitrées et la mer.'),
    'SpherePreau':('Jardin du cloître',20,'Regarder le rythme des arcades sur les quatre côtés du préau, puis lever les yeux vers le transept.'),
    'SphereNef':('Nef romane',19,'Dans l’axe de l’église, parcourir du regard les grandes arcades, les tribunes géminées et les fenêtres hautes.'),
    'SphereChoeur':('Chœur gothique',25,'Suivre les nervures depuis la naissance des voûtes. La galerie ajourée du triforium court devant les verrières.'),
    'SphereChevet':('Chevet',13,'Depuis un point en hauteur à l’est, observer les deux volées d’arcs-boutants et le raccord entre les chapelles et la terrasse.'),
    'SphereParvis':('Parvis occidental',20,'La façade classique marque l’entrée de l’abbatiale. Faire demi-tour vers la baie depuis le parvis.'),
}
DETAILS={
    'ArcadeNord':('Bas-côté nord','Un fragment du relevé traversait le vitrage central. Son recul libère le panneau et laisse apparaître les ferrures.'),
    'ArcadeSud':('Bas-côté sud','Suivre l’appareil en plein cintre et les retombées de l’arc. Les joints entre la pierre et le mortier sont refermés.'),
    'TribuneNord':('Tribune de la nef','Les baies vont par paires. Les petites ouvertures sont volontaires. Le joint des fenêtres hautes rejoint la maçonnerie.'),
    'ReversArcade':('Revers des grandes arcades','Vue depuis le bas-côté vers la nef. Comparer la profondeur des arcs et la diffusion du jour dans les vitrages opposés.'),
    'PilesCroisee':('Croisée du transept','Vue d’ensemble des piliers et de la transition entre la nef romane et le chœur gothique.'),
    'RondPoint':('Rond-point du chœur','Les revers de 198 volumes du chœur ont été réorientés pour conserver un éclairage cohérent des moulures et des voûtes.'),
    'Triforium':('Triforium du chœur','Les 52 petits ajours de la frise inférieure sont ouverts. Les trilobes de la galerie sont mieux détachés devant les verrières.'),
    'Frise':('Détail de la frise','Observer la pierre évidée sous la main courante et les 37 socles qui relient les meneaux à la balustrade sur les onze travées.'),
    'Oculus':('Bras sud du transept','L’oculus supérieur et ses baies sont vus depuis la croisée. Examiner le contour du verre contre le parement.'),
    'GalerieOuest':('Galerie occidentale','Chaque embrasure traverse désormais l’épaisseur du mur. Le jour sur la baie reste visible à travers les trois vitrages.'),
    'BaiesOuest':('Trois baies sur la mer','Les tableaux ébrasés en pierre couvrent l’intervalle entre les deux parements, y compris sous les arcs.'),
    'CloitreNord':('Fenêtres du cloître','Les encadrements et le verre des huit jours de la galerie nord ont été repris pour laisser entrer une lumière diffuse.'),
    'Colonnettes':('Colonnettes du cloître','Les fûts sombres alternent en quinconce. Les décors au sommet des arcs et les reliefs des écoinçons restent stylisés.'),
    'Preau':('Préau','Vue du cloître depuis le jardin. Vérifier les espaces entre les colonnettes et la continuité de la couverture.'),
    'Deambulation':('Angle du cloître','Vue oblique sur les deux files d’arcs et le raccord de deux galeries, au niveau du regard.'),
    'Passage':('Baie du passage sud','Deux pans du relevé masquaient le haut de la fenêtre. La pierre encadre à présent le verre sur tout le cintre.'),
    'ExtTransept':('Transept nord','Le parement couvre les débords des arcatures. La porte en hauteur et le détail des assises sont restitués.'),
    'Nord':('Front nord de l’église','Contrôler le pignon du transept et les ouvertures hautes au-dessus des bâtiments monastiques.'),
    'BoutantsNord':('Arcs-boutants nord','Le jour sous la terrasse est refermé. Les appuis portent les fûts au-dessus de la nouvelle balustrade.'),
    'BoutantsSud':('Arcs-boutants sud','Observer la superposition des arcs et le raccord de la terrasse. Les profils et les croisillons sont interprétés.'),
    'Chevet':('Couronne du chevet','La terrasse couvre les voûtes autrefois exposées. Le relevé aérien conserve un relief irrégulier dans les parties hautes.'),
    'ChapellesNord':('Chapelles du nord','Le sol du déambulatoire et celui des chapelles sont retaillés en retrait du parement extérieur.'),
    'ChapellesSud':('Chapelles du sud','La ligne des chapelles est dégagée des débords du dallage et des fragments isolés du relevé.'),
    'GaleriesMer':('Merveille côté mer','Le mortier qui dépassait au travers du granite et les taches claires du retour ouest ont été repris.'),
    'Beffroi':('Tour de croisée','Point de contrôle du raccord de la toiture et des baies du clocher. Les parties sculptées gardent le relief du relevé.'),
    'Porte':('Portail occidental','Vue depuis le parvis. Contrôler les trois entrées, la fenêtre centrale et le rapport entre la façade et la tour.'),
}
def construire(d):
    refs=json.loads((d/'analyses/refs.json').read_text())
    images={}
    def ajouter(clef,f,sha=None):
        b=f.read_bytes()
        if sha:assert hashlib.sha256(b).hexdigest()==sha,f
        mime='png' if b.startswith(b'\x89PNG') else 'jpeg'
        images[clef]='data:image/'+mime+';base64,'+base64.b64encode(b).decode()
    for k,v in refs.items():
        ajouter('reference/'+k,d/v['path'],v['sha256'])
    noms=list(DETAILS)+['Tour%03d'%i for i in range(0,360,15)]
    for rep in ['avant','apres']:
        for n in noms+([] if rep=='avant' else list(VISITES)+['Large%03d'%i for i in range(0,360,15)]):
            ajouter(rep+'/'+n,d/rep/(n+'.png'))
    ajouter('diagnostic/avant',d/'analyses/arcchoeur.png')
    ajouter('diagnostic/apres',d/'analyses/rev_arcchoeur.png')
    assert len(images)==132+len(refs)
    html=(ICI/'visite.html').read_text()
    for k,v in dict(VISITES=VISITES,DETAILS=DETAILS,REFS=refs,IMAGES=images).items():
        html=html.replace('__'+k+'__',json.dumps(v,ensure_ascii=False,separators=(',',':')).replace('<','\\u003c'))
    (d/'Visite-360.html').write_text(html)
if __name__=='__main__':
    construire(Path(sys.argv[1]))
