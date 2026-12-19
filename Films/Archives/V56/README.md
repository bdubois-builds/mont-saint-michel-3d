# Les arcatures et les toits du levant · V56

[Les trois survols · 18 s](Trois-survols.mp4) · [Levant · 6 s](Drone-V56.mp4) · [Vue d’ensemble](Images/Grand-Logis.jpg) · [Arcatures](Images/Grand-Arcatures.jpg) · [Toiture](Images/Grand-Croupe.jpg) · [Carnet PDF](Mont-V56.pdf) · [Comparateur hors ligne](Mont-V56-Atelier.zip) · [Extrait Blender](Levant-V56.blend)

La caméra descend de la corniche à l’oculus de la salle des Gardes puis longe les hautes fenêtres. Sous une lumière rasante, on peut suivre le retrait des baies, les ombres portées des colonnettes et la jonction des deux couvertures. Le film de 18 secondes réunit trois études successives. Chaque secteur est filmé dans la version qui l’introduit.

| Début | Secteur | À observer |
| --- | --- | --- |
| 0 s | Terrasse occidentale · V54 | Pied de l’éperon et profondeur des jours |
| 6 s | Anciennes infirmeries · V55 | Lancettes, appuis et pente au-dessus du Poulain |
| 12 s | Façade est des logis · V56 | Huit arcatures, salle des Gardes et raccord au Châtelet |

Décompresser le ZIP et ouvrir **`Survol.html`**. Les boutons du lecteur donnent accès aux trois secteurs et à leur comparaison avant et après. Déplacer la séparation suspend la lecture. Le bouton Ralenti permet de suivre le raccord des pierres.

Pour les 18 paires d’images du levant, ouvrir `Comparer.html`. Faire glisser la séparation ou utiliser les boutons Avant et Après. Dans la section « La pierre et l’ombre », alterner le rendu, les couleurs diffuses et la maquette en matière uniforme. Six rectangles repèrent les échantillons de maçonnerie. Les trois vues en grand format sont accessibles dans ce même dossier. Les deux films sont des aperçus de contrôle à 24 images par seconde. Les images fixes sont plus détaillées.

## Teinte de la pierre

À la jonction du mur des logis et de la courtine, la différence de clarté demeure sur la passe de couleur diffuse et devient négligeable sous une matière uniforme. [La pierre de la V56](Images/V56-Logis.jpg) apparaît plus grise et plus sombre à cet endroit. Un [essai plus chaud](Images/Accord-Logis.jpg) sur les seuls granits de façade et le mortier rapproche les deux côtés. L’écart absolu médian de clarté des trois paires d’échantillons passe de 5,9 à 1,1 point L*. Il reste 7,3 points sur la paire intermédiaire.

Dans `Comparer.html`, le bouton **Comparer l’essai de teinte** est proposé sur les vues Les logis, Depuis le nord, Ciel diffus et Jour rasant. Les films et les fichiers Blender conservent les teintes de référence. L’essai se recalcule avec les scripts de l’atelier.

## Travaux et vérifications

La façade en partie photographique et la paroi en avancée laissent place à huit travées, dont quatre percées de hautes baies, et à six petits jours. L’oculus, les grilles, le vantail, les contreforts, la tour voisine, la jonction crénelée, les deux combles, les souches et l’épi sont construits en volume. La scène atteint 6 923 objets. Les 40 ajouts rassemblent 13 691 pièces fermées et 461 900 triangles. La caméra de la traversée originale conserve ses 2 304 positions.

| Contrôle local | V55 | V56 |
| --- | ---: | ---: |
| Écart vertical absolu médian sur les trois pans du toit, 1 823 points communs | 27,41 cm | 2,78 cm |
| Écart vertical au 90ᵉ centile | 36,65 cm | 7,03 cm |
| Rayons sans contact sur 134 067 sondes de façade et de couverture | 236 | 0 |
| Visées sur le verre, le métal ou le bois au retrait attendu | 0 sur 816 | 816 sur 816 |

Les échos IGN ont servi au réglage des formes. Ces mesures évaluent leur calage local. La grille ne détecte pas nécessairement les défauts plus fins que son pas de 5,2 cm. En bordure du toit, 201 visées atteignent encore l’ouvrage voisin conservé. Les profils de pierre, la serrurerie, les nuances des matériaux et les éléments dissimulés restent interprétés. La continuité de l’intérieur de la salle des Gardes après retrait de la paroi demande une vérification distincte.

## Ouvrir le modèle

Pour l’extrait autonome, télécharger [Levant-V56.blend](Levant-V56.blend) ou exécuter `python3 recuperer_extrait.py`. Dans Blender 4.5, la caméra active descend du comble vers l’oculus. Une seconde caméra suit les arcatures. Les deux trajets durent environ quinze secondes chacun.

Pour la scène complète, lancer `python3 telecharger.py` depuis un répertoire disposant de suffisamment d’espace. Conserver la position relative de `Levant/Scenes/Mont-V56.blend` et de `Tournage/Traverse-Tournage.blend`. Les fichiers Blender sont disponibles séparément du ZIP et les deux programmes contrôlent les empreintes.

[Notice technique](Atelier/NOTICE.md) · [Crédits et photographies](Droits/Levant.md) · [Conditions d’usage](DROITS.md)
