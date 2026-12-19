# Reconstituer la terrasse à partir de la V49

Travaille dans une copie du ZIP décompressé. La vérification initiale par `sha256sum -c SHA256SUMS` contrôle les fichiers avant toute régénération. Une nouvelle sauvegarde Blender peut modifier des empreintes même à géométrie égale.

## Environnement

Les scripts utilisent le module Python de Blender 4.5.17, NumPy, Shapely 2.1.2, Pillow et ReportLab. Ils sont testés sous Linux avec Python 3.11 pour bpy, une seconde installation Python 3.12 pour l’analyse, GCC avec OpenMP, Node.js et les polices DejaVu sous /usr/share/fonts/truetype/dejavu. Les commandes ci-dessous utilisent un environnement commun Python 3.11 avec ces paquets. Exécute les tâches lourdes successivement. L’extrait seul s’ouvre directement dans Blender.

Le dossier Mesures fournit la sélection fixe alerte.csv, la liste des références photos.json et les cadrages. Le fichier v46.json associe les indices historiques aux noms des objets conservés. Le script de la V49 téléchargé ci-dessous restitue le Mont et sa bibliothèque.

```bash
set -eu
export PYTHONPATH="$PWD/Atelier"
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=4
mkdir -p lot/Occident/Scenes Images Mesures
curl -fsSL 'https://raw.githubusercontent.com/bdubois-builds/mont-saint-michel-3d/be03a8646d847a2d8f765fd4235895443337d716/Films/Archives/V49/telecharger.py' -o lot/v49.py
(cd lot && python3 v49.py)
src="$PWD/lot/Combles/Scenes/Mont-V49.blend"
dst="$PWD/lot/Occident/Scenes/Mont-V50.blend"
g++ -O3 -std=c++17 -fPIC -shared -fopenmp Atelier/relief.cpp -o relief.so
python3 Atelier/niveaux.py
python3 Atelier/atlas.py "$src" avant
python3 Atelier/lecture.py avant
python3 Atelier/integrer.py "$src" "$dst"
python3 Atelier/integrer.py "$dst" --atlas
python3 Atelier/lecture.py apres
python3 Atelier/toits.py
python3 Atelier/ecarts.py
python3 Atelier/extrait.py "$dst"
python3 Atelier/extrait.py
python3 Atelier/verifier.py
sha256sum Parvis-V50.blend > Mesures/extrait.sha256
```

## Organisation du modèle

- repere.py définit l’origine du dessin et les deux axes locaux. Le premier va vers la baie, le second vers la Merveille. Le tableau xyz de ign.npz est exprimé en centimètres par rapport à E 367 760 et N 6 846 810 en Lambert-93. Z est la cote NGF-IGN69 en centimètres. Les colonnes de feat donnent la classe, le retour et le numéro de bande.
- niveaux.py ajuste les niveaux sur des plages dégagées. trace.py découpe l’emprise des anciens sols en zones disjointes. Les polygones sont enregistrés dans Mesures/emprise.json. lit.py construit le volume porteur. appareil.py et mailles.py posent les blocs. granit.py prépare les matériaux procéduraux.
- ensemble.py ajoute la collection V50 et place « V50 • État antérieur du parvis » sur les sept anciens objets. Ce modificateur retire leurs surfaces du résultat évalué, tout en conservant les données initiales. Pour revenir en arrière dans une copie du Mont complet, masquer la collection V50 à la fois dans la vue et au rendu et désactiver les sept modificateurs aux deux endroits. Utiliser directement la V49 pour une comparaison de référence.
- Les marches du portail sont à U 17,47, 17,01 et 16,55 m. Les quatre marches latérales correspondent à V 6,79, 7,15, 7,51 et 7,87 m. Leur nombre et les dimensions sont interprétés au nord. La bande en saillie reprend le tracé visible sans prétendre dater les maçonneries.
- parcours.py sonde verticalement les triangles à intervalles de 1 cm sur 16 lignes. Le rayon ascendant part à 2,3 cm de l’appui et parcourt 2,03 m. Ce test peut manquer un obstacle hors des lignes. verifier.py mesure la distance à la géométrie nouvelle pour les deux visites et le film d’origine.

## Mesures et vues

Les atlas utilisent les maillages évalués à l’image 398, vus du dessus et sous huit azimuts. Les couleurs signalent la matière photographique résiduelle. Un pixel peut représenter le même ouvrage dans plusieurs vues. Les comptes servent à localiser le travail, sans donner une surface réelle. Les tableaux toits-avant.csv et toits-apres.csv permettent de repérer les écarts persistants sur les couvertures.

Les mesures comparent les mêmes points à la première surface vue de dessus à 6 pixels par mètre. Le signe est modèle moins IGN. Dans ecarts.json, chaque série contient dans l’ordre la médiane signée, la médiane absolue, le 90e centile absolu et le maximum absolu en mètres. La grille utilise au plus un retour de classe 6 et de rang 1 par case de 50 cm et par bande. Le carré de l’alerte est traité à part. Tous les écarts sont conservés dans les CSV, y compris près des parois. Les deux bandes ont servi au réglage. Les coupes du carnet utilisent l’atlas initial pour la V49 et des rayons verticaux espacés de 1 cm pour la V50.

```bash
for rev in V49 V50
do
    file="$src"
    if test "$rev" = V50; then file="$dst"; fi
    python3 Atelier/epreuves.py "$file" 1200 6 "$rev" Nord Parement Plan Dalles Saillies Baie
    python3 Atelier/epreuves.py "$file" 1200 6 "$rev" Parvis Entree
done
for k in 0 1 2 3 4 5 6 7 8
do
    cp "avant$k.jpg" "Images/V49-Atlas-$k.jpg"
    cp "apres$k.jpg" "Images/V50-Atlas-$k.jpg"
done
python3 Atelier/reperes_html.py
node Atelier/comparer-test.js
python3 Atelier/carte.py
node Atelier/carte-test.js
python3 Atelier/carnet.py
```

Les 16 rendus Cycles utilisent le même éclairage et les mêmes optiques sur des sélections locales des scènes. Les 24 repères sont mesurés à 1 200 × 720 sur ces sélections. Les tests JavaScript vérifient les commandes dans un navigateur simulé. Le carnet réutilise avant.npz, avant.json, ign.npz, Mesures, les vues et les sources fournies. Le fichier de téléchargement à la racine du ZIP vise la version publiée de la V50.

[Conditions du projet](../DROITS.md) · [Photos](../Droits/Parvis.md) · [Crédits IGN et géoréférencement](../Droits/IGN.md)

