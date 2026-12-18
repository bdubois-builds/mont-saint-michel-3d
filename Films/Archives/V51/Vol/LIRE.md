# Mont-Saint-Michel · Un survol de l’abbatiale au sud

[Lire les 12 secondes du film](Drone-V51.mp4) · [Ouvrir les huit planches du PDF](Feuille-de-vol.pdf)

Après décompression, ouvrir **V51/Vol/Revoir.html** dans un navigateur. Choisir l’une des sept vignettes ou interrompre le film sur l’arrêt le plus proche. Le curseur révèle la V50 à gauche et la V51 à droite. Le bouton de reprise repart de l’image sélectionnée. Le lecteur fonctionne hors ligne avec la vidéo et le dossier `arrets` à côté de lui.

| Dans le film | À observer |
| --- | --- |
| De 0 à 7 s | Du comble cintré des infirmeries au collatéral, suivre la pente de l’ardoise, les tableaux des baies et l’arrivée du mur du Saut-Gaultier contre la nef. |
| De 7 à 12 s | Examiner le retour des arcades de l’oratoire à l’angle et les ombres derrière les supports. |

## Comment lire les différences

Les deux mouvements de caméra ciblent le versant sud. Le trajet de 2 304 images du Mont complet reste intact. Les vues proviennent d’une sélection d’objets des scènes Blender, avec leur voisinage proche et un ciel de studio. Le lointain et les ombres de bâtiments hors sélection peuvent différer d’un rendu de tout le Mont. Les deux versions partagent le cadrage et la lumière du jour. Les sept paires proviennent des rendus avant encodage vidéo.

Ce contrôle privilégie les formes et les raccords. Cycles utilise deux échantillons par pixel, un débruitage rapide et des textures plafonnées à 2 048 px. Les petits joints peuvent paraître plus doux ou scintiller dans les zones sombres. La couverture de l’oratoire et une partie de l’appareil restent des hypothèses de restitution. Voir le [carnet V51](https://raw.githubusercontent.com/bdubois-builds/mont-saint-michel-3d/4480bb58a2b2994add071676b4def4dc069c0664/Films/Archives/V51/Mont-V51.pdf) pour les relevés et les limites.

## Fichiers

- Film muet H.264, 800 × 400 px, 24 images par seconde. La coupe se situe à l’image Blender 169.
- `Cameras-sud.blend` contient les deux caméras animées seules. Dans une copie du Mont, ajouter la collection « V51 • Caméras du versant sud » par le menu Fichier > Ajouter, puis associer la première caméra à l’image 1 et la seconde à l’image 169. Conserver la résolution au format 2:1 et la cadence de 24 i/s.
- `Trajectoire.json` donne les 288 poses et focales. `Film.json` contient les métadonnées FFprobe. `Controle.csv` mesure les variations d’une image à la suivante et l’écart RVB moyen dû à l’encodage, sur 255 niveaux.
- Les noms des JPEG vont de 0000 à 0287. Les numéros d’images dans le lecteur et le PDF commencent à 1.
- [Droits](../DROITS.md) et [crédits du versant sud](../Droits/Midi.md). Aucun son ajouté.

## Refaire le calcul

La consultation ne demande aucune installation. Pour recalculer les vues, travailler depuis une copie du dossier V51 décompressé. Utiliser Python 3.11 avec bpy 4.5.17 et NumPy pour les commandes BPY. Les autres scripts utilisent Python 3 avec NumPy, Pillow, ReportLab, les polices DejaVu sous Linux, FFmpeg avec libx264 et Node.js. Les deux commandes de téléchargement recréent les scènes depuis GitHub et contrôlent leurs empreintes. Réserver plusieurs gigaoctets.

```sh
# Depuis V51, avec l’environnement bpy activé
BPY=python3
python3 telecharger.py
mkdir -p v50
curl -fsSL 'https://raw.githubusercontent.com/bdubois-builds/mont-saint-michel-3d/b24f6ee62012a20b767de164e7f7c3f0d2cbee0d/Films/Archives/V50/telecharger.py' -o v50/telecharger.py
python3 v50/telecharger.py
"$BPY" Vol/cameras.py
"$BPY" Vol/rejouer.py "$PWD/Midi/Scenes/Mont-V51.blend" 800 2 vues 0 288 1
"$BPY" Vol/rejouer.py "$PWD/Occident/Scenes/Mont-V50.blend" 800 2 reference 0 288 1 --v50
python3 Vol/exporter.py
python3 Vol/feuille.py
# Le montage refuse d’écraser le film livré
mv -n Vol/Drone-V51.mp4 Vol/Drone-V51-livre.mp4
bash Vol/monter.sh
python3 Vol/inspection.py
(cd Vol && node lecteur.test.js)
```

Les scripts reprennent le calcul aux images manquantes. Pour changer la résolution ou les paramètres de rendu, utiliser de nouveaux dossiers de sortie.

