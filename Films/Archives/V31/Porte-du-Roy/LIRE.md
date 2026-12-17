# La Grande Rue vers la porte du Roy · V31

Commencer par [la visite comparative](Visite.html). On peut déplacer la séparation, passer au rendu complet de chaque version et agrandir le document qui a servi de repère. Le fichier fonctionne hors ligne, vidéo comprise. L’[extrait de 4,5 secondes](Descente.mp4) suit les images 505 à 612 de la caméra Blender, de l’Auberge Saint-Pierre jusqu’au coude des Lutins. Il s’agit d’un essai de mouvement muet à 24 images/s en 512 × 288. Les douze couples d’images fixes en 864 × 486 ont été calculés dans Cycles à exposition et focale identiques pour chaque couple. La V31 ajoute huit sources locales.

## Scènes Blender 4.5

- [Descente.blend](Scenes/Descente.blend) est la version autonome de la rue. La caméra est active sur 960 images à 24 images/s. Le fichier s’ouvre au milieu du parcours. Revenir à la première image pour partir du haut. Les signets de la chronologie indiquent les principaux édifices. La scène suit le couloir de la rue et inclut les murs de la cour du Boulevard visibles par la herse. Certains grands JPEG sont réduits à 1 536 pixels de côté au maximum pour faciliter le transport. Les réglages de sortie sont en 1920 × 1080.
- [Mont-V31.blend](Scenes/Mont-V31.blend) reprend le maître complet et ses textures d’origine. Conserver sa bibliothèque à l’emplacement relatif `../../Tournage/Traverse-Tournage.blend`. Le film de 2 304 images reste actif. Pour travailler la descente, utiliser une copie, choisir la caméra « V31 • Descente de la Grande Rue », limiter la plage aux images 1 à 960 et contrôler le format 16/9 ainsi que l’exposition. La scène autonome a déjà les réglages de contrôle.
- [Boutiques.blend](Scenes/Boutiques.blend) est une bibliothèque d’ajouts. On peut en ajouter la collection V31 dans Blender. Seul l’assembleur applique aussi les masques réversibles aux enseignes génériques et construit les caméras. Ne pas ajouter deux fois la collection sur une V31.

Les deux grands fichiers Blender se téléchargent séparément. L’archive de l’atelier comprend les ajouts, les documents et les scripts pour reconstruire les scènes depuis la V30. Les empreintes de ces deux fichiers figurent dans `Scenes/SCENES.sha256`.

## Dossier de restitution

- [Douze positions de la caméra](Deroule.pdf) sur le mouvement de 40 s, avec les numéros des images correspondantes.

- [Carnet illustré](Carnet-Descente.pdf) et [plan au 1/400](Plan-Descente.pdf) à imprimer sur A3 à 100 % pour le plan.
- [Dessin DXF](Etudes/Grande-Rue.dxf), [poses de la caméra](Etudes/Trajet-Descente.csv) et [angles de contrôle](Etudes/Vues.csv).
- [Photographies, crédits et licences](Etudes/Reperes.csv), [conditions de travail](DROITS.md) et [reproduction des calculs](Atelier/REPRODUIRE.md).

Les nouvelles devantures sont des restitutions visuelles calées sur les bâtiments de la maquette. Les commerces ont changé d’état entre les prises de vue. Il n’y a pas de datation unique. Les menus, les vitrines, le mobilier et les teintes ne valent pas relevé sur place. Le bandeau de la boutique près de la porte reprend le nom du modèle précédent. L’intérieur des nouvelles boutiques n’est pas destiné à une visite. Le parcours complet de 40 s est animé dans Blender. Le rendu vidéo livré couvre 4,5 s.
