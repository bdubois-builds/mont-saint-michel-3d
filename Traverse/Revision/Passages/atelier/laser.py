"""Comparaison indépendante aux maxima locaux du LiDAR HD de l'IGN, tuile 0367-6847."""
import sys,csv
from pathlib import Path
import numpy as np
import bpy

def mesurer(scene,out):
    obs=scene.objects
    lignes=[]
    with (out.parent/'references/chevet/lidar_pinacles_chevet.csv').open() as f:
        for q in csv.DictReader(f):
            if q['tier']=='B?':continue
            i=int(q['id'][1:])
            objet='E03' if q['tier']=='C' else ('E' if q['tier']=='A' else 'M')+f'{i+(i>2):02d}'
            o=obs['Pinacle • '+objet]
            co=np.empty((len(o.data.vertices),3),'f')
            o.data.vertices.foreach_get('co',co.ravel())
            t=np.asarray(o.matrix_world)
            v=co@t[:3,:3].T+t[:3,3]
            z=v[:,2].max()
            assert abs(z-o['Sommet du relevé (m)'])<.001
            x,y=np.mean(v[v[:,2]>z-.05,:2],axis=0)
            a,b,h=[float(q[k]) for k in ('x','y','z_tip_NGF')]
            lignes.append(dict(IGN=q['id'],modele=objet,x_modele_m=round(x,3),y_modele_m=round(y,3),
                z_modele_m=round(z,3),x_IGN_m=a,y_IGN_m=b,z_IGN_m=h,
                ecart_plan_m=round(np.hypot(x-a,y-b),3),dz_modele_moins_IGN_m=round(z-h,3)))
    assert len(lignes)==len({e['modele']for e in lignes})==19
    with (out/'pointes-IGN.csv').open('w') as f:
        w=csv.DictWriter(f,fieldnames=list(lignes[0]),lineterminator='\n')
        w.writeheader();w.writerows(lignes)
    return lignes
if __name__=='__main__':
    f=Path(sys.argv[1]).resolve()
    with bpy.data.libraries.load(str(f)) as (x,y):
        y.objects=[n for n in x.objects if n.startswith('Pinacle • ')]
    s=bpy.context.scene
    for obj in y.objects:s.collection.objects.link(obj)
    bpy.context.view_layer.update()
    mesurer(s,f.parent/'mesures')
