# Rendu Workbench du .blend ouvert (jamais sauvegardé). blender -b X.blend -P render.py -- spec.json
# spec: out, exclude:[collections], fix: chemin d'un script appliqué avant rendu (optionnel), cams:[{id, camera|loc+look, lens, ortho, res:[w,h], up}]
import bpy, sys, json, os, time, mathutils, resource, runpy
spec=json.load(open(sys.argv[sys.argv.index('--')+1]))
D=bpy.data; sc=bpy.context.scene
if spec.get('fix'):
    t=time.time(); runpy.run_path(spec['fix'],run_name='__fix__'); print('FIX_APPLIED',round(time.time()-t,1),flush=True)
# Les volumes (brume, atmosphère) sont invisibles en Cycles mais opaques en Workbench : on les masque au rendu.
def volume_only(o):
    if o.type!='MESH' or not o.material_slots: return False
    for s in o.material_slots:
        m=s.material
        if not m or not m.node_tree: return False
        outs=[n for n in m.node_tree.nodes if n.type=='OUTPUT_MATERIAL']
        if not outs or outs[0].inputs['Surface'].is_linked or not outs[0].inputs['Volume'].is_linked: return False
    return True
hidden=[o.name for o in D.objects if volume_only(o)]
for n in hidden: D.objects[n].hide_render=True
print('VOLUMES_HIDDEN',len(hidden),hidden[:12],flush=True)
excl=set(spec.get('exclude',[]))
def walk(lc):
    if lc.name in excl: lc.exclude=True
    for ch in lc.children: walk(ch)
walk(bpy.context.view_layer.layer_collection)
sc.render.engine='BLENDER_WORKBENCH'
sh=sc.display.shading; sh.light='STUDIO'; sh.color_type='TEXTURE'; sh.show_cavity=True; sh.show_shadows=False
sc.render.use_simplify=True; sc.render.simplify_subdivision_render=0; sc.render.simplify_child_particles_render=0.0
sc.render.image_settings.file_format='JPEG'; sc.render.image_settings.quality=90
sc.render.resolution_percentage=100; sc.display.render_aa='8'
sc.view_settings.view_transform='Standard'; sc.view_settings.look='None'; sc.view_settings.exposure=0
sc.render.film_transparent=False
os.makedirs(spec['out'],exist_ok=True)
tmp=D.objects.new('BENCH_cam',D.cameras.new('BENCH_cam')); sc.collection.objects.link(tmp)
for c in spec['cams']:
    out=os.path.join(spec['out'],c['id']+'.jpg'); t=time.time()
    w,h=c.get('res',[1280,720]); sc.render.resolution_x=min(w,1280); sc.render.resolution_y=min(h,1280)
    assert sc.render.resolution_x*sc.render.resolution_y<=1280*720
    if 'camera' in c:
        cam=D.objects[c['camera']]; tmp.matrix_world=cam.matrix_world.copy(); tmp.data.lens=cam.data.lens; tmp.data.sensor_width=cam.data.sensor_width; tmp.data.type='PERSP'
        if 'lens' in c: tmp.data.lens=c['lens']
    else:
        tmp.location=mathutils.Vector(c['loc'])
        tmp.rotation_euler=(mathutils.Vector(c['look'])-tmp.location).to_track_quat('-Z','Y').to_euler()
        tmp.data.sensor_width=36; tmp.data.lens=c.get('lens',35)
        if c.get('ortho'): tmp.data.type='ORTHO'; tmp.data.ortho_scale=c['ortho']
        else: tmp.data.type='PERSP'
    tmp.data.sensor_fit='AUTO'
    tmp.data.clip_start=c.get('clip',0.1); tmp.data.clip_end=20000
    if 'shift' in c: tmp.data.shift_x,tmp.data.shift_y=c['shift']
    else: tmp.data.shift_x=tmp.data.shift_y=0
    sc.camera=tmp; sc.render.filepath=out
    bpy.ops.render.render(write_still=True)
    print('RENDERED',c['id'],round(time.time()-t,1),'MEM',resource.getrusage(resource.RUSAGE_SELF).ru_maxrss//1024,flush=True)
print('BATCH_DONE',flush=True)
