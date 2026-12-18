"""Maquette seule ou variante V39 réversible."""
from pierre import *
from plantations import plantations
from raccords import poser_murs, talus
from clos import construire

def fabriquer():
    rng=random.Random(4815)
    col=bpy.data.collections.new(COL)
    mats=palette()
    bilan={'moellons':mur(col,mats,rng),'bancs':assises(col,mats),'pre_m2':sols(col,mats,rng)}
    bilan.update(plantations(col,mats))
    bilan['raccords']=poser_murs(col,mats)
    bilan['clos']=construire(col,mats)
    talus(col,mats)
    return col,bilan

def appliquer(s):
    if s.collection.children.get(COL):
        afficher(s,True)
        return {'existant':True}
    col,bilan=fabriquer()
    bilan.update(preparation(s))
    s.collection.children.link(col)
    bpy.context.view_layer.update()
    return bilan
