# La grande archivolte du bras nord

Dans la photographie E033, trois boudins concentriques encadrent le remplage des quatre lancettes et des trois oculi. À la naissance, chacun retombe sur un support mince. La vue oblique E030 confirme les ressauts des supports et les ombres entre les moulures. Le modèle `Traverse-Arches.blend` portait deux boudins et deux fûts par côté. Les vues de contrôle retenues sont **16-Pignon**, **17-Ébrasement** et **18-Recul**.

[archivolte.py](archivolte.py) remplace les 101 pièces des deux anciens boudins et les 60 segments de leurs fûts. Le nouveau profil conserve l’axe du tympan et la naissance à 92 m NGF. Un léger surhaussement à la clef dégage le contour du grand oculus. Les claveaux ont des lits de pose en retrait, des arêtes chanfreinées et trois nuances de granite. Une corbeille évasée et son tailloir relient chacun des six fûts à son rouleau.

| Rang depuis le vitrage | Rayon horizontal | Altitude de l’axe à la clef | Claveaux |
|---|---:|---:|---:|
| Intérieur | 3,802 m | 96,223 m | 45 |
| Intermédiaire | 3,973 m | 96,355 m | 48 |
| Extérieur | 4,141 m | 96,489 m | 53 |

La variation de ton distingue également les 60 pierres des anneaux existants. Les 212 faces extérieures du remplage entre les ouvertures reçoivent de fines assises à joints légèrement creux. Les cotes, la division des claveaux, le détail des chapiteaux et les couleurs constituent une restitution à partir des photographies et du modèle. Les matériaux des vitraux, les fers, les pentes du toit, les maçonneries intérieures et les axes des sept baies sont conservés.

## Contrôles par extraction dans Blender 4.5

- Les 400 volumes de la nouvelle archivolte, comprenant pierres et fonds de joints, ont chacun un volume signé positif. Ses 20 378 faces ont une aire géométrique et une aire UV non nulles. Le nouveau maillage et le remplage conservé après retrait des deux anciens rouleaux ne présentent aucune arête ouverte ni incohérence d’orientation.
- 241 positions angulaires sur les trois rangs, à chaque fois au milieu et près des deux bords. Les 2 169 sondes rencontrent la nouvelle moulure et une maçonnerie de fond derrière elle.
- Les volumes sont engagés dans le support. Aucune intersection avec le verre ou les fers des sept baies. Depuis sept points de vue, les 810 sommets et centres des triangles du verre donnent 5 670 rayons. Les 3 145 points de visée dégagés sur les objets extraits avant intervention le restent après.
- Le deuxième appel à `appliquer()` ne crée aucun objet ni matériau supplémentaire.
