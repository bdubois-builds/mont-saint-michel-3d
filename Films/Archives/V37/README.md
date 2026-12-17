# Mont-Saint-Michel · La pierre et l’ombre

[![Le chevet depuis le sud-est dans la lumière du matin](Granite/Images/Vue-01.jpg)](Granite/Chevet-4K.mp4)

**[Film 4K · 10 s](Granite/Chevet-4K.mp4)** · [Carnet illustré](Granite/Chevet-V37.pdf) · [Comparatif et atelier hors ligne](Granite-V37.zip) · [Dossier de restitution](Granite/README.md)

Au-dessus de la corniche, le soleil accentue la différence de clarté entre la pointe et le fût. Plus bas, l’escalier de Dentelle recevait une patine plus jaune. Sur E03, le soubassement apparaissait 19,3 % plus clair que la pointe. Après harmonisation du granite, cet écart se limite à 4,0 % dans les mêmes conditions.

| Pinacle E03 | Avant | Après |
| --- | --- | --- |
| Rendu éclairé | [Vue V36](Granite/Images/avant-Mont.jpg) | [Vue V37](Granite/Images/apres-Mont.jpg) |
| Soleil principal éteint | [Vue V36](Granite/Images/avant-Ciel.jpg) | [Vue V37](Granite/Images/apres-Ciel.jpg) |
| Couleur diffuse | [Vue V36](Granite/Images/avant-Pierre.jpg) | [Vue V37](Granite/Images/apres-Pierre.jpg) |

Pour déplacer la séparation sur la pierre et agrandir le raccord, décompresser `Granite-V37.zip`, puis ouvrir `Granite/Comparer.html`. Le lecteur fonctionne hors ligne. Le film est livré sans son et couvre les quatre travellings du chevet.

## Retrouver la scène Blender

Le ZIP comprend les caméras, les dix photographies, le film, le PDF, les relevés et les scripts. Le master et la bibliothèque liée sont disponibles séparément en blocs vérifiables. Depuis le répertoire contenant le dossier extrait `Granite`, lancer la commande suivante avec Python 3.9 ou ultérieur.

```sh
python3 Granite/telecharger.py
```

Ouvrir `Granite/Scenes/Mont-V37.blend` avec Blender 4.5 LTS. Garder le fichier lié `Tournage/Traverse-Tournage.blend` au même emplacement relatif. Depuis une copie complète du dépôt, `python3 Films/Archives/V37/telecharger.py` utilise en priorité les blocs locaux V37 et V19 et contrôle les empreintes.

[Empreinte de l’archive](Granite-V37.zip.sha256) · [Droits et crédits](Granite/DROITS.md) · [Travellings V36](../V36/) · [Étude à 360°](../V35/)
