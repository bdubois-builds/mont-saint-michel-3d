# Navigation du bourg et du Saut-Gaultier

## Mesures et corrections

Le premier contrôle étendu de `Construction/preuve.py` sur les grilles d’origine trouvait 986 positions en collision. Après masquage de la corde en travers du passage du Saut-Gaultier, les neuf contacts sur la montée et les deux contacts du trajet sur la terrasse ont disparu. Les contrôles suivants ont porté séparément sur les maillages directs, les collections instanciées et la reprise de la tour Gabriel.

| Relevé | Centres retirés du bourg | Correction complémentaire |
|---|---:|---|
| Maillages après correction du portail sud | 975 | Aucune |
| 21 781 maillages instanciés examinés | 4 428 | 63 contacts sous le banc sur la terrasse |
| Dernière géométrie de la tour Gabriel | 670 | Aucune |
| **Total** | **6 073** | **63 sur la montée** |

La [photo du Saut-Gaultier](../References/Gaultier.jpg) montre un banc contre le mur à gauche du portail. Le [journal de construction](../Controle/Rue/journaux/rue-abbaye.journal.json) situe le point d’accroche de l’instance à (−23,26 m, −23,04 m, 80,08 m). Ce point n’est pas géoréférencé par la photo. Le banc reste en place. Dans la copie de `scripts/degre_nav.py`, neuf segments de rayon 57 mm suivent les rangées de contacts sous l’assise. Sur les 82 033 positions d’origine de la montée, seuls les 63 contacts mesurés sont désormais exclus.

## Reproduire les contrôles

Le [complément pour les instances](verifier_instances.py) utilise l’index spatial et les positions de `Construction/preuve.py`. Dans une copie de travail, lancer le contrôle avec `ETENDRE=1` sur la scène assemblée. Insérer les lignes suivantes avant l’assertion finale dans la copie de contrôle en adaptant les chemins. Le fichier `impasses.npz` est écrit avant cette assertion, qui échoue si des contacts subsistent.

```python
import runpy
runpy.run_path("/chemin/vers/Traverse/Revision/verifier_instances.py")["verifier"](
    globals(), "contacts-instances.npz"
)
```

Pour rejouer les trois relevés successifs depuis `Traverse`, utiliser une copie neuve des scripts d’origine avec Python 3 et NumPy. Pour une nouvelle mesure de la scène finale sur les grilles d’origine, les deux relevés des maillages directs et des instances suffisent.

```sh
mkdir -p /tmp/revision
cp -R scripts /tmp/revision/essai
python Revision/banc_gaultier.py scripts/degre_nav.py /tmp/revision/degre_nav.py Revision/mesures/contacts-instances.npz
cp /tmp/revision/degre_nav.py /tmp/revision/essai/
python Revision/grille_bourg.py /tmp/revision/essai /tmp/revision/bourg.npz \
    Revision/mesures/impasses-apres.npz Revision/mesures/contacts-instances.npz Revision/mesures/impasses-finale.npz
```

Le [script du bourg](grille_bourg.py) déduplique les contacts. Il retire uniquement la couche à l’altitude mesurée au centre de chaque case « Village ». Il signale les autres zones, dont les 63 contacts traités par le [script du banc](banc_gaultier.py). Les trajets, les hauteurs des autres niveaux, les libellés et le plan sont conservés. Les contrôles s’exécutent sur une copie temporaire avant l’écriture de la nouvelle grille et de son bilan `bourg.json`.

## Résultats et limites

Les 13 allers-retours dans le bourg, soit 4 058,98 m et 148 122 pas, ainsi que ses 15 destinations passent les contrôles. Le parcours de la tour Gabriel représente 116,42 m aller-retour. Les 27 départs fonctionnent. Le parcours principal de 1 005,02 m et la branche sud de 12,99 m sont franchissables dans les deux sens, avec un ressaut maximal de 227 mm. Les 44 382 positions du guide d’origine coïncident exactement avec le trajet recalculé. Le pilote atteint la crypte puis revient sur la baie.

| Grille du village | Centres praticables | Reliés au Châtelet | Autres composantes | Centres isolés |
|---|---:|---:|---:|---:|
| Initiale, quatre voisins | 2 029 376 | 2 029 376 | 0 | 0 |
| Corrigée, quatre voisins | 2 023 303 | 2 022 402 | 72 | 901 |
| Corrigée, huit voisins | 2 023 303 | 2 022 442 | 21 | 861 |

Le comptage exclut 148 centres déjà délégués à la grille de l’escalier. Avec les quatre voisins orthogonaux et le seuil de 234 mm de `Construction/Bourg/rues.cpp`, la halle de la cour du Boulevard présente deux îlots de 311 et 9 centres. Huit îlots près de la tour Gabriel en totalisent 405. Autoriser toutes les diagonales donne une estimation optimiste, car un déplacement diagonal peut couper un angle occupé. Les 901 centres libres isolés ont été conservés. Les départs et les trajets vérifiés les évitent. L’accès en marche libre à chaque point reste incertain.

Le test de `Construction/passages.cpp` détecte les surfaces entre 24,5 cm et 1,90 m au-dessus du point, ainsi que les intersections sur de courts segments successifs à 53 cm, 1,17 m et 1,63 m. La grille du bourg est échantillonnée tous les 8 cm. Ce contrôle ponctuel peut manquer un obstacle fin entre deux centres ou un contact latéral.
