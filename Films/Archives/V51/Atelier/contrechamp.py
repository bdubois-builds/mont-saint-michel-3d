"""Contrôle en perspective du fichier autonome, même cadre que l'étude issue du master."""
from regard import *
import sys
bpy.ops.wm.open_mainfile(filepath=str(D/'Midi-V51.blend'),load_ui=False,use_scripts=False)
sc=bpy.context.scene
sc.camera=sc.objects['Cour • Junghans']
sc.render.resolution_x=900
sc.cycles.samples=4;sc.cycles.max_bounces=3
sc.render.threads_mode='FIXED';sc.render.threads=4
sc.render.image_settings.file_format='JPEG';sc.render.image_settings.quality=97
poser(sc)
sc.render.filepath=str(D/'Images/Extrait-Gaultier.jpg')
bpy.ops.render.render(write_still=True)

