"""Vérification géométrique du vol dans la scène évaluée à l'image 398.
Utiliser Python avec bpy 4.5, NumPy et l'arborescence de Tournage.
"""
from pathlib import Path
import hashlib, sys, json, resource
import bpy
import numpy as np
from mathutils import Quaternion, Vector
from mathutils.bvhtree import BVHTree
BASE=Path(__file__).resolve().parent
T=Path(sys.argv[1]).resolve() if len(sys.argv)>1 else BASE.parent/'Tournage'
from mathutils import Matrix
import portes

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



def verifier():
    poses=[]
    fichiers={}
    for segment in ('envol','ascension','village','nef','final'):
        contenu=(BASE/'cameras'/f'{segment}.json').read_bytes()
        fichiers[segment]=hashlib.sha256(contenu).hexdigest()
        poses.extend(json.loads(contenu))
    assert poses==json.loads((BASE/"vol.json").read_text())
    assert all(p['frame']==i for i,p in enumerate(poses))
    source=T/'Traverse-Tournage.blend'
    bpy.ops.wm.open_mainfile(filepath=str(source),use_scripts=False,load_ui=False)
    scene=bpy.context.scene
    scene.frame_set(398)
    portes.corriger(scene)
    bpy.context.view_layer.update()
    dg=bpy.context.evaluated_depsgraph_get()
    seuil=1.
    points=[];controle=[];suite=[]
    axe=3.
    coupes=(877,1944,2016)
    for i,p in enumerate(poses):
        r=Quaternion(p['rotation'])
        origine=Vector(p['eye'])
        points.append(origine)
        l=p['near']
        z=l*36/p['lens']
        visees=[origine+r@Vector((z*(x+p.get('shift_x',0)),z*(y*1072/2560+p.get('shift_y',0)),-l))
                for x,y in [(0,0),(-.5,-.5),(-.5,.5),(.5,-.5),(.5,.5)]]
        suite.append(i+1<len(poses) and i+1 not in coupes)
        visees.append(Vector(poses[i+1]['eye']) if suite[i] else origine)
        visees.append(origine+r@Vector((z*(p.get("shift_x",0)),z*(p.get("shift_y",0)),-l)).normalized()*axe)
        controle.append(visees)
    print(len(points),'poses',resource.getrusage(resource.RUSAGE_SELF).ru_maxrss,flush=True)
    P=np.array(points)
    A=np.array(controle)
    low=np.minimum(P-seuil,A.min(axis=1))-.0005
    high=np.maximum(P+seuil,A.max(axis=1))+.0005
    mins={p['shot']:[seuil,None,None] for p in poses}
    axiaux={cle:[axe,None,None] for cle in mins}
    obstacles=[]
    voisins=[]
    nombre=candidats=0
    for nom,o,m in objets(scene,dg):
        nombre+=1
        boite=np.array([m@Vector(v) for v in o.bound_box])
        idx=np.flatnonzero(np.all((low<=boite.max(0))&(high>=boite.min(0)),axis=1))
        if not len(idx):continue
        candidats+=1
        mesh=o.data
        co=np.empty((len(mesh.vertices),3),dtype='f')
        mesh.vertices.foreach_get('co',co.ravel())
        co=co@np.array(m.to_3x3(),dtype='f').T+np.array(m.translation,dtype='f')
        tris=np.empty((len(mesh.loop_triangles),3),dtype='i')
        mesh.loop_triangles.foreach_get('vertices',tris.ravel())
        if len(tris)>25000:
            # Prendre l'union des tronçons locaux pour ne pas charger toute la baie.
            mn=np.minimum.reduceat(low[idx],np.arange(0,len(idx),80))
            mx=np.maximum.reduceat(high[idx],np.arange(0,len(idx),80))
            sel=np.zeros(len(tris),bool)
            co_min=np.stack([co[:,j][tris].min(1)for j in range(3)],axis=1)
            co_max=np.stack([co[:,j][tris].max(1)for j in range(3)],axis=1)
            for x,y in zip(mn,mx):
                sel|=(co_max[:,0]>=x[0])&(co_min[:,0]<=y[0])&(co_max[:,1]>=x[1])&(co_min[:,1]<=y[1])&(co_max[:,2]>=x[2])&(co_min[:,2]<=y[2])
            tris=tris[sel]
            del co_min,co_max
        if not len(tris):continue
        u,f=np.unique(tris.ravel(),return_inverse=True)
        arbre=BVHTree.FromPolygons(co[u].tolist(),f.reshape(-1,3).tolist(),all_triangles=True)
        for k in idx:
            i=int(k)
            cle=poses[i]['shot']
            org=points[i]
            loc,_,_,d=arbre.find_nearest(org,seuil)
            if d is not None:
                if d<mins[cle][0]:mins[cle]=[round(d,5),i,nom]
                if d<.2:voisins.append([i,nom,round(d,5)])
            for numero,cible in enumerate(controle[i]):
                if numero<5 and d is None:continue
                v=cible-org
                if v.length<1e-7:continue
                loc,_,_,dist=arbre.ray_cast(org,v.normalized(),v.length)
                if loc is not None:
                    if numero==6:
                        if dist<axiaux[cle][0]:axiaux[cle]=[round(dist,5),i,nom]
                    else:obstacles.append([i,nom,numero,round(dist,6)])
        del arbre
    return dict(poses=len(poses),sha256=fichiers,intervalles=sum(suite),maillages=nombre,candidats=candidats,
                methode='5 sondes du plan proche et 1 segment vers la pose suivante, hors coupes à 877 (verre du triplet), 1944 et 2016. Maillages de la scène et instances de collections à 398, hors instances procédurales. Minima plafonnés à 1 mètre autour de l’œil et 3 mètres sur l’axe caméra.',
                coupes=coupes,minima=mins,minima_sur_axe=axiaux,voisins_moins_de_20cm=voisins,intersections=obstacles)

if __name__=='__main__':
    bilan=verifier()
    (BASE/'controle.json').write_text(json.dumps(bilan,indent=2,ensure_ascii=False)+'\n')
    print(bilan['minima'],bilan['minima_sur_axe'],bilan['voisins_moins_de_20cm'][:18],bilan['intersections'][:18],resource.getrusage(resource.RUSAGE_SELF).ru_maxrss,flush=True)
