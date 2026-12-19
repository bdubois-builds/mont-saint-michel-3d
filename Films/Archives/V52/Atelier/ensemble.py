"""Insertion de la restitution dans la scène V51. La bibliothèque reste inchangée."""
from comble import *
from matieres import atlas
from repere import T
import json
COL='V52 • De la corniche à l’archange'
MASQUE='V52 • Dégagement de la flèche'
ANCIEN=(-.315,.266)
DECALAGE=T@np.array([AXE[0]-ANCIEN[0],AXE[1]-ANCIEN[1],0.])
COMBLE=['Support et solin du coyau','Pureau des quatre versants','Ardoises du tambour','Arêtiers et anneaux','Quatre lucarnes trilobées']
from galerie import galerie
GALERIE=['Poinçon, liens et enrayure','Corniche et consoles','Garde-corps ajouré','Arcatures de la lanterne','Chapiteaux et cabochons','Tore et bandeaux']
from degorgeoirs import gargouilles
from aiguille import pyramide
GARGO=['Huit dégorgeoirs du balcon','Seize gargouilles hautes']
HAUT=['Fût et hampe','Tables de la pyramide','Nervures et crochets','Agrafes et plis','Montants des clochetons','Épis à crochets dorés','Arcs et étrésillons','Rinceaux du couronnement']
LOTS=[(COMBLE,couverture),(GALERIE,galerie),(GARGO,gargouilles),(HAUT,pyramide)]
NOMS=sum(len(n)for n,_ in LOTS)
def degager(o):
    import bpy
    assert o.library is None and MASQUE not in o.modifiers
    arbre=bpy.data.node_groups.new(MASQUE,'GeometryNodeTree')
    for nom,sens in [('Ancien état','INPUT'),('Tour conservée','OUTPUT')]:
        arbre.interface.new_socket(name=nom,in_out=sens,socket_type='NodeSocketGeometry')
    entree=arbre.nodes.new('NodeGroupInput');entree.location=(-530,170)
    sortie=arbre.nodes.new('NodeGroupOutput');sortie.location=(414,170)
    pos=arbre.nodes.new('GeometryNodeInputPosition');pos.location=(-642,-67)
    xyz=arbre.nodes.new('ShaderNodeSeparateXYZ');xyz.location=(-431,-67)
    cmp=arbre.nodes.new('ShaderNodeMath');cmp.location=(-181,-66);cmp.operation='GREATER_THAN'
    cmp.inputs[1].default_value=114.929
    retire=arbre.nodes.new('GeometryNodeDeleteGeometry');retire.location=(155,150);retire.domain='FACE'
    l=arbre.links.new;l(entree.outputs[0],retire.inputs['Geometry']);l(pos.outputs[0],xyz.inputs[0])
    l(xyz.outputs[2],cmp.inputs[0]);l(cmp.outputs[0],retire.inputs['Selection']);l(retire.outputs[0],sortie.inputs[0])
    o.modifiers.new(MASQUE,'NODES').node_group=arbre
def construire(s):
    import bpy
    R.seed(520721)
    assert COL not in bpy.data.collections
    col=bpy.data.collections.new(COL);s.collection.children.link(col)
    ancien=s.objects['Flèche et clocher'];statue=s.objects['Archange']
    assert np.allclose(np.asarray(ancien.matrix_world),np.eye(4))
    assert np.allclose(np.asarray(statue.matrix_world),np.eye(4)) and not statue.animation_data
    degager(ancien)
    statue['V52 • position initiale']=list(statue.location)
    statue.delta_location=tuple(DECALAGE)
    mats=atlas();res=[]
    for noms,creer in LOTS:
        pieces=[Lot()for titre in noms]
        creer(*pieces)
        for titre,lot in zip(noms,pieces):
            res.append(lot.shader(col,'V52 • '+titre,mats));print(res[-1],flush=True)
    bpy.context.view_layer.update()
    return res,{'archange_translation_monde':DECALAGE.tolist(),'seuil_m':114.929,'axe_local':AXE}

