import sys,bpy
from pathlib import Path as P
sys.path.insert(0,'Atelier')
from commun import *
import prises
p,d,w,ech,*ids=sys.argv[1:]
w=int(w);ech=int(ech)
bpy.ops.wm.open_mainfile(filepath=str(P(p).resolve()),load_ui=False,use_scripts=False)
s=bpy.context.scene
actif(s)
pref=bpy.context.preferences.addons['cycles'].preferences
pref.compute_device_type='OPTIX';pref.refresh_devices()
for a in pref.devices:a.use=a.type=='OPTIX'
assert any(a.use for a in pref.devices)
s.timeline_markers.clear();s.animation_data_clear()
prises.reglage(s,json.loads(P('Atelier/vues62.json').read_text()))
qs={q['id']:q for q in json.loads(s['Vues'])}
ids=ids or list(qs)
eyes=np.array([qs[k]['eye']for k in ids])
# Décor rapproché, UNIQUEMENT pour les épreuves de cadrage.
for o in (s.objects if w<1200 else []):
 if o.type not in ('MESH','CURVE') or o.hide_render:continue
 b=np.array([o.matrix_world@Vector(v) for v in o.bound_box])
 if not ((eyes>=b.min(0)-17)&(eyes<=b.max(0)+17)).all(axis=1).any():o.hide_render=True
print('Choix',ids,flush=True)
for k in ids:prises.photo(s,qs[k],w,ech,P(d))
print('FIN')
