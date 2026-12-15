"""Calcul Cycles, images repérées à partir de zéro. CLI python (module bpy 4.5)."""
import os,sys,time,json,math
from pathlib import Path
import bpy
from mathutils import Quaternion,Vector
sys.path.append(str(Path(__file__).resolve().parent/"cameras"))
from reglages import fixer,regler,soleil

def prise(s,poses,i,motion):
    cam=s.camera
    p=poses[i]
    if motion:
        for ob in (cam,cam.data):ob.animation_data_clear()
        ref=Quaternion(p['rotation'])
        for j in (-1,0,1):
            q=poses.get(i+j,p)
            if max(i,i+j) in (877,1944,2016) and j:q=p
            regler(cam,q)
            rot=Quaternion(q['rotation']);rot.make_compatible(ref)
            cam.rotation_quaternion=rot
            for ob,attrs in ((cam,['location','rotation_quaternion']),(cam.data,['lens','shift_y','shift_x'])):
                for a in attrs:ob.keyframe_insert(data_path=a,frame=398+j)
        for ob in (cam,cam.data):
            ad=ob.animation_data
            for fc in ad.action.layers[0].strips[0].channelbag(ad.action_slot).fcurves:
                for k in fc.keyframe_points:k.interpolation='LINEAR'
                fc.update()
        s.frame_set(398)
    regler(cam,p)
    s.view_settings.exposure=p['expo']
    bpy.context.view_layer.update()
    assert (Vector(p['eye'])-cam.matrix_world.translation).length<.002

def calcul():
    source,name,indices,largeur,hauteur,ech,flou=sys.argv[1:8]
    t0=time.time()
    poses={p['frame']:p for p in json.loads(Path(source+'.json').read_text())}
    ids=[i for e in indices.split(',') for i in (range(*map(int,e.split(':'))) if ':' in e else [int(e)])]
    bpy.ops.wm.open_mainfile(filepath=str(Path(os.getenv('BLEND','scene.blend')).resolve()),use_scripts=False,load_ui=False)
    s=bpy.context.scene
    s.frame_set(398)
    fixer(s)
    soleil(s,'VM')
    r=s.render;c=s.cycles
    r.threads=12
    r.fps=24;r.fps_base=1.
    r.use_compositing=False;r.use_sequencer=False;r.use_stamp=False
    r.use_motion_blur=float(flou)>0
    if r.use_motion_blur:
        r.motion_blur_shutter=float(flou);r.motion_blur_position='CENTER'
        for ob in s.objects:
            if ob.type=='MESH':
                ob.cycles.use_deform_motion=False
                ob.cycles.use_motion_blur=False
    pref=bpy.context.preferences.addons['cycles'].preferences
    pref.compute_device_type=os.environ.get('MOTEUR','OPTIX');pref.refresh_devices()
    for d in pref.devices:d.use=d.type==pref.compute_device_type
    print('GPU',[(d.name,d.type) for d in pref.devices if d.use],flush=True)
    assert sum(d.use for d in pref.devices)==1
    c.device='GPU';c.denoiser='OPTIX';c.denoising_use_gpu=True
    c.texture_limit_render='OFF'
    c.samples=int(ech);c.use_adaptive_sampling=int(ech)>=12
    c.adaptive_min_samples=min(12,c.samples);c.adaptive_threshold=.018
    c.max_bounces=8;c.diffuse_bounces=3;c.glossy_bounces=4
    c.transparent_max_bounces=16;c.transmission_bounces=8
    r.resolution_x=int(largeur);r.resolution_y=int(hauteur)
    r.image_settings.color_depth='16' if int(largeur)>1200 else '8'
    r.image_settings.compression=4
    print('Tournage',name,len(ids),s.view_settings.view_transform,s.view_settings.look,
         'Vitraux',next(n for n in bpy.data.materials['Verre en losange • chœur, triforium et chapelles'].node_tree.nodes if n.label=='Jour diffus à travers les carreaux').inputs['Strength'].default_value,flush=True)
    if os.getenv("VERSANT")=="1":
        import versant
        versant.appliquer(s)
    s.world.cycles.sampling_method='MANUAL'
    s.world.cycles.sample_map_resolution=2048
    if os.getenv("MIROIR")=="1":
        import envol
        envol.miroir(True)
    if os.getenv('PORTES')=='1':
        import portes
        portes.corriger(s)
    if os.getenv('Z')=='1':
        from optique import profondeur
        z=profondeur(s)
    precedent=None
    for i in ids:
        if poses[i]['shot']!=precedent:
            precedent=poses[i]['shot']
            if precedent in ('ogives','large'):
                import final
                getattr(final,precedent)(s)
                if source=="salle":
                    import salle_detail
                    salle_detail.regler(s)
        if os.getenv('Z')=='1':
            z.file_slots[0].path=f'z{name}{i:04d}-'
        target=Path(f'{name}{i:04d}.png')
        if target.is_file() and target.with_suffix('.ok').exists():continue
        t=time.time()
        prise(s,poses,i,r.use_motion_blur)
        if source=="salle" and poses[i]["plan"]=="Le chapiteau":
            cam=s.camera.data
            cam.dof.use_dof=True
            cam.dof.focus_distance=poses[i]['focus']
            cam.dof.aperture_fstop=9.0
        r.filepath=str(target.resolve())
        bpy.ops.render.render(write_still=True)
        target.with_suffix('.ok').write_text(str(target.stat().st_size))
        print('TAKE',name,i,round(time.time()-t,3),round(time.time()-t0,3),flush=True)
if __name__=='__main__':calcul()
