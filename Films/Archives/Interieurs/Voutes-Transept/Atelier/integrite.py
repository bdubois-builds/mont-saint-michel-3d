"""Contrôler en lecture seule dans l'arborescence finale avec les neuf liens montés."""
from profils import *
from trajets import DEC
import hashlib
f=Path(os.getenv("VERIFIER_BLEND",dst))
ouvre(f)
assert len(bpy.data.scenes)==32 and len(bpy.data.libraries)==9
li=json.loads((p/'Bibliotheques.json').read_text())
rel={str(Path(bpy.path.abspath(l.filepath)).resolve().relative_to(f.parent.parent.resolve())) for l in bpy.data.libraries}
assert rel==set(li),(rel,set(li))
assert len(scene(0).objects)==6794
assert all(o.type=='MESH' for o in scene(0).objects if o.name.startswith('VT • Reins et blocage'))
assert sum(o.name.startswith('VT • Reins et blocage') for o in scene(0).objects)==2
n,er=evaluer()
sondes=json.loads((p/'Relecture.json').read_text())
for k in ['TC','SM']:assert sondes[k]['penetrations']==sondes[k]['lacunes_10mm']==0
controles=json.loads((p/'Controle.json').read_text())
for k in ['28','24']:
    for d in ['master','visite']:assert controles[k][d]['alertes']==0
for j in [28,24]:
    a=np.genfromtxt(p/f'Trajet-{j}-master.csv',delimiter=',',usecols=(0,1,2,3),skip_header=1)
    i=a[:,0].astype(int)-1
    v=piste(j)[i,:3]
    assert np.max(np.abs(a[:,1:]-v))<.0001
    if j==24:
        for l,k in DEC.items():assert np.max(np.abs(piste(24)[395:1441]-piste(l)[395+k:1441+k]))<.0002
verif=dict(blender=bpy.app.version_string,sha256=hashlib.sha256(f.read_bytes()).hexdigest(),scenes=len(bpy.data.scenes),objets_scene_00=len(scene(0).objects),liens=len(li),absents=sum(int(o.is_missing) for o in bpy.data.objects),sommets=n,ecart_max=er)
(p/'Livraison.json').write_text(json.dumps(verif,indent=2))
print(verif)
