"""Générer le lot local seul, puis l'assembler avec les réserves V33."""
from cours import *
bpy.ops.wm.read_factory_settings(use_empty=True)
with bpy.data.libraries.load(str(src),link=False) as(a,b):
    b.objects=[sol]
terrain=arbre_bvh(b.objects[0])
def altitude(x,y):
    p=terrain.ray_cast(V((x,y,80)),-Z)[0]
    assert p is not None and p.z>10,(x,y,p)
    return p
collection=init()
for i,l in enumerate(lignes[:21]):
    mur(Lot('%02d • '%(i+1)+l[1]),i,altitude)
g=Lot('20 • Têtes et chaînages des murs')
for i,t in [(0,1),(1,1),(2,1),(4,1),(5,0),(6,1),(8,0),(9,0),(9,1),(11,1),(12,1),(13,1),(14,1),(15,1),(17,0),(19,0)]:
    a,d,n,L,h=pose(i);p=a+d*(L*t)
    pilier(g,p,d,h[-1 if t else 0],min(h[-1 if t else 0]-1.03,altitude(p.x,p.y).z-.43),.52 if i!=0 else .625)
g.fin()
print('Pierre',len(journal),inventaire,flush=True)
palier()
jardins(altitude)
cours()
couronne(altitude)
for fn,entete,rows in [('Maillages','objet sommets faces',journal),('Racines','objet surface categorie x y z',appuis),
                       ('Profils','zone mur x y u v dessus base epaisseur longueur',profils)]:
    with open(J/(fn+'.csv'),'w')as f:
        w=csv.writer(f);w.writerow(entete.split());w.writerows(rows)
note('Comptages.json',dict(inventaire))
print('Total',len(journal),sum(p[1]for p in journal),sum(p[2]for p in journal),inventaire,flush=True)
sc=bpy.data.scenes.new('Terrasses • Complément à position absolue')
sc.collection.children.link(collection)
sc.unit_settings.system='METRIC'
bpy.data.libraries.write(str(B/'Ensemble.blend'),{sc},compress=True)
print('Bibliothèque', (B/'Ensemble.blend').stat().st_size)
