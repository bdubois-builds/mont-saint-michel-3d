from lucarnes import combles
from nef import *
from combles import couvrir
from epaulement import flanc,tympan
from matieres import atlas_mat
from repere import local,monde
from atlas import array
import json,bpy
COL='V53 • Nef et croisillon nord'
MASQUE='V53 • Réservation du croisillon nord'
def liberer(o,selection):
    """Attribut de face réversible, conservé dans les branches du graphe existant."""
    # Les arcatures du transept sont liées à la bibliothèque commune.
    # Une copie locale conserve leurs faces originales et autorise l'attribut local.
    if o.data.library:
        o['V53 • origine']=o.data.name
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
    if 'V53 • origine' in o:o.modifiers.move(len(o.modifiers)-1,0)
def selection(o):
    m=o.data;mat=np.array(o.matrix_world)
    if o.name=='Abbatiale':
        x,y,z=local(array(m.polygons,'center',3,'f')@mat[:3,:3].T+mat[:3,3]).T
        nef=(x>-28.41)&(x<-6.16)&(y>3.84)&(y<6.53)&(z>91.035)&(z<96.611)
        rampant=(x>-28.46)&(x<-6.54)&(y>5.1)&(y<9.25+.04*(x+11.))&(z>88.779)&(z<91.73)
        retour=(x>-7.87)&(x<-5.862)&(y>5.049)&(y<9.56)&(z>88.864)&(z<98.941)
        galerie=(x>-8.696)&(x<-5.515)&(y>9.113)&(y<17.717)&(z>84.35)&(z<93.472)
        return nef|rampant|retour|galerie
    # La paroi de fond est constituée d'un noyau et des pierres de doublage.
    # Sélection par élément entier. Conserver planchers, retours et arcatures.
    sommets=local(array(m.vertices,'co',3,'f')@mat[:3,:3].T+mat[:3,3])
    a=np.sort(array(m.edges,'vertices',2),axis=1)
    # Les sommets provenant de la bibliothèque ne sont pas rangés par bloc.
    ids=np.arange(len(sommets))
    while True:
        h=ids.copy()
        np.minimum.at(h,a[:,0],ids[a[:,1]])
        np.minimum.at(h,a[:,1],ids[a[:,0]])
        if np.array_equal(h,ids):break
        ids=h[h]
    _,id=np.unique(ids,return_inverse=True)
    bas=np.full((id.max()+1,3),999.);haut=-bas.copy()
    np.minimum.at(bas,id,sommets);np.maximum.at(haut,id,sommets)
    retenir=(haut[:,0]<-6.462)&(bas[:,2]>87.35)&(haut[:,2]<91.49)
    assert 100<retenir.sum()<480,(retenir.sum(),len(bas))
    return retenir[id[array(m.loops,'vertex_index')[array(m.polygons,'loop_start')]]]
NOMS=21
MODIF=['Abbatiale','Arcatures du transept • ouest']
def construire(s):
    assert not bpy.data.collections.get(COL)
    R.seed(530234)
    lots={}
    def lot(n,orientation='ouest'):
        lots[n]=Lot(orientation);return lots[n]
    def nord(n):return lot(n,'nord')
    def toit(n):return lot(n,'toit')
    haut(nord('Parement de la nef'),nord('Claveaux et appuis'),nord('Contreforts de la nef'),nord('Résille et barlotières'))
    retombee(nord('Corniche et raccord'),nord('Modillons de la nef'))
    flanc(lot('Mur de la coursière'),lot('Cintre et tableaux'),lot('Verrière de la coursière'),lot('Culées et glacis'),lot('Retour sur le collatéral'),lot('Corbeaux et larmiers'))
    couvrir(toit('Pureau du bras nord'),toit('Pureau de la croisée'),toit('Pureau du bas-côté'),toit('Plombs et faîtages'))
    tympan(nord("Pignon intermédiaire"),nord("Rampants et noquets"))
    combles(toit("Jouées et volets"),toit("Croupes des cinq lucarnes"),toit("Arêtiers, bavettes et chatières"))
    mats=atlas_mat()
    col=bpy.data.collections.new(COL);s.collection.children.link(col)
    items=[t.shader(col,f'V53 • {i:02d} · {k}',mats)for i,(k,t)in enumerate(lots.items(),1)]
    travaux={}
    for n in MODIF:
        o=s.objects[n];sel=selection(o)
        assert sel.any();liberer(o,sel)
        travaux[n]=int(sel.sum())
    print('Reprises',travaux,'pièces',sum(i[3]for i in items))
    from solides import controle
    for o in col.objects:controle(o,o.data)
    return items,travaux
