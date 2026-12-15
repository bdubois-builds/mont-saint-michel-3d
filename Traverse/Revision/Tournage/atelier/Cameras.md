# Raccords de caméra avant le réglage de lumière

La bibliothèque **Cameras-Raccords.blend** contient 13 caméras, les deux scènes et leurs marqueurs. Elle utilise le repère métrique de Traverse. Les films conservent leur durée à 24 images/s et le cadre 16/9. Les lumières et les décors résident dans le projet de production. Ajouter la collection seule dans une scène ne copie ni les marqueurs, ni la courbe d’exposition de la scène.

## Les trois raccords de Vol sacré

| Images | Passage | Modification |
|---|---|---|
| 316–357 | Fin du tour puis approche | Ralentissement jusqu’au point de fermeture, départ sur le même axe. Le tour accélère brièvement avant le freinage afin de conserver sa durée et son tracé. |
| 676–717 | Grande Rue et auberge | Mouvement le long du trajet initial. La variation d’axe entre 696 et 697 passe de 5,60° à 0,59°. |
| 1252–1293 | Nef et voûtes | Montée progressive. Le saut en hauteur de 26,2 cm passe à 3,2 cm. L’arrondi s’écarte jusqu’à 18,2 cm du tracé précédent. |

Les autres coupes franches sont conservées. L’exposition et la focale évoluent progressivement aux trois raccords. Les valeurs de **verification-raccords.json** proviennent de la relecture des courbes dans Blender 4.5.17. Les 3 330 poses hors des trois plages et la totalité de Sous le chœur sont identiques à celles de la bibliothèque source.

## Passage à la bibliothèque de tournage

La commande `python atelier/exposition.py` lancée à la racine du dossier sur une copie des sources crée **Cameras-Tournage.blend** à partir de **Cameras-Raccords.blend**. Elle s’arrête si le fichier de sortie existe déjà. La nouvelle bibliothèque contient les courbes d’exposition de la rue et des commerces, en plus des raccords de caméra. Elle conserve les positions, les axes et les focales.

Pour le rendu complet, ouvrir **Traverse-Tournage.blend** et suivre le guide du dossier. Les poses relues sont déjà incorporées dans cette maquette. Le sélecteur applique à la fois les trajectoires et les profils de lumière.

## Contrôles autonomes

Utiliser Python avec bpy 4.5.17 et NumPy dans un processus distinct. Lancer ces commandes depuis le dossier des scripts. Le dossier de destination doit être nouveau.

```sh
python adoucissement.py /chemin/vers/Cameras-des-deux-films.blend relecture
python verifier_lecture.py relecture/poses-films.json
python verifier_mouvement.py relecture/poses-films.json
```

Le premier script vérifie l’empreinte de l’original, enregistre une copie, la rouvre et relit ses 3 456 poses. Le deuxième anime une caméra de test et compare les poses évaluées aux valeurs exportées. Le dernier calcule les vitesses et les sauts par plan. Ces tests comparent les paramètres des caméras. Le contrôle des obstacles et des matériaux dépend de la maquette chargée.
