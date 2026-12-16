# Relecture des voûtes du transept

[Ouvrir les trois planches](Confrontation.pdf) · [Consulter la superposition](https://bdubois-builds.github.io/mont-saint-michel-3d/confrontation-transept.html) · [Retrouver la variante Blender](../Voutes-Transept/LIRE-MOI.md)

**Conserver la variante de visite comme hypothèse.** La coupe transversale publiée par Paul Gout donne des hauteurs d’étage compatibles avec la géométrie des deux cryptes. Le tirage reproduit un dessin de Corroyer. La parenté des documents limite la portée de la vérification. Aucun relevé coté indépendant des deux bras n’a été identifié dans les ajouts accessibles à la date de cette édition. Le master de référence reste intact.

## Comparer les niveaux

Dans [Comparer.html](Comparer.html), choisir le dessin puis la crypte. La coupe 3D traverse les travées à 2 m à l’ouest et à l’est, ou les doubleaux à 2 mm de l’axe de la croisée. Seule la section à l’axe est nominalement dans le même plan que le dessin. Les deux autres sont projetées sur le même fond pour comparer les profils. On peut masquer les repères et faire varier l’opacité de la géométrie. Aucune ressource distante n’est nécessaire à la lecture locale.

| Du sol du transept au sol bas | État de visite antérieur, nominal | Variante des voûtes | Dessin de 1875 | Dessin moins variante | Sensibilité graphique |
| --- | ---: | ---: | ---: | ---: | ---: |
| Trente-Cierges, nord | 8,82 m | 7,34 m | 7,30 m | −4 cm | 6,94 à 7,64 m |
| Saint-Martin, sud | 9,56 m | 8,08 m | 8,19 m | +11 cm | 7,83 à 8,53 m |

Les colonnes comparent des **distances verticales**. Les valeurs de la variante sont les moyennes des deux travées mesurées sur les surfaces évaluées dans Blender. L’état antérieur provient de la révision 893297d, avec le dallage haut à 80,610 m, les sols nord à 71,793 m et sud à 71,050 m dans le repère local. Les deux hauteurs de l’état antérieur dépassent les plages de lecture. L’écart entre les sols nord et sud reste à contrôler, avec environ 0,74 m dans le modèle et 0,89 m sur la reproduction.

Les distances du dallage supérieur au premier contour de voûte de 1875 valent 1,05 m au nord et 1,13 m au sud. Le modèle donne respectivement 1,02 et 1,11 m dans les travées, 1,39 et 1,36 m au droit des doubleaux. Le premier trait peut décrire un arrière-plan. Sur la feuille de référence, le bord détecté se trouve un pixel plus haut que le pointage précédent. Le détail des assises, l’épaisseur du remplissage et le nombre de marches restent des hypothèses. Les résultats ne constituent ni une expertise structurelle ni un rattachement au nivellement national.

## Protocole de lecture

1. La référence AD50 1 Fi 5-478, vers 1873, fournit 323 pixels pour 30 m. L’axe est à u = 1522 et le sol haut à v = 1223,5. Les coordonnées en pixels partent du coin supérieur gauche. Les feuilles G341 et C18 sont tournées de 90° dans le sens horaire avant toute lecture.
2. La coupe de 1875 publiée dans Paul Gout, tome II, p. 341, est recalée sur les parties hautes de T478. La fenêtre [1320,1740[ × [1050,1202[ exclut le dallage et les cryptes. La corrélation des niveaux de gris à deux résolutions règle uniquement la translation, la rotation et une échelle uniforme. Le coefficient de corrélation de 0,746 n’est pas un indice de précision historique. Quatre variantes de la fenêtre donnent des échelles de 12,31 à 12,38 px/m. L’échelle retenue vaut 12,331 px/m, la rotation −1,394°. La conversion des distances mesurées à colonne constante tient compte de l’inclinaison.
3. Les profils de luminance repèrent les bords des deux sols et la première chute de luminosité près de chaque clé. Les intervalles de lecture sont fixés dans Atelier/confronter.py. Entre les deux stations, le dallage haut dérive de 9 pixels sur le tirage. On soustrait le sol haut local de chaque sol bas. La sensibilité combine ±2 pixels sur chacun des deux traits et les cinq calages. Elle ne quantifie ni les erreurs communes aux deux documents ni les biais de l’échelle T478.
4. Les graduations de 0 à 50 m de la figure 18 de Corroyer se lisent approximativement de u = 1053 à 1523. Prise littéralement, cette barre et les limites des bras vers u = 1210 et 1380 impliquent à peine 18 m de largeur. Les plans D137 et C17 donnent 37,68 et 37,29 m. Cette divergence de près d’un facteur deux et la définition du dessin rendent son emploi métrique trop incertain. Aucun facteur correctif arbitraire n’a été appliqué.
5. Les treize cordes des absides sont mesurées séparément dans Blender, entre E +5,55 et +6,15 m par pas de 5 cm. L’entraxe à E +5,85 vaut 28,225 m. Les pointages des plans existants diffèrent de +0,011 m pour Gout XXXV, +0,339 m pour AD50 28 Fi 148 et +0,851 m pour Corroyer fig. 16. L’accord avec Gout est attendu car cette feuille a servi au placement. Les axes des absides et ceux des voûtes courantes sont distincts.

## Déterminer la suite

La troisième feuille du PDF permet de relever les deux sols hauts depuis un repère commun, la distance à chacun des sols bas, puis la distance aux intrados à l’ouest, à l’axe et à l’est. Ajouter un plan coté des deux absides et les positions de visée. Conserver les métadonnées de date et d’état. Une coupe indépendante doit permettre de lire son échelle, ses références de niveau et son trait de coupe avant de servir à une correction. Toute modification des hauteurs demande ensuite un nouveau contrôle des seuils, des marches, des remplissages et des caméras.

## Reproduire

Les fichiers *Blender.csv* et *Absides.csv* sont issus de la scène 00 du fichier Mont-Saint-Michel-Voutes.blend, empreinte 2543b51467df7fa342aeebd181226019e908892cf01fb67fed3a98e64f925fb7. Les coordonnées sont en mètres. E est positif vers l’est et N vers le nord. Les profils, calculs, recalages et projections sont livrés en CSV. Les données *Sources.csv* renvoient aux feuilles d’origine, *Notices-POP.csv* à une sélection de dix notices parmi les 612 du corpus consulté. Les clichés de reproduction restent liés à leurs notices.

Pour recalculer, travailler sur une copie. Conserver les dossiers frères Transept et Voutes-Transept, ou définir les chemins TRANSEPT et VOUTES. Le premier contient Documents, Sources.csv et Portées.csv. Le second contient la variante, ses bibliothèques relatives et Coupes.json. Utiliser Python 3.11 avec bpy 4.5 pour la première étape. Les documents utilisent NumPy, Pillow, SciPy, ReportLab, Noto et DejaVu. Les vérifications facultatives utilisent PyMuPDF et Playwright avec Chromium.

```sh
python Atelier/mesurer_blender.py
python3 Atelier/confronter.py
python3 Atelier/carnet.py
python3 Atelier/lecteur.py
python3 Atelier/verifier_pdf.py
python3 Atelier/verifier_web.py
```

Les extraits de Corroyer et Gout proviennent des scans cités. Les montages superposent les nouveaux tracés à des vues en niveaux de gris. Les droits de tiers et les licences des composants antérieurs sont conservés. Voir [la notice](DROITS.md) et les [crédits du projet](../../../../Credits.md).
