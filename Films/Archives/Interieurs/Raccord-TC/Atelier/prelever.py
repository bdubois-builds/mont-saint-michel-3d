"""Intersection de la zone de raccord avec les mailles du master 00, avant modificateurs."""
import bpy, sys, numpy as np, json, hashlib, os
from pathlib import Path
D=Path(__file__).resolve().parents[1]
TC=D.parent/'Trente-Cierges'
sys.path.insert(0,str(TC/'Atelier'))
from repere import fixe,boite,geometrie
cache=Path(os.environ.get("TC_CACHE",str(D/'calculs')))
cache.mkdir(exist_ok=True)
lo=np.array([-22.,-6.,-1.15])
hi=np.array([17.4,5.9,7.3])
def extraire():
    f=TC/'Mont-Saint-Michel-Trente-Cierges.blend'
    sha=hashlib.sha256(f.read_bytes()).hexdigest()
    assert sha==next(q[:64] for q in (TC/'SHA256SUMS').read_text().splitlines() if q.endswith('  '+f.name))
    bpy.ops.wm.open_mainfile(filepath=str(f),load_ui=False,use_scripts=False)
    s=next(s for s in bpy.data.scenes if s.name.startswith('00 •'))
    t=next(s for s in bpy.data.scenes if s.name.startswith('28 •'))
    l=bpy.data.libraries
    assert len(l)==9 and not [o for o in bpy.data.objects if o.is_missing]
    assert all(Path(bpy.path.abspath(i.filepath)).exists() for i in l)
    b=fixe(t.camera.parent)
    M=b.inverted()
    assert abs(b.translation.z-70.35)<.00005
    s27=next(q for q in bpy.data.scenes if q.name.startswith('27 •'))
    V=fixe(s27.camera.parent)
    P=M@V
    print('TC et MV',np.array(P),V.translation.z)
    assert abs(V.translation.z-b.translation.z)<.001
    maxe=0
    from mathutils import Euler,Vector
    pts=[]
    for j in range(8617,8842):
        fs=sorted([f for f in s27.camera.animation_data.action.fcurves if f.data_path in ('location','rotation_euler')],key=lambda f:(f.data_path,f.array_index))
        assert len(fs)==6
        x,y,z,a,r,c=[f.evaluate(j) for f in fs]
        xyz=P@Vector((x,y,z))
        direction=P.to_3x3()@Euler((a,r,c)).to_matrix()@Vector((0,0,-1))
        pts.append([j,*xyz,*direction])
        if (j-1)%24==0:print('Cadre',j,*np.round([*xyz,*direction],4))
    np.savetxt(cache/'approche.csv',pts,delimiter=',',fmt='%.8f')
    print('Focales',s27.camera.data.lens,t.camera.data.lens)
    m=[]; pack={}
    for o in sorted(s.objects,key=lambda obj:obj.name):
        if o.type!='MESH' or o.hide_render or not len(o.data.vertices): continue
        bb=boite(o,M)
        if not (np.all(bb.max(0)>lo) and np.all(bb.min(0)<hi)):continue
        v,f0=geometrie(o,M,True)
        xyz=v[f0]
        mask=(xyz.max(1)>lo).all(1)&(xyz.min(1)<hi).all(1)
        if not mask.any():continue
        key='o%03d'%len(m)
        ids,inv=np.unique(f0[mask].ravel(),return_inverse=True)
        vs=v[ids]; pack[key+'v']=vs;pack[key+'f']=inv.reshape((-1,3)).astype(np.int32)
        info=[key,o.name,len(inv.ravel())//3,vs.min(0).round(4).tolist(),vs.max(0).round(4).tolist()]
        m.append(info)
        print(key,o.name,info[2],*vs.min(0).round(2),'/',*vs.max(0).round(2))
    np.savez(cache/'zone.npz',**pack)
    (cache/'objets.json').write_text(json.dumps(dict(master=sha,scene=s.name,vers_monde=np.array(b).tolist(),MV_vers_TC=np.array(P).tolist(),mailles=m),ensure_ascii=False))
if __name__=='__main__':extraire()
