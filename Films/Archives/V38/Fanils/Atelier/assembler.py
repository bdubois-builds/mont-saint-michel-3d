"""Créer un master dérivé, sans modifier les mouvements ou les lumières du film."""
from pathlib import Path
import sys,hashlib,json
import bpy
import numpy as np
from fanils import appliquer,CLE,anciens
from mesurer import triangles,bilan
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
        if o.type!='MESH' or not(o.name in ('Escalier de dentelle','Chevet • pinacles et corbeaux des chapelles','Abbatiale','Châtelet et logis','Merveille','Tribunes et bâtiments monastiques') or o.name.startswith(('Porte des Fanils • ','Fanils • fenêtres du logis','Logis des Fanils • drapeau','Logis des Fanils • arcad','Arcs-boutants • ','Pinacle • ','Logis V35 • ','Élévation ','Travée '))):continue
        v=np.empty((len(o.data.vertices),3),'f')
        o.data.vertices.foreach_get('co',v.ravel())
        ret['maillages'][o.name]=hashlib.sha256(v.tobytes()).hexdigest()
    return ret
src=Path(sys.argv[1]).resolve();dest=Path(sys.argv[2]).resolve()
assert not dest.exists()
assert sha(src)=='6a08f10d3be74573d12da5656bc8dbb7b02e40bc888f5bcec6eb4c9d446b29c9'
s=charger(src)
inv=verifier(s)
k=s.frame_current
s.frame_set(398)
avant=triangles(s.objects[anciens[0]])
reprises=appliquer(s)
assert reprises==appliquer(s)
s.frame_set(k)
assert 'FINISHED' in bpy.ops.wm.save_as_mainfile(filepath=str(dest),compress=True,relative_remap=False)
print('Ecrit',dest,dest.stat().st_size)
s=charger(dest)
assert json.loads(s[CLE])==reprises
s.frame_set(398)
ajouts=[o for o in s.objects if o.get("origine")=="Fanils • restitution extérieure V38"]
assert len(ajouts)==len(reprises['lots'])
for o in ajouts:
    assert not o.hide_render and not o.data.validate()
    assert not any(not m.material for m in o.material_slots)
    assert np.isfinite(triangles(o)).all()
    assert reprises['lots'][o.name.split(' • ',1)[1]]==[len(o.data.vertices),len(o.data.polygons)]
controle=bilan(avant,triangles(s.objects['Les Fanils • Chaux et baies de la grève']),reprises['baies'])
assert controle['total']['points']>300 and len(controle['profils'])>=25
for n in ['aile','pavillon','total']:
    assert controle[n]['points']>100 and controle[n]['apres'][0]<.10 and controle[n]['apres'][0]<controle[n]['avant'][0]
s.frame_set(k)
apres=verifier(s)
inv['objets']+=len(ajouts)
assert apres==inv,[x for x in inv if inv[x]!=apres[x]]
rapport=dict(origine=sha(src),master=sha(dest),reprises=reprises,verifications=apres,mesures=controle)
(Path(__file__).resolve().parents[1]/'Mesures/master.json').write_text(json.dumps(rapport,ensure_ascii=False,indent=1)+'\n')
print('Contrôles conformes',rapport['master'])
