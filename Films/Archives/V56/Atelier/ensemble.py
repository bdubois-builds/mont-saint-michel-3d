"""Élévation et comble du levant. Découpe aux limites et retrait non destructif des parements."""
import bpy,bmesh
from atlas import array
from vues import hist
from raccord import *
from matieres import atlas_mat
COL='V56 • Arcatures et croupe du levant'
MASQUE='V56 • Dégagement de la façade'
INTERIEUR='V56 • Réserve des tableaux'
MODIF=[hist[i][0] for i in (17,6,4506)]
SALLE=hist[1262][0]
def coords(o,pts):
    m=np.asarray(o.matrix_world)
    return local(pts@m[:3,:3].T+m[:3,3])
def projeter(o,f):
    return proj(coords(o,array(o.data.polygons if f else o.data.vertices,'center' if f else 'co',3,'f')))
def baie(o):
    if o.data.library:
        o['V56 • origine']=o.data.name
        o.data=o.data.copy()
    assert not o.library and not o.data.library
    if not o.data.shape_keys:o.shape_key_add(name='Base',from_mix=False)
    cle=o.shape_key_add(name=INTERIEUR,from_mix=True)
    x,z,d=projeter(o,False).T
    k=(x>-2.272)&(x<4.176)&(z>58.846)&(z<67.9)&(d>-.811)
    a=array(cle.relative_key.data,'co',3,'f')
    delta=(d[k]+.811)*.649
    v=np.linalg.inv(np.asarray(o.matrix_world)[:3,:3])@T@vec[2]
    a[k]-=delta[:,None]*v
    cle.data.foreach_set('co',a.ravel());cle.value=1.;o.data.update()
    return [int(k.sum()),round(float(delta.max()),3)]
def couper(o,plans,tag=None):
    # Subdivision, sans suppression. Les attributs conservent la sélection initiale.
    me=o.data;M=np.asarray(o.matrix_world);N=np.linalg.inv(M)
    print('Coupe',o.name,len(me.polygons),me.shape_keys)
    if tag is not None:
        attr=me.attributes.new('secteur56','INT','FACE')
        attr.data.foreach_set('value',np.ascontiguousarray(tag,dtype='i'));me.update()
    bm=bmesh.new();bm.from_mesh(me)
    for k,b in plans:
        p=np.zeros(3);p[k]=b
        xyz=monde(placage(p))
        orig=N[:3,:3]@xyz+N[:3,3]
        norm=M[:3,:3].T@T@vec[k];norm/=np.linalg.norm(norm)
        geo=list(bm.verts)+list(bm.edges)+list(bm.faces)
        bmesh.ops.bisect_plane(bm,geom=geo,dist=.000006,plane_co=orig,plane_no=norm)
    bm.normal_update();bm.to_mesh(me);bm.free();me.update()
    if tag is None:return
    a=me.attributes['secteur56'];v=array(a.data,'value').ravel()
    me.attributes.remove(a)
    return v
def selection(o):
    m=o.data
    if o.name==MODIF[0]:
        # Deux volumes et leurs baies. Sélection des composantes entières, puis coupe.
        p=projeter(o,False);t=array(m.loop_triangles,'vertices',3)
        A,B,idx=ilots(p,t)
        sel=(B>[-6.37,57.09,-1.65]).all(1)&(A<[5.4,71.,2.4]).all(1)
        assert sel.sum()==37,sel.sum()
        tag=np.zeros(len(m.polygons),'i')
        tag[array(m.loop_triangles,'polygon_index')]=sel[idx[t[:,0]]]
        tag=couper(o,[(1,59.575),(0,9.193),(2,-2.047)],tag)
        x,z,d=projeter(o,True).T
        return (tag==1)&(x<9.193)&(z>59.575)&((d>-2.047)|(x<-5.867))
    if o.name==MODIF[1]:
        couper(o,[(2,fin),(0,-5.879),(0,4.984),(1,75.878),(1,69.017),(0,-10.542),(2,-7.23),(0,9.189),(2,-1.12),(1,77.936)])
        x,z,d=projeter(o,True).T
        main=(x>-5.879)&(x<4.984)&(d>-2.155)&(z>67.371)
        toit=(x>-5.879)&(x<4.984)&(d>fin)&(z>75.878)
        tour=(x>-10.68)&(x<=-5.879)&(d>-2.62)&(z>59.585)&(z<69.017)
        pavillon=(x>-10.542)&(x<=-5.344)&(d>-7.23)&(d<-1.12)&(z>77.936)
        neuf=(x>-10.542)&(x<-5.879)&(d>-2.742)&(z>68.61)&(z<77.937)
        nord=(x>=4.984)&(x<9.189)&(d>-1.12)&(z>67.45)&(z<73.46)
        souche=(x>3.955)&(x<5.43)&(d>-13.26)&(d<-11.481)&(z>76.604)
        sortie=(x>=4.984)&(x<5.686)&(z>75.15)&(z<75.99)&(d>-.67)
        return main|toit|tour|neuf|pavillon|nord|souche|sortie
    assert o.name==MODIF[2]
    couper(o,[(2,fin)])
    return projeter(o,True)[:,2]>fin
def construire(s):
    assert not bpy.data.collections.get(COL)
    R.seed(560506)
    lots={}
    def lot(n):
        lots[n]=Sud(nef);return lots[n]
    m=lot('Huit travées de granit')
    c=lot('Voussoirs, seuils et tableaux')
    col=lot('Colonnettes et chapiteaux')
    v=lot('Verres des huit fenêtres')
    f=lot('Plombs et barlotières')
    corps(m,c,col,v,f,lot('Pentes des appuis'))
    sommitale(lot('Corniche et larmier'),lot('Consoles étagées'),lot('Gargouilles et rejet d’angle'))
    salle(lot('Façade de la salle des Gardes'),lot('Oculus à trois moulures'),lot('Verres bas et fond du vantail'),lot('Croix, barres et clous'),lot('Vantail de chêne'))
    epaulements(lot('Fruit et cordon de la salle'),lot('Deux contreforts'),lot('Joues des contreforts'))
    aile(lot('Tour en retrait et palier'),lot('Barreaux de la tour'),lot('Jours de la tour'))
    couverture(lot('Volige, égouts et coyaux'),[lot('Ardoises de la croupe'),lot('Ardoises du versant sud'),lot('Ardoises du versant nord')],lot('Arêtiers, faîte et raccords'))
    pannes(lot('Rives et retours'),lot('Chaperons de rive'),lot('Petite souche'))
    faitage(lot('Épi ouvragé'),lot('Embase et collerette'))
    f=lots['Barreaux de la tour'];v=lots['Jours de la tour']
    retour(lot('Élévation de la tour'),lot('Raccords du pavillon'),f,v)
    courtine(lot('Courtine biaise'),lot('Créneaux vers le Châtelet'),f,v)
    cheminee(lot('Haute souche octogonale'),lot('Bandeaux et mitre'),lot('Foyer de la souche'))
    pavillon(lot('Ardoises du pavillon'),lot('Appareil sous le pavillon'),lot('Rives du pavillon'))
    mats=atlas_mat()
    col=bpy.data.collections.new(COL);s.collection.children.link(col)
    items=[t.shader(col,f'V56 • {i:02d} · {k}',mats)for i,(k,t)in enumerate(lots.items(),1)]
    assert len(items)==NOMS
    travaux={}
    for n in MODIF:
        o=s.objects[n];sel=selection(o)
        assert sel.any(),n
        liberer(o,sel)
        travaux[n]=int(sel.sum())
    travaux[SALLE]=baie(s.objects[SALLE])
    print('Reprises',travaux,'pièces',sum(i[3]for i in items))
    from solides import controle
    for o in col.objects:controle(o,o.data)
    return items,travaux
NOMS=40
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
        o['V56 • origine']=o.data.name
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
