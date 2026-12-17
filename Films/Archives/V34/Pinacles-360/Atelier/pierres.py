"""Repères de contrôle issus des quarante objets du master sans modification de celui-ci."""
import sys,bpy,json,collections,math,csv
from pathlib import Path
from mathutils import Vector
from mathutils.bvhtree import BVHTree
D=Path(__file__).resolve().parents[1]
bpy.ops.wm.open_mainfile(filepath=str(Path(sys.argv[-1]).resolve()),load_ui=False,use_scripts=False)
s=bpy.context.scene;s.frame_set(398)
axes={r['id']:r for r in csv.DictReader((D/'Atelier/sommets.csv').open())}
items={}
for o in s.objects:
    if o.type!='MESH' or not o.name.startswith('Pinacle • '):continue
    id=o.name.split(' • ')[-1]
    M=o.matrix_world
    ps=[M@v.co for v in o.data.vertices]
    z=max(v.z for v in ps)
    top=[p for p in ps if z-p.z<.004]
    m=collections.Counter(o.material_slots[p.material_index].name for p in o.data.polygons)
    items[id]=dict(objet=o.name,sommet=[round(y,5)for y in sum(top,Vector())/len(top)],zmax=round(z,5),zmin=round(min(v.z for v in ps),5),faces=dict(m))
print('Objets',len(items),sorted(items),flush=True)
for k in ['E03','R08','R05','I01','E09']:print(k,items.get(k))
(D/'Mesures/pinacles.json').write_text(json.dumps(items,indent=1,ensure_ascii=False)+'\n')
def repere(oeil,ref,cible):
    dx,dy,dz=Vector(cible)-Vector(oeil)
    x,y,z=Vector(ref)-Vector(oeil)
    a=math.atan2(dx,dy)-math.atan2(x,y)
    return (0.5+a/(2*math.pi))%1,0.5-math.atan2(dz,math.hypot(dx,dy))/math.pi
pts=[]
for i,p in enumerate(json.loads((D/'Atelier/postes.json').read_text()),1):
    for id,el in items.items():
        a,b,_=el['sommet']
        for z in (el['zmax']-.82,el['zmax']-1.6,el['zmax']-2.4):
            if z<el['zmin']:continue
            u,v=repere(p['eye'],p['look'],[a,b,z])
            pts.append([i,id,a,b,round(z,5),round(u,7),round(v,7)])
with (D/'Mesures/axes-projetes.csv').open('w')as f:
    w=csv.writer(f);w.writerow(['vue','id','x','y','z','u','v']);w.writerows(pts)
