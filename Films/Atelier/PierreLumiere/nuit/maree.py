"""La Veille • marée haute de cinéma, mètres et secondes, sans cache externe."""
import math
import bpy
import numpy as np

NIVEAU=7.96


def surface(s):
    """Trois trains d'ondes, chacun décomposé en quadrature sur deux clés de forme.

    Pas fin contre le rocher et sur le reflet. L'espacement augmente au large,
    où l'onde est amortie pour que les triangles ne découpent pas l'horizon.
    """
    def axe(a,b,n):
        bord=np.geomspace(2.8,12000.,34)
        return np.concatenate([a-bord[::-1],np.linspace(a,b,n),b+bord])
    x,y=axe(-487,355,339),axe(-182,518,329)
    xx,yy=np.meshgrid(x,y)
    pts=np.column_stack((xx.ravel(),yy.ravel(),np.full(xx.size,NIVEAU))).astype('f')
    xx,yy=pts[:,0],pts[:,1]
    n=len(x)
    a=np.arange(len(pts),dtype=np.int32).reshape(len(y),n)[:-1,:-1].ravel()
    faces=np.stack((a,a+1,a+1+n,a+n),axis=-1)
    mer=bpy.data.meshes.new('Estran • nappe à marée haute')
    mer.vertices.add(len(pts))
    mer.vertices.foreach_set('co',pts.ravel())
    mer.loops.add(faces.size)
    mer.loops.foreach_set('vertex_index',faces.ravel())
    mer.polygons.add(len(a))
    mer.polygons.foreach_set('loop_start',np.arange(0,faces.size,4,dtype='i'))
    mer.polygons.foreach_set('use_smooth',np.ones(len(a),dtype='?'))
    mer.update(calc_edges=True)
    eau=bpy.data.objects.new('La baie • ressac',mer)
    bpy.context.collection.objects.link(eau)
    eau.shape_key_add(name='Niveau de marée')
    eau.data.shape_keys.use_relative=True
    coeff=np.exp(-(xx/520.)**8-((yy-155.)/470.)**8)
    # Faible clapot à l'abri du promontoire. Le même relief dessine le contact
    # des vagues avec les murs et la silhouette mouvante de l'île dans l'eau.
    coeff*=.44+.56*np.clip((np.hypot(xx,yy)-103.)/145.,0.,1.)
    taux=s.render.fps/s.render.fps_base
    for i,(onde,cap,ampl) in enumerate(((51.,.26,.033),(30.,-.16,.018),(18.4,.64,.0076))):
        k=math.tau/onde
        omega=math.sqrt(9.81*k*math.tanh(5.2*k))
        phi=k*(xx*math.sin(cap)+yy*math.cos(cap))
        phi+=.67*np.sin(.021*xx+.018*yy+i*2.6)+1.138*i
        for j,profil in enumerate((np.sin(phi),np.cos(phi))):
            cle=eau.shape_key_add(name='Houle %g m • %s'%(onde,'AB'[j]),from_mix=False)
            cle.slider_min=-1.01
            cle.slider_max=1.01
            p=pts.copy()
            p[:,2]+=ampl*coeff*profil
            cle.data.foreach_set('co',p.ravel())
            for f in range(-2,293,3):
                cle.value=math.cos(omega*(f-1)/taux-j*math.pi/2)
                cle.keyframe_insert(data_path='value',frame=f)
    return eau


def eau_sale(s):
    """Réflexion diélectrique. Deux spectres de rides défilent à des vitesses distinctes."""
    m=bpy.data.materials.new('Baie • eau profonde et rides de vent')
    m.use_nodes=True
    m.diffuse_color=(.014,.046,.061,1)
    g=m.node_tree
    g.nodes.clear()
    l=g.links.new
    def n(typ,x,y,**kw):
        v=g.nodes.new('ShaderNode'+typ)
        v.location=(x,y)
        for cle,val in kw.items():
            v.inputs[cle].default_value=val
        return v
    geo=n('NewGeometry',-1450,150)
    bs=n('BsdfPrincipled',620,200,IOR=1.334,Roughness=.069)
    bs.inputs['Base Color'].default_value=(.006,.021,.029,1.)
    out=n('OutputMaterial',950,220)
    l(bs.outputs[0],out.inputs['Surface'])
    prev=None
    taux=s.render.fps/s.render.fps_base
    for i,(u,v,cap,vitesse,relief) in enumerate(((.113,.49,.32,1.04,.038),(.52,1.92,-.11,.36,.0048))):
        y=430-520*i
        vec=n('Mapping',-1130,y,Scale=(u,v,1.),Rotation=(0,0,cap))
        vec.label='Courant' if i==0 else 'Vent de surface'
        l(geo.outputs['Position'],vec.inputs['Vector'])
        mouvement=vec.inputs['Location']
        for f in (-1,291):
            t=(f-1)/taux
            mouvement.default_value=(vitesse*u*.36*t,-vitesse*v*t,0.)
            mouvement.keyframe_insert(data_path='default_value',frame=f)
        b=n('TexNoise',-860,y,Scale=1.,Detail=2.35,Roughness=.51,Distortion=.13)
        b.noise_dimensions='4D'
        for f in (-1,291):
            b.inputs['W'].default_value=i*4.56+(.073+i*.15)*(f-1)/taux
            b.inputs['W'].keyframe_insert(data_path='default_value',frame=f)
        l(vec.outputs[0],b.inputs[0])
        bump=n('Bump',-75+295*i,y-120,Strength=.88,Distance=relief)
        l(b.outputs[0],bump.inputs['Height'])
        if prev is not None:l(prev,bump.inputs['Normal'])
        prev=bump.outputs[0]
        if i==0:
            rug=n('MapRange',-410,660)
            for nom,val in [('From Min',.21),('From Max',.76),('To Min',.046),('To Max',.105)]:
                rug.inputs[nom].default_value=val
            l(b.outputs[0],rug.inputs['Value'])
            l(rug.outputs[0],bs.inputs['Roughness'])
    l(prev,bs.inputs['Normal'])
    if g.animation_data:
        for fc in g.animation_data.action.fcurves:
            for k in fc.keyframe_points:k.interpolation='LINEAR'
    return m


def construire(s):
    o=surface(s)
    o.data.materials.append(eau_sale(s))
    return o
