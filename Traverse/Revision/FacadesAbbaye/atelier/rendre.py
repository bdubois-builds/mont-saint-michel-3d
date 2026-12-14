"""Épreuves comparables avec Blender 4.5 LTS et Cycles sur CPU. Aucune écriture dans le .blend."""
import sys, time, json, os
from pathlib import Path
import bpy

VUES={}
CAMERAS={}
RUES={}

def rendre(dest, taille, samples, noms, formats=None):
    s=bpy.context.scene
    s.frame_set(398)
    for marqueur in s.timeline_markers:
        if marqueur.camera:
            marqueur.camera=None
    s.animation_data_clear()
    cadrer(s)
    # Figer les objets animés (notamment les bannières) sur la même image.
    # Ne pas reconstruire l'accélérateur de rayons pour le vent dans les neuf
    # groupes de végétation. L'instant 398 reste identique sur toutes les vues.
    for arbre in bpy.data.node_groups:
        if arbre.bl_idname!='GeometryNodeTree' or not arbre.name.startswith('Plantations •'):
            continue
        for n in list(arbre.nodes):
            if n.type!='INPUT_SCENE_TIME':
                continue
            for prise in n.outputs:
                if not prise.is_linked:
                    continue
                v=arbre.nodes.new('ShaderNodeValue')
                t=s.frame_current_final
                v.outputs[0].default_value=t*s.render.fps_base/s.render.fps if prise.name=='Seconds' else t
                for lien in list(prise.links):
                    arbre.links.new(v.outputs[0],lien.to_socket)
            arbre.nodes.remove(n)
    for ob in s.objects:
        if ob.animation_data:
            ob.animation_data_clear()
    for key in bpy.data.shape_keys:
        if key.animation_data:
            key.animation_data_clear()
    for m in bpy.data.materials:
        if m.node_tree and m.node_tree.animation_data:
            m.node_tree.animation_data_clear()
    bpy.context.view_layer.update()
    s.render.engine='CYCLES'
    s.render.threads_mode='FIXED'
    s.render.threads=4
    s.render.use_persistent_data=True
    s.render.use_motion_blur=False
    s.render.resolution_percentage=100
    s.render.image_settings.file_format='PNG'
    s.render.image_settings.color_mode='RGB'
    s.render.image_settings.color_depth='8'
    c=s.cycles
    c.device='CPU'
    if taille<=512:
        s.render.use_simplify=True
        s.render.simplify_subdivision_render=6
        c.texture_limit_render='2048'
    c.denoiser='OPENIMAGEDENOISE'
    c.denoising_use_gpu=False
    c.use_denoising=True
    c.use_adaptive_sampling=False
    c.samples=samples
    c.use_animated_seed=False
    c.seed=0
    c.max_bounces=6
    c.diffuse_bounces=3
    c.glossy_bounces=3
    c.transparent_max_bounces=10
    c.transmission_bounces=6
    c.sample_clamp_indirect=7
    dest.mkdir(exist_ok=True,parents=True)
    # Changer seulement la pose d'une caméra de rendu limite les reconstructions de la scène.
    optique=bpy.data.cameras.new('Épreuve temporaire')
    oeil=bpy.data.objects.new('Épreuve temporaire',optique)
    s.collection.objects.link(oeil)
    s.camera=oeil
    dossier=dest
    for nom in noms:
        dest=dossier.parent/'orbite' if (nom.startswith('Large') or nom.isdigit()) else (dossier.parent/'details' if nom.startswith('Detail') else dossier)
        dest.mkdir(exist_ok=True,parents=True)
        t=time.time()
        if os.getenv('REPRISE') and (dest/(nom+'.json')).is_file() and (dest/(nom+'.png')).is_file():
            continue
        cam=s.objects[CAMERAS[nom]]
        if cam is None:
            cam=next(o for o in s.objects if o.type=='CAMERA' and o.name.startswith(nom+' •'))
        oeil.matrix_world=cam.matrix_world
        for prop in ('type','sensor_fit','sensor_width','sensor_height','clip_start','clip_end','lens',
                     'shift_x','shift_y','panorama_type','fisheye_lens','fisheye_fov'):
            setattr(optique,prop,getattr(cam.data,prop))
        s.view_settings.exposure=cam.get('exposition',.1)
        x,y=VUES.get(nom,(16,10))
        rapide=taille<=512 and (nom.startswith('Orbite') or nom in RUES and nom not in ('rue-t095','rue-t096','revue-r089a','maisons-terr-sud'))
        px=min(taille,352) if rapide else taille
        c.samples=min(samples,3) if rapide else samples
        if formats and nom in formats:
            px,c.samples=formats[nom]
        s.render.resolution_x=round(px*x/max(x,y))
        s.render.resolution_y=round(px*y/max(x,y))
        bpy.context.view_layer.update()
        s.render.filepath=str(dest/(nom+'.png'))
        bpy.ops.render.render(write_still=True)
        assert s.camera==oeil,nom
        meta=dict(camera=cam.name,position=list(cam.matrix_world.translation),
                  rotation=list(cam.matrix_world.to_quaternion()),projection=cam.data.type,
                  focale=cam.data.fisheye_lens if cam.data.type=='PANO' else cam.data.lens,
                  decalage=[cam.data.shift_x,cam.data.shift_y],exposition=s.view_settings.exposure,
                  taille=[s.render.resolution_x,s.render.resolution_y],echantillons=c.samples)
        (dest/(nom+'.json')).write_text(json.dumps(meta,ensure_ascii=False,indent=2)+'\n')
        print('VUE',nom,round(time.time()-t,1),flush=True)
