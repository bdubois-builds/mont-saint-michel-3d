"""Deux angles rentrants du chemin de ronde. Mesures et coupes en coordonnées monde."""
import bmesh
import numpy as np

OUVRAGE = 'Courtines et mâchicoulis'
# Centres des couvertines successives sur la géométrie évaluée de V64.
# Raccorder également les abouts des deux tronçons à leurs voisins immédiats.
ANGLES = {
    'A': ((53.6566,-117.3631,15.8126), (54.4842,-117.1302,15.8079),
          (54.8412,-117.2313,15.8036), (55.4032,-117.8818,15.8000)),
    'B': ((63.5978,-116.3927,15.8768), (63.7149,-115.5042,15.9117),
          (63.9421,-115.1263,15.9562), (64.6664,-114.8173,15.9980)),
}


def determinant(u,v):
    return u[...,0]*v[...,1]-u[...,1]*v[...,0]


def recouvrement(p,q):
    """Aire commune de deux empreintes convexes, en m²."""
    for a,b in zip(q,np.roll(q,-1,axis=0)):
        d=determinant(b-a,p-a)
        points=[]
        for i in range(len(p)):
            if (d[i-1]>=0)!=(d[i]>=0):
                points.append(p[i-1]+(p[i]-p[i-1])*d[i-1]/(d[i-1]-d[i]))
            if d[i]>=0:
                points.append(p[i])
        if len(points)<3:return 0.
        p=np.array(points)
    return abs(determinant(p-p[0],np.roll(p,-1,axis=0)-p[0]).sum())*.5


def profil(centre,candidats,faces,xyz,utilisations,mat):
    ids=[j for j,p in candidats.items() if np.linalg.norm(p-centre)<.002]
    assert len(ids)==1,('Couvertine introuvable ou ambiguë',centre,ids)
    j=ids[0]
    # Vérifier la signature du générateur avant de modifier le moindre sommet.
    # Chaque lit comporte quatre faces de rive puis sa table.
    assert j>=9 and mat[j-9:j+1]==[0]*5+[2]*5
    idx=np.array(faces[j-9:j+1],int).reshape(2,5,4)
    colonnes,compte=np.unique(idx,return_counts=True)
    assert len(colonnes)==16 and np.array_equal(utilisations[colonnes],compte)
    for couche,largeur in zip(idx,(.57,.655)):
        bas,haut=couche[:4,1],couche[4]
        for i in range(4):
            assert list(couche[i])==[bas[i-1],bas[i],haut[i],haut[i-1]]
        assert np.max(abs(xyz[bas,:2]-xyz[haut,:2]))<.0001
        p=xyz[haut,:2]
        assert max(abs(np.linalg.norm(p[i]-p[3-i])-largeur) for i in (0,1))<.0001
        assert determinant(p[1]-p[0],p[3]-p[0])>0
    assert np.max(abs(xyz[idx[0,4],2]-xyz[idx[1,:4,1],2]))<.0001
    return j,idx


def angle(avant,apres,g,d,soudures):
    mesures={}
    for couche,libelle in enumerate(('fut','couvertine')):
        gauche,droite=g[couche],d[couche]
        p,q=avant[gauche[4],:2],avant[droite[4],:2]
        initial=recouvrement(p,q)
        assert initial>.002
        for k,l in ((0,1),(3,2)):
            # Les deux parements restent sur leurs droites d'origine. Seul le
            # joint commun bouge. Le débord est traité séparément du fût.
            u,v=p[l]-p[k],q[l]-q[k]
            if abs(determinant(u,v))<1.e-4:
                # Au départ de A, deux parements colinéaires se superposent
                # sur 28 mm. Répartir la coupe également sur les deux rives.
                assert np.linalg.norm(p[l]-q[k])<.029
                assert abs(determinant(u,p[l]-q[k]))<.0001
                xy=(p[l]+q[k])*.5
            else:
                t,r=np.linalg.solve(np.column_stack((u,-v)),q[k]-p[k])
                assert .4<t<1.05 and -.05<r<.6
                xy=p[k]+t*u
            for bas in (True,False):
                i=int(gauche[l,1] if bas else gauche[4,l])
                j=int(droite[k,1] if bas else droite[4,k])
                # Le pied enterré seul présente un dénivelé entre tronçons.
                assert abs(avant[i,2]-avant[j,2])<(.046 if bas and couche==0 else .0001)
                apres[i]=apres[j]=(*xy,(avant[i,2]+avant[j,2])*.5)
                soudures[j]=i
        a,b=apres[gauche[4],:2],apres[droite[4],:2]
        residuel=recouvrement(a,b)
        assert residuel<1.e-8
        for contour in (a,b):
            rives=np.roll(contour,-1,axis=0)-contour
            assert min(determinant(rives,np.roll(rives,-1,axis=0)))>.1
        mesures[libelle]=dict(avant_m2=round(float(initial),6),apres_m2=round(float(residuel),6))
    mesures['joint_xyz']=apres[g[1,4,1:3]].round(5).tolist()
    return mesures


def ajuster(bm,avant,apres,faces,modifs,soudures,M):
    bm.verts.ensure_lookup_table()
    bm.faces.ensure_lookup_table()
    retirer,ajouts=set(),[]
    for j,idx,joints in modifs:
        # Retirer la table cachée du fût, sa tête intérieure et les deux têtes
        # de la couvertine. La tête libre est recousue aux deux sous-faces.
        retirer.update((j-5,j-4,j-2))
        retirer.update(j-9+i for i in joints)
        fut,bas,haut=idx[0,4],idx[1,:4,1],idx[1,4]
        for i in range(4):
            if i in joints:continue
            ids=[bas[i-1],fut[i-1],fut[i],bas[i]]
            if i in (0,2):ids.extend((haut[i],haut[i-1]))
            ajouts.append(([bm.verts[int(k)] for k in ids],ids,bm.faces[j-4+i].material_index))
    cibles={bm.verts[k]:bm.verts[i] for k,i in soudures.items()}
    inv=np.linalg.inv(M)
    for i in set(soudures)|set(soudures.values()):
        bm.verts[i].co=inv[:3,:3]@apres[i]+inv[:3,3]
    uv=list(bm.loops.layers.uv.values())
    if uv:
        # Prolonger la projection affine des parements, sans étirer l'appareil.
        for j,_,_ in modifs:
            for i in range(j-9,j+1):
                if i in retirer:continue
                fi=faces[i]
                p=avant[fi]
                delta=(apres[fi]-p)@np.linalg.pinv(p-p.mean(axis=0),rcond=1.e-4)
                for couche in uv:
                    tex=np.array([lp[couche].uv[:] for lp in bm.faces[i].loops])
                    for lp,st in zip(bm.faces[i].loops,tex+delta@tex):
                        lp[couche].uv=st
    bmesh.ops.delete(bm,geom=[bm.faces[j] for j in retirer],context='FACES_ONLY')
    for sommets,ids,mat in ajouts:
        f=bm.faces.new(sommets)
        f.material_index=mat
        pts=apres[ids]
        tex=pts[:,:2]
        if len(ids)==6:
            u=tex[3]-tex[0]
            tex=np.column_stack((tex@(u/np.linalg.norm(u)),pts[:,2]))
        for couche in uv:
            for lp,st in zip(f.loops,tex):lp[couche].uv=st
    bmesh.ops.weld_verts(bm,targetmap=cibles)
    sommets=set(cibles.values())
    orphelines={e for v in sommets for e in v.link_edges if not e.link_faces}
    if orphelines:bmesh.ops.delete(bm,geom=list(orphelines),context='EDGES')
    bm.normal_update()
    # La coupe à chaque raccord doit former une chaîne de sept arêtes
    # continues, depuis le pied extérieur jusqu'au pied intérieur.
    joints=set()
    destinations=list(cibles.values())
    for debut in range(0,len(destinations),8):
        coupe=set(destinations[debut:debut+8])
        bords={e for v in coupe for e in v.link_edges if set(e.verts)<=coupe}
        assert len(bords)==7 and all(e.is_contiguous for e in bords)
        joints.update(bords)
    assert min(f.calc_area() for v in sommets for f in v.link_faces)>1.e-8
    assert len(bm.faces)==len(faces)-len(retirer)+len(ajouts)
    return len(joints)


def construire(a):
    obj=a.murs(OUVRAGE)
    ma=obj.data
    M=np.asarray(obj.matrix_world)
    co=np.empty(3*len(ma.vertices),dtype='f')
    ma.vertices.foreach_get('co',co)
    avant=co.reshape(-1,3)@M[:3,:3].T+M[:3,3]
    apres=avant.copy()
    faces=[list(f.vertices) for f in ma.polygons]
    mat=[f.material_index for f in ma.polygons]
    utilisations=np.bincount([i for f in faces for i in f])
    candidats={i:avant[f].mean(axis=0) for i,f in enumerate(faces) if len(f)==4 and mat[i]==2}
    modifs,soudures,details=[],{},{}
    for nom,centres in ANGLES.items():
        troncons=[profil(c,candidats,faces,avant,utilisations,mat) for c in centres]
        details[nom]={}
        for position,(_,g),(_,d) in zip(('entree','angle','sortie'),troncons,troncons[1:]):
            details[nom][position]=angle(avant,apres,g,d,soudures)
        for (j,idx),joints in zip(troncons,((2,),(0,2),(0,2),(0,))):
            modifs.append((j,idx,joints))
    assert len(soudures)==48
    bm=bmesh.new()
    try:
        bm.from_mesh(ma)
        joints=ajuster(bm,avant,apres,faces,modifs,soudures,M)
        assert len(bm.verts)==len(avant)-len(soudures)
        bm.to_mesh(ma)
        ma.update()
    finally:
        bm.free()
    return dict(angles=len(details),raccords=len(soudures)//8,details=details,sommets_soudes=len(soudures),
                aretes_jointives=joints,sous_faces=2*len(modifs),
                deplacement_max_m=round(float(np.linalg.norm(avant-apres,axis=1).max()),5))
