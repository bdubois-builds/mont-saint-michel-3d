# Les verrières du transept

## Confrontation aux documents

Les plans du projet donnent les axes généraux. Les ouvertures proviennent de `Traverse/Construction/pierre.py`. Le parement et les moulures extérieures sont distincts du bras intérieur. La [photo E033 de Zairon](../photos/E033.jpg), prise du jardin, montre quatre lancettes sous trois oculi. Les deux lancettes médianes sont à la fois plus hautes et plus larges. On distingue un fer vertical dans chaque fenêtre latérale, deux dans chacune des fenêtres centrales et huit traverses alignées entre les quatre fenêtres.

Dans le bras sud, [A093](../photos/A093.jpg) et [A056](../photos/A056.jpg) permettent de compter deux montants et quatre traverses par baie, cinq montants et trois traverses dans l’oculus. [A091](../photos/A091.jpg) montre le rapport à l’orgue. La teinte du jour est peu saturée. La nuance du verre et le dessin des plombs sont restitués d’après ces vues et les propriétés existantes du modèle.

## Les deux bras

- [lateral.py](lateral.py) déplace ensemble les écoinçons, les tores intérieurs, les quatre surfaces vitrées et les 2 880 sommets des profils extérieurs associés. Les quatre jours mesuraient 1,412 × 6,025 m dans le modèle. Les deux jours latéraux mesurent maintenant 1,15 × 5,77 m et les deux jours médians 1,46 × 6,025 m. Les axes médians s’écartent de 5 cm de chaque côté. Le pied des fenêtres et le grand arc de décharge restent en place. Ce sont des cotes de travail.
- [ferrures.py](ferrures.py) masque uniquement les anciennes faces des fers, puis coupe les nouvelles barres selon le contour de chaque vitrage. Les profils octogonaux, les brides et les rives des baies sont en volume. Le réseau fin comprend 675 sections de plomb de 5,7 mm de largeur. Leurs axes reprennent les deux familles de diagonales du matériau. Les losanges du matériau assurent déjà la coupure du jour. Les sections fines sont exclues des ombres et du rebond diffus pour éviter de doubler cet effet.
- [souffle.py](souffle.py) module le jour visible à l’intérieur par losange et par travée. Les reflets extérieurs suivent le même grain. Les chemins de lumière indirecte sont conservés. La palette concerne aussi les baies romanes qui utilisent les trois matériaux partagés. Le verre reste une approximation visuelle adaptée au film Blender.

## Calcul sur le pignon nord

[calage.py](calage.py) ajuste une caméra perspective sur onze repères dans le fichier de 658 × 900 px. Les douze mesures supplémentaires correspondent aux sommets des lancettes et à deux bords par lancette à la ligne y = 417,83 px. Le calcul compare la distance dans l’image pour un sommet et l’écart horizontal pour un bord. On mesure le contour théorique du plan vitré. Les moulures peuvent le masquer légèrement dans l’image rendue.

| Erreur moyenne sur les douze mesures | Avant | Après |
|---|---:|---:|
| Même photo, même projection | 5,84 px | 4,03 px |

Dix repères se rapprochent. Sur la lancette de droite, la pointe et le bord droit s’écartent davantage. Le [fichier de mesure](../mesures/calage.json) donne les valeurs individuelles. Les onze repères de réglage ont eux-mêmes une erreur moyenne de 4,87 px. L’estimation atteint la borne basse de hauteur de la caméra. Le toit du cloître, le pignon et le clocher restent décalés. La photo a servi à choisir les proportions. Il s’agit donc d’un ajustement local sur cette vue, sans validation indépendante de la profondeur ou des dimensions réelles.

## Sondes dans le modèle rouvert

[verifier.py](verifier.py) sonde les douze polygones des onze baies du transept depuis chaque face au pas de 25 mm, en incluant les ferrures et les profils attenants. Les premiers impacts se répartissent entre verre, ferrures et pierre. Le contrôle complémentaire [sondes.py](sondes.py) cherche les surfaces parasites des cinq relevés sur les 30 polygones vitrés romans du périmètre. Il ne rencontre aucun de ces relevés sur 103 390 points au pas de 4 cm depuis la nef. Ces deux grilles ne donnent pas un coefficient de transparence.

## Un contrôle sur une autre photographie

Une fois la géométrie fixée, la vue oblique [E030](../photos/E030.jpg) de Zairon donne une seconde projection, calculée par [oblique.py](oblique.py). Les quatre intersections des fers axiaux des deux lancettes latérales avec leur première et leur huitième barre placent le plan dans la photographie de 900 × 643 pixels. La même homographie s’applique aux deux contours. Ces croisements sont des repères de construction communs au test. Ils ne servent pas à évaluer le nombre de fers de l’état initial.

L’écart moyen passe de 3,17 à 1,09 px sur les douze points, de 3,52 à 1,20 px sur les quatre pointes et de 2,99 à 1,04 px sur les huit bords. Deux écarts individuels augmentent légèrement. Le modèle n’a pas été ajusté à cette seconde projection. Une variation aléatoire indépendante de ±1 px sur chaque coordonnée des quatre repères et des douze mesures laisse un gain moyen positif sur les 2 000 répétitions. La projection suppose tous les points dans un même plan. Elle ne corrige ni la distorsion de l’objectif ni l’épaisseur des tableaux.

## Vérification des coordonnées Blender

Le module [contours.py](contours.py) recharge successivement les bras nord des deux fichiers, vérifie leur empreinte et lit leurs sommets dans le repère mondial. Il applique la rotation et la focale inscrites dans la fiche de chaque rendu 30, puis coupe les polygones du verre à la hauteur de mesure. Les écarts moyens retrouvés sur E033 valent 5,8364 et 4,0272 px. La plus grande différence avec la projection théorique est inférieure à 0,001 px. Cet accord porte sur deux calculs numériques, sans préjuger de la précision de la photographie.
