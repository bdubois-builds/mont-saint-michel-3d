# Pierre, bois, verre et surfaces de circulation

## Audit technique

Le [contrôle](controle.py) inventorie les objets et les matériaux après réouverture. Il vérifie les images incorporées, les affectations de matériaux et les UV des maillages utilisant une texture d’image détectée. Les UV donnent la position de chaque face sur une image. Une surface d’aire UV nulle n’en échantillonne qu’un point ou une ligne. Les matériaux procéduraux et les projections en coordonnées objet n’exigent pas forcément d’UV.

| Sur la scène principale | Assemblage initial | Après révision |
|---|---:|---:|
| Images incorporées, avec empreinte | 336 | 336 |
| Maillages signalés sans UV nécessaires | 29 | 0 |
| Faces à UV d’aire nulle ou quasi nulle dans les couches existantes | 16 876 | 3 111 |
| Matériaux présents après réouverture | 751 | 785 |

Les empreintes SHA-256 des images intégrées coïncident toutes entre les deux scènes. Les retouches portent sur le dépliage, l’affectation, la géométrie et les nœuds des matériaux. [matieres.py](matieres.py) a reprojeté **29 287 faces sur 41 maillages**, y compris les surfaces initialement sans couche UV, absentes du décompte des faces aplaties. La projection suit le plan dominant de chaque face et la dimension du motif. Les feuilles imprimées utilisent la surface du motif entier.

Sur les 3 111 faces restantes, 3 069 occupent le chant des affiches, enseignes et étiquettes du matériau « Baie • cartes ». Elles gardent la couleur du bord du motif. Les 42 autres appartiennent à des éléments importés dont la surface concernée totalise environ 7 cm² dans le repère des maillages. Leur atlas d’origine est conservé pour éviter les débordements de motifs. Le contrôle des coordonnées ne démontre ni l’absence de tous les étirements ni la justesse de chaque matière représentée.

## Comparaison des rendus

- **Grande Rue.** Les fibres suivent les poutres. Des variations de patine adoucissent l’uniformité des enduits. La couche « Pluie • eau entre les pavés » reste présente, masquée pour retrouver les sols secs des clichés. Pour une séquence sous la pluie, réactiver sa visibilité dans le rendu et dans la vue 3D.
- **Nef, transept et tour.** L’ardoise suit la pente des nouveaux pans. La tour, le clair-étage et une partie des arcs-boutants reçoivent une pierre patinée. Le soubassement de la tourelle est plus sombre sous la cote 92,2 m. Les baies du beffroi ont un fond plus sombre.
- **Chevet.** Les vitrages présentent un reflet gris sombre côté baie et gardent leur apparence lumineuse côté chœur. La scène d’origine possède un soleil artificiel lié aux objets de l’église, dont l’éclairage atteignait aussi le dos de certaines maçonneries. [chevet.py](chevet.py) utilise neuf copies locales de matériaux sur 22 objets. L’atténuation sur les faces exposées concerne les rayons directs de caméra et croît entre 32 et 38 m du centre de l’église. Des bandes très claires subsistent à certains angles. Ce réglage dépend de la position de l’observateur et du soleil intérieur réglé à 31,5. En cas de nouvel éclairage, vérifier les matériaux « • revers » depuis le chœur et depuis l’extérieur.
- **Salles basses et Merveille.** Consulter les comparaisons de [l’abbatiale](abbatiale.md) et des [fondations](fondations.md) pour les dalles, la statuaire, les joints, les voûtes et les bancs.

Les photographies n’ont pas toutes la même météo, balance des blancs ou exposition. Les nuances de granit, d’ardoise et de bois sont des choix visuels. Ces contrôles ne remplacent pas une mesure colorimétrique sur place.
