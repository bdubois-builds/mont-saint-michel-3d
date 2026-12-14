# Zone `ouest` — versant sud-ouest (Fanils, tour Gabriel, montée aux Poulains)

**Axes** : `axe-ouest.json` (177 m, Porte des Fanils → Cours des Fanils → Chemin de la Montée aux Poulains → Montée aux Poulains) ; `axe-ouest-service.json` (16 m, voie `service`, non exploité).
**Inventaire (mesuré, sondes `sonde_ouest.py` / `sonde_fanils.py`)** : la tour Gabriel (`Tour Gabriel • moulin et couronnement`, 24,5 k tri.) a déjà sa plate-forme à 18,5 m, le moulin (rayon 3,4 m), un cône d'ardoise jusqu'à 28,1 m surmonté d'un épi (29,1 m), l'échauguette à dôme et une petite cheminée. Le logis des Fanils (`107   Maison`) est présent (faîtage 26,8 à 27,2 m) mais **sans aucune souche de cheminée**. La voie passe sous le logis par un passage de 3,5 m de large et de 6,6 m sous plafond (s = 20,8 à ~30), **sans vantaux**.

**Photos** : aucune photo Panoramax dans la zone (x < −20) ; les deux plus proches (−16,−93 et −17,−97) regardent la baie. Pages Commons consultées (regard seul, aucun pixel reporté) :
- https://commons.wikimedia.org/wiki/File:Tour_Gabriel,_Le_Mont_Saint-Michel.jpg (vue plongeante, 2015)
- https://commons.wikimedia.org/wiki/File:Turm_Gabriel.jpg (O. Meister, 2022)
- https://commons.wikimedia.org/wiki/File:FranceNormandieLeMontSaintMichelFanilsTourGabriel.jpg
- https://commons.wikimedia.org/wiki/File:Les_Fanils_im_Mont-Saint-Michel.jpg (O. Meister, 2022)
- https://commons.wikimedia.org/wiki/File:Enceinte_des_Fanils_-_Mur_de_la_mont%C3%A9e_du_Poulin,_au_sud_-_Mont-Saint-Michel_(Le)_-_M%C3%A9diath%C3%A8que_de_l%27architecture_et_du_patrimoine_-_APMH00015008.jpg
- Textes : wikiwand « Fortifications du Mont-Saint-Michel » (tour de 1534, moulin à partir de 1627, tourelle servant de phare) ; waymarking WM12NCW (caserne de 1928). Bloquée : https://commons.wikimedia.org/wiki/Category:Tour_Gabriel (autorisation non accordée à temps).

**Écarts classés (12 vues AVANT, `rendus/avant/`)** : 1. La porte des Fanils réelle est un corps de garde bas, couvert de dalles, à arc en plein cintre, placé devant le logis ; la maquette fait passer la voie dans un tunnel rectangulaire haut de 6,6 m percé dans le logis. **Non traité** : il faudrait reprendre le maillage 107. 2. Le logis est en moellon gris ; sur les photos, il est clair, avec des encadrements en pierre de taille. **Non traité** (matériau). 3. Pas de souches de cheminée : **traité**. 4. Tour Gabriel : fidèle dans l'ensemble ; la souche du moulin est plus haute sur les photos. Épi seul, sans girouette : **traité**. 5. Montée aux Poulains : murets couronnés déjà présents. Le mur crénelé du cliché ancien n'a pas été vérifié : **non traité**.

**Construit (`ouest.py`, collection « Versant ouest • compléments d’après photos », 5 objets, ~1 100 triangles)** :
- 4 souches de cheminée en pierre (chaperon et bandeau), deux à chaque pignon du logis. Leur nombre et leur place aux pignons sont **observés** (photos Fanils). La section (1,3 × 0,6 m), la hauteur (+1,7 m) et le dessin sont **interprétés**. Elles sont calées par rayons sur l'ardoise.
- Épi en fer avec bagues, croisillon et fanion de girouette, sur l'épi existant (29,1 → 30,4 m). La tige est **observée**, la girouette est **interprétée**.
- 2 vantaux de chêne ouverts (1,6 × 3,4 m, couvre-joints, 3 pentures) contre les piédroits, à l'entrée sud du passage (s = 20,8). **Interprétation** : aucune photo de ce passage n'a été consultée.
- Rien n'est masqué ni supprimé. Aucun objet au milieu du passage : les vantaux sont à 3 cm des murs.

**Vérifié** : journaux `RUE` (4 souches, épi et 2 vantaux « construit » ; pied des souches entre 25,5 et 25,9 m, après correction d'un appui tombé hors du toit) ; 12 vues APRÈS aux mêmes positions (`rendus/apres/`) ; planche `rendus/ouest-avant-apres.jpg` (photo | avant | après, 4 lignes). Le niveau d'eau de l'image 398 noie la grève : les vues o09 et o10 montrent la mer, pas l'estran des photos.

**Coût** : pod `nhwlxakpte4x6c` (MSM-ouest, RTX 4090 à 0,89 $/h, la RTX PRO 4500 étant indisponible), ~21 min, soit ≈ 0,32 $. Pod terminé, `get-pod` répond 404. Tripo 3D : 0 génération. Kit : aucun objet du kit utilisé, faute de photo justifiant des lanternes.
