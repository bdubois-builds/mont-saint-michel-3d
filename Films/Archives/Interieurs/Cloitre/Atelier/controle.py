"""Vérifie le trajet Blender après réouverture. Rayons aux épaules et au sol dans deux scènes."""
from pathlib import Path
import sys,math,bpy,collections,numpy as np,gc
from mathutils import Vector as V
from mathutils.bvhtree import BVHTree
from bisect import bisect_right
F=24
from mouvement import N
def cadre(s):
    c=s.camera
    fs=sorted([x for x in c.animation_data.action.fcurves if x.data_path in ('rotation_euler','location')],key=lambda x:(x.data_path,x.array_index))
    assert len(fs)==6
    return np.array([[f.evaluate(i) for f in fs] for i in range(1,s.frame_end+1)],float)
def fixe(o):
    # Transformation de base des objets hors de la couche affichée.
    if o.parent:return fixe(o.parent)@o.matrix_parent_inverse@o.matrix_basis
    return o.matrix_basis.copy()
def index(s,mat,structure=False,debut_seul=False):
    inv=mat.inverted();verts=[];faces=[];debut=[];noms=[]
    # Découpage spatial autour de l'itinéraire. Aucun tri par nom ou matériau.
    boites=[((-56.,-63.,-5.),(-27.,-52.,5.7)),((-58.,-56.,-5.),(-49.,-32.,6.1)),
            ((-58.,-39.,-3.),(-26.,-24.,7.91)),((-32.,-32.,-2.1),(-15.,-1.,8.1)),
            ((-35.,-6.,-10.),(-24.,1.,7.91)),((-35.,-11.,-10.),(27.,-1.,-.51))]
    if debut_seul:boites=[((-35.,-63.,-2.7),(-17.,-47.,5.7)),((-23.,-57.,-1.7),(27.,-32.,8.7))]
    if debut_seul==2:
        boites=[((.15,-24.,-2.15),(38.,-1.,8.2)),((1.,-21.,2.),(17.,-12.,12.65)),((3.,-44.,-.35),(25.,-20.,8.75))]
    if debut_seul==3:
        boites=[((-.5,-22.1,-2.1),(38.,.5,21.5))]
    if debut_seul==4:
        boites=[((-3.40,-17.84,7.70),(28.4,-5.42,20.0))]
    for ob in s.objects:
        if ob.type!='MESH' or ob.hide_render:continue
        T=np.array(inv@(fixe(ob) if structure else ob.matrix_world))
        local=np.array(ob.bound_box)
        if structure and np.all(local==-1):
            points=np.empty(len(ob.data.vertices)*3,'f')
            if not len(points):continue
            ob.data.vertices.foreach_get("co",points)
            co=points.reshape(-1,3)
            from itertools import product
            local=np.array(list(product(*zip(co.min(0),co.max(0)))))
        bb=local@T[:3,:3].T+T[:3,3]
        qq=[q for q in boites if not ((bb.max(0)<q[0]).any() or (bb.min(0)>q[1]).any())]
        if not qq:continue
        me=ob.data;vs=np.empty(len(me.vertices)*3,'f');me.vertices.foreach_get('co',vs)
        v=vs.reshape((-1,3))@T[:3,:3].T+T[:3,3]
        t=np.empty(len(me.loop_triangles)*3,'i');me.loop_triangles.foreach_get('vertices',t)
        u=t.reshape((-1,3));p=v[u]
        l,h=p.min(1),p.max(1)
        keep=np.logical_or.reduce([(h>a).all(1)&(l<b).all(1) for a,b in qq])
        if not keep.any():continue
        ids,tri=np.unique(u[keep].flatten(),return_inverse=True)
        debut.append(len(faces));noms.append(ob.name)
        faces.extend((tri.reshape((-1,3))+len(verts)).tolist());verts.extend(v[ids].tolist())
    print('Secteur contrôlé',len(faces),'triangles',flush=True)
    tree=BVHTree.FromPolygons(verts,faces,all_triangles=True)
    def test(p,d=(0,0,-1),lim=72):
        _,_,k,r=tree.ray_cast(p,d,lim)
        return (r,noms[bisect_right(debut,k)-1]) if r is not None else (999.,'vide')
    return test
def verif(s,xy,structure=False,secteur=None):
    print('Scène',s.name,len(s.objects),'objets')
    bpy.context.window.scene=s;bpy.context.view_layer.update()
    m=s.objects['Chevaliers • repère de la Merveille'].matrix_world.copy()
    test=index(s,m,structure,xy[0,0]>0 if secteur is None else secteur)
    def t3(p):return tuple(round(float(a),3) for a in p)
    def erreur(key,data):pb[key].append((i,*data))
    pb=collections.defaultdict(list)
    rap=np.linalg.norm(np.diff(xy[:,:3],axis=0),axis=1)*24.
    rot=np.max(np.abs(np.diff(xy[:,3:],axis=0)),axis=1)*24*180/math.pi
    print('Caméra',len(xy),'images. Distance',round(sum(rap)/24,2),'m. Vitesse maxi',round(rap.max(),3),'m/s, image',np.argmax(rap)+2)
    print('Rotation max.',round(rot.max(),3),'°/s, image',np.argmax(rot)+2)
    radial=(999.,)
    angles=[V((math.cos(j*math.pi/8),math.sin(j*math.pi/8),0)) for j in range(16)]
    sol=None;libre=(999.,);ecran=(999.,);step=(0.,);minp=(999.,);maxp=(0.,)
    for i,(*p,a,b,c) in enumerate(xy,1):
        X=V(p);u=V((math.cos(c),math.sin(c),0.))
        d=V((-math.sin(a)*math.sin(c),math.sin(a)*math.cos(c),-math.cos(a)))
        r,k=test(X,d)
        if r<ecran[0]:ecran=(r,k,i)
        if r<.29:erreur('focale '+k, (t3(X),r))
        for j in [0,-1,1]:
            Y=X+u*(j*.262)
            pied,n=test(Y)
            toit,m0=test(Y,(0,0,1))
            haut=pied+toit
            if haut<libre[0]:libre=haut,n,m0,i,t3(Y)
            if pied<minp[0]:minp=pied,n,i,t3(Y)
            if pied>maxp[0]:maxp=pied,n,i,t3(Y)
            if pied<1.065 or pied>1.896:erreur('sol '+n,(j,t3(Y),round(pied,2)))
            if haut<1.9 or toit==999:erreur('plafond '+m0,(j,t3(Y),round(haut,2)))
            if j:continue
            z=X.z-pied
            if sol is not None:
                if abs(z-sol)>step[0]:step=(abs(z-sol),n,i,t3(X))
                if abs(z-sol)>.224:erreur('ressaut '+n,(t3(Y),round(z-sol,3)))
                vv=X-ancien
                if vv.length>1e-6:
                    for up in (-.83,-.266,.0,.232):
                        rl,nom=test(ancien+V((0,0,up)),vv.normalized(),vv.length)
                        if rl<999:erreur('frontal '+nom,(t3(Y),round(rl,3)))
            for up in (.259,.81,1.26,1.683):
                for side in (-1,1):
                    dist,nom=test((X.x,X.y,z+up),u*side,.259)
                    if dist<999:erreur('latéral '+nom,(up,t3(Y),dist))
            if xy[0,0]>0 or secteur==4:
                for rise in (.361,.864,1.31,1.619):
                    for direction in angles:
                        r,n=test((X.x,X.y,z+rise),direction,.74)
                        if r<radial[0]:radial=(r,n,i,rise,t3(X))
            sol=z;ancien=X
    if radial[0]<999:print('Dégagement radial minimal sur seize directions et quatre hauteurs',radial)
    print('Hauteur libre minimale',libre,'\nRessaut maximal',step,'\nHauteurs optiques',minp,maxp,'\nObjet le plus proche en visée',ecran)
    print('Contrôles',3*len(xy),'paires de rayons au sol et au plafond.',len(pb),'types d’écarts')
    for k,l in sorted(pb.items()):
        print('Écart',k,len(l),l[0],l[len(l)//2],l[-1])
    return not pb and radial[0]>=.262 and rap.max()<1.91 and rot.max()<55.
def parcours(s,xy):
    print('Galerie, seuil occidental et réfectoire, images 1 à',N+24)
    seuil=verif(s,xy[:N+24],True,4);gc.collect()
    xy=xy[N:]
    print('Réfectoire et retour des Hôtes, images 1 à',2208+24)
    depart=verif(s,xy[:2208+24],True,3);gc.collect()
    xy=xy[2208:]
    # Les trois secteurs se recouvrent sur une seconde à chaque raccord.
    print('Départ de la salle des Hôtes, images 1 à',1608)
    h=verif(s,xy[:1608],True,2);gc.collect()
    xy=xy[1584:]
    print('Scène 24, images 1 à 1848')
    a=verif(s,xy[:1848],True);gc.collect()
    print('Images 1825 à 6912, numéros de la scène 23')
    b=verif(s,xy[1824:],True);gc.collect()
    return seuil and depart and h and a and b
def verifier(f,strict=True):
    bpy.ops.wm.open_mainfile(filepath=str(Path(f).resolve()),load_ui=True,use_scripts=False)
    scenes=list(bpy.data.scenes);print('Blender',bpy.app.version_string,len(scenes),'scènes')
    print('Liens',[(k.filepath,k.is_missing) for k in bpy.data.libraries])
    absents=[q.name for q in bpy.data.user_map() if q.is_missing]
    print('Ressources manquantes',len(absents),absents[:6])
    assert not absents and len(scenes)==31 and all(s.camera and s.camera in list(s.objects) for s in scenes)
    s=next(s for s in scenes if s.name.startswith('27 •'));xy=cadre(s)
    assert s.render.fps==24 and s.frame_end==N+10704
    for sc in scenes:
        if sc.name[:2] in ('00','27'):
            assert 'HT • Repère des Hôtes' in sc.objects and 'MV • Repère commun' in sc.objects and 'Ouest • retour de la galerie' not in sc.objects
    ancien=next(sc for sc in scenes if sc.name.startswith('26 •'))
    assert np.array_equal(cadre(ancien),xy[N:])
    assert min(k.frame for k in ancien.timeline_markers)==1
    assert all(next(q.frame for q in s.timeline_markers if q.name==k.name)==N+k.frame for k in ancien.timeline_markers)
    for sc in (s,next(u for u in scenes if u.name.startswith('00 •'))):
        assert 'CL • Intrados du passage' in sc.objects
        assert 'CL • Dalles du seuil' in sc.objects
        assert len([o for o in sc.objects if o.name.startswith('Écoinçon •')])>=40
    assert 'CL • Intrados du passage' not in ancien.objects
    assert len([o for o in s.objects if o.type=='LIGHT' and o.data.type=='SUN' and not o.hide_render])==1
    for sc in (s,ancien):
        assert sc.world.node_tree.animation_data.action and sc.animation_data.action
    def ciels(sc):
        return (sc.world.node_tree.animation_data.action.fcurves[0],sc.animation_data.action.fcurves[0])
    for apres,avant in zip(ciels(s),ciels(ancien)):
        delta=max(abs(avant.evaluate(i)-apres.evaluate(i+N)) for i in range(1,10705))
        print('Correspondance',avant.data_path,'écart maximal',delta)
        assert delta<.0001
    print('10704 poses de la scène 26 conservées à l’identique')
    a=parcours(s,xy)
    b=parcours(next(s for s in scenes if s.name.startswith('00 •')),xy)
    print('Validité des deux parcours',a,b)
    if strict:assert a and b
    return xy
if __name__=='__main__':
    import argparse
    args=argparse.ArgumentParser()
    args.add_argument('fichier')
    args.add_argument('--trajet',type=Path)
    args.add_argument('--structure',action='store_true')
    args.add_argument('--diagnostic',action='store_true')
    opts=args.parse_args()
    if opts.structure:
        bpy.ops.wm.open_mainfile(filepath=str(Path(opts.fichier).resolve()),load_ui=True,use_scripts=False)
        s=next(s for s in bpy.data.scenes if s.name.startswith('27 •'));xy=cadre(s)
        print('Contrôle complémentaire des matrices locales et des parents hors couche active')
        assert parcours(next(s for s in bpy.data.scenes if s.name.startswith('00 •')),xy)
        print('Structure validée')
    else:xy=verifier(opts.fichier,not opts.diagnostic)
    if opts.trajet:
        np.savetxt(opts.trajet,np.column_stack([np.arange(1,len(xy)+1),xy]),delimiter=',',
                   header='image,x_m,y_m,z_m,rx_rad,ry_rad,rz_rad',comments='',fmt=['%d']+['%.6f']*6)
