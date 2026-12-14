# Rendu Workbench de la scène de travail ouverte (base_pr3.blend), jamais sauvegardé.
# blender -b base_pr3.blend -P rendre.py -- spec.json
# spec: out, blend (optionnel), fix (script de géométrie appliqué avant rendu), highlight:[objets en rouge], cams:[{id, loc, look, lens, ortho, res}]
import bpy, sys, json, os, time, mathutils, resource, runpy
bpy.context.preferences.system.gl_texture_limit=os.getenv('TEXLIM','CLAMP_1024')
spec=json.load(open(sys.argv[sys.argv.index('--')+1]))
D=bpy.data; sc=bpy.context.scene
if spec.get('materials'):
    with D.libraries.load(spec.get('blend',P)) as (s_,d_): d_.materials=[n for n in spec['materials'] if n in s_.materials]
    print('MATERIAUX',[m.name for m in d_.materials if m],flush=True)
bpy.context.view_layer.update()
fx=spec.get('fix') or []
for f in ([fx] if isinstance(fx,str) else fx):
    t=time.time(); runpy.run_path(f,run_name='__fix__'); print('FIX_APPLIED',f,round(time.time()-t,1),flush=True)
def volume_only(o):
    if o.type!='MESH' or not o.material_slots: return False
    for s in o.material_slots:
        m=s.material
        if not m or not m.node_tree: return False
        outs=[n for n in m.node_tree.nodes if n.type=='OUTPUT_MATERIAL']
        if not outs or outs[0].inputs['Surface'].is_linked or not outs[0].inputs['Volume'].is_linked: return False
    return True
for o in D.objects:
    if volume_only(o): o.hide_render=True
for n in spec.get('hide',[]):
    if n in D.objects: D.objects[n].hide_render=True
if spec.get('highlight'):
    red=D.materials.new('BENCH_rouge'); red.diffuse_color=(1,0.05,0.05,1)
    for n in spec['highlight']:
        o=D.objects.get(n)
        if o and o.type=='MESH':
            o.data=o.data.copy()
            for s in o.material_slots: s.link='OBJECT'; s.material=red
sc.render.engine='BLENDER_WORKBENCH'
sh=sc.display.shading; sh.light='STUDIO'; sh.color_type='TEXTURE'; sh.show_cavity=True; sh.show_shadows=bool(spec.get('ombres',False)); sh.shadow_intensity=spec.get('ombre_int',0.45)
sh.background_type='VIEWPORT' if False else sh.background_type
sc.world=sc.world or D.worlds.new('w'); sc.world.color=(0.55,0.62,0.72)
sc.render.use_simplify=True; sc.render.simplify_subdivision_render=0; sc.render.simplify_child_particles_render=0.0
sc.render.image_settings.file_format='JPEG'; sc.render.image_settings.quality=88
sc.render.resolution_percentage=100; sc.display.render_aa=spec.get('aa','8')
if spec.get('ombres'): sc.display.light_direction=tuple(spec.get('lumiere',(0.45,-0.55,0.70)))
sc.view_settings.view_transform='Standard'; sc.view_settings.look='None'
os.makedirs(spec['out'],exist_ok=True)
tmp=D.objects.new('BENCH_cam',D.cameras.new('BENCH_cam')); sc.collection.objects.link(tmp)
for c in spec['cams']:
    out=os.path.join(spec['out'],c['id']+'.jpg'); t=time.time()
    w,h=c.get('res',[1280,720]); sc.render.resolution_x=w; sc.render.resolution_y=h
    assert w*h<=1280*720 and max(w,h)<=1280
    tmp.location=mathutils.Vector(c['loc'])
    fw=(mathutils.Vector(c['look'])-tmp.location).normalized()
    if c.get('up'):
        up=mathutils.Vector(c['up']); up=(up-fw*up.dot(fw)).normalized(); rt=fw.cross(up)
        tmp.rotation_euler=mathutils.Matrix((rt,up,-fw)).transposed().to_euler()
    else: tmp.rotation_euler=fw.to_track_quat('-Z','Y').to_euler()
    tmp.data.shift_x=c.get('shift',[0,0])[0]; tmp.data.shift_y=c.get('shift',[0,0])[1]
    tmp.data.sensor_width=36; tmp.data.sensor_fit='AUTO'; tmp.data.lens=c.get('lens',35)
    if c.get('ortho'): tmp.data.type='ORTHO'; tmp.data.ortho_scale=c['ortho']
    else: tmp.data.type='PERSP'
    tmp.data.clip_start=c.get('clip',0.5); tmp.data.clip_end=20000
    sh.show_shadows=bool(c.get('ombres',spec.get('ombres',False)))
    if sh.show_shadows: sc.display.light_direction=tuple(c.get('lumiere',spec.get('lumiere',(0.45,-0.55,0.70))))
    sc.camera=tmp; sc.render.filepath=out
    bpy.ops.render.render(write_still=True)
    print('RENDERED',c['id'],round(time.time()-t,1),'MEM',resource.getrusage(resource.RUSAGE_SELF).ru_maxrss//1024,flush=True)
print('BATCH_DONE',flush=True)
