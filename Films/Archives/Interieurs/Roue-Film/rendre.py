"""Cycles 4.5 LTS. Un processus par carte visible. Fin comprise, 1 à 360."""
from pathlib import Path
import sys,time,os
import bpy
def calcul(debut,pas,fin):
    bpy.ops.wm.open_mainfile(filepath=str(Path('Roue-15s.blend').resolve()),load_ui=True,use_scripts=False)
    s=bpy.context.scene
    assert s.name=='Roue • Parcours 15 s' and s.render.engine=='CYCLES'
    r=s.render;c=s.cycles
    assert (r.resolution_x,r.resolution_y,r.resolution_percentage,r.fps)==(2560,1072,100,24)
    assert r.image_settings.file_format=='PNG' and r.image_settings.color_depth=='16'
    assert r.use_motion_blur and c.use_denoising and not c.use_animated_seed
    r.threads_mode='FIXED';r.threads=int(os.getenv('FILS',8))
    r.use_sequencer=False;r.use_stamp=False;r.use_persistent_data=True
    if os.getenv('CPU')=='1':
        c.device='CPU';c.denoiser='OPENIMAGEDENOISE'
    else:
        pref=bpy.context.preferences.addons['cycles'].preferences
        pref.compute_device_type='OPTIX';pref.refresh_devices()
        for d in pref.devices:d.use=d.type=='OPTIX'
        print('CARTES',[(d.name,d.type) for d in pref.devices if d.use],flush=True)
        assert sum(d.use for d in pref.devices)==1
        c.device='GPU';c.denoiser='OPTIX';c.denoising_use_gpu=True
    c.samples=int(os.getenv('ECH',96));c.use_adaptive_sampling=True
    c.adaptive_threshold=.014;c.adaptive_min_samples=min(16,c.samples)
    r.image_settings.compression=5
    print('SCENE',bpy.app.version_string,s.name,c.device,c.denoiser,c.samples,s.view_settings.view_transform,flush=True)
    prises=sorted((m.frame,m.camera) for m in s.timeline_markers if m.camera)
    assert [a for a,_ in prises]==[1,145,241]
    # L'intégralité du temps d'exposition appartient au même objectif à chaque coupe.
    s.timeline_markers.clear()
    assert all(not (o.visible_camera or o.visible_glossy or o.visible_transmission) for o in s.objects if o.type=='LIGHT')
    for i in range(debut,fin+1,pas):
        p=Path(f'R{i:04d}.png')
        ok=p.with_suffix('.ok')
        if ok.is_file() and p.is_file() and p.stat().st_size==int(ok.read_text()):continue
        t=time.monotonic()
        s.camera=next(o for a,o in reversed(prises) if i>=a)
        s.frame_set(i);r.filepath=str(p.resolve())
        bpy.ops.render.render(write_still=True,scene=s.name)
        assert p.stat().st_size>65536
        ok.write_text(str(p.stat().st_size))
        print('PRISE',i,'%.2f'%(time.monotonic()-t),p.stat().st_size,s.camera.name,'%.4f'%s.camera.data.dof.focus_distance,flush=True)
    print('FIN',flush=True)

if __name__=='__main__':calcul(*map(int,sys.argv[1:4]))
