import os,sys,bpy,time
from pathlib import Path
D=Path(__file__).resolve().parents[1]
def filmer(dossier,indices,largeur=768,spp=4,rebonds=4,film=False,offset=0):
    s=bpy.context.scene
    if film or os.getenv('EPREUVE'):
        for o in s.objects:
            if o.type!='CAMERA' and o.animation_data:o.animation_data_clear()
        for m in bpy.data.materials:
            if m.node_tree and m.node_tree.animation_data:m.node_tree.animation_data_clear()
            if not m.library:m.cycles.emission_sampling='NONE'
        s.world.node_tree.animation_data_clear();s.world.cycles.sampling_method='AUTOMATIC'
        s.world.cycles.sample_map_resolution=256;s.cycles.use_light_tree=False
    s.render.resolution_x=largeur;s.render.resolution_y=round(largeur*float(os.getenv("RATIO","0.41875"))/2)*2
    s.cycles.samples=spp;s.cycles.use_adaptive_sampling=False;s.cycles.max_bounces=rebonds
    s.cycles.diffuse_bounces=min(3,rebonds);s.cycles.glossy_bounces=min(2,rebonds)
    s.cycles.transparent_max_bounces=10
    s.render.threads_mode='FIXED';s.render.threads=int(os.getenv('FILS','4'))
    s.render.use_persistent_data=True;s.render.use_simplify=True;s.cycles.texture_limit_render=os.getenv('TEXTURES','1024' if largeur<=1280 else '2048')
    s.render.image_settings.file_format='PNG';s.render.image_settings.compression=12
    if film:s.render.image_settings.file_format='JPEG';s.render.image_settings.quality=97
    out=D/dossier;out.mkdir(exist_ok=True,parents=True)
    for i in indices:
        s.frame_set(i+offset);p=out/('Vue-%03d.'%i+('jpg' if film else 'png'));s.render.filepath=str(p)
        if film and p.is_file() and p.stat().st_size>2000:continue
        t=time.monotonic();bpy.ops.render.render(write_still=True)
        print('CADRE',i,round(time.monotonic()-t,3),round(s.view_settings.exposure,2),flush=True)
