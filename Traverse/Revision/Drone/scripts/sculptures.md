# Écoinçons des galeries occidentale et orientale

Les vues rapprochées 033 et 034 plaçaient exactement le même fleuron au centre de deux écoinçons. Les photographies montrent une créature ailée à queue recourbée et un personnage portant une grappe entre des sarments. Les deux motifs ont été sculptés en volume dans le repère des archivoltes. Les bras, les grappes et la queue présentent de véritables dégagements. Le matériau est le même calcaire de Caen que celui des arcs.

**Attribution des travées.** L'emplacement exact de ces deux détails ne se déduit pas des photographies. Les reliefs ont été attribués aux supports déjà centrés par les caméras du contrôle. Le dragon se trouve sur « Écoinçon • Églantine 8.006 » dans la galerie de la baie. Le vendangeur est sur « Écoinçon • Églantine 8.003 » dans la galerie du réfectoire. L'objet a conservé son identifiant pour rester compatible avec l'inventaire. Le nouveau nom de maillage et la propriété msm_relief_photo identifient le motif. Les contours, le visage et la profondeur restent interprétés. La frise supérieure des deux travées reste celle de la maquette.

| Contrôle local | 033 • Dragon et palmettes | 034 • Vendangeur |
|---|---:|---:|
| Triangles | 58 994 | 82 194 |
| Volumes fermés | 3 | 1 |
| Saillie maximale sur le fond | 69 mm | 72 mm |
| Distance minimale au profil de l’arc | 29,7 mm | 30,4 mm |
| Distance minimale au départ de frise | 11,9 mm | 5,5 mm |

Sur les 66 objets du relevé partiel, deux seulement reçoivent de nouvelles données. Chaque volume pénètre de plus de 7 mm dans le fond de pierre et s’en détache vers les allées. Les deux maillages ont été vérifiés par les outils de Blender. Chaque arête est parcourue dans les deux sens, les volumes signés sont positifs et le contrôle par arbre de triangles ne relève aucune intersection entre faces sans sommet commun.

Le fichier sculptures.npz conserve les sommets et triangles déjà calculés. Le module sculptures.py les relie aux deux objets sans dépendance externe à Blender. Le générateur tailler.py est fourni à titre de source. Il reconstruit les formes à partir de profils, d’unions adoucies et d’incisions en millimètres. Il utilise NumPy, SciPy, scikit-image 0.25.2 et VTK 9.3.1. Les photons et les ombres sur ces motifs dépendent de la scène. Aucune photographie n'est projetée sur la pierre.
