# Relecture des façades à pans de bois de la première vague

Relecteur : rôle `revue`, deuxième vague, 9 décembre 2026. Objet : les 12 façades de `rue.json` et de `zones/haut/rue-haut.json`, l'auvent de 013, puis la maison 041 à la demande de l'orchestrateur.

## Comment le jugement a été formé

- **43 vues** (`vues-revue.json`) : pour chaque façade, deux vues rectilignes rapprochées (champ de 98°, l'une depuis l'aval de la rue, l'autre depuis l'amont) et les vues fisheye 17,7 mm aux positions des photos GoPro qui la montrent.
- Chaque vue a été rendue deux fois en 1440 × 1080, 64 échantillons : **première vague** (sept configurations d'origine, `rue.py` d'origine) et **corrigé** (les mêmes sept, `rue.py` relu, `corrections/rue.json` et `corrections/rue-haut.json`). Rendus dans `rendus/premiere-vague/` et `rendus/corrige/`.
- Les planches ont été regardées une à une : `rendus/revue-avant-apres.jpg` (photo, première vague, corrigé, six lignes), `rendus/revue-rapprochees-bas.jpg` et `rendus/revue-rapprochees-haut.jpg` (première vague, corrigé, toutes les maisons).
- Limite : dans le haut de la rue, les vues fisheye aux positions des photos (t107, t120, t127) cadrent le pied des murs et presque pas les étages. Pour 011, 089, 031 et 013, le verdict repose sur les vues rapprochées et sur la lecture des photos, pas sur une superposition.

Mesuré = lu au journal de `rue.py`. Observé = vu sur une photo citée. Interprété = dessin choisi faute de relevé.

## Tableau des maisons

| Maison | Écart constaté sur la première vague | Verdict | Correction (`corrections/`) |
|---|---|---|---|
| **042**, rive ouest | Quatre étages de bois sur 10,9 m (mesuré), la photo t094 en montre trois sous le toit et le relevé deux. Bois brun sombre à croix et écharpes, la photo montre une grille régulière beige clair. Vitrages clairs qui se lisent comme des panneaux. | **corrigé** | `etages` 3 × 2,7 m, comble bardé d'ardoise à trois lucarnes sur les 2,7 m restants (interprété), trame de 1 m sans croix ni écharpe, bois `#9a8c74`, vitres sombres, appuis. Trois étages et non deux : c'est ma lecture de t094, à trancher sur place. |
| **039 rouge**, rive est | Trois étages au lieu de deux (t096). Croix en allège absentes de la photo. | **corrigé** | `etages` 2 × 2,75 m, 2,2 m d'ardoise au-dessus, sans croix, vitres sombres, appuis. |
| **039 gris-vert**, rive est | Trois étages de 3,1 m au lieu de deux (t097). Colombage large, la photo le montre serré. | **corrigé** | `etages` 2, `potelets` 3, 3,9 m d'ardoise à deux lucarnes. Ce haut bardé est le plus interprété des douze. |
| **009**, au coude | Seul le petit côté nord-ouest (3,6 m) était habillé, sur deux étages montant à la pointe du pignon : le rectangle dépassait des rampants. La grande façade verte que t093 et t094 montrent de face restait un mur de pierre à volets verts. Grandes écharpes absentes de la photo. | **corrigé**, rez-de-chaussée **à reprendre** | Façade ajoutée, « 009 • façade sur le coude » : 7,5 m, un étage, colombage serré, 0,5 m d'ardoise sous le toit. Petit côté borné à un étage, mur d'origine au-dessus. Le rez-de-chaussée reste en pierre à fenêtres barreaudées, la photo le montre en bois vert avec une porte cochère. |
| **077**, adossée au rempart | Deux étages à croix et à trois baies, t092 montre un seul étage à grands panneaux crème et une baie, sous le toit. | **corrigé** | `etages` 1 × 2,6 m, `potelets` 0, trame de 1,6 m, 1,8 m d'ardoise (`nu_haut` 0,40 pour couvrir un ressaut du mur). Le rez-de-chaussée de la maquette est une boutique, la photo montre des portes de bois : hors de portée de `rue.py`. |
| **011 essentage** | Trois niveaux bardés sur 8,3 m pour un seul observé (t106). Le bardage se lisait comme un enduit gris taché. Pas de lambrequin. | **corrigé** | `etages` 1, `rangs` 0,18, `lambrequin`, mur d'origine conservé sur 5,6 m. Deux rangs de baies de la maquette sous la sablière basse (mesuré). |
| **011 hôtel** | Trois étages pour un seul (t107), croix en allège. | **corrigé** | `etages` 1, décharges obliques, tête descendue de 0,4 m par `eviter_baies` pour ne pas couper une fenêtre de la maquette (mesuré), mur d'origine sur 4,7 m. |
| **088 sur rue** | Nombre d'étages juste. Bardage plat et sombre, vitrage clair. | **corrigé en partie**, teinte **à reprendre** | `rangs` 0,17 et vitres sombres. Teinte laissée à `#5b5049`, plus sombre que t118. |
| **088 pignon sud** | Forme juste, pointe comprise. Même bardage plat. À l'angle avec la face sur rue, le moellon et la descente d'eau restent visibles entre les deux bardages. | **à reprendre** | `rangs` sur le rectangle seulement. La pointe est posée par `haut.py`, sans rangs, et elle reste sombre quand on éclaircit la façade (`rendus/essai-teinte-claire-088/`) : j'ai donc gardé la teinte d'origine. Pointe et angle sont à reprendre dans `haut.py`. |
| **089**, étage sur boutique | Trois étages sur 7,8 m, t120 n'en montre qu'un, la suite est hors cadre. Hors relevé. | **corrigé**, **douteux** | `etages` 2 × 2,7 m, colombage serré, mur d'origine sur 2,4 m. Six rangs de baies sous la sablière basse : le pied du bois mord sur le haut des ouvertures du rez-de-chaussée. Monter `rdc` change la hauteur d'égout lue par la sonde (33,45 m à 3,0, 31,9 m à 3,25) : laissé à 3,0. |
| **031** | Un étage, juste. Vitrages clairs. L'enseigne au poisson pend devant l'appui de la baie centrale. | **corrigé**, enseigne **à reprendre** | Croix de Saint-André sous chaque baie (t124), appuis, vitres sombres. Enseigne à glisser d'environ 0,8 m (`s` 200,9 vers 200,1), non essayé. |
| **013**, corps sur rue | Deux étages de 3,3 m. Le relevé en compte un, en notant qu'on ne voit que le dessous (t127). | **corrigé**, nombre d'étages **douteux** | `etages` 2 × 2,75 m, 1,1 m d'ardoise, colombage serré. |
| **013, auvent** | Égout d'ardoise sur aisseliers, conforme à t127. Passage de 2,33 à 2,85 m (mesuré). | **conforme** | Inchangé. |
| **041**, hôtellerie de la Sirène | La maquette d'origine porte déjà des étages à colombage serré en encorbellement, deux lisibles sur `r041b` (vues `r041a`, `r041b`, face à t096). Hourdis beige soutenu au lieu de blanc, et un bandeau enduit d'environ un mètre entre la devanture et le premier encorbellement, que la photo ne montre pas. | **conforme telle quelle** | Aucune façade ajoutée : une peau de `rue.py` doublerait un colombage existant. La teinte du hourdis se règle dans le matériau d'origine, hors de `rue.py`. |

## Constats communs aux douze façades

- **Hauteur** : `rue.py` posait le bois du premier plancher à l'égout de la maquette. Huit façades sur douze avaient un étage de trop ou plus (042, 039 ×2, 009, 077, 011 ×2, 089). Les quatre autres : 088 sur ses deux faces et 031, justes, et 013 dont le compte reste incertain.
- **Vitrages** : le verre de grisaille, clair, posé sur le hourdis, se lisait comme un panneau. `vitre: "sombre"` règle le défaut sur toutes les façades corrigées.
- **Volume** : la maquette est plus haute que les maisons réelles. Au-dessus des étages observés il reste de 0,5 à 5,6 m de mur. Six façades le reçoivent bardé d'ardoise, sur 0,5 à 3,9 m, ce qui se lit comme un comble (042, 039 ×2, 009 sur le coude, 077, 013). Quatre le gardent en pierre, sur 2,2 à 5,6 m (011 ×2, 089, et le petit côté de 009 dont le mur est un pignon). Aucun des deux n'est observé.
- **Objets accrochés** : cinq objets tiennent sur un pan de bois (enseignes de 042, 039 rouge, 011, 031, lanterne de 089). Leur support au journal est le même avant et après, leur position bouge de 3 cm au plus. Vus sur les rendus : pas de pénétration, sauf l'enseigne de 031. Huit autres objets muraux ont pour support une menuiserie (« Baies… ») : enseigne au blé `s` 88, lanternes `s` 84, 94 et 155,5, lanterne à chaîne `s` 90, porte-menus `s` 86, 118,6 et 134,6. Ils sont hors de mes vues : **non vérifiés**.

## Clés ajoutées à `rue.py`

Toutes optionnelles, documentées en tête du fichier. Par façade :

| Clé | Effet |
|---|---|
| `etages`, `h_etage` | Borne le bois à `etages × h_etage` au-dessus de `rdc` (2,7 m par défaut). C'est la clé demandée par `maisons` : pour une galerie d'un étage, `"etages": 1, "h_etage": 2.4`. |
| `haut`, `nu_haut`, `lucarnes` | Ce qui finit le mur au-dessus : `"mur"` (défaut), `"ardoise"`, `"essentes"`, sa saillie et ses petites baies. |
| `toit` | Montée du petit toit d'ardoise sur la tête du bois. |
| `eviter_baies` | Glisse la tête de ± 0,9 m pour ne pas couper une fenêtre de la maquette, et le dit au journal. |
| `potelets`, `croix`, `echarpes` | Colombage serré ou à grands panneaux, part des croix de Saint-André, décharges obliques. |
| `appuis`, `vitre` | Appui saillant sous chaque baie, vitrage sombre. |
| `lambrequin`, `rangs` | Frise en dents de scie et rangs en relief d'un essentage. |

Hors façades : `cle_scene()` abrège la propriété de scène « Habillage • … » quand le nom de `collection` dépasse 63 octets. L'ancien `rue.py` plantait (`KeyError`), le nouveau passe et reconnaît une seconde application (`essais/banc.py`, rejoué sous Blender 4.5.17 : `pod/retour/banc-pod.log`).

`niveaux` existait déjà et garde son sens : il partage toute la hauteur du mur, il ne la borne pas.

## Rétrocompatibilité

Essai à blanc des sept configurations d'origine, sans les modifier, avec l'ancien puis le nouveau `rue.py` (`pod/lot.sh essai A` et `essai B`, résultats dans `pod/retour/`) :

| | ancien `rue.py` | `rue.py` relu |
|---|---:|---:|
| Lignes `RUE` | 197 | 197 |
| `Traceback`, code de sortie | 0, 0 | 0, 0 |
| Objets de la scène | 4 865 → 5 098 | 4 865 → 5 098 |
| Collections ajoutées | 33 | 33 |
| Objets des sept habillages | 208 | 208 |
| Faces des sept habillages | 18 293 | 18 293 |
| Faces des 22 gabarits de mobilier | 388 278 | 388 278 |
| Objets d'origine masqués ou modifiés | 11 | 11 |

Par collection, objets, faces et triangles sont égaux, et l'empreinte MD5 des sommets, des faces et des matrices est la même pour les 33 collections. Les sept journaux sont identiques ligne à ligne. Détail : `pod/retour/comparaison-A-B.txt`.

Le fichier essayé sur le pod porte l'empreinte `b6b65aa2…` (`pod/retour/rue-essaye-sur-le-pod-b6b65aa2.py`). Le `rue.py` livré n'en diffère que par l'en-tête : les deux arbres syntaxiques sont égaux une fois la documentation retirée.

Avec les corrections (`essai C`) : 198 lignes `RUE`, aucun `Traceback`. Bas de la rue : 41 objets, 3 787 faces (40 et 4 573 avant). Haut : 48 objets, 3 358 faces (3 830 avant). Les 31 autres collections sont inchangées.

## Ce qui reste à reprendre

1. `haut.py` : pointe du pignon de 088 (rangs, teinte) et raccord d'angle entre ses deux bardages.
2. Rez-de-chaussée de 009 et de 077, que `rue.py` ne touche pas.
3. Nombre d'étages de 042 (deux ou trois), de 089 et de 013 : à trancher sur une photo cadrée plus haut.
4. Enseigne de 031 et huit objets muraux posés sur des menuiseries.
5. `relever_facade` : la hauteur d'égout dépend de `rdc` (cas de 089). Non corrigé, pour ne pas changer le résultat des configurations existantes.
6. `eviter_baies` coûte 30 à 60 s par façade, un rayon prenant environ 40 ms sur la maquette complète. Une grille plus lâche suffirait.
7. Finir le haut par un pignon à pans de bois qui suit le rampant : non fait.
