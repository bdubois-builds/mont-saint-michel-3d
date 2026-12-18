"""Contrôles de visibilité, hauteur libre et jonctions sur les surfaces évaluées."""
from ensemble import *
from inventaire import objets
from atlas import array
from mathutils.bvhtree import BVHTree
import csv
def sous_ensemble(sc,bas,haut,sans=()):
    dg=bpy.context.evaluated_depsgraph_get()
    trees=[]
    for o in objets(sc):
        if o.type!='MESH' or o.name=='Atmosphère de l’abbatiale':continue
        a=o.evaluated_get(dg);m=a.data;M=np.asarray(a.matrix_world)
        bb=np.array(a.bound_box)@M[:3,:3].T+M[:3,3]
        if (bb.max(0)<bas).any()or(bb.min(0)>haut).any():continue
        p=array(m.vertices,'co',3,'f')@M[:3,:3].T+M[:3,3]
        f=array(m.loop_triangles,'vertices',3)
        if not len(f):continue
        ok=((p[f].max(1)>bas)&(p[f].min(1)<haut)).all(1)
        if not ok.any():continue
        j,inv=np.unique(f[ok].ravel(),return_inverse=True)
        trees.append((o.name,BVHTree.FromPolygons(p[j].tolist(),inv.reshape(-1,3).tolist(),all_triangles=True)))
    def lancer(p,dir,limite):
        hit='vide'
        for name,tree in trees:
            q,_,k,t=tree.ray_cast(p,dir,limite)
            if q is not None and t<limite:hit,limite=name,t
        return hit,limite
    return lancer

def sondes(sc):
    from oratoire import A,B,C,axe
    from collections import Counter
    lancer=sous_ensemble(sc,[-30,-28,79.9],[5,-6,96.7])
    lignes=[]
    def tir(nom,v,a,b,cible):
        a,b=monde(a),monde(b)
        r=b-a;longueur=np.linalg.norm(r)
        o,d=lancer(a,r/longueur,longueur)
        lignes.append([nom,v,*a,*b,o,d,o.startswith(cible)])
    for k,(a,b,n)in enumerate(((A,B,4),(B,C,6))):
        l,at=axe(a,b);e=.439 if k==0 else .402
        for i in range(n):
            for z in (80.523,81.035,81.57):
                for x in (-.179,0.,.179):
                    def cote(d):
                        u,h,y=at(e+(l-e*2)*(i+.5)/n+x,z,d)
                        return [u,-y,h]
                    tir('Ouest' if k==0 else 'Sud',i+1,cote(.425),cote(-.728),'vide')
    groupes=[('Clair-étage',CENTRES,91.47,94.871,7.14,5.34,('Tripartition','V51 • 04')),
             ('Collatéral',(-20.07344,-14.34862,-8.6238),81.80,85.393,11.13,9.915,('Bas-côté','V51 • 04'))]
    for nom,centres,bas,haut,d,D0,cibles in groupes:
        for i,c in enumerate(centres):
            for x in (-.42,-.23,.03,.23,.42):
                for z in np.linspace(bas+.196,haut+.38,9):
                    tir(nom,i+1,[x+c,-d,z],[x+c,-D0,z],cibles)
    for x in (-.42,-.23,.03,.23,.42):
        for z in np.linspace(87.62,90.45,9):
            tir('Orgue',1,[-6.65,-17.061-x,z],[-5.06,-17.061-x,z],('Bras sud','Verrières'))
    with open(D/'Mesures/sondes.csv','w',newline='')as f:
        w=csv.writer(f);w.writerow(('zone','baie','x1','y1','z1','x2','y2','z2','surface','distance','conforme'));w.writerows(lignes)
    tab={}
    for titre in dict.fromkeys(a[0] for a in lignes):
        c=[v for v in lignes if v[0]==titre]
        tab[titre]=dict(rayons=len(c),libres_ou_vitrail=sum(v[-1]for v in c),autres=Counter(v[-3]for v in c if not v[-1]))
    (D/'Mesures/parcours.json').write_text(json.dumps(tab,ensure_ascii=False,indent=2))
    print(tab)

