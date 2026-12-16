# Du promenoir aux Trente-Cierges

[Lire les coupes](https://bdubois-builds.github.io/mont-saint-michel-3d/raccord-trente-cierges.html) · [Carnet A3](Raccord-Trente-Cierges.pdf) · [Fiche de relevé A4](Fiche-de-releve.pdf) · [Archive complète](https://raw.githubusercontent.com/bdubois-builds/mont-saint-michel-3d/main/Films/Archives/Interieurs/Raccord-TC-Atelier.zip)

Le passage s’ouvre au nord de la dernière pile du promenoir. La porte biaise donne dans une petite salle à deux voûtes. La caméra contourne la colonne par le nord, emprunte le berceau puis gagne la chapelle. La visite est praticable dans la restitution. Sa position et ses niveaux sont à confirmer.

## Voir le passage

- **Traversee.blend** contient une scène autonome dans Blender 4.5 LTS. Lancer la lecture à l’image 1 pour suivre la caméra PM-TC pendant 42 s à 24 images/s. F12 restitue les matériaux et la lumière sous Cycles. Les onze épreuves de [Rendus](Rendus) sont des images fixes. Le dossier ne contient pas de film encodé.
- **Coupe-D.blend** présente la moitié ouest de l’avant-salle vue depuis la chapelle. La teinte terre cuite rend les chants lisibles. Les fermetures de coupe et les arrières de coques teintés servent au dessin. Utiliser les DXF pour les mesures.
- **Coupes.html** fonctionne hors ligne. Choisir une lettre ou une vignette, afficher le profil et sélectionner un dessin d’archives. Les liens vers le dépôt nécessitent Internet.
- Le [carnet](Raccord-Trente-Cierges.pdf) rassemble sept planches A3. Les pages 1 à 3 sont au 1/75 à l’impression à 100 %. Les [dix DXF](Plans) sont en mètres, avec géométrie, axes et annotations séparés. Le calque HYPOTHESES du plan contient les trois positions alternatives. Les coupes regardent vers l’ouest, le nord à droite. C et F sont en biais.
- Le [master de référence](../Trente-Cierges/LIRE-MOI.md) et ses neuf bibliothèques restent inchangés. La branche filmée est une dérivation autonome de la scène 28 complétée par la dernière partie du promenoir. Elle n’ajoute aucune salle au registre.

## Décision sur l’architecture

La distance en plan entre la dernière pile PR5 et le fût mesure **14,50 m** dans le modèle. Les trois documents ramenés à l’échelle de l’atlas donnent 12,77 m, 12,92 m et 11,84 m. La translation moyenne sur la file de piles exclut le fût. Elle laisse des écarts de position de 2,085 m, 1,921 m et 2,787 m. Le pli de Gout est proche de la liaison. Les deux Corroyer sont apparentés et les piles de contrôle sont presque alignées. Aucune feuille ne fournit seule le bon déplacement.

Si on translate le cylindre du fût seul, le centre de la caméra de la scène 28 l’intersecte sur 18 images pour chacun des deux Corroyer. Il frôle le passage proposé par Gout. Ce test de cohérence cinématique n’établit pas la position historique. Revoir ensemble les murs de l’avant-salle, les retombées, les voûtains, la porte et la caméra une fois le relevé disponible.

La coupe de l’Aquilon donne environ 6,45 m jusqu’au promenoir, à rapprocher des 6,36 m du modèle. La coupe du transept suggère environ 2,5 m depuis les Chevaliers jusqu’au sol sous le bras nord. Dans la maquette, le trajet vers les Chevaliers franchit un palier à +1,86 m et redescend à zéro. La coupe traverse un autre axe. Elle ne justifie pas d’ajouter un escalier au seuil de l’avant-salle. Les états du bâtiment et le rattachement des sols restent à établir.

## Rattacher les mesures au modèle

Remplir une copie de la [fiche de terrain](Fiche-de-releve.pdf). Mesurer à l’horizontale les deux distances entre les bords de la baie au plan C et l’axe du fût. Repérer les mêmes bords pour la largeur. Relever les sols avec un instrument commun en fermant le cheminement sur PR5. Distinguer les volées vers la Merveille du degré ancien condamné décrit par Paul Gout, tome II, pages 479 et 480.

Pour une fiche numérique, garder les champs du formulaire actifs. Avec PyMuPDF installé, exécuter `python3 Atelier/depouiller.py fiche-remplie.pdf > comparaison.csv`. Les distances et niveaux sont en mètres, avec point ou virgule. Le script recalcule les écarts depuis les champs Mesure et ne reprend ni l’identité de l’équipe ni les valeurs d’écart inscrites à la main. Si la largeur C et les deux diagonales sont renseignées, la position du fût s’affiche dans le repère de cette porte. Le signe positif transversal va vers le tableau nord. La solution choisie est du côté de l’avant-salle. Un troisième contrôle depuis PR5 permet d’évaluer la cohérence du rattachement.

Les [sources](Sources.csv), leurs empreintes, les [méthodes](Atelier/REPRODUIRE.md), les [crédits](Credits-modele.md) et les [licences](Licences-modele.md) accompagnent l’édition. Les photographies et gravures conservent leur provenance. Les cotes au millimètre sont des valeurs numériques de la maquette. Les pointés sur archives ont une incertitude bien supérieure.
