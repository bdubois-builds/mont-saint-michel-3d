"""Créer un master dérivé, sans modifier les mouvements ou les lumières du film."""
from pathlib import Path
import sys,hashlib,json
import bpy
import numpy as np
from granite import appliquer,CLE,verifier as verifier_materiaux
def sha(p):
    with p.open('rb')as f:return hashlib.file_digest(f,'sha256').hexdigest()
def charger(f):
    bpy.ops.wm.open_mainfile(filepath=str(f),load_ui=False,use_scripts=False)
    bpy.context.preferences.filepaths.save_version=0
    return bpy.context.scene
def verifier(s):
    absent=[i.name for i in bpy.data.images if i.source=='FILE' and not i.packed_file and not Path(bpy.path.abspath(i.filepath,library=i.library)).is_file()]
    assert not absent and not any(x.is_missing for x in bpy.data.libraries)
    ret=dict(images=len(bpy.data.images),objets=len(s.objects),absentes=absent,duree=[s.frame_start,s.frame_end],monde=s.world.name,animation=[],maillages={},bibliotheques=[l.filepath for l in bpy.data.libraries])
    instant=s.frame_current
    for cadre in [1,131,398,710,1152,1458,1800,2031,2304]:
        s.frame_set(cadre)
        ret['animation'].append([cadre,s.camera.name,[round(x,5)for r in s.camera.matrix_world for x in r],round(s.camera.data.lens,5),s.view_settings.exposure])
    s.frame_set(instant)
    for o in s.objects:
        if o.type!='MESH' or not(o.name in ('Escalier de dentelle','Chevet • pinacles et corbeaux des chapelles','Abbatiale','Châtelet et logis','Merveille','Tribunes et bâtiments monastiques') or o.name.startswith(('Arcs-boutants • ','Pinacle • ','Logis V35 • ','Élévation ','Travée '))):continue
        v=np.empty((len(o.data.vertices),3),'f')
        o.data.vertices.foreach_get('co',v.ravel())
        ret['maillages'][o.name]=hashlib.sha256(v.tobytes()).hexdigest()
    return ret
src=Path(sys.argv[1]).resolve();dest=Path(sys.argv[2]).resolve()
assert not dest.exists()
assert sha(src)=='d46d737ff29713af81c45d334b8dc07daba62d0e3f7380b19e3057e7fd5b5183'
s=charger(src)
inv=verifier(s)
k=s.frame_current
s.frame_set(398)
reprises=appliquer(s)
assert reprises==appliquer(s)
s.frame_set(k)
assert 'FINISHED' in bpy.ops.wm.save_as_mainfile(filepath=str(dest),compress=True,relative_remap=False)
print('Ecrit',dest,dest.stat().st_size)
s=charger(dest)
assert json.loads(s[CLE])==reprises
verifier_materiaux(s,reprises['pierre'])
apres=verifier(s)
assert apres==inv,[x for x in inv if inv[x]!=apres[x]]
bilan=dict(origine=sha(src),master=sha(dest),reprises=reprises,invariants=inv)
(Path(__file__).resolve().parents[1]/'Mesures/master.json').write_text(json.dumps(bilan,ensure_ascii=False,indent=1)+'\n')
print('Contrôles conformes',bilan['master'])
