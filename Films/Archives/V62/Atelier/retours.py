"""Retraits mesurés dans les coupes locales de la V61.

Les positions sont en coordonnées monde. Un point géométrique peut être porté
par plusieurs sommets de faces voisines. Les déplacer ensemble garde les joints,
les UV et les faces voisines. Aucune translation de la maison ou de la tour.
"""
import numpy as np
from mathutils import Vector

# Arêtes de deux pans de la rive 062. Le zinc et les joints debout restent en place.
RIVE=(
    (94.02058,-56.80343,14.18099),(94.02702,-56.80795,14.35081),
    (94.03152,-56.81083,14.18104),(94.03991,-56.81555,14.35077),
    (94.56408,-57.10984,14.14640),(94.57247,-57.11455,14.31612),
)
# Les deux abouts supérieurs du parement tourné vers l'escalier du moulin.
# La face arrière, les appuis à 0,50 m et la cote haute 19,32 m ne bougent pas.
FRONT=((-108.44587,-43.92662,19.32),(-107.65559,-44.90184,19.32))
DOS=((-108.70951,-44.13026,19.32),(-107.88367,-45.12921,19.32))

def deplacer(obj,repere,deplacement,mat):
    m=obj.data
    M=obj.matrix_world
    inverse=M.inverted()
    xyz=np.empty((len(m.vertices),3),dtype=np.float32)
    m.vertices.foreach_get('co',xyz.ravel())
    T=np.asarray(M)
    monde=xyz@T[:3,:3].T+T[:3,3]
    modifications={}
    for point,translation in zip(repere,deplacement,strict=True):
        proches=np.flatnonzero(np.max(np.abs(monde-point),axis=1)<.0003)
        assert len(proches), (obj.name,point)
        for i in proches:
            assert int(i) not in modifications
            modifications[int(i)]=Vector(translation)
    # Vérifier chaque face concernée et seulement ces faces, y compris les chants.
    avant={}
    for f in m.polygons:
        if any(v in modifications for v in f.vertices):
            assert mat in m.materials[f.material_index].name, (obj.name,f.index)
            avant[f.index]=(f.area,f.normal.copy())
    assert avant
    for i,d in modifications.items():
        v=m.vertices[i]
        v.co=inverse@(M@v.co+d)
    m.update()
    ratios=[]
    for i,(aire,normale) in avant.items():
        p=m.polygons[i]
        assert aire>0 and p.area>.30*aire and p.normal.dot(normale)>.70,(obj.name,i)
        ratios.append(p.area/aire)
    ecart=max(abs((M@m.vertices[i].co).z-monde[i,2]) for i in modifications)
    assert ecart<.0001
    return dict(objet=obj.name,points_geometriques=len(repere),sommets=len(modifications),
        faces=len(avant),rapport_min_aires=round(min(ratios),4),ecart_z_max_m=round(float(ecart),6),
        avant=repere,apres=(np.array(repere)+deplacement).round(5).tolist())


def refouillement(ob):
    """Porte de la tour du moulin entre le logis de l'escalier et le fût.
    Inscrire la baie sur la corde des deux pans. Les points de départ et
    d'arrivée de l'arête restent dans le nu du fût, comme les pans adjacents.
    """
    import bmesh
    A=np.array([-110.09760,-47.81065])
    B=np.array([-111.25308,-46.06471])
    C=np.array([-110.52893,-46.83516])
    U=(B-A)/np.linalg.norm(B-A)
    N=np.array([U[1],-U[0]])
    O=np.array([-110.135,-47.556])
    n=np.array([.887,.461])
    n/=np.linalg.norm(n)
    d=np.array([-n[1],n[0]])
    m=ob.data
    M=ob.matrix_world
    inv=M.inverted()
    bm=bmesh.new()
    bm.from_mesh(m)
    def xy(v):return np.asarray((M@v.co)[:2])
    def z(v):return (M@v.co).z
    def proche(v,p):return np.linalg.norm(xy(v)-p)<.0002
    # La menuiserie, les piédroits, le linteau et les deux pentures
    # forment six pièces distinctes. Préserver les assemblages et les UV.
    anciens=set()
    mords=[]
    for v in bm.verts:
        if not 18.52<z(v)<20.92:continue
        p=xy(v)
        a=(p-O)@d
        b=(p-O)@n
        if not (-.20<a<1.19 and -.15<b<.18):continue
        if not all(m.materials[f.material_index].name.startswith(
            ('Village  •  Bois ancien','Estran • Pierres de taille','L’atelier • fer'))
            for f in v.link_faces):continue
        anciens.add(tuple(np.round([*p,z(v)],4)))
        retrait=min(b,.067+max(0.,b-.155))
        q=O-((O-A)@N-.025)*N+a*U+retrait*N
        v.co=inv@Vector((*q,z(v)))
        mords.extend(v.link_faces)
    assert len(anciens)==48,len(anciens)
    assert len(set(mords))==36
    # Scinder l'arête uniquement. Les faces incidentes restent jointes,
    # y compris lorsque les deux pans sont portés par des îlots UV séparés.
    bas=[v for v in bm.verts if abs(z(v)-18)<.001 and proche(v,C)]
    cote=[(v,e) for v in bas for e in v.link_edges if proche(e.other_vert(v),C)
          and abs(z(e.other_vert(v))-23.2)<.001]
    assert len(cote) in (1,2)
    delta=(C-A)@N
    assert .14<delta<.21
    plats=[]
    for pied,e in cote:
        tete=e.other_vert(pied)
        coins=[]
        for f in list(e.link_faces):
            assert len(f.verts)==4
            u,w=sorted([v for v in f.verts if v not in (pied,tete)],key=z)
            assert any(proche(u,p) and proche(w,p)for p in (A,B))
            coins.append((u,w))
        _,bas1=bmesh.utils.edge_split(e,pied,(18.48-18.)/5.2)
        _,haut1=bmesh.utils.edge_split(bm.edges.get((bas1,tete)),bas1,(21.00-18.48)/(23.2-18.48))
        for u,w in coins:
            for p,r in ((u,bas1),(w,haut1)):
                face=next(f for f in r.link_faces if p in f.verts)
                bmesh.utils.face_split(face,p,r)
            plats.append(next(f for f in u.link_faces if haut1 in f.verts))
        for v in (bas1,haut1):
            v.co=inv@Vector((*(C-delta*N),z(v)))
    assert len(plats)==2
    bm.normal_update()
    assert all(len(f.verts)==4 and f.calc_area()>1e-6 for f in set(mords)|set(plats))
    assert plats[0].normal.dot(plats[1].normal)>.999
    bm.to_mesh(m)
    bm.free()
    m.update()
    return dict(axe='w948249092',pieces=6,pans=2,retrait_arete_m=round(float(delta),4),
                pied_m=18.48,haut_m=21.00,saillie_bois_m=.025,saillie_piedroits_m=.092)

def construire(a):
    # Limiter le débord vers la ruelle. La façade se trouve à 37 cm de l’axe.
    O=np.array([93.562,-56.811])
    N=np.array([.48945,.87204])
    N/=np.linalg.norm(N)
    d=(np.asarray(RIVE)[:,:2]-O)@N
    dr=(.331-d)[:,None]*np.r_[N,0.]
    assert np.all((d>.22)&(d<.24))
    c=deplacer(a.murs('062   Maison'),RIVE,dr,'Toitures du bourg')
    c.update(axe='w35969723',retrait_max_m=round(float((.331-d).max()),4))
    # Le parement incliné conserve sa base. Le retour reste lié à la face
    # extérieure sur tout le chant de la pile, chaperon compris.
    n=np.array([.775,.632,0.])
    n/=np.linalg.norm(n)
    dt=np.tile(-.165*n,(2,1))
    epaisseur=(np.array(FRONT)+dt-np.array(DOS))@n
    assert epaisseur.min()>.15
    g=deplacer(a.murs('Tours, échauguettes et clochetons'),FRONT,dt,'Estran • Murailles')
    g.update(axe='w41667881',retrait_max_m=.165,epaisseur_min_en_tete_m=round(float(epaisseur.min()),4))
    h=refouillement(a.murs('Tours, échauguettes et clochetons'))
    return dict(ruelle_des_cocus=c,moulin_de_gabriel=g,porte_du_moulin=h,points=[[94.27,-56.96,14.28],[-108.18,-44.52,18.07],[-110.40,-47.2,19.61]])
