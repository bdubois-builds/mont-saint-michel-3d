# Mont-Saint-Michel · Le chevet en mouvement

[![Le chevet depuis le sud-est, image 30 du travelling](Travelling/Images/Vue-01.jpg)](Travelling/Chevet-V36.mp4)

**[Film de contrôle · 10 s](Travelling/Chevet-V36.mp4)** · [Carnet photographique](Travelling/Chevet-V36.pdf) · [Lecteur, comparatif et atelier hors ligne](Travelling-V36.zip) · [Méthode et mesures](Travelling/README.md)

Pour comparer les rendus, télécharger et décompresser `Travelling-V36.zip`, puis ouvrir `Travelling/Comparer.html` avec son dossier d’images à côté. Le curseur sépare deux prises de vue à caméra, ciel et exposition identiques. La passe diffuse isole les changements de matériau.

Les ardoises de plusieurs petits versants et la maçonnerie près des souches sont raccordées au parement voisin. Le contrôle couvre les 40 pinacles du modèle pour la conservation des sommets, avec un gros plan du fleuron E03 pour la lecture en mouvement. Les plans n'épuisent pas les angles de vue de l'abbaye.

## Master Blender 4.5

Le ZIP contient le film, le carnet, les relevés, les scripts et la collection de caméras. La scène principale et sa bibliothèque se téléchargent à part. Depuis le répertoire contenant `Travelling/`, lancer la commande suivante avec Python 3.

```sh
python3 Travelling/telecharger.py
```

Le script contrôle le SHA-256 des blocs et des fichiers entiers. Il préserve un fichier existant qui diffère. Ouvrir ensuite `Travelling/Scenes/Mont-V36.blend`. Conserver `Tournage/Traverse-Tournage.blend` à sa place. Avec une copie du dépôt, la commande `python3 Films/Archives/V36/telecharger.py` utilise en priorité les blocs locaux des versions V36 et V19.

[Empreinte du ZIP](Travelling-V36.zip.sha256) · [Conditions et crédits](Travelling/DROITS.md) · [Précédente étude 360°](../V35/)
