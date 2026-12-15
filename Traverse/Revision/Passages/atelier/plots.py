"""Deux éperons de rive des culées sud, sous les pinacles E01 et E02."""
from math import radians

import bpy
import numpy as np
from mathutils import Vector as V
from taille import Taille, Z, vect, eventail


# Axes du relevé, azimut des faces, décalages en plan du nez sur la pile.
AXES = [(13.94874,-10.16266,-73.10,.127), (17.81389,-8.99857,-72.90,.129)]


def bout(g, x, y, angle, dec):
    a = radians(angle)
    u = vect(a)
    v = Z.cross(u)
    p = V((x,y,0.))+v*dec
    # Dé à ressauts. Le retour latéral et le dernier lit sont pris dans la
    # maçonnerie du contrefort. Garder en place le retour sous la terrasse.
    def lit(profil):
        g.bloc([[p+u*d+v*l+Z*z for d,l in [
            (ar,-t+.016), (ar+.016,-t), (av-.024,-t), (av,-t+.022),
            (av,t-.022), (av-.024,t), (ar+.016,t), (ar,t-.016)]]
            for z,ar,av,t in profil])
    lit([(90.373,.36,1.991,.612), (90.704,.36,1.983,.608),
         (90.757,.36,1.935,.588), (91.857,.401,1.929,.588),
         (91.931,.401,1.951,.611), (92.034,.401,1.951,.611),
         (92.098,.40,1.922,.584), (92.916,.40,1.921,.583),
         (93.677,.41,1.906,.556), (93.728,.41,1.971,.618),
         (93.834,.41,1.971,.616), (93.951,.41,1.909,.563),
         (94.302,.41,1.894,.559), (94.403,.412,1.862,.54),
         (94.666,.413,1.575,.469)])
    # Les deux vues sud et les coupes montrent une console de plan brisé,
    # couronnée par une courte aiguille à section carrée.
    lit([(90.361,1.591,2.238,.394), (91.895,1.592,2.205,.384),
         (91.951,1.59,2.245,.407), (92.037,1.59,2.245,.407),
         (92.213,1.591,2.203,.373), (92.694,1.578,2.163,.296),
         (93.356,1.592,2.108,.241), (94.135,1.599,2.025,.157),
         (94.688,1.431,1.917,.093)])
    q = p+u*2.124
    g.fût(q,a,[(90.346,.488), (91.821,.461), (91.927,.493),
               (92.048,.492), (92.186,.443), (92.527,.421),
               (92.704,.359), (93.15,.279), (93.87,.158),
               (94.622,.058)],4,0,.056)
    g.fleuron(q,a,94.87,.314)
    for j,d in enumerate(eventail(a)):
        if j == 2:
            continue
        g.flanc(q,d,92.062,.274,.888,.274)
        for z,r in ((92.447,.402),(92.985,.279),(93.481,.208),(94.081,.105)):
            g.feuille(q+d*r+Z*z,d,.118)
    for signe in (-1,1):
        b = p+u*1.88+v*(signe*.534)
        g.fût(b,a,[(90.61,.081),(91.852,.073),(91.921,.098),(92.053,.098),
                  (92.107,.064),(93.648,.066),(93.764,.096)],6,2,0)


def masquer(ob):
    # Exclure exclusivement les sommets au-dessus du pavage, sans retirer les
    # faces qui franchissent le nu de la terrasse. Lier le retrait au groupe
    # de nœuds de l'Abbatiale permet de retrouver la portion originale.
    m = ob.data
    n = len(m.polygons)
    a = np.empty(n, dtype=bool)
    centres = np.empty((n, 3), dtype='f')
    m.polygons.foreach_get('center', centres.ravel())
    m.attributes['Chœur'].data.foreach_get('value', a)
    z = centres[:, 2]
    retraits = []
    for x,y,az,_ in AXES:
        u = vect(radians(az))
        w = Z.cross(u)
        d,t = ((centres[:,:2]-[x,y]) @ np.array([u[:2],w[:2]]).T).T
        retrait = ~a & (d > .62) & (d < 2.68) & (abs(t) < .756) & (z > 90.58) & (z < 92.50)
        for i in np.flatnonzero(retrait):
            if min(m.vertices[k].co.z for k in m.polygons[int(i)].vertices) < 90.485:
                retrait[i] = False
        retraits.append(retrait)
    masque = retraits[0] | retraits[1]
    m.attributes.new("Culées • éperons de rive", 'BOOLEAN', 'FACE').data.foreach_set('value',masque)
    m.attributes['Chœur'].data.foreach_set('value',a | masque)
    m.update()
    return [int(r.sum()) for r in retraits]


def appliquer():
    s = bpy.context.scene
    bilan = []
    retraits = masquer(s.objects["Abbatiale"])
    for j,axe in enumerate(AXES,1):
        ident = f'E{j:02}'
        nom = 'Chevet • éperon de rive '+ident
        if s.objects.get(nom):
            raise ValueError(nom)
        base = s.objects[f'Arcs-boutants • {j:02}']
        materiaux = [slot.material for slot in s.objects['Pinacle • '+ident].material_slots]
        assert len(materiaux) == 4
        g = Taille()
        bout(g,*axe)
        o = g.enregistrer(base.users_collection[0],nom,materiaux)
        o['Source'] = 'Drones-Center 2022. Rives au sud. Petite taille interprétée.'
        bilan.append(dict(objet=nom,siege=base.name,volumes=len(g.debuts),faces=len(g.f),crochets=g.crochets,masque=retraits[j-1]))
    bpy.context.view_layer.update()
    return bilan
