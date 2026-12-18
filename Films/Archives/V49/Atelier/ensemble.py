"""Dépose réversible par attribut de faces. Réserver les anciens relevés sous les pentes."""
from facons import *
from pathlib import Path
import json
D=Path(__file__).resolve().parents[1]
INDEX=json.loads((D/'v46.json').read_text())
COL='V49 • Cloître, réfectoire et Saint-Pierre'
NOMS=['Petit pignon • sud','Petit pignon • nord','Retour • support et arases','Retour • chatière et crête',
      'Réfectoire • versant sud','Réfectoire • versant nord','Réfectoire • volige et chéneaux','Réfectoire • plomb',
      'Saint-Pierre • côté nef','Saint-Pierre • côté sente','Saint-Pierre • croupe','Saint-Pierre • égouts et assises','Saint-Pierre • arêtiers et solins']
M='V49 • Dépose des anciennes couvertures'
K='V49 • Réserve sous les couvertures'
SUPPORTS=[37,3536,346,350,351,558]
def depose(o,j):
    # Pas de suppression de sommets partagés avec un pignon ou un dormant.
    if o.data.users>1 or o.data.library:o.data=o.data.copy()
    me=o.data;assert not me.library and M not in o.modifiers
    n=len(me.polygons);P=np.empty(3*n,'f');me.polygons.foreach_get('center',P)
    tr=np.asarray(o.matrix_world);P=P.reshape(-1,3)@tr[:3,:3].T+tr[:3,3]
    x,y=S.local(*P[:,:2].T);z=P[:,2]
    mat=np.empty(n,'i');me.polygons.foreach_get('material_index',mat)
    if j==37:choix=np.ones(n,bool)
    elif j==3536:choix=(mat==1)|(mat==6)
    elif j==346:
        pan=(mat==0)&(y>13.079)&(x<2.64)&(z<30)&(z>26.2)
        # La rive du porche reste en place avec sa croix.
        profils=(mat==9)&(x<2.72)&(y>13.018)&(z>26.125)&(z<29.6)&~((x>2.45)&(z>27)&(z<28))
        retour=(mat==7)&(x< -6.0)&(x> -6.3)&(y>13.05)&(z>26.31)&(z<29.52)
        choix=pan|profils|retour
        assert 3<=pan.sum()<=5
    elif j==350:choix=(mat==0)|(mat==7)
    elif j==351:choix=(mat==9)&(z>26.37)&(y>13.017)&(x<2.75)
    elif j==558:choix=(x<2.8)&(y>13.04)&(z>26.115)&(z<30)
    assert choix.any(),j
    att=me.attributes.new(name=M,type='BOOLEAN',domain='FACE')
    att.data.foreach_set('value',np.ascontiguousarray(choix))
    tree=bpy.data.node_groups.new('Dépose V49 • '+str(j),'GeometryNodeTree')
    for name,io in [('Maillage','INPUT'),('Conservé','OUTPUT')]:
        tree.interface.new_socket(name=name,in_out=io,socket_type='NodeSocketGeometry')
    a=tree.nodes.new('NodeGroupInput');a.location=(-400,130)
    b=tree.nodes.new('NodeGroupOutput');b.location=(190,130)
    k=tree.nodes.new('GeometryNodeInputNamedAttribute');k.location=(-405,-75)
    k.data_type='BOOLEAN';k.inputs['Name'].default_value=att.name
    rem=tree.nodes.new('GeometryNodeDeleteGeometry');rem.domain='FACE';rem.mode='ALL'
    tree.links.new(a.outputs[0],rem.inputs['Geometry']);tree.links.new(k.outputs[0],rem.inputs['Selection'])
    tree.links.new(rem.outputs[0],b.inputs[0])
    mod=o.modifiers.new(M,'NODES');mod.node_group=tree
    if j==351:o.modifiers.move(len(o.modifiers)-1,0)
    return {'faces_masquees':int(choix.sum()),'sur':n}
def reserve(o,j):
    # Ajouter uniquement un delta relatif au Basis. Les autres clés restent intactes.
    assert np.allclose(o.matrix_world,np.eye(4))
    sk=o.data.shape_keys;assert sk.use_relative and K not in sk.key_blocks
    def coords(c):
        arr=np.empty(3*len(c.data),'f');c.data.foreach_get('co',arr)
        return arr.reshape(-1,3).astype(float)
    base=coords(sk.reference_key);P=base.copy()
    for key in sk.key_blocks:
        if key.value and not key.mute:
            assert not key.vertex_group
            P+=(coords(key)-coords(key.relative_key))*key.value
    X,Y,Z=P.T
    retrait=np.zeros(len(P));decal=np.zeros_like(base)
    for f in ([S] if j==70 else [C,R]):
        x,y=f.local(X,Y)
        plafond=np.minimum.reduce([plan(a,x,y)for a in f.plans])
        if f is S:
            borne=(x> -6.81)&(x<2.792)&(y>12.46)&(y<20.15)&(Z<30.3)&(Z>24.4)
            marge=.356
        elif f is C:
            borne=(x>.197)&(x<np.where(y<.37,4.47,4.595))&(y> -2.305)&(y<2.325)&(Z>80.96)&(Z<85.57)
            marge=.115
        else:
            borne=(x>1.624)&(x<36.372)&(y> -5.784)&(y<5.671)&(Z>84.)&(Z<93.1)
            marge=.177
            # L'ancien relevé de la tourelle débordait à l'arrière du cylindre construit.
            # Enfouir ce mince excédent radialement dans le tambour, sans tirer la pierre vers le bas.
            rayon=np.hypot(x-.66,y-5.97)
            k=(rayon<1.598)&(rayon>.88)&(x>1.52)&(Z>86.39)&(Z<89.62)
            borne&=~k
            d=.824/rayon[k]-1
            dx=(x[k]-.66)*d;dy=(y[k]-5.97)*d
            decal[k,0]=dx*f.c-dy*f.s;decal[k,1]=dx*f.s+dy*f.c
            # Réserver au fond et au dos du chéneau le seul volume désormais occupé.
            dans=(x>1.813)&(x<36.048)&(Z>84.54)
            cote=np.abs(y)
            revers=dans&(cote>5.56)&(cote<6.209)&(Z<np.where(y<0,86.215,87.38))&~k
            # Sur le revers du mur, ramener la frange scannée derrière l'appareillage.
            haut=revers&(Z>=85.41)&(cote>5.99)
            dv=np.sign(y[haut])*(6.211-cote[haut])*.989
            decal[haut,0]=-dv*f.s;decal[haut,1]=dv*f.c
            # Le pan de la volige et la bavette se recouvrent.
            borne|=revers&~haut
            plafond[revers]=np.maximum(85.12,plafond[revers])
            haut_sud=dans&(y< -6.03)&(y> -6.435)&(Z>85.774)&(Z<86.235)
            retrait[haut_sud]=(Z[haut_sud]-85.773)*.937

        # Conserver le maillage complet et son ordre vertical sous le nouveau plan.
        delta=np.maximum(0,Z-plafond+marge)*.96
        retrait[borne]=delta[borne]
    assert 0<(retrait>0).sum()<.06*len(P)
    cle=o.shape_key_add(name=K,from_mix=False)
    base+=decal;base[:,2]-=retrait;cle.data.foreach_set('co',base.astype('f').ravel());cle.value=1.
    return {'sommets_radiaux':int((np.abs(decal[:,0])>0).sum()),'sommets_en_retrait':int((retrait>0).sum()),'sur':len(P),'max_m':round(float(retrait.max()),3)}
BANDE='V49 • Granit des retours de chéneau'
def raccord(o):
    # Sur les seuls triangles résiduels de l'extrados, substituer le granite procédural
    # à la photographie projetée. La sélection voyage avec les faces dans la pile.
    me=o.data;n=len(me.polygons)
    P=np.empty(3*n,'f');me.polygons.foreach_get('center',P)
    X,Y,Z=P.reshape(-1,3).T
    x,y=R.local(X,Y)
    sel=(x>1.55)&(x<36.43)&(abs(y)>5.37)&(abs(y)<6.69)&(Z>84.454)&(Z<87.42)
    mat=np.empty(n,'i');me.polygons.foreach_get('material_index',mat)
    sel&=np.isin(mat,[i for i,v in enumerate(me.materials)if v and v.name.startswith('Granite, ardoise et jardins')])
    assert 0 < sel.sum() < n*.05
    attr=me.attributes.new(name=BANDE,type='BOOLEAN',domain='FACE')
    attr.data.foreach_set('value',np.ascontiguousarray(sel))
    g=bpy.data.node_groups.new(BANDE,'GeometryNodeTree')
    for k,io in [('Maillage','INPUT'),('Dos des chéneaux','OUTPUT')]:
        g.interface.new_socket(name=k,in_out=io,socket_type='NodeSocketGeometry')
    a=g.nodes.new('NodeGroupInput');a.location=(-400,150)
    b=g.nodes.new('NodeGroupOutput');b.location=(245,150)
    c=g.nodes.new('GeometryNodeInputNamedAttribute');c.location=(-400,-30);c.data_type='BOOLEAN';c.inputs['Name'].default_value=BANDE
    d=g.nodes.new('GeometryNodeSetMaterial');d.inputs['Material'].default_value=bpy.data.materials[M_TAILLE]
    g.links.new(a.outputs[0],d.inputs['Geometry']);g.links.new(c.outputs[0],d.inputs['Selection']);g.links.new(d.outputs[0],b.inputs[0])
    o.modifiers.new(BANDE,'NODES').node_group=g
    return int(sel.sum())


def construire(sc):
    assert not sc.collection.children.get(COL)
    col=bpy.data.collections.new(COL);sc.collection.children.link(col);res=[];bilan={}
    def nom():return 'V49 • %02d · %s'%(len(res)+1,NOMS[len(res)])
    def ajout(o):
        o['source']='IGN LiDAR HD 0367-6847 • bandes 21 et 22. Photos et hypothèses dans le carnet V49.'
        o['etude']='Gabarit ajusté au nuage. Pureau, solins et détails artisanaux de restitution.'
        d=[o.name,len(o.data.vertices),len(o.data.polygons),o.get('ardoises',0)]
        res.append(d);print(d)
    for j in SUPPORTS+[4,70]:
        o=sc.objects[INDEX[j][0]]
        bilan[o.name]=(depose if j in SUPPORTS else reserve)(o,j);print(o.name,bilan[o.name])
    bilan['Retours de chéneau']={'faces_revetues':raccord(sc.objects[INDEX[4][0]])}
    from berceau import bois
    bilan['Berceau et cintres du réfectoire']=bois(sc,INDEX)
    palette()
    for n,f in SITES:
        support=Maille(n);plomb=Maille(n)
        for i in range(len(f.plans)):
            ajout(versant(col,nom(),f,i,support,len(res),.195 if f is C else .219,.126 if f is C else .145))
        appuis(f,support,plomb)
        for m in (support,plomb):
            m.nom=nom();ajout(m.objet(col))
    assert len(NOMS)==len(res)
    bpy.context.view_layer.update()
    return res,bilan

