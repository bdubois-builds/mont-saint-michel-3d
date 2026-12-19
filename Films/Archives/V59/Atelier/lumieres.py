from commun import *
ambiances={
 'ambre':('qwantani_late_afternoon',-156,.66,6.1,(1.,.715,.47),.94,.24,.83),
 'levant':('qwantani_morning',-23,.66,5.8,(1.,.805,.61),1.08,.30,.84),
 'matin':('kloofendal_48d_partly_cloudy',-56,.88,5.4,(1.,.926,.803),1.30,.11,.81),
 'ouest':('kloofendal_48d_partly_cloudy',-126,.85,5.3,(1.,.914,.79),1.34,.17,.86),
 'nacre':('kloofendal_28d_misty',-91,1.23,3.75,(1.,.891,.76),2.60,.17,.92),
 'aurore':('qwantani_dawn',14,.69,3.75,(1.,.545,.30),1.25,.46,1.05),
 'soir':('kloppenheim_06',169,.73,4.1,(1.,.59,.32),1.65,.39,.95)}
mondes={}
HDR=lire(D/'lumieres.json')
def monde(nom):
 if nom in mondes:return mondes[nom]
 hd,az,fill,power,rgb,deg,ev,horiz=ambiances[nom]
 hdr=HDR[hd+'_puresky']
 import ciels
 ciels.lire(hd+'_puresky')
 assert sha(hdr['path'])==hdr['sha256']
 w=bpy.data.worlds.new('Baie • '+nom);w.use_nodes=True
 t=w.node_tree; t.nodes.clear()
 def node(kind):return t.nodes.new('ShaderNode'+kind)
 def link(src,dst):t.links.new(src,dst)
 coord=node('TexCoord');rot=node('VectorRotate');rot.rotation_type='Z_AXIS'
 link(coord.outputs['Generated'],rot.inputs['Vector']);rot.inputs['Angle'].default_value=radians(hdr['az']-az)
 env=node('TexEnvironment');env.image=bpy.data.images.load(str(P(hdr['path']).resolve()),check_existing=True)
 link(rot.outputs['Vector'],env.inputs['Vector'])
 # Un seul disque solaire pour les ombres. Écrêtage limité à la lumière diffuse.
 lim=node('VectorMath');lim.operation='MINIMUM';link(env.outputs[0],lim.inputs[0]);lim.inputs[1].default_value=(hdr['limit']*1.3,)*3
 mix=node('MixRGB');mix.inputs[0].default_value=.32
 link(lim.outputs[0],mix.inputs[1]);mix.inputs[2].default_value=tuple(hdr['mean']*k for k in (.835,.927,1.085))+(1.,)
 sky=node('Background');sky.inputs[1].default_value=fill/hdr['mean'];link(mix.outputs[0],sky.inputs[0])
 cap=node('VectorMath');cap.operation='MINIMUM';link(env.outputs[0],cap.inputs[0]);cap.inputs[1].default_value=(hdr['mean']*160.,)*3
 vis=node('Background');vis.inputs[1].default_value=horiz/hdr['mean'];link(cap.outputs[0],vis.inputs[0])
 lp=node('LightPath');test=node('Math');test.operation='MAXIMUM'
 link(lp.outputs['Is Camera Ray'],test.inputs[0]);link(lp.outputs['Is Glossy Ray'],test.inputs[1])
 ox=node('MixShader');link(test.outputs[0],ox.inputs[0]);link(sky.outputs[0],ox.inputs[1]);link(vis.outputs[0],ox.inputs[2])
 out=node('OutputWorld');link(ox.outputs[0],out.inputs[0])
 w.cycles.sampling_method='AUTOMATIC';w.cycles.sample_map_resolution=1024
 mondes[nom]=w
 return w
