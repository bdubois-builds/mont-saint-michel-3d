
# Rendu Workbench économe en mémoire et en lecture seule : on part d'une scène vide et on LIE
# uniquement les collections et caméras utiles depuis Traverse.blend (jamais sauvegardé).
# blender -b --factory-startup --threads 2 --python render_workbench.py -- spec.json
# spec = {"blend": chemin, "out": dir, "res": [1280,720], "collections": [...], "cams": [{"id":..,"camera":"nom"} | {"id":..,"loc":[x,y,z],"look":[x,y,z],"lens":mm}]}
import bpy, sys, json, os, time, mathutils
spec=json.load(open(sys.argv[sys.argv.index('--')+1]))
if spec.get('list'):
    with bpy.data.libraries.load(spec['blend'],link=True) as (src,dst):
        print('COLLS',json.dumps(sorted(src.collections),ensure_ascii=False)); print('NOBJ',len(src.objects))
    sys.exit(0)
for o in list(bpy.data.objects): bpy.data.objects.remove(o)
sc=bpy.context.scene
import re
norm=lambda s: re.sub(r'\s+',' ',s).strip().lower()
with bpy.data.libraries.load(spec['blend'],link=True) as (src,dst):
    byn={norm(n):n for n in src.objects}
    for c in spec['cams']:
        if 'camera' in c and c['camera'] not in src.objects: c['camera']=byn.get(norm(c['camera']),c['camera'])
    camnames=[c['camera'] for c in spec['cams'] if 'camera' in c]
    dst.collections=[n for n in spec['collections'] if n in src.collections]
    dst.objects=[n for n in camnames if n in src.objects]
    missing=[n for n in spec['collections'] if n not in src.collections]
print('MISSING_COLLS',missing,flush=True)
for col in dst.collections:
    if col: sc.collection.children.link(col)
for ob in dst.objects:
    if ob: sc.collection.objects.link(ob)
excl=set(spec.get('exclude',[]))
def walk(lc):
    if lc.name in excl: lc.exclude=True; print('EXCLUDED',lc.name)
    for ch in lc.children: walk(ch)
walk(bpy.context.view_layer.layer_collection)
sc.render.engine='BLENDER_WORKBENCH'
sh=sc.display.shading
sh.light='STUDIO'; sh.color_type=spec.get('color','TEXTURE'); sh.show_cavity=True; sh.show_shadows=False
sc.render.use_simplify=True; sc.render.simplify_subdivision_render=0; sc.render.simplify_child_particles_render=0.0
sc.render.image_settings.file_format='JPEG'; sc.render.image_settings.quality=88
sc.render.resolution_percentage=100
sc.display.render_aa='5'
os.makedirs(spec['out'],exist_ok=True)
tmp=None
w,h=spec.get('res',[1280,720])
for c in spec['cams']:
    out=os.path.join(spec['out'],c['id']+'.jpg')
    if os.path.exists(out): print('SKIP',c['id']); continue
    t=time.time()
    rw,rh=c.get('res',[w,h]); sc.render.resolution_x=min(rw,1280); sc.render.resolution_y=min(rh,720)
    lcs={}
    def walk2(lc):
        lcs[lc.name]=lc
        for ch in lc.children: walk2(ch)
    walk2(bpy.context.view_layer.layer_collection)
    for n,lc in lcs.items():
        if n in spec.get('collections',[]): lc.exclude = n in c.get('exclude',[])
    if 'camera' in c:
        cam=bpy.data.objects.get(c['camera'])
        if cam is None: print('NOCAM',c['camera'],flush=True); continue
        if 'frame' in c: sc.frame_set(c['frame'])
        if 'clip' in c:  # caméra liée en lecture seule : on copie sa pose dans une caméra temporaire
            if tmp is None:
                tmp=bpy.data.objects.new('BENCH_cam',bpy.data.cameras.new('BENCH_cam')); sc.collection.objects.link(tmp)
            tmp.matrix_world=cam.matrix_world.copy(); tmp.data.lens=cam.data.lens; tmp.data.sensor_width=cam.data.sensor_width
            tmp.data.clip_start=c['clip']; tmp.data.clip_end=20000; cam=tmp
    else:
        if tmp is None:
            tmp=bpy.data.objects.new('BENCH_cam',bpy.data.cameras.new('BENCH_cam')); sc.collection.objects.link(tmp)
        tmp.location=mathutils.Vector(c['loc'])
        tmp.rotation_euler=(mathutils.Vector(c['look'])-tmp.location).to_track_quat('-Z','Y').to_euler()
        tmp.data.lens=c.get('lens',26); tmp.data.sensor_width=36; tmp.data.clip_start=0.1; tmp.data.clip_end=20000
        cam=tmp
    sc.camera=cam
    sc.render.filepath=out
    bpy.ops.render.render(write_still=True)
    info=dict(id=c['id'],camera=cam.name,loc=[round(v,2) for v in cam.matrix_world.translation],rot_deg=[round(v*57.2958,1) for v in cam.matrix_world.to_euler()],lens=round(cam.data.lens,1),sensor=cam.data.sensor_width,secs=round(time.time()-t,1))
    print('RENDERED',json.dumps(info,ensure_ascii=False),flush=True)
    with open(os.path.join(spec['out'],'renders.jsonl'),'a') as f: f.write(json.dumps(info,ensure_ascii=False)+'\n')
print('BATCH_DONE',flush=True)
