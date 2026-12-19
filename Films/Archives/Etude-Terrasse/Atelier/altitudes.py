"""Recouper les retours LiDAR et la V39 sans ajuster le modèle.
Python 3.11, bpy 4.5, shapely 2.1, laspy[lazrs] 2.7, numpy.
"""
import sys, json, hashlib, csv
from pathlib import Path
from collections import Counter
import numpy as np
import shapely as sh
import laspy, bpy
from laspy.copc import Bounds
from mathutils.bvhtree import BVHTree
root=Path(__file__).resolve().parents[1]
laz=Path(sys.argv[1])
bpy.ops.wm.open_mainfile(filepath=str(root/'Modele/Terrasse-Chevet.blend'),load_ui=False,use_scripts=False)
s=bpy.data.scenes[0]
m=s.objects['Essai • Couverture continue'].data
v=np.array([a.co[:] for a in m.vertices])
p=sh.union_all([sh.Polygon(v[list(f.vertices),:2]) for f in m.polygons])
assert len(p.interiors)==10 and abs(p.area-342.097)<.001
zone=p.buffer(-.4)
with laspy.CopcReader.open(laz) as reader:
    q=reader.query(bounds=Bounds(np.array([367760,6846795,88]),np.array([367796,6846830,98])))
X,Y,Z=np.array(q.x)-367760,np.array(q.y)-6846810,np.array(q.z)
first=np.array(q.return_number)==1
mask=first & sh.contains_xy(zone,X,Y)
z=Z[mask]
def bande(h):
    return (Z>=h-.05001)&(Z<=h+.05001)
centre=float(np.round(np.median(z),2))
bas=mask & bande(centre)
haut=mask & bande(96.09)
est=first & bande(96.09) & (X>22) & (Y>-10) & (Y<18)
# Le deuxième contrôle est indépendant des limites de la couverture.
# Chercher la surface 3D la plus proche parmi TOUS les maillages du chevet.
groupes={}
for o in s.objects:
    if o.type!='MESH': continue
    groupes[o.name]=BVHTree.FromPolygons([o.matrix_world@u.co for u in o.data.vertices],
                                         [f.vertices[:]for f in o.data.polygons])
cat=Counter()
rows=[]
for x,y,h in sorted(zip(X[est],Y[est],Z[est])):
    dist,nom=min((b.find_nearest((x,y,h))[-1],n)for n,b in groupes.items())
    famille='pinacle' if nom.startswith('Pinacle • R') else ('arc' if nom.startswith('Arcs-boutants') else 'autre')
    cat[famille]+=1
    rows.append([round(x+367760,2),round(y+6846810,2),round(h,2),nom,round(dist,3)])
d=root/'Mesures'
d.mkdir(exist_ok=True)
with (d/'Retours-est.csv').open('w',encoding='utf-8') as f:
    w=csv.writer(f,lineterminator='\n')
    w.writerow(['E_L93','N_L93','Z_NGF','objet_le_plus_proche','distance_3D_m'])
    w.writerows(rows)
with laz.open('rb') as f:empreinte=hashlib.file_digest(f,'sha256').hexdigest()
mesure=dict(credit='© IGN, LiDAR HD 25LHDEE, 4 mars 2026, édition du 20 novembre 2026. Licence Ouverte 2.0.',
            dalle=laz.name,sha256=empreinte,origine_L93=[367760,6846810],selection_ngf=[88,98],
            couverture=dict(retrait_m=.40,n=len(z),mediane=centre,plage_90=[round(centre-.05,2),round(centre+.05,2)],
                            n_90=int(bas.sum()),plage_96=[96.04,96.14],n_96=int(haut.sum()),
                            n_90_91=int(((z>=90)&(z<91)).sum()),n_96_97=int(((z>=96)&(z<97)).sum())),
            est=dict(limites_xy=[22,36,-10,18],plage_96=[96.04,96.14],n=len(rows),proximite=cat,
                     mediane_3d_m=round(float(np.median([r[-1] for r in rows])),3),
                     distance_max_pinacle=max(r[-1]for r in rows if r[3].startswith('Pinacle • R'))))
print(mesure)
(d/'Niveaux.json').write_text(json.dumps(mesure,ensure_ascii=False,indent=2)+'\n')
# Coordonnées du plan de contrôle en mètres, sans les autres points du relevé.
plan={'rives':[np.round(np.array(r.coords),3).tolist() for r in [p.exterior,*p.interiors]],
      'points_bas':np.round(np.column_stack((X[bas],Y[bas])),2).tolist(),
      'points_est':[[round(r[0]-367760,2),round(r[1]-6846810,2)] for r in rows]}
(d/'Plan.json').write_text(json.dumps(plan,ensure_ascii=False,separators=(',',':'))+'\n')
