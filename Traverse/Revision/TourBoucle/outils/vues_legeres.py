"""Épreuves de contrôle dans une scène allégée : seuls les objets utiles au groupe de vues sont chargés depuis le master
(lecture seule). Soleils, monde, AgX et image 398 repris du master ; réglages Cycles de Traverse/Revision/rendre.py."""
import bpy, sys, json, time, os
from pathlib import Path
from mathutils import Vector, Matrix
src, dest, taille, samples, fgroupes, fvues, freg, groupe, *noms = sys.argv[sys.argv.index('--')+1:]
dest=Path(dest); dest.mkdir(parents=True, exist_ok=True)
G=json.load(open(fgroupes))[groupe]; VUES=json.load(open(fvues)); REG=json.load(open(freg))
def rss(): return int(next(l for l in open('/proc/self/status') if l.startswith('VmRSS')).split()[1])//1024
bpy.ops.wm.read_factory_settings(use_empty=True)
s=bpy.context.scene
veux=set(G['objets'])
with bpy.data.libraries.load(src, link=False) as (de, vers):
    vers.objects=[n for n in de.objects if n in veux]
    vers.worlds=[REG['world']] if REG['world'] in de.worlds else []
print('chargés',len(vers.objects),'sur',len(veux),'RSS',rss(),flush=True)
for o in vers.objects:
    if o is not None: s.collection.objects.link(o)
s.world=vers.worlds[0] if vers.worlds else None
s.frame_set(398)
for arbre in bpy.data.node_groups:
    if arbre.bl_idname!='GeometryNodeTree' or not arbre.name.startswith('Plantations •'): continue
    for n in list(arbre.nodes):
        if n.type!='INPUT_SCENE_TIME': continue
        for prise in n.outputs:
            if not prise.is_linked: continue
            v=arbre.nodes.new('ShaderNodeValue'); t=s.frame_current_final
            v.outputs[0].default_value=t*24/24 if prise.name!='Seconds' else t/24
            for lien in list(prise.links): arbre.links.new(v.outputs[0],lien.to_socket)
        arbre.nodes.remove(n)
for ob in bpy.data.objects:
    if ob.animation_data: ob.animation_data_clear()
for key in bpy.data.shape_keys:
    if key.animation_data: key.animation_data_clear()
for m in bpy.data.materials:
    if m.node_tree and m.node_tree.animation_data: m.node_tree.animation_data_clear()
for L in REG['lumieres']:
    if L['type']!='SUN': continue
    d=bpy.data.lights.new(L['nom'],'SUN'); d.energy=L['energie']; d.color=L['couleur'][:3]
    if L['angle'] is not None: d.angle=L['angle']
    o=bpy.data.objects.new(L['nom'],d); o.matrix_world=Matrix(L['matrice']); s.collection.objects.link(o)
vs=s.view_settings; vs.view_transform=REG['view_transform']; vs.look=REG['look']; vs.gamma=REG['gamma']
r=s.render; c=s.cycles
r.engine='CYCLES'; r.threads_mode='FIXED'; r.threads=2; r.use_persistent_data=True; r.use_motion_blur=False
r.resolution_percentage=100; r.image_settings.file_format='JPEG'; r.image_settings.quality=92; r.image_settings.color_mode='RGB'
c.device='CPU'; r.use_simplify=True; r.simplify_subdivision_render=6; c.texture_limit_render=os.getenv('TEXLIM','2048')
c.denoiser='OPENIMAGEDENOISE'; c.denoising_use_gpu=False; c.use_denoising=True; c.use_adaptive_sampling=False
c.samples=int(samples); c.use_animated_seed=False; c.seed=0
c.use_light_tree=False; c.debug_use_compact_bvh=True; c.debug_use_spatial_splits=False
c.max_bounces=6; c.diffuse_bounces=3; c.glossy_bounces=3; c.transparent_max_bounces=10; c.transmission_bounces=6; c.sample_clamp_indirect=7
optique=bpy.data.cameras.new('Épreuve audit'); oeil=bpy.data.objects.new('Épreuve audit',optique)
s.collection.objects.link(oeil); s.camera=oeil
taille=int(taille)
for nom in (noms or G['vues']):
    v=VUES[nom]; t=time.time()
    pos=list(v['pos'])
    if v.get('sol'):
        ok,pt,*_=s.ray_cast(bpy.context.evaluated_depsgraph_get(),Vector((pos[0],pos[1],300)),Vector((0,0,-1)))
        if ok: pos[2]=pt.z+v['sol']
        print('SOL',nom,ok,round(pos[2],2),flush=True)
    oeil.location=pos
    oeil.rotation_euler=(Vector(v['cible'])-Vector(pos)).to_track_quat('-Z','Y').to_euler()
    optique.type='ORTHO' if v.get('ortho') else 'PERSP'
    if v.get('ortho'): optique.ortho_scale=v['ortho']
    optique.lens=v.get('focale',28); optique.sensor_width=36; optique.clip_start=.1; optique.clip_end=40000; optique.shift_x=0; optique.shift_y=v.get('shift',0)
    vs.exposure=v.get('expo',.1)
    x,y=v.get('format',(3,2))
    r.resolution_x=round(taille*x/max(x,y)); r.resolution_y=round(taille*y/max(x,y))
    bpy.context.view_layer.update()
    r.filepath=str(dest/(nom+'.jpg'))
    bpy.ops.render.render(write_still=True)
    json.dump({'vue':nom,'groupe':groupe,'pos':pos,'cible':v['cible'],'focale':optique.lens,'taille':[r.resolution_x,r.resolution_y],'echantillons':c.samples,
               'exposition':vs.exposure,'objets_charges':len(vers.objects),'secondes':round(time.time()-t,1)},open(dest/(nom+'.json'),'w'))
    print('VUE',nom,round(time.time()-t,1),'RSS',rss(),flush=True)
