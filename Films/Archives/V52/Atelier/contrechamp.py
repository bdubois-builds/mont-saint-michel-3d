"""Deux planches sur l’extrait autonome. La reconstruction des paramètres du cliché est dans optique.py."""
import bpy,sys,json
from mathutils import Matrix
from repere import D
src=D/'Cime-V52.blend'
bpy.ops.wm.open_mainfile(filepath=str(src),load_ui=False,use_scripts=False)
sc=bpy.context.scene;r=sc.render
r.engine='CYCLES';r.threads_mode='FIXED';r.threads=4;r.resolution_percentage=100
r.use_persistent_data=True;r.image_settings.file_format='JPEG';r.image_settings.quality=98
sc.cycles.max_bounces=5;sc.cycles.samples=12;sc.cycles.use_denoising=True
def photo(nom,l,h):
    r.filepath=str(D/'Images'/('Grand-'+nom+'.jpg'))
    r.resolution_x=l;r.resolution_y=h
    bpy.ops.render.render(write_still=True)
info=json.loads((D/'Mesures/optique.json').read_text())
cam=bpy.data.cameras.new('Vue ouest');cam.lens=info['focale_mm_36'];cam.clip_end=1200
o=bpy.data.objects.new(cam.name,cam);sc.collection.objects.link(o);sc.camera=o
o.rotation_euler=Matrix(info['rotation']).to_euler();o.location=info['origine_monde']
photo('Ouest',836,1544)
sc.camera=sc.objects['Lanternon']
photo('Lanternon',1764,1400)
