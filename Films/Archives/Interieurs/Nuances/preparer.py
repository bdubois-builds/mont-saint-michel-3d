"""Rendre les corrections éditables dans une copie de la maquette, sans calculer de vidéo."""
from pathlib import Path
import argparse, json, bpy
from reglages import fixer,regler,soleil
from cameras import final
import camera_salle, salle_detail, versant, portes

def ouvrir(source, vue):
    bpy.ops.wm.open_mainfile(filepath=str(source.resolve()),use_scripts=False,load_ui=False)
    s=bpy.context.scene
    s.frame_set(398)
    fixer(s)
    soleil(s,'VM')
    s.render.use_compositing=False
    s.render.use_sequencer=False
    s.render.fps=24
    s.render.fps_base=1
    s.render.resolution_x=2560
    s.render.resolution_y=1072
    s.render.image_settings.color_depth='16'
    s.cycles.texture_limit_render='OFF'
    s.world.cycles.sampling_method='MANUAL'
    s.world.cycles.sample_map_resolution=2048
    if vue=='ouest':
        versant.appliquer(s)
        portes.corriger(s)
        poses=json.loads(Path(__file__).with_name('vol.json').read_text())
        p=poses[475]
        assert p['frame']==475
        regler(s.camera,p)
        s.view_settings.exposure=p['expo']
        s.cycles.samples=40
        s.cycles.use_adaptive_sampling=True
        s.cycles.adaptive_threshold=.018
        s.cycles.adaptive_min_samples=12
        s.cycles.max_bounces=8
        s.cycles.glossy_bounces=4
        s.cycles.transparent_max_bounces=16
        s.cycles.transmission_bounces=8
        s.render.filepath='//Rendus/ouest'
    else:
        final.ogives(s)
        salle_detail.regler(s)
        for m in list(s.timeline_markers):
            s.timeline_markers.remove(m)
        poses=json.loads(Path(__file__).with_name('salle.json').read_text())
        camera_salle.construire(s,poses)
        for frame in (1,97,181,265,360):
            s.frame_set(frame)
            assert s.camera['plan']==poses[frame-1]['plan']
        s.frame_set(1)
    bpy.context.view_layer.update()
    print('Vue prête',vue,s.camera.name,flush=True)
    return s
if __name__=='__main__':
    a=argparse.ArgumentParser(description=__doc__)
    a.add_argument('vue',choices=['salle','ouest'])
    a.add_argument('source',type=Path)
    a.add_argument('copie',type=Path,nargs='?')
    p=a.parse_args()
    if p.copie and (p.copie.exists() or p.copie.suffix!='.blend'):
        a.error('Choisir un nouveau fichier .blend')
    ouvrir(p.source,p.vue)
    if p.copie:
        bpy.ops.wm.save_as_mainfile(filepath=str(p.copie.resolve()),compress=True,copy=True)
