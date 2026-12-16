"""Reprise réversible des assises. Calcul Blender natif, sans script au chargement."""
from parametres import *
from functools import lru_cache
@lru_cache(None)
def profil(nord,couloir):
    name='VT • Naissances • '+('Trente-Cierges' if nord else 'Saint-Martin')
    if couloir:name+=' • seuil oriental'
    g=bpy.data.node_groups.new(name,'GeometryNodeTree')
    g.is_modifier=True
    for d in ['INPUT','OUTPUT']:g.interface.new_socket(name='Geometry',in_out=d,socket_type='NodeSocketGeometry')
    def node(t,x,y,nom):
        n=g.nodes.new(t);n.label=nom;n.location=(x,y);n.width=174;return n
    xt=node('NodeGroupInput',365,435,'Appareil sous la voûte')
    fin=node('NodeGroupOutput',940,435,'Maçonnerie reprise')
    pos=node('GeometryNodeInputPosition',-735,0,'En mètres')
    ax=node('ShaderNodeSeparateXYZ',-495,0,'Hauteur de taille')
    L=g.links.new
    L(pos.outputs[0],ax.inputs[0])
    def segment(y,z0,z1,h,label):
        n=node('ShaderNodeMapRange',-235,y,label);n.clamp=True
        L(ax.outputs['Z'],n.inputs[0])
        for i,val in enumerate((z0,z1,0.,-h)):n.inputs[i+1].default_value=val
        return n.outputs[0]
    if nord:out=segment(55,.48,3.005,RN,'Sous le doubleau')
    else:
        a=segment(204,.20,1.48,.49*RS,'Sous les appuis')
        b=segment(-135,1.48,3.30,.51*RS,'Vers les sommiers')
        n=node('ShaderNodeMath',5,15,'Retrait cumulé');n.operation='ADD'
        L(a,n.inputs[0]);L(b,n.inputs[1]);out=n.outputs[0]
    delta=node('ShaderNodeCombineXYZ',260,25,'Verticale seule')
    L(out,delta.inputs['Z'])
    n=node('GeometryNodeSetPosition',665,435,'Cintres conservés')
    geom=xt.outputs[0]
    if couloir:
        # L'ancienne coupe du passage s'arrêtait 27 mm sous son sol.
        # Conserver les assises du seuil ancien entièrement enterrées dans le lit du palier fixe.
        X=node('ShaderNodeMath',-248,-521,'Dans le tableau');X.operation='GREATER_THAN';X.inputs[1].default_value=4.7895;L(ax.outputs[0],X.inputs[0])
        Y=node('ShaderNodeMath',-248,-702,'Au retour du palier');Y.operation='GREATER_THAN';Y.inputs[1].default_value=4.5425;L(ax.outputs[1],Y.inputs[0])
        Z=node('ShaderNodeMath',-248,-880,'Sous l’ancien seuil');Z.operation='LESS_THAN';Z.inputs[1].default_value=.732;L(ax.outputs[2],Z.inputs[0])
        def et(x,y,h):
            j=node('FunctionNodeBooleanMath',50,h,'Zone du seuil');j.operation='AND'
            L(x,j.inputs[0]);L(y,j.inputs[1]);return j.outputs[0]
        test=et(et(X.outputs[0],Y.outputs[0],-515),Z.outputs[0],-742)
        contre=node('GeometryNodeSetPosition',385,715,'Ancien seuil sous le palier')
        L(geom,contre.inputs[0]);L(test,contre.inputs[1]);contre.inputs['Offset'].default_value=(0,0,-HAUSSE-.03)
        geom=contre.outputs[0]
        # Le deuxième décalage est nul pour les points descendus sous le niveau de base.
    L(geom,n.inputs[0]);L(delta.outputs[0],n.inputs['Offset']);L(n.outputs[0],fin.inputs[0])
    return g
def regler(o,nord):
    m=o.modifiers.new('VT • Hauteur des piédroits','NODES')
    m.node_group=profil(nord,'CR • SM •' in o.name)
    o.modifiers.move(len(o.modifiers)-1,0)
    o['VT']='TC' if nord else 'SM'
def evaluer():
    """Matérialiser les formes uniquement en mémoire pour les sondages, avant chanfreins."""
    sc=bpy.data.scenes.new('Contrôle temporaire des profils')
    obs=[o for o in bpy.data.objects if o.get('VT') in ('TC','SM')]
    for o in obs:sc.collection.objects.link(o)
    ancien=bpy.context.window.scene;bpy.context.window.scene=sc
    mets=[(m,m.show_viewport) for o in obs for m in list(o.modifiers)[1:]]
    for m,_ in mets:m.show_viewport=False
    dg=bpy.context.evaluated_depsgraph_get()
    total=0;err=0.
    for o in obs:
        mesh=o.evaluated_get(dg).data
        n=len(o.data.vertices)
        assert n==len(mesh.vertices) and o.modifiers[0].type=='NODES'
        a=np.empty((n,3),'f');b=a.copy()
        o.data.vertices.foreach_get('co',a.ravel());mesh.vertices.foreach_get('co',b.ravel())
        deformee(o,a)
        err=max(float(np.max(abs(b-a))),err);total+=n
    print('Sommets vérifiés dans Blender',total,'écart',err)
    assert total>300000 and err<.00001
    for m,val in mets:m.show_viewport=val
    bpy.context.window.scene=ancien;bpy.data.scenes.remove(sc)
    return total,err
def deformee(o,a):
    if 'CR • SM •' in o.name:
        d=(a[:,0]>4.7895)&(a[:,1]>4.5425)&(a[:,2]<.732)
        a[d,2]-=HAUSSE+.03
    a[:,2]-=retrait(a[:,2],o['VT']=='TC')
