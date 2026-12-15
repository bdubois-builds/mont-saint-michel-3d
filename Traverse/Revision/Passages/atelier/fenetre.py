"""Maison 088. Habillage de la face sur la Grande Rue, en aval de l’enseigne.
Le cliché Panoramax t117f montre les essentes du pignon. Même principe sur
la face en retour, avec les deux baies du relevé de Rue/zones/haut.
"""
import random
import bpy
from mathutils import Vector
from murets import reserver
from taille import Taille, Z

BAIES='Baies   ·   Maison.044'
RUE='Essentage   ·   088 • essentage sur rue'


def nuances(source):
    """Gris bruns, variations limitées à cet étage. Conserver le relief hérité."""
    teintes=[]
    for i,t in enumerate((.72,.88,1.,1.12,1.24)):
        m=source.copy()
        m.name='Maison 088 • essente patinée %02d'%(i+1)
        couleur=(.135*t,.120*t,.105*t,1.)
        m.diffuse_color=couleur
        noeuds=m.node_tree.nodes
        finition=noeuds['Mix (Legacy).001']
        finition.inputs[0].default_value=.63
        finition.inputs[2].default_value=couleur
        teintes.append(m)
    return teintes


def appliquer():
    """Réserver les trois ensembles de l'ancien étage. Ne pas couper le support de l'enseigne."""
    ancien=bpy.data.objects[BAIES]
    mur=bpy.data.objects[RUE]
    assert len(mur.data.vertices)==424 and len(ancien.data.polygons)==12689
    def centre(a):
        return sum((mur.data.vertices[j].co for j in range(a,a+8)),Vector())/8
    origine=centre(288)
    delta=centre(368)-origine
    distance=delta.length
    assert 4.60<distance<4.62
    axe=delta.normalized()
    normal=Z.cross(axe)
    assert normal.x<-.96
    faces=[f for a in (4070,5060,6050) for f in range(a,a+698)]
    choix=set(faces)
    touches=set()
    voisins=set()
    for f in ancien.data.polygons:
        (touches if f.index in choix else voisins).update(f.vertices)
    assert len(touches)==3*2384 and not touches.intersection(voisins)
    # Les trois rangées incluent bacs, ferrures de bacs, feuillage et pétales.
    def local(v):
        v=v.co-origine
        return (v.dot(axe),v.dot(normal),v.z)
    intrusions=[]
    for v in ancien.data.vertices:
        x,y,z=local(v)
        if v.index in touches:
            assert -1.10<x<5.55 and -.36<y<.09 and -.57<z<.20
            if y>-.0225:
                intrusions.append(y+.0225)
        elif -1.75<x<5.90 and -.9<z<2.2:
            assert y<-.022
    assert .10<max(intrusions)<.12
    n=reserver(ancien,faces)
    # Les 18 bandes de huit mètres du premier essentage sont remplacées par
    # des éléments distincts. Les modificateurs conservent les pièces d'origine.
    bandes=list(range(11*6,29*6))
    assert all(mur.data.polygons[i].material_index==0 for i in bandes)
    nb=reserver(mur,bandes)
    g=Taille()
    rng=random.Random(88117)
    def point(x,y,z):
        return origine+axe*x+normal*y+Z*z
    # Les hauteurs des trois zones se calent sur les traverses existantes.
    gauche,droite=-1.819,6.430
    appuis=[(gauche,-.562),(.562,distance-.562),(distance+.562,droite)]
    rangs=0
    for zbas,zhaut,nr,segments in [
            (-.92,-.05,7,[(gauche,droite)]),
            (-.05,1.27,11,appuis),
            (1.27,2.202,8,[(gauche,droite)])]:
        for i in range(nr):
            bas=zbas+i*(zhaut-zbas)/nr
            haut=zbas+(i+1)*(zhaut-zbas)/nr
            for a,b in segments:
                largeur=.148
                xs=[a]
                while xs[-1]<b-.214:
                    xs.append(xs[-1]+(.075 if len(xs)==1 and rangs%2 else largeur)+rng.uniform(-.017,.017))
                xs.append(b)
                for x,y in zip(xs[:-1],xs[1:]):
                    x+=.0014
                    y-=.0014
                    pied=bas+rng.uniform(.0007,.0032)
                    tete=haut-.0004
                    saillie=rng.uniform(-.002,.005)
                    def tranche(z,d):
                        return [point(x,-.024,z),point(y,-.024,z),point(y,d,z),point(x,d,z)]
                    g.bloc([tranche(pied,saillie),tranche(tete,-.013)],rng.choice((0,1,1,2,2,2,3,3,4)))
            rangs+=1
    nom='Montée • maison 088, essentes sur la Grande Rue'
    ob=g.enregistrer(mur.users_collection[0],nom,nuances(mur.data.materials[0]))
    del ob['Pierres'],ob['Crochets et pétales']
    ob['Rangs']=rangs
    ob['Essentes']=len(g.debuts)
    ob.data.uv_layers.active.name='Essentes • un mètre'
    infos=dict(volumes=len(g.debuts),faces=len(g.f),rangs=rangs)
    return dict(objets={ob.name:infos},bacs_masques=3,faces_bacs=n,faces_bandes=nb,
                depassement_initial_m=round(max(intrusions),5),sommets_en_saillie=len(intrusions))
