"""Caler quatre pains sur les tablettes et le bouquet de baguettes dans sa panière."""
import bpy
from echelle import points, surface, ecart


def appliquer():
    scene = bpy.context.scene
    produits = ['Levain.008','Levain.009','Campagne.001','Campagne.002']
    pains = [scene.objects['Fournil • '+n] for n in produits]
    baguettes = [o for o in scene.objects if o.name.startswith('Fournil • Baguette') and o.type=='MESH']
    assert len(baguettes)==12
    supports = [surface(o) for o in scene.objects if o.name.startswith((
        'Fournil • Comptoirs,','Fournil • Four à bois','Fournil • Panière','Fournil • Corbeille'))]

    def jeu(o):
        v = points(o)
        bas = v[v[:,2] < v[:,2].min() + .04]
        return min(ecart(p, supports) for p in bas)

    resultats = []
    for lot in [[o] for o in pains]+[baguettes]:
        avant = min(jeu(o) for o in lot)
        assert .007 < avant < .021, (lot[0].name, avant)
        for o in lot:
            m = o.matrix_world.copy()
            m.translation.z -= avant
            o.matrix_world = m
        bpy.context.view_layer.update()
        apres = min(jeu(o) for o in lot)
        assert abs(apres)<.0001
        resultats.append(dict(noms=[o.name for o in lot],jeu_initial_m=avant,jeu_final_m=apres))
    return dict(lots=resultats)
