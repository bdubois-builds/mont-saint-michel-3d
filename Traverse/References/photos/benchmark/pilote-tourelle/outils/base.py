# Construit la scène de travail : collections utiles de Traverse.blend (main) + scripts de la PR #3, enregistrée à part.
import bpy, sys, runpy, time, math, numpy as np
sys.path.insert(0,'/workspace/msm-pilot/tools'); from charger import charger
B='/workspace/msm-assets/maquette/Traverse/Traverse.blend'
charger(["Abbaye","Église haute","Abbatiale • chœur flamboyant","Portails et passage du cloître","Relief","Remparts","Couvertures • faîtages, solins et zinc","Patine • maçonnerie en relief","Baie et lumières"],chemin=B)
for f in ['/workspace/msm-pilot/deps/tour_croisee.py','/workspace/msm-pilot/deps/bras_transept.py']:
    t=time.time(); runpy.run_path(f,run_name='__fix__'); print('FIX',f,round(time.time()-t,1),flush=True)
bpy.ops.outliner.orphans_purge(do_recursive=True)
bpy.ops.wm.save_as_mainfile(filepath='/workspace/msm-pilot/work/base_pr3.blend',compress=False)
print('SAVED',flush=True)
