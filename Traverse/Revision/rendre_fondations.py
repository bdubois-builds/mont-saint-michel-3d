"""Paires sur la scène Profondeurs isolée, sans modification du fichier de construction."""
from pathlib import Path
import json
import sys

import bpy
from mathutils import Vector

ICI = Path(__file__).resolve().parent
sys.path[:0] = [str(ICI), str(ICI.parent / 'scripts')]
from crypte_lien import c, h
from fondations import appliquer
from rendre import VUES, poses


def serie(dest, taille=480, echantillons=8, etats=("avant", "apres")):
    bpy.ops.wm.open_mainfile(filepath=str(ICI.parent/'Construction'/'Profondeurs.blend'),
                             use_scripts=False, load_ui=False)
    s = bpy.context.scene
    s.render.engine = 'CYCLES'
    s.render.threads_mode = 'FIXED'
    s.render.threads = 2
    s.render.use_persistent_data = True
    s.render.resolution_percentage = 100
    s.render.image_settings.file_format = 'PNG'
    s.render.image_settings.color_mode = 'RGB'
    s.render.image_settings.color_depth = '8'
    s.cycles.device = 'CPU'
    s.cycles.denoiser = 'OPENIMAGEDENOISE'
    s.cycles.denoising_use_gpu = False
    s.cycles.use_denoising = True
    s.cycles.use_adaptive_sampling = False
    s.cycles.samples = echantillons
    s.cycles.max_bounces = 4
    s.cycles.diffuse_bounces = 3
    s.cycles.seed = 0
    s.cycles.use_animated_seed = False
    photos = {'F%02d'%n: (n,poses[n],VUES['F%02d'%n]) for n in poses}
    photos['F03'] = (3, ((23.03,3.24,1.65),(22.82,-1.37,3.10),14.7,0.), (900,600))
    photos['Quadrilobes'] = (5, ((10.71,-.707,1.62),(10.71,0,.009),34.5,0.), (1,1))
    photos['Rosace'] = (6, ((5.50,-3.341,1.62),(5.50,-2.634,.009),34.5,0.), (1,1))
    # Cycles réactive la caméra du marqueur à chaque rendu. Neutraliser ces marqueurs
    # dans la session temporaire sans enregistrer la scène de construction.
    s.timeline_markers.clear()
    ref = s.camera
    cam = ref.copy()
    cam.data = ref.data.copy()
    s.collection.objects.link(cam)
    s.camera = cam
    if not tuple(etats) in (("avant", "apres"), ("avant",), ("apres",)):
        raise ValueError("Ordre attendu : avant puis apres")
    for etat in etats:
        if etat == 'apres':
            corrections = appliquer()
            assert corrections.get('panneaux') == 2
        dossier = dest/etat
        dossier.mkdir(exist_ok=True, parents=True)
        for nom in ('Quadrilobes','Rosace',*sorted(k for k in photos if k.startswith('F'))):
            n, (loc,cible,focale,decalage), (w,y) = photos[nom]
            reference = next(o for o in s.objects if o.type=='CAMERA' and o.name.startswith('F%02d •'%n) and o!=cam)
            transfo = h if n<=4 else c
            cam.location = transfo(*loc)
            cam.rotation_euler = (Vector(transfo(*cible))-cam.location).to_track_quat('-Z','Y').to_euler()
            cam.data.lens = focale
            cam.data.shift_y = decalage
            s.view_settings.exposure = reference['exposition']
            s.render.resolution_x = round(taille*w/max(w,y))
            s.render.resolution_y = round(taille*y/max(w,y))
            bpy.context.view_layer.update()
            s.render.filepath = str(dossier/(nom+'.png'))
            bpy.ops.render.render(write_still=True)
            assert s.camera == cam, (nom, s.camera.name)
            meta = dict(camera=nom, source='Profondeurs.blend', position=list(cam.location),
                        rotation=list(cam.matrix_world.to_quaternion()), focale=focale, decalage=[0.,decalage],
                        exposition=s.view_settings.exposure, taille=[s.render.resolution_x,s.render.resolution_y],
                        echantillons=echantillons)
            (dossier/(nom+'.json')).write_text(json.dumps(meta, ensure_ascii=False, indent=2)+'\n')


if __name__=='__main__':
    out,*args=sys.argv[sys.argv.index('--')+1:]
    etats = tuple(args[2:]) or ('avant', 'apres')
    if not set(etats) <= {'avant', 'apres'}:
        raise ValueError('Indiquer avant ou apres')
    serie(Path(out).resolve(), *map(int,args[:2]), etats=etats)
