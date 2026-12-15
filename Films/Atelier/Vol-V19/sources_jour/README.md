# Lumière des cinq verrières hautes du chœur

Depuis le dossier `Vol`, avec Blender 4.5.17 ou Python équipé de `bpy` 4.5.17 et NumPy, exécuter l’une des commandes suivantes. Adapter les deux chemins au projet.

```sh
blender --background --factory-startup --python-exit-code 1 --python sources_jour/mesurer.py -- --modele ../Tournage/Traverse-Tournage.blend --sortie .
python sources_jour/mesurer.py --modele ../Tournage/Traverse-Tournage.blend --sortie .
```

Le script ouvre la maquette sans l’enregistrer et remplace `jour.json` et `jour-libre.npy` dans le dossier de sortie. Utiliser la maquette intégrale du tournage. La bibliothèque des caméras seule ne contient ni verrières ni sources lumineuses.

## Méthode

À l’image 398, le script isole les vitrages au-dessus de 95,5 m et ajuste un plan vertical par baie. Les travées 03 à 07 se lisent de gauche à droite depuis la nef. La baie 05 est dans l’axe. Les positions sont en mètres dans le repère monde Blender. Les normales pointent vers l’extérieur. L’azimut est compté de +X vers +Y.

La grille contient 5 × 180 × 50 longueurs en mètres au format `float32`. Les lignes suivent l’altitude croissante de `z0` à `z1`. Les colonnes vont de −`width`/2 à +`width`/2 le long de `tangent`. Pour chaque point, une sonde de 15 m remonte vers le soleil. En cas d’occultation, la valeur est nulle. Sinon, une sonde suit la lumière sur 30 m au plus, jusqu’au premier obstacle ou au sol à 80,6 m.

Les fractions à 8 et 16 m portent sur tout le rectangle de chaque baie. Pour la version du film, les fractions à 8 m sont d’environ 0 %, 17,8 %, 40,6 %, 40,4 % et 19,9 %. Les échantillons sont pris sur les maillages de base des objets qui bloquent le soleil dans la collection Église haute. Le verre est exclu des obstacles. Les modificateurs, la réfraction et la diffusion multiple ne sont pas simulés par ce calcul.

Le fichier JSON distingue la puissance du soleil de la maquette et celle du profil de vol VM, fixée à 28,2 dans `reglages.py`. La couleur linéaire du faisceau est une estimation pour le compositing, obtenue à partir de la teinte du soleil, du verre et de l’atmosphère.
