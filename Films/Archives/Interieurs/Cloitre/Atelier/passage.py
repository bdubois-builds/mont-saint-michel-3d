"""Parement dans le percement ouest du réfectoire. Le repère HT reste en mètres."""
from tailleur import Pierres, pas, progression, uni, cos, sin
from math import acos
from matieres import roche
import bpy

def ajouter(master,visite,rep):
    galerie=bpy.data.collections.new('CL • Quatre galeries et préau')
    visite.collection.children.link(galerie)
    complet=next(c for c in master.collection.children_recursive if 'Merveille • cloître détaillé' in c.name)
    # Seule la moitié des galeries figurait en fond dans la visite 26.
    # Éviter de dupliquer les objets et les éclairages des scènes de travail.
    deja=set(visite.objects)
    for ob in complet.all_objects:
        if ob.type=='MESH' and ob not in deja and not ob.hide_render:
            galerie.objects.link(ob)
    print('Galeries',len(galerie.objects),'objets complémentaires')
    assert any(o.name.startswith('Écoinçon •') for o in galerie.objects)
    coll=bpy.data.collections.new('CL • Passage de plain-pied')
    mats={k:roche(n,c,k) for k,n,c in [
        ('granit','Granodiorite • piédroits',(.335,.316,.290)),
        ('arc','Claveaux du passage',(.39,.365,.332)),
        ('pave','Granit adouci par le passage',(.285,.269,.256))]}
    jamb=Pierres('Assises des piédroits')
    arc=Pierres('Intrados du passage')
    pav=Pierres('Dalles du seuil')
    # L’axe réel est décalé d’un centimètre par rapport à celui du vaisseau.
    C=3.49;S=10.834;L=.780;H=.950;R=(L*L+H*H)/(2*L)
    for signe in (-1,1):
        def profil(a,d):
            # Section de l’arc à deux centres, même tracé que le gros œuvre.
            th=a*acos((R-L)/(R+d))
            return C+signe*(L-R+(R+d)*cos(th)),S+(R+d)*sin(th)
        bas=9.003
        for i in range(6):
            haut=9+(S-9)*(i+1)/6
            xs=pas(14.361,16.617,.42 if i%2 else .50,.185)
            for x,b in zip(xs,xs[1:]):
                # Joint retraité sur 9 à 14 mm, entièrement dans le tableau.
                d=L-uni(.009,.014)
                l=sorted([C+signe*d,C+signe*(L+.027)])
                jamb.bloc(x+.0026,b-.0026,*l,bas,haut-.0021,'granit')
            bas=haut+.0021
        xs=progression(14.361,16.617,5)
        for i,(xa,xb) in enumerate(zip(xs,xs[1:])):
            # Décalage des joints dans l’épaisseur et de part et d’autre de la clef.
            for a,b in zip(*[progression(0,1,5+(i%2))[j:] for j in (0,1)]):
                d=-uni(.010,.014)
                arc.prisme([[(x,*profil(t,u)) for x,u in ((xa+.0026,d),(xb-.0026,d),
                           (xb-.0026,.035),(xa+.0026,.035))]
                           for t in progression(a+.0018,b-.0018,7)],'arc')
    # Les dalles s’arrêtent au départ des terres cuites. Le passage reste de niveau.
    xs=[14.565,15.023,15.61,16.187,16.69]
    for j,(xa,xb) in enumerate(zip(xs,xs[1:])):
        ys=[2.708,3.49,4.272] if j%2 else [2.708,3.157,3.884,4.272]
        for a,b in zip(ys,ys[1:]):
            pav.bloc(xa+.0025,xb-.0025,a+.0025,b-.0025,8.960,9.005+uni(-.0007,.0007),'pave')
    for obj,be in [(jamb,.0027),(arc,.0023),(pav,.0038)]:
        o=obj.finir(coll,mats,rep,be)
        print(o.name,obj.nb,len(o.data.polygons))
    for sc in (master,visite):
        sc.collection.children.link(coll)
        sc['CL • V05–06']='Niveau HT +9 m. Joints et parement de l’intrados interprétés. Profil de la baie conservé.'

