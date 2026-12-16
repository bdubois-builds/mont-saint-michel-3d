"""Relevé indépendant de la scène 00. Les mailles ne sont jamais réenregistrées dans le master."""
from repere import *
from mathutils import Matrix,Euler
from hashlib import sha256
from pathlib import Path
import os
p=Path(__file__).resolve().parents[1]
src=Path(os.environ.get('MASTER_TRANSEPT',p.parent/'Niveaux-Nord'/'Mont-Saint-Michel-Nord.blend'))
cache=p/'calculs';cache.mkdir(exist_ok=True)
def charges():
    assert sha256(src.read_bytes()).hexdigest()=='80b13838f0ae7ccdb8c88c6e4c840d8ab83393f0ba32b0787e7007f2abc998d8'
    bpy.ops.wm.open_mainfile(filepath=str(src),load_ui=False,use_scripts=False)
    assert len(bpy.data.libraries)==9 and not any(o.is_missing for o in bpy.data.objects)
    S=bpy.data.scenes
    def scene(j):return next(s for s in S if s.name.startswith('%02d •'%j))
    H=fixe(scene(27).objects['HT • Repère des Hôtes'])
    assert abs(H.translation.z-69.36)<.001
    T=Matrix.Translation((0,0,69.36))@H.inverted()
    from section import couche
    mats={};R=[]
    for o in sorted(scene(0).objects,key=lambda o:o.name):
        if o.type!='MESH' or o.hide_render or not len(o.data.vertices) or o.name.startswith('Atmosphère de l’abbatiale') or not couche(o): continue
        bb=boite(o,T);l,h=bb.min(0),bb.max(0)
        if h[0]<-3 or l[0]>25 or h[1]<-55 or l[1]>-5 or h[2]<67 or l[2]>107:continue
        v,t=geometrie(o,T,True)
        # Recadrage large, sans décimer les triangles.
        q=v[t];tt=t[((q.min(1)<[25,-5,107])&(q.max(1)>[-3,-55,67])).all(1)]
        if not len(tt):continue
        a,inv=np.unique(tt.ravel(),return_inverse=True)
        j=str(len(R));mats[j+'v']=v[a].astype('f');mats[j+'t']=inv.reshape((-1,3)).astype('i')
        R.append([j,o.name,couche(o),np.array(T@fixe(o)).tolist(),[c.name for c in o.users_collection],len(tt)])
    print('Mailles',len(R),sum(q[-1] for q in R))
    (cache/'noms.json').write_text(json.dumps(R,ensure_ascii=False))
    (cache/'HT.json').write_text(json.dumps(np.array(T).tolist()))
    np.savez(cache/'HT.npz',**mats)
if __name__=='__main__':charges()
