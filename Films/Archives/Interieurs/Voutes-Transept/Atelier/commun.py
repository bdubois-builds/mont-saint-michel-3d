from repere import *
from mathutils import Matrix,Euler,Vector
from hashlib import sha256
p=root
b=p.parent
src=Path(os.environ.get('SOURCE_VARIANTE',b/'Variante-Cryptes'/'Mont-Saint-Michel-Variante.blend'))
dst=p/'Mont-Saint-Michel-Voutes.blend'
cache=p/'calculs';cache.mkdir(exist_ok=True)
def ouvre(f=src):
    if f==src:assert sha256(src.read_bytes()).hexdigest()=='8238b31549582c5e59c105aaf7a833d55469a41943cb1ffa48b47a1ba02bea13'
    bpy.ops.wm.open_mainfile(filepath=str(f),load_ui=False,use_scripts=False)
    bpy.context.preferences.filepaths.save_version=0
    assert len(bpy.data.libraries)==9 and not any(o.is_missing for o in bpy.data.objects)
def scene(j):return next(s for s in bpy.data.scenes if s.name.startswith('%02d •'%j))
def cadre():
    return fixe(scene(0).objects['Croisée • quatre ogives et œil de cloches']).inverted()
def ref():
    A=fixe(scene(0).objects['Croisée • quatre ogives et œil de cloches']);A[2][3]=0
    return A.inverted()
def piste(j):
    c=scene(j).camera
    fs=sorted([f for f in c.animation_data.action.fcurves if f.data_path in ['location','rotation_euler']],key=lambda f:(f.data_path,f.array_index))
    assert len(fs)==6 and scene(j).frame_start==1 and not c.constraints
    V=ref()@(fixe(c.parent)@c.matrix_parent_inverse if c.parent else Matrix.Identity(4))
    traj=np.array([[f.evaluate(i) for f in fs] for i in range(1,scene(j).frame_end+1)])
    return np.array([[*(V@Vector(r[:3])),*(V.to_3x3()@Euler(r[3:]).to_matrix()@Vector((0,0,-1)))] for r in traj])
