"""Distance des yeux aux parois, faisceau du plan proche et intervalles entre poses."""
import json,sys
from pathlib import Path
import bpy
import numpy as np
from mathutils import Vector,Quaternion,Matrix
from mathutils.bvhtree import BVHTree
from epreuves import lire,sauver,M

def objets(s,dg):
    def enfants(obj,monde,nom):
        if obj.hide_render or not obj.visible_camera:return
        if obj.type=='MESH':
            o=obj.evaluated_get(dg)
            if len(o.data.polygons):yield nom,o,monde
        if obj.instance_collection:
            c=obj.instance_collection
            parent=monde@Matrix.Translation(-c.instance_offset)
            for elem in c.all_objects:
                yield from enfants(elem,parent@elem.matrix_world,nom+' / '+elem.name)
    for ob in s.objects:
        yield from enfants(ob,ob.evaluated_get(dg).matrix_world.copy(),ob.name)

def controle(s,version):
    s.frame_set(398)
    dg=bpy.context.evaluated_depsgraph_get()
    pistes={'TR':lire('traversee'),**lire('poses-films'+version)}
    for k,v in lire('points-passage').items():
        if v.get('frame'):pistes['V18-'+k[:2]]=[v]
    noms=[];fins=[];yeux=[];suites=[]
    for k,poses in pistes.items():
        for i,p in enumerate(poses):
            oeil=Vector(p['eye'])
            r=Quaternion(p['rotation'])
            l=p.get('near',.035)
            z=l*p.get('capteur',36)/p['lens']
            noms.append((k,p.get('image',p.get('frame'))))
            yeux.append(oeil)
            a=[oeil+r@Vector(((x+p.get('shift_x',0))*z,(y/p['aspect']+p.get('shift_y',0))*z,-l))
                for x,y in [(0,0),(-.5,-.5),(-.5,.5),(.5,-.5),(.5,.5)]]
            suites.append(i+1<len(poses))
            a.append(Vector(poses[i+1]['eye']) if suites[-1] else oeil)
            fins.append(a)
    # Revoir aussi les intervalles reliant les trois couples corrigés.
    for i,(k,_) in enumerate(noms[:-1]):
        if not suites[i] and k in ['VM01','VM03','VM06']:
            fins[i][-1]=yeux[i+1]
            suites[i]=True
    P=np.array(yeux)
    A=np.array(fins)
    low=np.minimum(P-.2,A.min(axis=1))-.0005
    high=np.maximum(P+.2,A.max(axis=1))+.0005
    hit=[]; dist={k:[.2,None,None] for k in pistes};candidats=0;total=0
    for nom,o,m in objets(s,dg):
        total+=1
        b=np.array([m@Vector(v) for v in o.bound_box])
        bmin=b.min(axis=0);bmax=b.max(axis=0)
        num=np.flatnonzero((low[:,0]<=bmax[0])&(high[:,0]>=bmin[0])&
          (low[:,1]<=bmax[1])&(high[:,1]>=bmin[1])&(low[:,2]<=bmax[2])&(high[:,2]>=bmin[2]))
        if not len(num):continue
        candidats+=1
        # Sommets en coordonnées monde pour les échelles non uniformes.
        mesh=o.data
        co=np.empty((len(mesh.vertices),3),dtype=np.float32)
        mesh.vertices.foreach_get('co',co.ravel())
        co=co@np.array(m.to_3x3(),dtype='f4').T+np.array(m.translation,dtype='f4')
        tris=np.empty((len(mesh.loop_triangles),3),dtype=np.int32)
        mesh.loop_triangles.foreach_get('vertices',tris.ravel())
        if not len(tris):continue
        # Enlever les triangles hors du volume englobant des positions concernées.
        if len(tris)>25000:
            mn=low[num].min(axis=0);mx=high[num].max(axis=0)
            sel=np.ones(len(tris),dtype=bool)
            for axis in range(3):
                t=co[:,axis][tris]
                sel &= (t.max(axis=1)>=mn[axis])&(t.min(axis=1)<=mx[axis])
            tris=tris[sel]
            if not len(tris):continue
        unique,indices=np.unique(tris.ravel(),return_inverse=True)
        tree=BVHTree.FromPolygons(co[unique].tolist(),indices.reshape(-1,3).tolist(),all_triangles=True)
        for i in num:
            k,id=noms[i]
            eye=yeux[i]
            loc,_,_,d=tree.find_nearest(eye,.20)
            if loc is not None and d<dist[k][0]:
                dist[k]=[round(d,6),nom,id]
            if d is None and (not suites[i] or (fins[i][-1]-eye).length<.199):continue
            for j,pt in enumerate(fins[i]):
                if j!=5 and d is None:continue
                v=pt-eye
                if v.length<1e-7:continue
                p,_,_,r=tree.ray_cast(eye,v.normalized(),v.length)
                if p is not None:hit.append([k,id,nom,j,round(r,6)])
        del tree
    return dict(positions=len(noms),intervalles=sum(suites),sondes_par_pose=5,maillages=total,candidats=candidats,
        methode='Maillages caméra à 398, instances de collection comprises, hors instances procédurales. Distance plafonnée à 20 cm. Rayons 0 à 4 au plan proche, 5 vers la pose suivante.',
        minima=dist,intersections=hit)
if __name__=='__main__':
    bpy.ops.wm.open_mainfile(filepath=str(Path(sys.argv[1]).resolve()),use_scripts=False,load_ui=False)
    r=controle(bpy.context.scene,sys.argv[3] if len(sys.argv)>3 else '')
    sauver(M/sys.argv[2],r)
    print(r['minima'],len(r['intersections']),r['intersections'][:6],flush=True)
