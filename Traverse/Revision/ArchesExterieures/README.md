# Mont-Saint-Michel · Revue des arches extérieures

Le répertoire de révision est `Traverse/Revision/ArchesExterieures`. Le dépôt contient le code de modification et les mesures. La livraison complète fournit aussi la scène construite, les ressources de la visite, les images et les publications. Les commandes ci-dessous s’exécutent depuis le dossier de la livraison décompressée.

## Fichier de départ et périmètre

Le constructeur vérifie l’empreinte SHA-256 de `Traverse-Arches.blend` de la révision locale `9e07c0a`. Ce fichier inclut les passes 360, 150, Drone puis Arches et verrières. Les relevés des onze branches et quatre demandes de fusion GitHub figurent sous mesures/branches*.txt. Le contrôle porte sur les façades de l’abbaye. Le film et l’éclairage d’origine restent en place.

| Reprise | Note de construction | Vues |
|---|---|---|
| Plan incliné et deux ogives | [Saut-Gaultier](atelier/gaultier.md) | 01–03, 24 |
| Arcades du soubassement | [Terrasse](atelier/terrasse.md) | 04–06 |
| Deux pans de façade et leurs baies | [Logis](atelier/logis.md) | 07–09 |
| Voussures, larmier et chapiteaux | [Grand Degré](atelier/portail.md) | 10–12 |
| Triplet et grande baie | [Cloître ouest](atelier/occident.md) | 13–15 |
| Trois rouleaux autour du remplage | [Transept nord](atelier/archivolte.md) | 16–18 |
| Pleins cintres sur les quatre côtés | [Tour de croisée](atelier/beffroi.md) | 19–21 |

Les vues 22 et 23 reprennent les réglages des perspectives sud de la revue Drone. Toutes les images ont été calculées à nouveau. Les vues 13, 16, 19 et 21 reçoivent aussi une seconde direction de soleil. La position ne change que dans la scène de rendu en mémoire.

## Construire et rouvrir une copie

Python 3.11 avec bpy 4.5.17, NumPy et un compilateur C++17 pour l’essai de circulation. Le calcul CPU a utilisé quatre cœurs avec un budget mémoire de 16 Gio. Lancer les opérations successivement. Le dossier essai est un dossier de travail vide. Le constructeur ne remplace pas un fichier existant.

```sh
export OMP_NUM_THREADS=4 OPENBLAS_NUM_THREADS=1
base=/chemin/Traverse-Arches.blend
mkdir -p essai/mesures
cp mesures/inventaire-avant.json essai/mesures/
python atelier/assembler.py "$base" essai/Traverse-Exterieurs.blend
python atelier/verifier.py essai/Traverse-Exterieurs.blend
python atelier/geotest.py . essai/Traverse-Exterieurs.blend
```

Les commandes suivantes s’appliquent directement à la maquette livrée. Travailler sur une copie du dossier pour conserver les rapports d’origine. La première commande recalcule trois rendus témoins dans un nouveau répertoire.

```sh
python atelier/cadres.py Traverse-Exterieurs.blend essai/images 07-Logis 13-Triplet 24-Calage
python atelier/verifier.py Traverse-Exterieurs.blend
python atelier/controle_pierres.py
python atelier/geotest.py . Traverse-Exterieurs.blend
```

## Refaire les publications

Pour recalculer les 52 images dans une copie de la livraison, conserver le modèle de départ indiqué ci-dessus. Les paramètres de cadrage sont dans [prises.json](atelier/prises.json). Le rendu utilise Cycles à l’image 398, une limite de texture de 2 048 pixels, une graine fixe et Open Image Denoise. Les formats des images sont plafonnés à 515, 520 ou 648 pixels selon le cadrage. Seules les vignettes de contrôle utilisent ces limites. La définition du film reste inchangée.

```sh
unset REPRISE
python atelier/cadres.py "$base" avant
python atelier/serie.py Traverse-Exterieurs.blend
python atelier/calage.py
python atelier/traces.py
python atelier/album.py
python atelier/livret.py
```

Le calcul du calage requiert SciPy. Les deux derniers scripts emploient Pillow, NumPy, ReportLab et les polices Liberation de Linux. Le script de calage lit des coordonnées relevées à la main. Celui de tracé relit les arêtes des 69 claveaux enregistrés dans le fichier. Il utilise la matrice de la caméra 24 du témoin. Le comparateur vérifie l’identité des perspectives et des réglages de chaque paire ainsi que les dimensions et l’absence de pixels magenta caractéristiques d’images manquantes.

## Lire les contrôles

- [Opérations](mesures/operations.json) consigne les empreintes, le film, les objets et les sept interventions.
- [Inventaire avant](mesures/inventaire-avant.json) et [inventaire après](mesures/inventaire-apres.json) vérifient les images, les bibliothèques et les UV. La liste des 3 111 faces UV déjà signalées est inchangée.
- [Contrôle des pierres](mesures/pierres.json) examine les huit nouveaux objets. Les contacts entre pièces et les auto-intersections n’entrent pas dans ce contrôle global. Certaines pièces sont engagées dans le mur pour assurer les raccords. Les essais locaux complémentaires figurent dans les notes par secteur.
- [Surfaces](mesures/surfaces.json) inventorie les matériaux utilisés après application des modificateurs. Une transmission volontaire du verre n’est pas une erreur. L’inspection des résultats complète ce relevé.
- [Rendus](mesures/rendus.json) et [soleil](mesures/soleil.json) donnent les contrôles photométriques simples et les réglages de la contre-épreuve. [Passages](mesures/passages.txt) consigne les tests de circulation.
- [Pose](mesures/calage.json) et [profils](mesures/profils.json) se rapportent à la même photo D064. Les écarts sont en pixels du document de travail de 800 × 600. Ces écarts ne constituent pas des cotes sur site.
