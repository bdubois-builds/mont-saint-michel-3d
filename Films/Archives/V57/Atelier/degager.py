"""Garder la géométrie d’origine et le graphe des campagnes précédentes."""
import bpy,numpy as np
from repere import local,monde
MASQUE='V57 • Dégagement des ouvrages'
def array(r,k,n=1,dtype='i'):
    a=np.empty(len(r)*n,dtype);r.foreach_get(k,a)
    return a if n==1 else a.reshape(-1,n)
def pts(o,faces=True):
    t=np.array(o.matrix_world)
    p=array(o.data.polygons if faces else o.data.vertices,'center' if faces else 'co',3,'f')
    return p@t[:3,:3].T+t[:3,3]

def ilots(v,t):
    # Certaines pierres de V47 ont un jeu de sommets distinct pour chaque face.
    # Les souder par position uniquement pour sélectionner la pièce entière.
    _,c=np.unique(v,axis=0,return_inverse=True)
    c=c.ravel()
    a,b=c[t[:,:2]].T
    d=c[t[:,2]]
    n=c.max()+1;u=np.arange(n)
    i=np.r_[a,b];j=np.r_[b,d]
    while True:
        h=u.copy()
        np.minimum.at(u,i,h[j]);np.minimum.at(u,j,h[i]);u=u[u]
        if np.array_equal(u,h):break
    q,g=np.unique(u[c],return_inverse=True)
    g=g.ravel()
    A=np.full((len(q),3),np.inf);B=-A
    np.minimum.at(A,g,v);np.maximum.at(B,g,v)
    return A,B,g

def liberer(o,selection):
    """Attribut de face réversible, conservé dans les branches du graphe existant."""
    # Certains éléments anciens peuvent être liés à la bibliothèque commune.
    # Une copie locale conserve leurs faces originales et autorise l'attribut local.
    if o.data.library:
        o['V57 • origine']=o.data.name
        o.data=o.data.copy()
    m=o.data
    assert m.users==1 and not o.library and not m.library and MASQUE not in m.attributes
    a=m.attributes.new(MASQUE,'BOOLEAN','FACE')
    a.data.foreach_set('value',np.ascontiguousarray(selection,dtype=bool));m.update()
    arbre=bpy.data.node_groups.get(MASQUE)
    if arbre is None:
        arbre=bpy.data.node_groups.new(MASQUE,'GeometryNodeTree')
        for nom,sens in [('Entrée','INPUT'),('Parement conservé','OUTPUT')]:
            arbre.interface.new_socket(name=nom,in_out=sens,socket_type='NodeSocketGeometry')
        entree=arbre.nodes.new('NodeGroupInput');entree.location=(-530,70)
        sortie=arbre.nodes.new('NodeGroupOutput');sortie.location=(170,70)
        nom=arbre.nodes.new('GeometryNodeInputNamedAttribute');nom.location=(-510,-80)
        nom.data_type='BOOLEAN';nom.inputs['Name'].default_value=MASQUE
        retire=arbre.nodes.new('GeometryNodeDeleteGeometry');retire.location=(-155,60);retire.domain='FACE'
        l=arbre.links.new;l(entree.outputs[0],retire.inputs['Geometry']);l(nom.outputs[0],retire.inputs['Selection']);l(retire.outputs[0],sortie.inputs[0])
    o.modifiers.new(MASQUE,'NODES').node_group=arbre
    o.modifiers.move(len(o.modifiers)-1,0)
