# Mont-Saint-Michel · Murs et raccords V40

[**Carnet illustré, quatre pages**](Murs-V40.pdf) · [Comparateur autonome](Comparer.html) · [17 ressauts à confronter aux photos](Mesures/ressauts.csv) · [Détail des 1 273 paires](Mesures/decisions.csv)

Cette archive part du [master V39](https://github.com/bdubois-builds/mont-saint-michel-3d/tree/d77c53d043230d47081f20319b0ea671098ce8a6/Films/Archives/V39). Elle intègre la variante du [jardin sud](https://github.com/bdubois-builds/mont-saint-michel-3d/pull/38) puis les reprises des murets extérieurs repérés par le [diagnostic du Mont](https://github.com/bdubois-builds/mont-saint-michel-3d/pull/39). Le film, la caméra et la V39 restent disponibles. La V40 est une proposition de restitution à relire avant la prochaine prise de vues.

## Voir les changements

Sur ordinateur, télécharger le fichier Comparer.html et l’ouvrir dans un navigateur. Les dix images y sont intégrées. Les cadrages et les matériaux de lecture sont identiques dans les deux états. Les vues Cycles isolent les murs avec le terrain et les cheminements. Elles ne montrent pas les autres constructions ni la végétation.

| Secteur du diagnostic | Paires réunies dans un même ouvrage | Paires laissées distinctes | Intersections initiales reprises |
|---|---:|---:|---:|
| Saint-Pierre M12 | 5 | 0 | 5 |
| Grande Rue M63 | 21 | 5 | 3 |
| Jardin sud M57 | 52 | 2 | 1 |
| Escalier du nord-est M03 | 14 | 0 | 5 |
| Passage sud M02 | 14 | 0 | 6 |

### Saint-Pierre
![Saint-Pierre avant](Images/Saint-Pierre-avant.jpg)
![Saint-Pierre après](Images/Saint-Pierre-apres.jpg)

### Grande Rue
![Grande Rue avant](Images/Grande-Rue-avant.jpg)
![Grande Rue après](Images/Grande-Rue-apres.jpg)

### Jardin sud
![Jardin avant](Images/Jardin-avant.jpg)
![Jardin après](Images/Jardin-apres.jpg)

## Retrouver le master dans Blender 4.5 LTS

Télécharger [telecharger.py](telecharger.py) en version brute dans un dossier disposant d’au moins 1,2 Go libres et y lancer avec Python 3.9 ou plus récent.

```sh
python3 telecharger.py
```

Ouvrir **Murs/Scenes/Mont-V40.blend**. Garder **Tournage/Traverse-Tournage.blend** à cet emplacement relatif. La bibliothèque V19 est réutilisée si elle est déjà vérifiée. Les 42 blocs du master sont contrôlés par SHA-256. Une copie locale différente n’est jamais remplacée. Pour vérifier sans écrire utiliser `python3 telecharger.py --verifier`. Pour un dépôt privé, exécuter le script à côté des blocs dans un clone authentifié avec V19 et V40.

Dans la scène, la collection **V40 • Raccords du Mont** contient les 126 volumes. Les numéros des objets correspondent à la colonne lot de [lots.csv](Mesures/lots.csv). Les deux modificateurs du même nom sur le réseau d’origine et ses moellons sont réversibles. Pour retrouver la variante du jardin sud, masquer cette collection et désactiver ces deux modificateurs ensemble. Réactiver les trois pour la V40. Masquer uniquement les ajouts laisserait des lacunes. La variante du jardin est déjà intégrée et ne doit pas être importée une seconde fois.

## Résultats et limites

- Sur les 182 secteurs examinés, les 87 paires de couronnements parallèles qui s’interpénétraient appartiennent désormais chacune à un seul ouvrage. Ce sont des paires de tronçons, plusieurs peuvent appartenir au même mur. Sur 1 273 rapprochements, 769 sont réunis, 19 raccordés à un ouvrage détaillé, 424 laissés distincts en plan, 60 au droit de soutènements étagés et un au palier V29/V33. Le critère exact est dans [traces.py](Atelier/traces.py).
- Le réseau de 4 282 tronçons est conservé sous les masques. 1 475 tronçons ont été repris et 2 807 conservés à leurs coordonnées. Les masques concernent 14 748 faces de structure et 11 moellons entiers. Les 126 volumes reconstruits sont fermés, orientés et vérifiés par arbre de volumes englobants. Le granite de la terrasse sud est repris sur les chaperons avec des joints transversaux simulés par le matériau. Les cotes de pose sont des choix de restitution.
- Les [313 appuis](Mesures/appuis.csv) aux nœuds communs ont tous un contact en plan. 296 retrouvent la cote de l’axe conservé à moins de 2 mm dans le modèle. Les 17 ressauts évitent une surface de pierre très inclinée entre des niveaux distincts. La plus grande marche de maçonnerie mesure 1,44 m au lot 23, près de X −61,20 et Y −45,86. Il faut la comparer aux vues de terrain en priorité. Aucune surface de chaperon ajoutée ne coupe les segments témoins du perron (0,99 m) et de la galerie (1,80 m).
- Sur les triangles réextraits, aucun recouvrement entre nouveaux couronnements au-dessus de 50 cm² de surface projetée dans la tranche de contrôle de 98 mm. Les [292 contacts](Mesures/contacts_about.csv) à ce seuil avec le réseau conservé se répartissent entre 290 emboîtements de bout et deux retours presque perpendiculaires. Ces deux derniers relient M10522 au lot 117 et M38717 au lot 57. Garder ces encastrements évite de rouvrir les jonctions. Les têtes anciennes et les retours transversaux ne sont pas systématiquement jointifs à fleur.
- Le contrôle ciblé concerne les couronnements du réseau extérieur inventorié et leurs raccords identifiés. Les profils sculptés et les ouvrages étagés ont été examinés à partir des axes du diagnostic. Ces tests ne constituent ni un relevé exhaustif des murs intérieurs, ni un recalage IGN, ni une certification des dimensions réelles. Les couvertines continues et leurs joints optiques doivent être revus en conditions de tournage.

## Reproduire les vérifications

Les données du diagnostic, les faces réévaluées après sauvegarde et les volumes de contrôle sont inclus. Dépendances du contrôle hors Blender avec Python 3.11 ou 3.12, NumPy, SciPy et Shapely 2.1. La génération du PDF utilise ReportLab et les polices DejaVu.

```sh
python3 Atelier/bilan.py
python3 Atelier/test_relecture.py
python3 Atelier/carnet.py
```

Pour reconstruire ou produire les rendus dans une copie de travail, BPY désigne un Python 3.11 avec bpy 4.5.17, NumPy 1.26 et Shapely 2.1.2. La bibliothèque Tournage doit être en place dans les deux arborescences. Prévoir un nouveau fichier en sortie. La relecture et les rendus peuvent être lancés directement avec la V40 restaurée. Les scripts régénèrent les mesures et des fichiers intermédiaires NPZ.

```sh
mkdir -p Murs/Scenes
"$BPY" Atelier/integrer.py Choeur/Scenes/Mont-V39.blend Murs/Scenes/Mont-V40.blend
"$BPY" Atelier/relire.py Murs/Scenes/Mont-V40.blend
"$BPY" Atelier/comparer.py 1088 9
```

Le garde-fou de la V39 seul rejetterait une suppression de plus de 20 % des profils. Le contrôle V40 compare la liste exacte des déposes, toutes les coordonnées conservées et les volumes ajoutés. La comparaison est effectuée à l’image 398 avec le même état du jardin pour les deux versions.

[Crédits](Droits/Credits-modele.md) · [Sources IGN](Droits/IGN.md) · [Conditions des apports](DROITS.md) · [Empreintes](SHA256SUMS)
