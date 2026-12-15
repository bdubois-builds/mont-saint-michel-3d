from pathlib import Path
import bpy,sys,os
dossier=Path(__file__).resolve().parent.parent
args=sys.argv[sys.argv.index('--')+1:]
scene=Path(os.environ.get('SALLE',dossier/'Salle-des-Chevaliers.blend'))
bpy.ops.wm.open_mainfile(filepath=str(scene),use_scripts=False,load_ui=False)
sc=bpy.context.scene
sc.render.resolution_x=int(args[0])
sc.render.resolution_y=round(sc.render.resolution_x*.625)
sc.cycles.samples=int(args[1])
sc.render.image_settings.file_format='JPEG'
sc.render.image_settings.quality=96
sc.render.use_persistent_data=True
dest=Path(args[2])
dest.mkdir(exist_ok=True,parents=True)
for i in args[3:]:
    sc.camera=next(o for o in sc.objects if o.name.startswith(f'Ch. {int(i):02d} •'))
    sc.render.filepath=str(dest/f'Vue-{int(i):02d}.jpg')
    bpy.ops.render.render(write_still=True)
