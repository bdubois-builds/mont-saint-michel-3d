"""Écarts à la surface réellement évaluée, dans le repère local du Mont."""
from ensemble import *
from vues import cadres
from atlas import array
import bpy,csv,bmesh,solides
from mathutils.bvhtree import BVHTree
from repere import monde,local
from pathlib import Path
def nuage():
    g=np.load('ign.npz')
    f=g['feat'];x=g['xyz']*.01
    k=(f[:,0]==6)&(f[:,1]==1)&(x[:,2]>=114.99)&(x[:,2]<159)&(np.linalg.norm(x[:,:2],axis=1)<9.6)
    return x[k],f[k,2]
def combiner(parties):
    v=[];f=[];n=0
    for p,t in parties:
        v.append(p);f.append(t+n);n+=len(p)
    return BVHTree.FromPolygons(np.vstack(v),np.vstack(f),all_triangles=True)
def recueillir(sc,verif=False):
    dg=bpy.context.evaluated_depsgraph_get()
    part={};lignes=[]
    for o in sc.objects:
        if o.name not in cadres and not o.name.startswith('V52 •'):continue
        a=o.evaluated_get(dg);m=a.data;M=np.asarray(a.matrix_world)
        v=array(m.vertices,'co',3,'f')@M[:3,:3].T+M[:3,3]
        t=array(m.loop_triangles,'vertices',3)
        if o.name.startswith('V52 •') and verif:
            assert m.uv_layers.active and o.visible_camera and not o.hide_render
            assert all(i and i.use_nodes for i in m.materials)
            assert np.isfinite(array(m.uv_layers.active.data,'uv',2,'f')).all()
            bm=bmesh.new();bm.from_mesh(m)
            assert all(e.is_manifold and e.is_contiguous for e in bm.edges),o.name
            surf=min(f.calc_area()for f in bm.faces)
            if surf<=1.e-10: print('À reprendre',o.name,surf)
            assert surf>1.e-10 and bm.calc_volume(signed=True)>0,o.name
            bm.free()
            lignes.append(solides.controle(o,m))
        part[o.name]=(v,t)
    assert set(cadres).issubset(part) and len(part)==len(cadres)+NOMS
    if verif:solides.ecrire(lignes)
    return part

def essais(sc):
    p=recueillir(sc,True)
    a=np.load('avant-objets.npz')
    anciens=[(monde(a[str(i)+'ev']),a[str(i)+'et'])for i in [2,3,28,29,30,31,32,41,50]]
    x,bande=nuage();vieux=combiner(anciens)
    da=np.array([vieux.find_nearest(pt)[3]for pt in x])
    del vieux
    actuel=combiner(p.values())
    db=np.array([actuel.find_nearest(pt)[3]for pt in x])
    def stats(l):
        return np.round([np.median(l),np.mean(l),np.percentile(l,90),np.max(l)],5).tolist()
    res={}
    clefs=np.searchsorted([117.,123.,128.19,130.09,133.83,139.68,152.05,154.71],x[:,2])
    liste=['Coyau','Pans','Tambour','Balcon','Lanterne','Clochetons','Aiguille','Hampe','Archange']
    for i,key in enumerate(liste+['Ensemble','Bande 21','Bande 22']):
        s=clefs==i if i<9 else bande>0 if i==9 else bande==i+11
        res[key]=dict(retours=int(s.sum()),V51=stats(da[s]),V52=stats(db[s]))
        print(key,res[key],flush=True)
    with open('Mesures/points.csv','w',newline='')as f:
        wr=csv.writer(f);wr.writerow(['x','y','z_NGF','bande','zone','distance_V51_m','distance_V52_m'])
        for j,pt in enumerate(x):
            wr.writerow([*np.round(pt,2),bande[j],liste[clefs[j]],round(da[j],6),round(db[j],6)])
    Path('Mesures/ecarts.json').write_text(json.dumps(res,ensure_ascii=False,indent=2))
    return actuel,p

def controles(bvh,parties):
    def coord(angle,x,z,d):
        return monde(site(d*cos(angle)-x*sin(angle),d*sin(angle)+x*cos(angle),z))
    tests=[]
    def tir(n,key,p,q,libre=True):
        u=q-p;L=np.linalg.norm(u)
        pt,_,_,d=bvh.ray_cast(p,u/L,L)
        tests.append([n,key,*p,*q,libre,d,(pt is None)==libre])
    for j in range(8):
        a=PAS*(j+.5)
        for z in (130.33,131.,131.72,132.33,132.88):
            for x in (-.159,0.,.159):
                tir('Baie',j+1,coord(a,x,z,2.6),coord(a,x,z,1.38))
        for k in range(-2,3):
            for z in (129.417,129.638,129.746):
                for x in (-.051,.051):
                    u=.372*k+x
                    tir('Balcon',j*5+k+3,coord(a,u,z,2.64),coord(a,u,z,2.174))
        for z in np.arange(134.34,151.8,.23):
            tir('Couverture de la pyramide',j+1,coord(a,0.,z,2.47),coord(a,0.,z,.06),False)
    for i in range(4):
        a=i*pi*.5;z=sommet(i);D=pan(i,z)+.184
        for h in (.071,.235,.409,.56):
            for x in (-.14,0.,.14):
                tir('Lucarne',i+1,coord(a,x,z+h,D+.31),coord(a,x,z+h,D-.48))
                tir('Fond de la lucarne',i+1,coord(a,x,z+h,D+.31),coord(a,x,z+h,D-1.12),False)
        for h in (114.99,115.02,115.092,115.364,116.5):
            for u in np.linspace(-.985,.985,47):
                tir('Raccord de corniche',i+1,coord(a,u*largeur(i,h),h,pan(i,h)+.643),coord(a,u*largeur(i,h),h,pan(i,h)-.743),False)
    with open('Mesures/rayons.csv','w',newline='')as f:
        wr=csv.writer(f);wr.writerow(['zone','n','X','Y','Z','X2','Y2','Z2','vide_attendu','distance_m','ok'])
        wr.writerows(tests)
    checks={g:[sum(bool(l[-1])for l in tests if l[0]==g),sum(l[0]==g for l in tests)]for g in sorted(set(l[0]for l in tests))}
    print('Tests',checks,flush=True)
    for row in [x for x in tests if not x[-1]][:4]:print(row)
    # La base de l’archange et la tige doivent effectivement se rejoindre.
    tige=combiner([parties['V52 • Fût et hampe']])
    statue=combiner([parties['Archange']])
    jonction=tige.overlap(statue)
    print('Jonction archange',len(jonction),flush=True)
    assert jonction
    Path('Mesures/jonctions.json').write_text(json.dumps(dict(tirs=checks,intersection_hampe_archange=len(jonction)),ensure_ascii=False,indent=2))
    assert all(x[-1] for x in tests)
if __name__=='__main__':
    import sys
    if len(sys.argv)==2:
        bpy.ops.wm.read_factory_settings(use_empty=True);sc=bpy.context.scene
        with bpy.data.libraries.load(sys.argv[1],link=False)as (a,b):b.objects=list(cadres)
        for o in b.objects:sc.collection.objects.link(o)
        sc.frame_set(398);construire(sc)
    else:
        bpy.ops.wm.open_mainfile(filepath=str(D/'Cime-V52.blend'),load_ui=False,use_scripts=False)
        sc=bpy.context.scene
    controles(*essais(sc))

