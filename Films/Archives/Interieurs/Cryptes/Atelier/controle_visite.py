"""Lecture isolée de la visite complète, comparaison des F-Curves puis des dégagements."""
from pathlib import Path
import bpy,sys,numpy as np
from controle import cadre,parcours
f,csv=map(Path,sys.argv[1:3])
bpy.ops.wm.open_mainfile(filepath=str(f.resolve()),load_ui=True,use_scripts=False)
s,=list(bpy.data.scenes)
assert not bpy.data.libraries and not any(q.is_missing for q in bpy.data.user_map())
assert s.camera and s.camera in list(s.objects) and s.frame_start==1 and s.frame_end==6912
absents=[im.name for im in bpy.data.images if im.source in ('FILE','TILED','SEQUENCE','MOVIE') and not im.packed_file]
print('Bibliothèques liées',len(bpy.data.libraries),'Images externes',absents)
assert not absents
xy=cadre(s)
test=np.loadtxt(csv,delimiter=',',skiprows=1)[:,1:]
erreur=np.max(np.abs(xy-test))
print('Écart absolu maximal avec les poses du master (m ou rad)',erreur)
assert erreur<=.00000051
print('Soleils',[(o.name,o.data.energy) for o in s.objects if o.type=='LIGHT' and o.data.type=='SUN' and not o.hide_render])
assert parcours(s,xy)
print('Visite autonome validée')
