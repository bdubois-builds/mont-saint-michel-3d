"""Palier du Grand Degré. Assises pleines d'après les photos 1189 et 1190.
Cotes interprétées. Repères des deux bancs en place conservés dans le fichier.
"""
from pathlib import Path

import bpy
import numpy as np
from mathutils import Vector
from taille import Taille
import passage

BANCS = ['banc-granit • abbaye 00', 'banc-granit • abbaye 01']
NOM = 'Palier • assises de granit'
LIMITES = np.array([[55., 56., 37.], [60., 62., 39.35]])


def appliquer(scripts=None):
    s = bpy.context.scene
    assert NOM not in bpy.data.objects
    g = Taille()
    orig = [s.objects[n] for n in BANCS]
    sols = [s.objects[n] for n in ('Versants et grève du Mont', passage.SOL)]
    arbre, _ = passage.construire(sols, LIMITES)
    mesures = []
    for i, banc in enumerate(orig):
        mat = banc.matrix_world.copy()
        assert banc.instance_collection.name == 'Gabarit • banc-granit'
        assert (mat.translation - Vector(((56.832,58.093,38.351), (56.663,59.915,38.499))[i])).length < .01

        def point(x, y, z):
            p = mat @ Vector((x, y, 0))
            p.z = z
            return p

        def bloc(a, b, avant, arriere, fond, haut, indice, taille):
            def lit(z, retrait):
                x, X = a + retrait, b - retrait
                y, Y = avant + retrait, arriere - retrait
                c = taille * 1.35
                return [point(u, v, z) for u, v in (
                    (x+c,y),(X-c,y),(X,y+c),(X,Y-c),(X-c,Y),(x+c,Y),(x,Y-c),(x,y+c))]
            g.bloc([lit(fond,taille*.5), lit(fond+taille,0),
                    lit(haut-taille,0), lit(haut,taille)], indice)

        # Le niveau remonte au droit de la reprise du pavage du deuxième banc.
        limites = (-.79, .79) if not i else (-.699, .252)
        hauteurs = (38.584, 38.585) if not i else (38.604, 38.752)
        for j, z in enumerate(hauteurs):
            joint = -.185 if i else 0.
            a,b = (limites[0],joint-.006) if not j else (joint+.003,limites[1])
            hauteur, assise = [], []
            for x in np.linspace(a+.035,b-.035,17):
                for y in (-.44,-.38,-.2,-.068):
                    h = arbre.ray_cast(point(x,y,39.28), (0,0,-1), 2.)[0].z
                    if y == -.44:
                        hauteur.append(z-h)
                    else:
                        assise.append(h)
            bas = min(assise)-.105
            # Joint noyé, deux lits de pierre, dalle de couverture débordante.
            bloc(a+.04,b-.04,-.365,-.065,bas,z-.112,0,.004)
            bloc(a+.028,b-.028,-.388,-.044,bas+.008,z-.303,1+j,.007)
            m = a + (.52 if i == j else .45)*(b-a)
            bloc(a+.025,m-.004,-.391,-.042,z-.295,z-.115,2+i,.006)
            bloc(m+.004,b-.025,-.393,-.043,z-.295,z-.115,1+i,.006)
            bloc(a,b,-.431,-.018,z-.112,z,4,.011)
            mesures.append(dict(banc=i, dalle=j, niveau_m=z, hauteur_en_facade_m=[min(hauteur),max(hauteur)],
                                enfoncement_min_m=min(assise)-bas-.008))
    mats = [bpy.data.materials['Montée • '+n] for n in ('Ragréage','Gris','Bleuté','Clair','Couvertine')]
    objet = g.enregistrer(orig[0].users_collection[0], NOM, mats)
    bpy.context.view_layer.update()
    nav, pas = passage.grille_bourg(Path(scripts) if scripts else Path(bpy.data.filepath).parent/'scripts', LIMITES)
    volumes, plages = passage.construire([objet], LIMITES)
    grille = passage.grille(volumes, nav, pas, plages)
    assert grille['obstacles']==0, grille
    for b in orig:
        b.hide_render = b.hide_viewport = True
    return dict(objets=[NOM], instances_masquees=BANCS, dalles=mesures, grille=grille)
