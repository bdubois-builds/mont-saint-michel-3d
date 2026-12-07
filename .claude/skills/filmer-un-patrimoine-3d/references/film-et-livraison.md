# Du découpage aux masters

## De l’idée au trajet

Écrire le point de départ, ce que le spectateur doit comprendre au dernier plan et le motif du raccord. Pour un regard de visiteur, un son de pas qui change de réverbération peut annoncer le portail avant la coupe. Pour un vol rapide, établir la géographie d’abord par une orbite, puis garder un repère lisible pendant le zoom et le virage.

Tenir une feuille de montage avec le numéro du plan, la durée en images, le lieu, le mouvement, l’axe, la focale et le son. Fixer la cadence avant de chronométrer les coupes. Conserver l’animation de position, rotation, focale et exposition dans des caméras éditables. Aux rotations complètes, conserver la continuité des signes des quaternions. Pour les intérieurs étroits, vérifier le segment de vol, l’ouverture réelle et le cadre pendant le virage. Si deux maisons distinctes se raccordent par montage, le décrire ainsi dans la notice.

## Épreuve et calcul sur plusieurs machines

Rendre début, milieu et fin de chaque plan, puis une petite séquence au format cible. Sur la séquence, examiner la couleur des pierres, les hautes lumières du vitrail, le bruit dans les ombres, le scintillement des petits motifs, le mouvement des reflets et le flou de caméra. Aligner marée et soleil aux raccords. Comparer les retouches sous les mêmes lumière, focale, exposition et transformation d’affichage.

Si le calcul déporté est utile et autorisé, réserver un lot court pour mesurer mémoire vidéo, temps par image, coût et débit de copie. Épingler la même version de Blender et les mêmes sources pour les nœuds. Calculer l’estimation à partir des durées GPU cumulées. Les tarifs de cartes, crédits audio et frais de stockage ont des unités différentes. Ne démarrer le parc qu’après l’épreuve et dans le budget du projet.

Découper chaque plan en plages inclusives numérotées. Un registre commun attribue chaque plage une seule fois et mémorise le plan, les bornes, la définition, les dépendances et les empreintes. Évaluer les positions de caméra de part et d’autre de la frontière du lot afin que l’obturateur voie le même mouvement. Conserver un original linéaire en OpenEXR demi-précision pour l’étalonnage. Produire une copie AgX, avec transformation colorimétrique explicite, pour la lecture et les rushes Rec.709. Une conversion déjà appliquée doit être identifiée au montage.

En cas d’interruption, vérifier les images complètement écrites, reprendre à la première manquante et conserver un seul exemplaire canonique de chaque plage. Une fois les lots copiés, contrôler taille, nombre d’images et empreinte. Relire les deux côtés de chaque jonction sous forme de séquence. Comparer la variation entre les images de la jonction à celle des images voisines.

## Monter, écouter et livrer

Monter depuis les rushes de haute qualité et les pistes séparées. Conserver la réverbération et les perspectives du lieu dans les bruitages, ménager l’espace de la musique aux coupes choisies, mesurer le niveau intégré et la crête vraie. Documenter les sources, le service et les conditions propres à une musique générée. Garder le fichier audio fourni par le service dans son format d’origine.

Décoder le master et le fichier de diffusion de bout en bout. Vérifier cadence, durée audio/vidéo, horodatages continus, couleur et nombre exact d’images. Dans un master à PCM sans perte, comparer à chaque échantillon le PCM décodé et le WAV approuvé. Dans la copie AAC, vérifier le départ, la durée, le niveau et la crête après décodage. Revoir toute image noire, immobilité ou coupe inattendue à son emplacement. Un carton final peut comporter un maintien volontaire.

Pour les lots du projet qui contiennent des manifestes JSON, le [vérificateur de plages](../scripts/verifier_lots.py) compare le montage attendu aux plages reçues. Son argument de durées vient de la feuille de montage indépendante. Il peut aussi relire les rushes MOV et comparer leurs empreintes.

```sh
python3 scripts/verifier_lots.py /chemin/Films/Atelier/lots drone   --images 336 144 216 192 168 216 168 --rushes /chemin/Films/Plans
```

Pour la remise, réunir MP4, master, mixage et pistes, crédits, scènes/caméras, scripts, rapports et empreintes selon le périmètre convenu. Un document de reprise nomme le fichier maître, les dépendances et la commande qui régénère un plan. Tester réellement une lecture des fichiers depuis la seconde copie avant de libérer la machine de calcul. Pour la diffusion publique, préparer le lot depuis les éléments autorisés et inspecter également les archives imbriquées et les textes intégrés aux fichiers Blender.
