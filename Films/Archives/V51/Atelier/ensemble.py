from facadesud import *
from oratoire import oratoire
from retour import bras,pignon
NOMS=22
MODIF=['Abbatiale','Tribunes et bâtiments monastiques','Murs nord • chapelles, transept et escalier','Cour de l’église • contreforts et oratoire']
from matieres import atlas_mat
from repere import local,monde
from atlas import array
import json,bpy
COL='V51 • Le versant sud de la nef'
MASQUE='V51 • Dégagement du parement sud'
def liberer(o,selection):
    """Attribut de face réversible, conservé dans les branches du graphe existant."""
    # Les deux maillages du Grand Degré sont liés à la bibliothèque commune.
    # Une copie locale conserve leurs faces originales et autorise l'attribut local.
    if o.data.library:
        o['V51 • origine']=o.data.name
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
    if 'V51 • origine' in o:o.modifiers.move(len(o.modifiers)-1,0)
def emprise(o):
    m=o.data;mat=np.array(o.matrix_world)
    centres=local(array(m.polygons,'center',3,'f')@mat[:3,:3].T+mat[:3,3])
    x,y,z=centres.T
    d=-y+.0415*(x+14.)
    # Combles et fenêtres au-dessus du collatéral. Limiter le retrait aux polygones photographiques.
    haut=(x>-28.64)&(x<-6.03)&(d>4.96)&(d<7.02)&(z>90.99)&(z<96.63)
    rampant=(x>-28.64)&(x<-6.42)&(d>6.1)&(d<10.315)&(z>88.85)&(z<92.24)
    bas=(x>-12.413)&(x<-6.69)&(-y>10.052)&(-y<12.46)&(z>80.23)&(z<88.57)
    inf=(x>-41.711)&(x<-29.058)&(-y>15.36-.0151*(x+35.4))&(-y<19.575)&(z>84.94)&(z<89.97)
    souche=(x>-29.22)&(x<-28.28)&(-y>14.685)&(-y<16.24)&(z>88.71)&(z<90.92)
    mur=(x>-41.605)&(x<-31.67)&(-y>18.566)&(-y<19.89)&(z>76.28)&(z<84.982)
    if o.name.startswith('Murs nord'):
        # Les deux pans se rejoignent au sommet du Grand Degré.
        mat=array(m.polygons,'material_index')
        return (x>-15.25)&(x<-7.824)&(-y>15.53)&(-y<20.423)&((z>78.732)|(((mat==4)|(mat==6)|(mat==12))&(z>77.47)))
    if o.name.startswith('Cour de'):
        return (x>-14.302)&(x<-10.443)&(-y>19.83)&(-y<20.421)&(z>78.668)
    oriel=(x>-14.95)&(x<-7.815)&(-y>14.996)&(-y<20.359)&(z>78.941)&(z<84.45)
    retour=(x>-8.69)&(x<-6.645)&(-y>11.94)&(-y<16.18)&(z>79.407)&(z<84.48)
    transept=(x>-6.88)&(x<-5.25)&(-y>13.541)&(-y<20.193)&(z>83.37)&(z<96.059)
    angle=(x>-6.881)&(x<-4.256)&(-y>19.28)&(-y<22.36)&(z>84.971)&(z<92.272)
    console=(x>-5.36)&(x<-3.344)&(-y>20.782)&(-y<22.295)&(z>83.52)&(z<86.124)
    return console|angle|haut|rampant|bas|inf|souche|mur|oriel|retour|transept
def retour_gaultier(s):
    """Dégager la baie du bas-côté, en conservant le départ du mur côté oratoire."""
    o=s.objects['Saut-Gaultier • grands emmarchements et balustrades']
    assert o.library is None and o.data.shape_keys is None
    if o.data.library:o.data=o.data.copy()
    m=o.data;assert m.users==1
    M=np.array(o.matrix_world)
    v=array(m.vertices,'co',3,'f')
    q=local(v@M[:3,:3].T+M[:3,3])
    x,y,z=q.T;d=-y
    ok=(x>-15.399)&(x<-14.536)&(z>79.675)&(d>9.945)&(d<15.604)
    dx=.759*np.clip((15.604-d[ok])/(15.604-10.346),0,1)
    assert 300<sum(ok)<3000
    q[ok,0]-=dx
    key='V51 • Raccord du Saut-Gaultier'
    o.shape_key_add(name='Origine')
    k=o.shape_key_add(name=key)
    v[ok]=(monde(q[ok])-M[:3,3])@np.linalg.inv(M[:3,:3]).T
    k.data.foreach_set('co',np.ascontiguousarray(v,'f').ravel())
    k.value=1.;m.update()
    return dict(sommets=int(ok.sum()),decalage_en_tete_m=float(dx.max()),limite_m=15.604)

def construire(s):
    assert not bpy.data.collections.get(COL)
    R.seed(511023)
    lots={}
    def lot(k):lots[k]=Lot();return lots[k]
    haut(lot('Assises de la nef'),lot('Jambages, arcs et appuis'),lot('Contreforts du clair-étage'),lot('Cames et fers'))
    toitures(lot('Ardoises de la nef'),lot('Ardoises du collatéral'),lot('Solin et couvre-joints'))
    collateral(lot('Appareil du collatéral'),lot('Glacis et contrefort est'),lots['Cames et fers'])
    infirmeries(lot('Corniche et comble cintré'),lot('Pureau des infirmeries'),lot('Zinc et chéneau'),lot('Lucarne et souches'))
    facade(lot('Maçonnerie des infirmeries'),lot('Tableaux et appuis'),lot('Menuiseries et grilles'))
    oratoire(lot('Mur et corniche de l’oratoire'),lot('Baies trilobées et colonnettes'),lot('Couverture de l’oratoire'),lot('Retour sur la tourelle'))
    bras(lot('Parement autour de la baie de l’orgue'))
    pignon(lot('Retour d’ardoise sur le pignon ouest'))
    mats=atlas_mat()
    # Déjaunir uniquement le fût sous la corniche sans altérer la texture partagée.
    o=s.objects['Tourelle d’escalier • fût, corniche et cône']
    slot=o.material_slots[6]
    assert slot.material.name.startswith('Tourelle')
    o['V51 • matériau antérieur']=slot.material.name
    mat=slot.material.copy()
    mat.name='V51 • Fût à l’ombre du bras sud'
    nt=mat.node_tree
    bs=next(n for n in nt.nodes if n.type=='BSDF_PRINCIPLED')
    base=bs.inputs['Base Color'];sour=base.links[0].from_socket
    n=nt.nodes.new('ShaderNodeHueSaturation');n.label='Patine grise des photos 020 et 056'
    n.inputs['Saturation'].default_value=.43;n.inputs['Value'].default_value=.766
    n.location=(bs.location.x-250,bs.location.y+375)
    nt.links.new(sour,n.inputs['Color']);nt.links.new(n.outputs[0],base)
    slot.link='OBJECT';slot.material=mat
    fût=o.material_slots[0]
    o['V51 • matériau du fût haut']=fût.material.name
    fût.link='OBJECT';fût.material=mat
    col=bpy.data.collections.new(COL);s.collection.children.link(col)
    items=[t.shader(col,f'V51 • {i:02d} · {k}',mats) for i,(k,t)in enumerate(lots.items(),1)]
    travaux={'Retour':retour_gaultier(s)}
    for n in MODIF:
        o=s.objects[n];sel=emprise(o)
        if sel.any():liberer(o,sel)
        travaux[n]=int(sel.sum())
    print('Reprises',travaux,'pierres et détails',sum(i[3]for i in items))
    return items,travaux


