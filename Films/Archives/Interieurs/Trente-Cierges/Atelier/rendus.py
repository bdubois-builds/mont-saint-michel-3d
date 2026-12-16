from scene import *
w,n,chem,*v=sys.argv[1:]
bpy.ops.wm.open_mainfile(filepath=str(out/libre),load_ui=False,use_scripts=False)
s=bpy.context.scene
s.render.resolution_x=int(w);s.render.resolution_y=round(int(w)*.5625)
s.render.resolution_percentage=100
s.render.image_settings.file_format='JPEG';s.render.image_settings.color_depth='8';s.render.image_settings.quality=96
s.cycles.samples=int(n);s.cycles.adaptive_min_samples=min(12,int(n));s.cycles.max_bounces=7;s.cycles.diffuse_bounces=4
s.render.use_motion_blur=False;s.render.use_persistent_data=True;s.render.threads_mode='FIXED';s.render.threads=4
path=Path(chem).resolve();path.mkdir(exist_ok=True,parents=True)
for i in v:
    s.camera=next(o for o in s.objects if o.type=='CAMERA' and o.name.startswith('TC • '+i+' •'))
    s.render.filepath=str(path/('TC-'+i+'.jpg'))
    bpy.ops.render.render(write_still=True,scene=s.name)
    print('Vue',i,flush=True)
