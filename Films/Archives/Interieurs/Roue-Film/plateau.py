"""Préparation du tournage dans une copie du modèle du Saut-Gaultier. Blender 4.5."""
from pathlib import Path
import math,os
import numpy as np
import bpy
from mathutils import Vector as V
root=Path(__file__).resolve().parent
source=root.parent/'Roue'/'Salle-de-la-Roue.blend'
dest=root/'Roue-15s.blend'

def ficelle(obj):
    # Le maillage de base décrit, par toron, des anneaux de neuf sommets.
    # Axe U déroulé sur chaque face pour éviter une couture au dernier pan.
    me=obj.data
    xyz=np.empty((len(me.vertices),3),'f')
    me.vertices.foreach_get('co',xyz.ravel())
    anneaux=xyz.reshape(3,-1,9,3)
    assert anneaux.shape[1]==1497
    axe=anneaux.astype('d').mean((0,2))
    d=np.r_[0,np.cumsum(np.linalg.norm(np.diff(axe,axis=0),axis=1))]
    assert 25<d[-1]<33
    vi=np.empty(len(me.loops),'i')
    me.loops.foreach_get('vertex_index',vi)
    u=(vi%9).astype('f')
    for p in me.polygons:
        if p.loop_total==4 and (p.index-1)%(1496*9+2)%9==8:
            sl=slice(p.loop_start,p.loop_start+4)
            a=u[sl]
            assert set(a)=={8.,0.}
            a[a==0]=9.
    uv=me.uv_layers.new(name='Déroulé des torons')
    uv.data.foreach_set('uv',np.stack((u/9+(vi//(1497*9))*.37,d[vi//9%1497]),axis=1).astype('f').ravel())
    me.update()
    mat=me.materials[0]
    nt=mat.node_tree
    bs=nt.nodes['Principled BSDF']
    ancien=bs.inputs['Base Color'].links[0].from_socket
    bump=bs.inputs['Normal'].links[0].from_node
    bump.inputs['Strength'].default_value=.178
    bump.inputs['Distance'].default_value=.004
    bs.inputs['Sheen Weight'].default_value=.22
    bs.inputs['Sheen Roughness'].default_value=.54
    bs.location.x=1940;nt.nodes['Material Output'].location.x=2300
    def node(name,x,y):
        n=nt.nodes.new('ShaderNode'+name);n.location=(x,y);return n
    def feed(a,b):
        if isinstance(a,(float,int)):b.default_value=a
        else:nt.links.new(a,b)
    def op(f,a,b,x,y):
        o=node('Math',x,y);o.operation=f
        feed(a,o.inputs[0]);feed(b,o.inputs[1]);return o.outputs[0]
    v=node('UVMap',-1240,-1000);v.uv_map=uv.name
    e=node('SeparateXYZ',-1030,-1010);feed(v.outputs[0],e.inputs[0])
    t=e.outputs[1]
    phi=op('ADD',e.outputs[0],op('MULTIPLY',t,6.26,-780,-1120),-560,-1000)
    rad=op('MULTIPLY',phi,math.tau,-360,-990)
    pos=node('CombineXYZ',60,-1060)
    feed(op('COSINE',rad,0,-155,-976),pos.inputs[0])
    feed(op('SINE',rad,0,-155,-1170),pos.inputs[1])
    feed(op('MULTIPLY',t,2.98,-155,-1360),pos.inputs[2])
    def bruit(scale,y):
        b=node('TexNoise',260,y);feed(pos.outputs[0],b.inputs[0])
        b.inputs['Scale'].default_value=scale;b.inputs['Detail'].default_value=2.8
        return b.outputs[0]
    bruit1=bruit(14.3,-1240);bruit2=bruit(59.,-770)
    phase=op('ADD',op('MULTIPLY',rad,24.,236,-1730),
             op('MULTIPLY',bruit1,3.15,487,-1530),675,-1540)
    cr=op('SINE',phase,0,865,-1550)
    relief=op('ADD',op('MULTIPLY',cr,.124,1048,-1510),
            op('ADD',op('MULTIPLY',bruit2,.81,628,-755),
                 op('MULTIPLY',bruit1,.19,627,-971),884,-838),1230,-1088)
    n=node('Bump',1496,-655);n.label='Fils en sens inverse du câblage'
    feed(bump.outputs[0],n.inputs['Normal']);feed(relief,n.inputs['Height'])
    n.inputs['Distance'].default_value=.00212;n.inputs['Strength'].default_value=.56
    feed(n.outputs[0],bs.inputs['Normal'])
    tint=node('ValToRGB',1380,-280);feed(relief,tint.inputs[0])
    tint.color_ramp.elements[0].color=(.54,.535,.518,1)
    tint.color_ramp.elements[1].color=(1.29,1.405,1.595,1)
    mult=node('MixRGB',1665,-106);mult.blend_type='MULTIPLY'
    feed(1.,mult.inputs[0]);feed(ancien,mult.inputs[1]);feed(tint.outputs[0],mult.inputs[2])
    feed(mult.outputs[0],bs.inputs['Base Color'])
    # Une subdivision pour faire disparaître le profil polygonal dans le gros plan.
    mod=obj.modifiers.new('Galbe des trois torons','SUBSURF')
    mod.levels=1;mod.render_levels=1;mod.uv_smooth='NONE'

def lumiere(s):
    for nom,k in {
      'Rebond sur le seuil':.64,'Éclaircie du matin':.67,
      'Le Poulain • ciel diffus':.84,'Lumière sur le tambour':1.22,
      'Au revers de la roue':.54,'Le revers dans la travée':.475,
      'Voûte • retour est':.57,'Le palier vu de la galerie':.795,
      'Liseré sur le revers du câble':1.33,'En retrait des rayons':1.48,
      'Fond de la fosse':1.3,'Rayons du revers':.73}.items():
        s.objects[nom].data.energy*=k
    s.objects['Lumière sur le tambour'].data.color=(1.,.911,.77)
    s.objects['Le revers dans la travée'].data.color=(.852,.89,1.)
    s.objects['Liseré sur le revers du câble'].data.color=(1.,.795,.572)
    def jour(nom,p,q,c,l,h,e,angle):
        d=bpy.data.lights.new(nom,'AREA')
        d.shape='RECTANGLE';d.size=l;d.size_y=h;d.spread=math.radians(angle)
        d.color=c;d.energy=e
        o=bpy.data.objects.new(nom,d)
        s.objects['Rebond sur le seuil'].users_collection[0].objects.link(o)
        o.parent=s.objects['Roue • axe du poulain']
        o.visible_camera=o.visible_glossy=o.visible_transmission=False
        o.location=p;o.rotation_euler=(V(q)-V(p)).to_track_quat('-Z','Y').to_euler()
    jour('Jour sur la joue opposée',(-.592,6.28,3.57),(1.07,8.46,1.66),(.61,.805,1),.619,1.237,63,84)
    jour('Rasant sur les fils',(-.733,6.144,3.132),(-.39,7.67,2.03),(1.,.895,.67),.37,.56,8.1,53)
    for o in s.objects:
        if o.type=='LIGHT':assert not (o.visible_camera or o.visible_transmission or o.visible_glossy)

def ajuster(s):
    cam=s.objects['02 • Trois torons']
    s.camera=cam
    dof=cam.data.dof
    dof.aperture_fstop=4.75;dof.aperture_blades=9
    # Mesure de la distance aux fibres, puis ajustement continu pour éviter que
    # le point ne saute d'une spire à la suivante.
    distances=[]
    for f in range(145,241,5):
        s.frame_set(f); M=cam.matrix_world.copy()
        dg=bpy.context.evaluated_depsgraph_get()
        ds=[]
        for dx in (-.12,-.06,0,.06,.12):
            for dy in (-.031,0,.031):
                p=M.translation
                ok,pos,_,_,o,_=s.ray_cast(dg,p,M.to_3x3()@V((dx,dy,-1)))
                if ok and o.name.startswith('Chanvre'):ds.append(-(M.inverted()@pos).z)
        if len(ds)>=6:distances.append((f,np.median(ds)))
    assert len(distances)>15
    a,b=np.array(distances).T
    courbe=np.polynomial.Polynomial.fit(a,b,4)
    print('Point sur le chanvre',courbe(145),courbe(240),flush=True)
    for f in range(145,241):
        dof.focus_distance=float(courbe(f));cam.data.keyframe_insert(data_path='dof.focus_distance',frame=f)
    s.frame_set(1);s.camera=s.objects['01 • Le long de la fosse']
    s.render.filepath='//Prises/Roue-'
    s.cycles.use_animated_seed=False
    s.cycles.use_denoising=True

if __name__=='__main__':
    bpy.ops.wm.open_mainfile(filepath=str(source),load_ui=True,use_scripts=False)
    bpy.context.preferences.filepaths.save_version=0
    s=bpy.data.scenes['Roue • Parcours 15 s'];bpy.context.window.scene=s
    bpy.context.view_layer.update()
    ficelle(next(o for o in s.objects if o.name.startswith('Chanvre')))
    import sys;sys.path.insert(0,str(root))
    import fibres
    fibres.filaments(next(o for o in s.objects if o.name.startswith('Chanvre')))
    import implantation
    lumiere(s);implantation.placement(s);ajuster(s)
    for f,v in [(1,.418),(144,.418),(145,.247),(240,.247),(241,.418),(360,.418)]:
        s.render.motion_blur_shutter=v;s.keyframe_insert(data_path='render.motion_blur_shutter',frame=f)
    s.frame_set(1)
    bpy.ops.wm.save_as_mainfile(filepath=str(dest),compress=True)
