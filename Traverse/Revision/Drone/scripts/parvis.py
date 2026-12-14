"""Recaler les points du parvis de Saint-Pierre sur la géométrie finale, sans modifier le parcours."""
import json
from pathlib import Path
import sys
import bpy
import numpy as np
from mathutils.bvhtree import BVHTree

def sols(dg):
    # Triangles de la scène évaluée dans une boîte entourant la volée et le raccord.
    lo,hi=np.array([98,8,21.2]),np.array([107,15,24.15])
    tris=[]
    def parcourir(c):
        if c.hide_render:return
        for o in c.objects:
            if o.type=='MESH' and not o.hide_render and not o.name.startswith('Atmosphère'):
                yield o
        for a in c.children: yield from parcourir(a)
    for obj in set(parcourir(bpy.context.scene.collection)):
        o=obj.evaluated_get(dg)
        mat=np.asarray(o.matrix_world)
        bbox=np.asarray(o.bound_box)@mat[:3,:3].T+mat[:3,3]
        if np.any(bbox.min(0)>hi) or np.any(bbox.max(0)<lo):continue
        m=o.data
        p=np.empty(len(m.vertices)*3,dtype='f')
        m.vertices.foreach_get('co',p)
        p=p.reshape(-1,3)@mat[:3,:3].T+mat[:3,3]
        m.calc_loop_triangles()
        ids=np.empty(len(m.loop_triangles)*3,dtype='i')
        m.loop_triangles.foreach_get('vertices',ids)
        for lot in np.array_split(ids.reshape(-1,3),len(ids)//240000+1):
            t=p[lot]
            a=t[(t.min(axis=1)<=hi).all(axis=1)&(t.max(axis=1)>=lo).all(axis=1)]
            if len(a):tris.append(a)
    pts=np.vstack(tris).reshape(-1,3)
    return BVHTree.FromPolygons(pts,np.arange(len(pts)).reshape(-1,3),all_triangles=True)

def ajuster(modele,source,dest):
    assert source!=dest
    bpy.ops.wm.open_mainfile(filepath=str(modele),use_scripts=False,load_ui=False)
    assert bpy.data.objects.get('Saint-Pierre • Parvis et fenêtres jumelles')
    arbre=sols(bpy.context.evaluated_depsgraph_get())
    with np.load(source) as f: b=dict(f)
    pas,x0,y0,W,H,N=b['schema'].tolist()
    N=int(N)
    journal=[]
    # La zone est délimitée par le mur de la nef, le terrain modifié et la rue.
    # On conserve chaque étiquette et chaque point praticable de la grille.
    for i in range(round((8-y0)/pas),round((15-y0)/pas)):
        for j in range(round((98-x0)/pas),round((107-x0)/pas)):
            x,y=x0+j*pas,y0+i*pas
            u=(x-95.112)*.99371-(y+4.635)*.112
            v=(x-95.112)*.112+(y+4.635)*.99371
            if not (2.625<u<9.12 and 13.40<v<18.36):continue
            tile=b['tiles'][i//N,j//N]
            if not tile:continue
            for k in (0,1):
                case=tile,k,i%N,j%N
                n=int(b['blocks'][case])
                mm=n&65535
                if not 22200<=mm<=23950: continue
                h=arbre.ray_cast((x,y,24.15),(0.,0.,-1.),2.90)[0]
                if h is None:continue
                z=round(h.z*1000)
                if abs(z-mm)<3:continue
                assert 22000<z<24010 and abs(z-mm)<1080,(x,y,mm,z)
                journal.append([round(x,2),round(y,2),mm,z])
                b['blocks'][case]=(n>>16<<16)+z
    print('Points recalés',len(journal),'écarts mm',np.percentile([v[3]-v[2] for v in journal],[0,10,50,90,100]),flush=True)
    d=dest.parent.parent/'mesures'
    d.mkdir(exist_ok=True,parents=True)
    (d/'parvis.json').write_text(json.dumps(dict(colonnes=['X_m','Y_m','avant_mm','apres_mm'],corrections=journal),ensure_ascii=False)+'\n')
    np.savez_compressed(dest,**b)

if __name__=='__main__': ajuster(*(Path(p).resolve() for p in sys.argv[-3:]))
