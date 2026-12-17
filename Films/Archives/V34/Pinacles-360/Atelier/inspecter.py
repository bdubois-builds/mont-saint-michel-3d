from pathlib import Path
import bpy,sys,os,collections,json,math
from mathutils import Vector
bpy.ops.wm.open_mainfile(filepath=str(Path(sys.argv[-1]).resolve()),load_ui=False,use_scripts=False)
s=bpy.context.scene
print("SCENES",[(x.name,len(x.objects)) for x in bpy.data.scenes],len(bpy.data.images))
print("RENDU",s.camera.name,s.frame_start,s.frame_end,s.render.resolution_x,s.render.resolution_y,s.render.use_compositing,s.render.use_sequencer,s.render.engine,s.view_settings.view_transform,s.view_settings.look,s.world.name,s.cycles.samples, s.cycles.max_bounces,s.cycles.texture_limit_render,s.render.use_simplify,s.render.use_motion_blur)
print("MARQUEURS",[(m.frame,m.name) for m in sorted(s.timeline_markers,key=lambda m:m.frame)][:45])
print("CAMERAS",[(o.name,[round(t,1)for t in o.location]) for o in s.objects if o.type=='CAMERA' and ('inacle' in o.name or 'phère' in o.name)][:21])
print("CYCLES",[(n.name,n.type) for n in s.world.node_tree.nodes][:26])
print("LUMINAIRES",collections.Counter(o.data.type for o in s.objects if o.type=='LIGHT'))
print('CALQUES',[(l.name,l.use,l.use_pass_diffuse_color,l.material_override) for l in s.view_layers])
print('MATERIAUX',len(bpy.data.materials),[(o.name,o.hide_render) for o in s.objects if 'pinacl' in o.name.lower() and o.type=='MESH'][:13])
print("STRUCTURE",[(x.name,x.hide_render)for x in s.collection.children][:29])
for f in (1,39,210,350,398,1050,1240,2130):
    s.frame_set(f)
    print(f,s.camera.name,round(s.view_settings.exposure,3),[(o.name,round(o.data.energy,3),o.hide_render,[round(k,2)for k in o.rotation_euler])for o in s.objects if o.type=='LIGHT' and o.data.type=='SUN'][:5])
