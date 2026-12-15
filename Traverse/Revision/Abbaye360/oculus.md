# Oculus du bras sud du transept

La [photographie de la croisée 093](../../References/par-zone/abbaye/interieur/transept-croisee/commons/abbatiale-interieur_093.jpg) montre le quadrillage du verre dans le disque au-dessus des deux baies romanes. Dans le rendu `Oculus`, une bande grise masquait une grande partie du disque. Les rayons de la caméra identifient le matériau « Chaux • rejointoiement • revers » de l’objet « Bras sud • baies en plein cintre et oculus ». Au pixel (272, 130), le premier contact se faisait avec la face 42168 du fichier contrôlé.

## Correction locale

L’oculus du [générateur du transept](../../Historique/Abbatiale/scripts/nef.py) a pour rayon 1,189 m et pour centre local x = 0, z = 13,522 m. Le lit inférieur d’un bloc de chaux transversal descendait à des hauteurs comprises entre 12,96 et 13,45 m, au milieu de cette ouverture. La reprise des surfaces du scan et le réglage des verrières laissaient ce bloc en place.

[oculus.py](oculus.py) s’applique après [verrieres.py](verrieres.py). Il retrouve ce bloc par sa forme, ses coordonnées et son matériau, indépendamment des numéros des faces. Il en conserve les parties latérales au-delà de x = ±1,28 m et referme ces deux volumes dans l’épaisseur des claveaux existants. La marge vis-à-vis du disque atteint 9,1 cm par côté. Les six faces de chaux du bloc deviennent quatorze faces, soit huit faces supplémentaires. La position des sommets des pierres, des plombs et du verre reste identique.

## Vérifications

- Le test perpendiculaire au parement couvre le disque jusqu’à 1 cm du bord, sur une grille de 2 cm. Sur 10 909 rayons arrêtés juste avant les plombs, 6 926 étaient interceptés avant correction et aucun après.
- Le test en perspective utilise la caméra `Photo • Oculus`, sa focale de 29 mm et le cadre de 544 × 363 pixels. Il retient les centres de pixels dont les rayons passent dans le cercle de l’ouverture côté église et dans celui du vitrage en retrait. Les premiers contacts ci-dessous sont calculés sur le maillage du bras sud extrait de la scène.
- Les deux parties conservées du bloc sont fermées. Blender valide le maillage sans réparation. Une deuxième application ne le modifie plus.

| Premier contact sur les 2 380 rayons de caméra | Avant | Après |
|---|---:|---:|
| Chaux | 1 914 | 0 |
| Verre | 431 | 2 076 |
| Fers et plombs | 25 | 290 |
| Granit de rive | 10 | 14 |

La largeur apparente de l’embrasure varie avec le point de vue. Les quelques rayons de rive qui touchent les pierres reflètent la découpe polygonale des claveaux. La vérification porte sur le dégagement géométrique depuis l’intérieur.
