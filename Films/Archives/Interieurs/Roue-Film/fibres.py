"""Petites fibres rattachées à l'enveloppe évaluée du câble, en mètres."""
import bpy,numpy as np

def filaments(obj):
    rng=np.random.default_rng(1710)
    dg=bpy.context.evaluated_depsgraph_get()
    dep=obj.evaluated_get(dg)
    me=dep.to_mesh()
    # Départ au milieu d'une facette réelle, en écartant les deux embouts.
    centres=np.empty((len(me.polygons),3),'f')
    normales=np.empty_like(centres)
    me.polygons.foreach_get('center',centres.ravel())
    me.polygons.foreach_get('normal',normales.ravel())
    dep.to_mesh_clear()
    indices=np.flatnonzero((centres[:,1]>2.5)&(centres[:,1]<8.4))
    n=17700
    j=rng.choice(indices,n,replace=False)
    p=centres[j];r=normales[j]
    u=np.array([0.,7.95,2.03])-p
    tangent=np.c_[0.05+np.zeros(n),u[:,2],-u[:,1]]
    tangent[p[:,1]<7.52]=[0,-1,0]
    tangent-=(tangent*r).sum(1,keepdims=True)*r
    def normaliser(a):return a/np.maximum(1e-7,np.linalg.norm(a,axis=1,keepdims=True))
    tangent=normaliser(tangent)
    tangent=normaliser(tangent+rng.normal(-.36,.38,(n,1))*np.cross(r,tangent))
    lat=np.cross(r,tangent)
    # Boucles de duvet et brins dépassants, deux tailles. Une extrémité
    # au moins pénètre la corde. On ne génère aucun fragment en suspension.
    longs=rng.random((n,1))<.08
    hauteur=rng.uniform(.00045,.00146,(n,1))+longs*rng.uniform(.001,.003,(n,1))
    longueur=rng.uniform(.0033,.012,(n,1))+longs*.007
    largeur=rng.uniform(.000112,.000238,(n,1))
    sens=rng.choice([-1.,1.],(n,1))
    voiles=rng.normal(0.,.00049,(n,1))
    x=[];rad=[]
    for t in np.linspace(0,1,6):
        h=-.00037+hauteur*np.where(longs,np.sin(2.*t),np.sin(np.pi*t))
        x.append(p+(t*longueur*sens)*tangent+h*r+(t*voiles+np.sin(5*t)*voiles)*lat)
        rad.append(largeur*(1-.76*t*t))
    courbes=bpy.data.hair_curves.new('Duvet du chanvre')
    courbes.add_curves([6]*n)
    courbes.attributes['position'].data.foreach_set('vector',np.stack(x,1).astype('f').ravel())
    radius=courbes.attributes.get('radius') or courbes.attributes.new('radius','FLOAT','POINT')
    radius.data.foreach_set('value',np.stack(rad,1).astype('f').ravel())
    courbes.set_types(type='CATMULL_ROM')
    o=bpy.data.objects.new('Chanvre • fines fibres soulevées',courbes)
    obj.users_collection[0].objects.link(o);o.parent=obj.parent
    m=bpy.data.materials.new('Chanvre • fibres de surface')
    m.use_nodes=True;nt=m.node_tree
    bs=nt.nodes['Principled BSDF']
    bs.inputs['Roughness'].default_value=.81
    bs.inputs['Sheen Weight'].default_value=.13
    rampe=nt.nodes.new('ShaderNodeValToRGB');rampe.location=(-430,0)
    rampe.color_ramp.elements[0].color=(.08,.062,.047,1.)
    rampe.color_ramp.elements[1].color=(.641,.547,.42,1.)
    var=nt.nodes.new('ShaderNodeHairInfo');var.location=(-702,0)
    nt.links.new(var.outputs['Random'],rampe.inputs[0])
    nt.links.new(rampe.outputs[0],bs.inputs['Base Color'])
    courbes.materials.append(m)
    print('Fibres',n,'sur la corde',flush=True)
