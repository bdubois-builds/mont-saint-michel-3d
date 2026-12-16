"""Tester les 768 poses enregistrées et répéter les sondages de l'Atlas."""
from repere import *
from scene import place,master,libre
from mathutils.bvhtree import BVHTree
from bisect import bisect_right
import gc
def index(s,T):
    points=[];faces=[];noms=[];idx=[]
    lo=np.array([-6.3,-5.92,-2.13]);hi=np.array([20.,5.49,7.2])
    for o in sorted(s.objects,key=lambda o:o.name):
        if o.type!='MESH' or o.hide_render or not len(o.data.vertices):continue
        v=boite(o,T)
        if not ((v.min(0)<hi).all() and (v.max(0)>lo).all()):continue
        V,F=geometrie(o,T,True);T3=V[F]
        m=(T3.max(1)>lo).all(1)&(T3.min(1)<hi).all(1)
        if not m.any():continue
        ids,I=np.unique(F[m].ravel(),return_inverse=True)
        noms.append(o.name);idx.append(len(faces))
        faces.extend((I.reshape(-1,3)+len(points)).tolist());points.extend(V[ids].tolist())
    bvh=BVHTree.FromPolygons(points,faces,all_triangles=True)
    def ray(x,y,z,d,lim):
        pt,_,i,r=bvh.ray_cast((x,y,z),d,lim)
        if pt is None:return '',None
        return noms[bisect_right(idx,i)-1],pt.z
    return ray
def sonder(ray):
    t=place().inverted()
    groupes=collections.defaultdict(list)
    with (root/'Sondages-avant.csv').open(encoding='utf-8-sig') as src,(root/'Sondages.csv').open('w',encoding='utf-8-sig') as dst:
        w=csv.writer(dst);r=csv.reader(src)
        w.writerow(next(r)+['Objet après','Z_HT après'])
        for row in r:
            if row[0] not in ['B','Avant-salle']:continue
            x,y,z=t@Vector((float(row[3]),float(row[4]),7.8))
            n,h=ray(x,y,z,(0,0,-1),8.76)
            w.writerow(row+[n,'' if h is None else round(h+.99,3)])
            groupes[row[0]].append([bool(row[5]),bool(n),n.startswith('TC •')])
    for z,vals in groupes.items():note(z,len(vals),'sondes • impacts avant, après, dont TC',*np.sum(vals,axis=0))
def verifier(s,poses,T,complete):
    ray=index(s,T)
    note(s.name,'•',len(s.objects),'objets')
    erreurs=[];sol=[];haut=[]
    for n,(x,y,z) in enumerate(poses,1):
        for u,v in [(0,0),(-.24,0),(.24,0),(0,-.24),(0,.24)]:
            o,h=ray(x+u,y+v,1,(0,0,-1),1.32)
            if h==None or abs(h)>.045:erreurs.append(('sol',n,x,y,h,o))
            else:sol.append(h)
            o,h=ray(x+u,y+v,1,(0,0,1),6.1)
            if h==None or h<1.912:erreurs.append(('hauteur',n,x,y,h,o))
            else:haut.append(h)
        for zo in (.32,.91,z,1.83):
            for j in range(16):
                a=math.pi*j/8
                o,h=ray(x,y,zo,(math.cos(a),math.sin(a),0),.25)
                if h is not None:erreurs.append(('obstacle',n,x,y,h,o))
    note(len(poses),'poses • écart sol',round(min(sol),4),round(max(sol),4),'m • hauteur libre minimale',round(min(haut),3),'m')
    note('Anomalies',len(erreurs))
    if erreurs:
        print(collections.Counter((r[0],r[-1]) for r in erreurs).most_common(18),erreurs[:2],erreurs[-2:],flush=True)
    if complete:sonder(ray)
    return len(erreurs)
def note(*args):
    message=' '.join(map(str,args));print(message,flush=True);result.append(message)
def tester(complete):
    f=master if complete else libre
    bpy.ops.wm.open_mainfile(filepath=str(root/f),load_ui=False,use_scripts=False)
    libs=[l for l in bpy.data.libraries]
    note(f,len(bpy.data.scenes),'scènes •',len(libs),'bibliothèques')
    assert len(bpy.data.scenes)==(32 if complete else 1)
    assert not [l.filepath for l in libs if not l.filepath.startswith('//') or not Path(bpy.path.abspath(l.filepath)).exists()]
    assert not [s.name for s in bpy.data.objects if s.is_missing]
    if not complete:assert not libs
    sc=next(s for s in bpy.data.scenes if s.name.startswith('28 •'))
    T=fixe(sc.camera.parent).inverted()
    poses=sorted([f for f in sc.camera.animation_data.action.fcurves if f.data_path=='location'],key=lambda f:f.array_index)
    assert len(poses)==3 and sc.frame_end==768
    xy=[[f.evaluate(i) for f in poses] for i in range(1,sc.frame_end+1)]
    assert np.max(np.abs(np.array(xy)-np.loadtxt(root/'Trajectoire.csv',delimiter=',',skiprows=1,usecols=(2,3,4))))<.00001
    note('Longueur de la trajectoire',round(np.linalg.norm(np.diff(xy,axis=0),axis=1).sum(),3),'m')
    err=verifier(sc,xy,T,False)
    if complete:
        s=next(s for s in bpy.data.scenes if s.name.startswith('00 •'))
        assert 'TC • Vantail ouvert et balisage' in s.objects
        assert 'MV • Passage oriental et témoin du retour' not in s.objects
        err+=verifier(s,xy,T,True)
    return err
if __name__=='__main__':
    result=[]
    note('Contrôle des maillages de base, sans biseaux. Repère de la salle. Rayons sur cinq axes verticaux et seize directions à quatre hauteurs, rayon de 25 cm.')
    err=tester(False)
    if '--visite' not in sys.argv:err+=tester(True)
    if not err:(root/'Controle.txt').write_text('\n'.join(result)+'\n')
    assert not err,err
