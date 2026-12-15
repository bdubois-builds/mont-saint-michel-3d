"""Trois tirages Cycles, indépendants de l'animation, dans le même décor."""
from pathlib import Path
import os,sys,time,hashlib
import bpy

VUES={1:(3840,2400,'01-La-Roue'),3:(2720,1700,'02-Le-Cable'),12:(1800,2520,'03-Le-Palier')}
def fixes(choix):
    bpy.ops.wm.open_mainfile(filepath=str(Path('Roue-15s.blend').resolve()),load_ui=True,use_scripts=False)
    s=bpy.data.scenes['La salle de la Roue'];bpy.context.window.scene=s
    r=s.render;cy=s.cycles
    r.threads_mode='FIXED';r.threads=8
    if os.getenv('CPU')=='1':
        cy.device='CPU';cy.denoiser='OPENIMAGEDENOISE'
    else:
        pref=bpy.context.preferences.addons['cycles'].preferences
        pref.compute_device_type='OPTIX';pref.refresh_devices()
        for d in pref.devices:d.use=d.type=='OPTIX'
        assert sum(d.use for d in pref.devices)==1
        cy.device='GPU';cy.denoiser='OPTIX';cy.denoising_use_gpu=True
    cy.samples=256;cy.use_adaptive_sampling=True;cy.adaptive_threshold=.011
    cy.adaptive_min_samples=32
    r.image_settings.file_format='JPEG';r.image_settings.quality=98
    r.use_motion_blur=False;r.resolution_percentage=100
    assert len([o for o in s.objects if o.type=='LIGHT'])==24
    for i in choix:
        w,h,nom=VUES[i]
        cam=next(o for o in s.objects if o.name.startswith(f'R. {i:02d} • '))
        s.camera=cam
        r.resolution_x=w;r.resolution_y=h
        f=Path(f'L{900+i}.jpg' if os.getenv('TRANSFERT') else nom+'.jpg')
        r.filepath=str(f.resolve());t=time.monotonic()
        bpy.ops.render.render(write_still=True,scene=s.name)
        print('VUE',i,w,h,round(time.monotonic()-t,1),hashlib.sha256(f.read_bytes()).hexdigest(),flush=True)
if __name__=='__main__':fixes([int(x) for x in sys.argv[1:]] or list(VUES))
