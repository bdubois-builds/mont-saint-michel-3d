"""Mesurer les coupes et le mouvement dans l'animation Blender effectivement publiée."""
import bpy,numpy as np,json,sys
from pathlib import Path as P
from sonde import Secteur
from commun import sha,ecrire
from mathutils import Vector
nom=sys.argv[1]
bpy.ops.wm.open_mainfile(filepath=str(P(nom).resolve()),load_ui=False,use_scripts=False)
s=bpy.context.scene
ms=sorted(s.timeline_markers,key=lambda m:m.frame)
routes=json.loads(s['Trajets'])
rapport=[]
assert len(ms)==len(routes)+len(json.loads(s['Vues']))
for r in routes:
    m=next(m for m in ms if m.name=='Marche '+r['id'])
    end=min([x.frame-1 for x in ms if x.frame>m.frame]+[s.frame_end])
    cam=m.camera
    f=cam.animation_data.action.fcurves
    def seq(n,i):
        c=f.find(n,index=i)
        return [c.evaluate(j) for j in range(m.frame,end+1)]
    xyz=np.array([seq('location',i) for i in range(3)]).T
    q=np.array([seq('rotation_quaternion',i) for i in range(4)]).T
    points=np.array(r['points'],float)
    arc=np.r_[0,np.linalg.norm(np.diff(points,axis=0),axis=1).cumsum()]
    t=np.linspace(0,arc[-1],len(xyz))
    centre=np.array([np.interp(t,arc,p)for p in points.T]).T
    ecart=np.max(np.linalg.norm((xyz-centre)[:,:2],axis=1))
    eye=xyz[:,2]-centre[:,2]
    step=np.linalg.norm(np.diff(xyz,axis=0),axis=1)
    tour=np.degrees(2*np.arccos(np.clip(np.abs((q[1:]*q[:-1]).sum(1)),0,1)))
    assert ecart<.0001 and step.max()<.06 and eye.min()>1.37 and eye.max()<1.8
    b=Secteur(s,xyz.min(0)-.65,xyz.max(0)+.65)
    vide=[];coups=[]
    for i,p in enumerate(xyz):
        v,n,j,d=b.b.find_nearest(Vector(p))
        vide.append(d)
        if i:
            vec=p-xyz[i-1];n=np.linalg.norm(vec)
            if n>1e-6:
                hit,ob,d=b.rayon(xyz[i-1],vec/n,n)
                if hit:coups.append([i+m.frame,ob])
    rapport.append(dict(id=r['id'],debut=m.frame,fin=end,images=len(xyz),erreur_xy_mm=round(float(ecart*1000),4),
        vitesse_max_m_s=round(float(step.max()*s.render.fps),3),rotation_max_deg_image=round(float(tour.max()),3),
        distance_surface_min_m=round(float(min(vide)),4),regard_z_min=round(float(eye.min()),4),regard_z_max=round(float(eye.max()),4),contacts=coups))
    print('Test',rapport[-1],flush=True)
ecrire('Controle/cameras.json',dict(scene=sha(nom),fps=s.render.fps,prises=rapport))
assert all(not d['contacts'] and d['distance_surface_min_m']>.025 for d in rapport)
print('FIN')
