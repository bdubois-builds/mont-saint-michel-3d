"""Rendu Cycles 4.5 par flux d'images entrelacés, un processus par carte."""
import os,sys,time,json
from pathlib import Path
import bpy
from optique import profondeur

def calcul():
    depart,pas,fin=map(int,sys.argv[1:4])
    bpy.ops.wm.open_mainfile(filepath=str(Path('Chevaliers-15s.blend').resolve()),load_ui=False,use_scripts=False)
    s=bpy.context.scene
    r=s.render;c=s.cycles
    r.threads_mode='FIXED';r.threads=int(os.getenv('FILS',8))
    r.use_sequencer=False;r.use_stamp=False
    if os.getenv('CPU')!='1':
        pref=bpy.context.preferences.addons['cycles'].preferences
        pref.compute_device_type='OPTIX';pref.refresh_devices()
        for d in pref.devices:d.use=d.type=='OPTIX'
        print('GPU',[(d.name,d.type) for d in pref.devices if d.use],flush=True)
        assert sum(d.use for d in pref.devices)==1
        c.device='GPU';c.denoiser='OPTIX';c.denoising_use_gpu=True
    else:c.device='CPU'
    r.resolution_percentage=int(os.getenv('TAILLE',100))
    c.samples=int(os.getenv('ECH',56))
    c.use_adaptive_sampling=c.samples>=12
    c.adaptive_threshold=.016;c.adaptive_min_samples=min(12,c.samples)
    r.image_settings.compression=4
    z=profondeur(s);z.file_slots[0].path='z'
    prises=sorted((m.frame,m.camera) for m in s.timeline_markers if m.camera)
    assert [a for a,_ in prises]==[1,145,265]
    # Utiliser la même caméra pendant toute la durée de l'obturation à chaque coupe.
    s.timeline_markers.clear()
    assert all(not o.visible_transmission for o in s.objects if o.type=='LIGHT' and o.data.type=='AREA')
    for i in range(depart,fin+1,pas):
        f=Path('c%04d.png'%i)
        marque=f.with_suffix('.ok')
        if marque.is_file() and f.exists():continue
        t=time.monotonic()
        s.camera=next(o for a,o in reversed(prises) if i>=a)
        s.frame_set(i)
        r.filepath=str(f.resolve())
        bpy.ops.render.render(write_still=True)
        assert f.stat().st_size>1000 and Path('z%04d.exr'%i).stat().st_size>1000
        marque.touch()
        print('IMAGE',i,s.camera.name,'%.2fs'%(time.monotonic()-t),flush=True)
    print('FIN',flush=True)
if __name__=='__main__':calcul()
