"""Vérification des seuils dans la scène générale avec la géométrie du Mont."""
from pathlib import Path
import sys,bpy,math,numpy as np,collections
sys.path.insert(0,str(Path(__file__).parent))
from mathutils import Vector as V
from mathutils.bvhtree import BVHTree
from parcours import cadre,NB,NOM_PLAN,H
def index(s,mat,box):
    """Un seul BVH des triangles de la région d'intérêt. Pas d'exclusion des décors de fond."""
    inv=mat.inverted();verts=[];faces=[];noms=[];lo,hi=box
    for ob in s.objects:
        if ob.type!='MESH' or ob.hide_render:continue
        T=np.array(inv@ob.matrix_world);bb=np.array(ob.bound_box)@T[:3,:3].T+T[:3,3]
        if (bb.max(0)<lo).any() or (bb.min(0)>hi).any():continue
        me=ob.data;vs=np.empty(len(me.vertices)*3,'f');me.vertices.foreach_get('co',vs)
        v=vs.reshape((-1,3))@T[:3,:3].T+T[:3,3]
        t=np.empty(len(me.loop_triangles)*3,'i');me.loop_triangles.foreach_get('vertices',t)
        u=t.reshape((-1,3));p=v[u]
        keep=(p.max(1)>lo).all(1)&(p.min(1)<hi).all(1)
        if not keep.any():continue
        ids,tri=np.unique(u[keep].flatten(),return_inverse=True)
        faces.extend((tri.reshape((-1,3))+len(verts)).tolist())
        verts.extend(v[ids].tolist());noms.extend([ob.name]*int(keep.sum()))
    tree=BVHTree.FromPolygons(verts,faces,all_triangles=True)
    print('Géométrie du secteur',len(faces),'triangles')
    def test(p,d=(0,0,-1),length=24):
        _,_,k,r=tree.ray_cast(p,d,length)
        return (r,noms[k]) if r is not None else (999.,'vide')
    return test
def couloir(s,lib,nom,lo,hi,passages,large,hmin):
    rep=s.objects[nom].matrix_world
    print('Parcours',lib,nom,tuple(round(x,3) for x in rep.translation))
    test=index(s,rep,(lo,hi))
    mal=collections.Counter();lim=1e5;cas=None;ok=0;maxpas=0
    last=None
    for i,(p,sol) in enumerate(passages,1):
        x,y,z=p
        for u in (0.,-large,large):
            b,n=test((x,y+u,z));a,m=test((x,y+u,z),(0,0,1))
            if a+b<lim:lim=a+b;cas=(i,round(x,3),round(y+u,3),n,m)
            if abs(z-b-sol)>.234:mal['sol '+n]+=1
            elif a+b<hmin:mal['haut '+m]+=1
            elif a>45:mal['non couvert '+m]+=1;print('Défaut local',round(x,3),round(y+u,3))
            else:ok+=1
            if not u:
                if last is not None:maxpas=max(maxpas,abs(z-b-last))
                last=z-b
                for k in (.255,.71,1.146,1.733):
                    for side in (-1,1):
                        d,c=test((x,y,z-b+k),(0,side,0),large+.006)
                        if d<large:mal['latéral '+c]+=1
        if i>1:
            vec=V(p)-precedent
            for h in (-.716,0,.248):
                d,c=test(precedent+V((0,0,h)),vec.normalized(),vec.length)
                if d<999:mal['frontal '+c]+=1
        precedent=V(p)
    print('Points conformes',ok,'/',len(passages)*3,'écart de sol maximal',round(maxpas,4),'hauteur minimale',round(lim,4),cas)
    print('Anomalies',dict(mal))
    return not mal and maxpas<.248
def verification(f,strict):
    bpy.ops.wm.open_mainfile(filepath=str(Path(f).resolve()),load_ui=True,use_scripts=False)
    s=bpy.context.scene;bpy.context.view_layer.update()
    print('Master',s.name,len(s.objects),'objets',len(bpy.data.scenes),'scènes')
    print('Bibliothèques relatives',[lib.filepath for lib in bpy.data.libraries])
    assert s.name.startswith('00') and len(bpy.data.scenes)==24
    assert all(lib.filepath.startswith('//') and not lib.is_missing for lib in bpy.data.libraries)
    absents=[x.name for x in bpy.data.user_map() if x.is_missing]
    print('Ressources introuvables',len(absents),absents[:4])
    print('Images empaquetées',sum(i.packed_file is not None for i in bpy.data.images))
    assert not absents and not [i for i in bpy.data.images if i.source=='FILE' and not i.packed_file]
    for sc in bpy.data.scenes:
        print(sc.name,len(sc.objects),sc.camera.name if sc.camera else 'sans caméra')
        assert sc.camera and sc.camera in list(sc.objects)
        if sc.name[:2] in ('00','01','02','03'):
            assert s.objects['AQ • Repère du dallage']==sc.objects['AQ • Repère du dallage']
            assert 'CL • Revers ouvert' in sc.objects
            assert 'AU • Cellier • vantaux' not in sc.objects
            assert 'SE • Portillon ouvert sur le palier' in sc.objects
            assert 'Quatorze marches et palier de la descente' not in sc.objects
    # Les deux raccords supplémentaires sont filmés sur les axes testés.
    for nr,fr,ident,y0,x1,x2 in [('19',216,'CL • Repère du Cellier',31.51+1.546-39.98/math.hypot(1,.104),-3.4,2.32),('20',240,'SE • Repère de la chapelle',-1.685,9.4,15.66)]:
        sc=next(s0 for s0 in bpy.data.scenes if s0.name.startswith(nr))
        assert sc.camera.parent==s.objects[ident] and fr==sc.frame_end
        cs=sorted([q for q in sc.camera.animation_data.action.fcurves if q.data_path=='location'],key=lambda f:f.array_index)
        traj=np.array([[q.evaluate(t) for q in cs] for t in range(1,fr+1)])
        assert np.max(np.abs(traj[:,1]-y0))<.001 and abs(traj[0,0]-x1)<.001 and abs(traj[-1,0]-x2)<.001 and np.min(np.diff(traj[:,0]))>0.
        print('Suivi du seuil',nr,fr,'poses sur le trajet mesuré.')
    from escaliers import solmarche
    vol=[(cadre(i)[0],solmarche(cadre(i)[0][0])) for i in range(1,NB+1)]
    a=couloir(s,'Promenoir – Aquilon – galerie','AQ • Repère du dallage',[-4.9,-3.51,-2],[25.7,3.6,13],vol,.296,1.94)
    y=31.51+1.546-39.98/math.hypot(1,.104)
    cell=[((x,y,1.385),0.) for x in np.linspace(-3.4,2.32,191)]
    c=couloir(s,'Cellier – Aumônerie','CL • Repère du Cellier',[-4,y-1.54,-.71],[2.6,y+1.54,9],cell,.289,1.97)
    escal=[]
    for x in np.linspace(9.4,15.66,251):
        h=min(1.,max(0.,(x-11.237)/(7*.261)))*1.167
        escal.append(((x,-1.685,h+1.34),h))
    e=couloir(s,'Saint-Étienne – Roue','SE • Repère de la chapelle',[9,-2.821,-.4],[16.2,-.5,9],escal,.284,1.885)
    print('Traversées contrôlées',sum((a,c,e)),'sur 3')
    if strict:assert a and c and e
if __name__=='__main__':verification(sys.argv[1],len(sys.argv)==2)

