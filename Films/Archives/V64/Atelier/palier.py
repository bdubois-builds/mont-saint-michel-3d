"""Saint-Pierre • Reprise du palier au confluent des venelles (P035 et P036).

Toutes les recherches portent sur des coordonnées métriques dans le modèle.
Les dalles et le détail du couvre-mur sont des hypothèses de restitution.
"""
from functools import lru_cache
from random import Random

import bpy
import numpy as np
from mathutils.bvhtree import BVHTree
from shapely import Polygon, box, union_all, get_parts
from shapely.geometry.polygon import orient
from shapely.affinity import rotate

SOL='Pavés et marches • réseau public'
PAV='Pavés des venelles et courtines • '
MUR='Murets, terrasses et garde-corps'


def region(o,bas=(81.5,-8.,31.3),haut=(87.3,-.4,32.4)):
    """Présélection dans le repère monde sans convertir le maillage entier en BMesh."""
    m=o.data
    mat=np.array(o.matrix_world)
    v=np.empty(3*len(m.vertices),'f')
    m.vertices.foreach_get('co',v)
    v=v.reshape(-1,3)@mat[:3,:3].T+mat[:3,3]
    ok=((v>=bas)&(v<=haut)).all(axis=1)
    idx=np.empty(len(m.loops),'i')
    s=np.empty(len(m.polygons),'i')
    m.loops.foreach_get('vertex_index',idx)
    m.polygons.foreach_get('loop_start',s)
    ids=np.flatnonzero(np.logical_or.reduceat(ok[idx],s))
    return v,[(int(i),m.polygons[i])for i in ids]


def retirer(a,nom,ids):
    """Écarter uniquement les blocs entiers remployés, sans dupliquer le réseau.

    Les bornes sont recalculées sur les faces évaluées, après les masques
    antérieurs. Les plages contiguës réduisent le nombre de comparateurs.
    """
    src=a.anciens[nom]
    if src not in a.modif:a.modif[src]=src.copy()
    o=a.modif[src]
    mod=o.modifiers.new('V64 • Dépose locale à Saint-Pierre','NODES')
    g=bpy.data.node_groups.new('V64 • Réservation du palier','GeometryNodeTree')
    mod.node_group=g
    for sens in ('INPUT','OUTPUT'):
        g.interface.new_socket(name='Géométrie',in_out=sens,socket_type='NodeSocketGeometry')
    def noeud(code,x,y):
        n=g.nodes.new(code)
        n.location=(x,y)
        return n
    entree=noeud('NodeGroupInput',0,350)
    sortie=noeud('NodeGroupOutput',1520,350)
    decoupe=noeud('GeometryNodeDeleteGeometry',1260,350)
    decoupe.domain='FACE'
    g.links.new(entree.outputs[0],decoupe.inputs['Geometry'])
    g.links.new(decoupe.outputs[0],sortie.inputs[0])
    index=noeud('GeometryNodeInputIndex',0,0)
    def compare(k,condition,pos):
        c=noeud('FunctionNodeCompare',250,-235*pos)
        c.data_type='INT'
        c.operation=condition
        g.links.new(index.outputs[0],c.inputs[2])
        c.inputs[3].default_value=int(k)
        return c.outputs[0]
    def test(x,y,op,u,v):
        c=noeud('FunctionNodeBooleanMath',u,v)
        c.operation=op
        g.links.new(x,c.inputs[0])
        g.links.new(y,c.inputs[1])
        return c.outputs[0]
    ids=sorted(set(ids))
    plages=np.split(ids,np.flatnonzero(np.diff(ids)>1)+1)
    resultats=[]
    for i,h in enumerate(plages):
        x=compare(h[0],'GREATER_EQUAL',2*i)
        y=compare(h[-1],'LESS_EQUAL',2*i+1)
        resultats.append(test(x,y,'AND',460,-470*i))
    pas=470
    while len(resultats)>1:
        r=resultats
        resultats=[test(r[i],r[i+1],'OR',650+150*np.log2(pas/470),-i*pas)
                   for i in range(0,len(r)-1,2)]
        if len(r)%2:resultats.append(r[-1])
        pas*=2
    g.links.new(resultats[0],decoupe.inputs['Selection'])
    a.taille.append(dict(objet=nom,faces=len(ids),plages=len(plages)))


def panneaux(a):
    """Conserver les lits des voies et leur profil. Fermer la fente au confluent."""
    o=a.obj(SOL)
    v,faces=region(o)
    profils=[]
    q=[]
    polys=[]
    for i,f in faces:
        p=v[list(f.vertices)]
        if f.material_index!=3 or p[:,2].min()<31.39:continue
        forme=Polygon(p[:,:2]).buffer(0)
        if forme.area<.0001:continue
        polys.append(forme)
        profils.append(list(range(len(q),len(q)+len(p))))
        q.extend(p)
    # Deux joues de soutènement espacées de 19 à 32 cm, à hauteurs différentes.
    # Toutes les cotes sont relues aux sommets des rives.
    g=[(84.647,-3.455),(84.617,-3.741),(84.562,-4.245),(84.508,-4.748),
       (84.454,-5.252),(84.400,-5.755),(84.345,-6.259),(84.291,-6.762),
       (84.237,-7.266),(84.183,-7.770)]
    d=[(84.655,-3.458),(84.747,-3.501),(84.964,-3.602),(84.964,-3.605),
       (84.919,-3.919),(84.851,-4.403),(84.782,-4.886),(84.714,-5.369),
       (84.645,-5.853),(84.576,-6.336),(84.507,-6.820),(84.439,-7.303),(84.370,-7.787)]
    def limite(pts):
        x=np.asarray(q)
        arr=[]
        for pt in pts:
            e=np.linalg.norm(x[:,:2]-pt,axis=1)
            assert e.min()<.0012,(pt,e.min())
            arr.append(x[e.argmin()])
        return np.asarray(arr)
    G,D=limite(g),limite(d)
    contour=np.vstack((G,D[::-1]))
    vide=Polygon(contour[:,:2]).buffer(0)
    # Triangulation en éventail le long des deux rives sans franchir la concavité.
    i=j=0
    t=[]
    while i+1<len(G) or j+1<len(D):
        tri=[G[i],D[j]]
        if j+1==len(D) or (i+1<len(G) and G[i+1,1]>D[j+1,1]):
            i+=1
            tri.append(G[i])
        else:
            j+=1
            tri.append(D[j])
        if Polygon(np.array(tri)[:,:2]).area>1e-7:
            t.append(tri)
            profils.append([len(q),len(q)+1,len(q)+2])
            q.extend(tri)
    assert abs(sum(Polygon(np.array(tri)[:,:2]).area for tri in t)-vide.area)<.0002
    arbre=BVHTree.FromPolygons(q,profils)
    @lru_cache(None)
    def z(x,y):
        p=arbre.ray_cast((x,y,35),(0,0,-1),6)[0]
        if p is None:
            # Sur le bord extérieur exact, l’arrondi en simple précision du BVH
            # peut exclure la face. Examiner les points immédiatement voisins.
            for dx,dy in [(0,.0001),(.0001,0),(-.0001,0),(0,-.0001)]:
                p=arbre.ray_cast((x+dx,y+dy,35),(0,0,-1),6)[0]
                if p is not None:break
        assert p is not None,(x,y)
        return p.z
    m=bpy.data.meshes.new('V64 • Lit du joint de palier')
    # Sommet ouvert au droit des lits existants, retombée sur le seul bout libre.
    arr=np.array(q[-len(t)*3:])
    f=[[3*i+1,3*i,3*i+2]for i in range(len(t))]
    i=len(arr)
    p,r=D[-1],G[-1]
    arr=np.vstack([arr,r-[0,0,.50],p-[0,0,.50],p,r])
    f.append([i,i+1,i+2,i+3])
    m.from_pydata(arr.tolist(),[],f)
    m.materials.append(o.material_slots[3].material)
    m.materials.append(o.material_slots[0].material)
    m.polygons[-1].material_index=1
    m.update()
    a.coll.objects.link(bpy.data.objects.new(m.name,m))
    return union_all(polys+[vide],grid_size=.000001),vide,z


def pavage(a):
    emprise,vide,z=panneaux(a)
    cible=box(82.68,-4.66,86.93,-.72)
    blocs=[]
    exclus=[]
    poses=[]
    compte={}
    roche=None
    # Les blocs d’origine ont un dessus à deux arêtes par sommet, un épaulement
    # biseauté et une retombée enterrée. Repérer les faces solidaires par les sommets.
    for nom in sorted(a.anciens):
        if not nom.startswith(PAV):continue
        n=int(nom.split(' • ')[1].split('.')[0])
        objet=a.obj(nom)
        o=objet.evaluated_get(bpy.context.evaluated_depsgraph_get()) if objet.modifiers else objet
        v,faces=region(o,bas=(81.20,-6.5,31.25),haut=(88.5,.5,32.15))
        retenus=set()
        for i,f in faces:
            if len(f.vertices)!=2*n:continue
            p=v[list(f.vertices)]
            if p[:,2].mean()<31.39:continue
            poly=Polygon(p[:,:2]).buffer(0)
            if not poly.intersects(cible):
                exclus.append(poly)
                continue
            retenus.update(f.vertices)
            poses.append(poly)
            # V59 remplace le granit au niveau de l’objet. Une référence
            # issue du maillage évalué disparaît lors de la sauvegarde.
            mat=objet.material_slots[f.material_index].material
            assert mat and not mat.is_evaluated
            assert roche is None or roche==mat,(roche,mat)
            roche=mat
        if not retenus:continue
        for _ in range(2):
            for i,f in faces:
                if not retenus.isdisjoint(f.vertices):retenus.update(f.vertices)
        groupes=[i for i,f in faces if not retenus.isdisjoint(f.vertices)]
        retirer(a,nom,groupes)
        compte[nom]=len(groupes)
    assert 130<len(poses)<330 and roche is not None,(len(poses),compte)
    # Le contour épouse les pavés conservés, le bord libre et la première marche.
    zone=union_all([cible,*poses,vide]).buffer(.016,join_style='mitre').buffer(-.012,join_style='mitre')
    zone=zone.intersection(emprise).difference(union_all(exclus).buffer(.004)).buffer(0)
    zone=max(get_parts(zone),key=lambda x:x.area).simplify(.001)
    assert zone.area>11
    pivot=(84.6,-3.10)
    alpha=-6.15
    forme=rotate(zone,-alpha,origin=pivot)
    tirage=Random(35064)
    # Lits à joints alternés, dans le prolongement du bord de la venelle.
    y=-8.08
    ligne=0
    while y<forme.bounds[3]:
        yy=y+tirage.uniform(.205,.247)
        x=80.-(ligne%2)*.193
        while x<forme.bounds[2]:
            xx=x+tirage.uniform(.329,.456)
            for part in get_parts(forme.intersection(box(x,y,xx,yy))):
                if part.area>.00002:
                    blocs.append(part)
            x=xx
        y=yy
        ligne+=1
    # Un très petit fragment est taillé dans la pierre voisine.
    for i,poly in sorted(enumerate(blocs),key=lambda q:q[1].area):
        poly=blocs[i]
        if poly is None or (poly.area>.022 and not poly.buffer(-.047).is_empty):continue
        longueurs=[(poly.intersection(p).length,k)for k,p in enumerate(blocs)
                   if p is not None and k!=i and p.intersects(poly)]
        if not longueurs:continue
        L,k=max(longueurs)
        if L>.025:
            fusion=blocs[k].union(poly)
            if fusion.geom_type=='Polygon':
                blocs[k]=fusion
                blocs[i]=None
    sommets=[]
    faces=[]
    couleur=[]
    carres=[]
    def anneau(p,g):
        # Couper seulement les coins sur le dessus. Un épaulement de faible
        # profondeur évite de déformer la largeur des joints au pied du bloc.
        d=np.roll(p,-1,axis=0)-p
        d/=np.maximum(.00001,np.linalg.norm(d,axis=1))[:,None]
        n=np.column_stack((-d[:,1],d[:,0]))
        h=n+np.roll(n,1,axis=0)
        return p+g*h/np.maximum(.52,(h*n).sum(axis=1))[:,None]
    for part in blocs:
        if part is None:continue
        part=rotate(part,alpha,origin=pivot)
        for poly in get_parts(part.buffer(-.0029,join_style='mitre')):
            if poly.area<.001:continue
            simple=orient(poly.simplify(.003),sign=1)
            p=np.array(simple.exterior.coords[:-1])
            haut=anneau(p,.004)
            if not Polygon(haut).is_valid or not simple.buffer(.00001).covers(Polygon(haut)):
                p=np.array(orient(poly,sign=1).exterior.coords[:-1])
                haut=anneau(p,.002)
                if not Polygon(haut).is_valid:continue
            carres.append(Polygon(p))
            h=tirage.uniform(.013,.017)
            # Reporter le profil réel sous chaque sommet du pavé. Contrôler
            # aussi les milieux des chants pour ne pas traverser le lit.
            def hauteurs(pt):
                return np.array([z(*xy)for xy in pt])
            cote=hauteurs(p)
            tab=hauteurs(haut)
            exces=hauteurs((p+np.roll(p,1,axis=0))*.5)-.5*(cote+np.roll(cote,1))
            h+=max(0,min(.012,np.max(exces)-.006))
            amp=tirage.uniform(.79,1.085)
            teinte=tirage.uniform(-.055,.08)
            tint=(amp*(.72+teinte),amp*.83,amp*(.984-teinte),tirage.uniform(.83,.963))
            j,N=len(sommets),len(p)
            for P,H in ((p,cote-.064),(p,cote+h-.005),(haut,tab+h)):
                sommets.extend(np.column_stack((P,H)))
                couleur.extend([tint]*N)
            for k in (j,j+N):
                for i in range(N):
                    u,w=k+i,k+(i+1)%N
                    faces.append((u,w,w+N,u+N))
            faces.append(list(reversed(range(j,j+N))))
            faces.append(list(range(j+2*N,j+3*N)))
    m=bpy.data.meshes.new('V64 • Assises du palier Saint-Pierre')
    m.from_pydata(sommets,[],faces)
    m.materials.append(roche)
    teinte=m.color_attributes.new(name='Quartz',domain='POINT',type='FLOAT_COLOR')
    teinte.data.foreach_set('color',np.array(couleur,'f').ravel())
    m.update()
    assert not m.validate()
    a.coll.objects.link(bpy.data.objects.new(m.name,m))
    chevauche=sum(p.area for p in carres)-union_all(carres).area
    assert chevauche<.000001,chevauche
    return dict(surface_m2=round(zone.area,4),fente_m2=round(vide.area,4),
                materiau=roche.name,anciens_blocs=len(poses),nouvelles_pierres=len(carres),faces_retirees=compte,
                chevauchement_m2=round(max(0.,chevauche),7))


def muret(a):
    """Un seul couronnement rampant sur le côté extérieur du petit escalier."""
    nom='Murs • 091.0 • M45'
    o=a.obj(nom)
    v=np.array([o.matrix_world@p.co for p in o.data.vertices])
    assert np.allclose(v[:,:2].min(0),[86.4068,-3.5368],atol=.002)
    assert np.allclose(v[:,:2].max(0),[87.2072,-1.8822],atol=.002)
    # Reprendre l’axe de la joue intérieure. Le talon de la maçonnerie reste à 0,50 m.
    depart=np.array([86.666,-3.461])
    arrivee=np.array([86.976,-1.941])
    L=np.linalg.norm(arrivee-depart)
    d=(arrivee-depart)/L
    n=np.array([d[1],-d[0]])
    haut,bas=32.166,31.467
    def point(s,t,h):
        return [*(depart+s*d+t*n),h]
    def faîte(s):return haut+(bas-haut)*s/L
    pt=[]
    faces=[]
    slots=[]
    def tour(anneaux,k):
        j=len(pt)
        for u,pts in enumerate(anneaux):
            pt.extend(pts)
            if u:
                for h in range(4):
                    l,m=j+h,j+(h+1)%4
                    faces.append((l-4,m-4,m,l))
                    slots.append(k)
            else:
                faces.append((j+3,j+2,j+1,j))
                slots.append(k)
            j+=4
        faces.append((j-4,j-3,j-2,j-1))
        slots.append(k)
    def anneau(i,j,r,z):
        return [point(x,y,z(x))for x,y in ((i,-r),(i,r),(j,r),(j,-r))]
    tour([anneau(0,L,.174,lambda s:.50),anneau(0,L,.174,lambda s:faîte(s)-.098)],0)
    sections=[-.034,.352,.76,1.186,L+.034]
    # Le joint rentré relie les pierres seulement dans les intervalles de 5 mm.
    for s in sections[1:-1]:
        tour([anneau(s-.0025,s+.0025,.204,lambda x:faîte(x)-.098),
              anneau(s-.0025,s+.0025,.204,lambda x:faîte(x)-.012)],0)
    for i,j in zip(sections,sections[1:]):
        tour([anneau(i+.0025,j-.0025,.212,lambda s:faîte(s)-.098),
              anneau(i+.0025,j-.0025,.212,lambda s:faîte(s)-.005),
              anneau(i+.0065,j-.0065,.208,faîte)],1)
    m=bpy.data.meshes.new('V64 • Saint-Pierre • Joue et quatre chaperons')
    m.from_pydata(pt,[],faces)
    m.materials.append(o.material_slots[0].material)
    m.materials.append(o.material_slots[1].material)
    m.polygons.foreach_set('material_index',slots)
    m.update()
    uv=m.uv_layers.new()
    for f in m.polygons:
        N=np.asarray(f.normal)
        t=d if abs(N[:2]@d)<.7 else n
        for k in f.loop_indices:
            p=np.array(pt[m.loops[k].vertex_index])
            uv.data[k].uv=(t@p[:2],p[2] if abs(N[2])<.75 else n@p[:2])
    m.update()
    assert not m.validate()
    a.retirer(nom)
    a.coll.objects.link(bpy.data.objects.new(m.name,m))

    # Le petit retour transversal arrive sur le nu extérieur du nouveau mur.
    mur=a.murs(MUR)
    mat=np.array(mur.matrix_world)
    inv=np.linalg.inv(mat)
    xyz=np.array([p.co for p in mur.data.vertices])@mat[:3,:3].T+mat[:3,3]
    debut=np.array([87.774,-2.65])
    fin=np.array([87.011,-2.234])
    u=(fin-debut)/np.linalg.norm(fin-debut)
    angle=0
    for i in np.flatnonzero(np.linalg.norm(xyz[:,:2]-fin,axis=1)<.191):
        p=xyz[i].copy()
        if p[2]>.6 and abs(p[2]-31.304)>.065:continue
        # Les points du seul profil terminal sont sur sa normale.
        if abs((p[:2]-fin)@u)>.002:continue
        t=(.173-(p[:2]-depart)@n)/(n@u)
        assert -.225<t<.01,t
        p[:2]+=t*u
        if p[2]>.6:p[2]+=t*.692/np.linalg.norm(fin-debut)
        mur.data.vertices[int(i)].co=inv[:3,:3]@p+inv[:3,3]
        angle+=1
    assert angle>=8,angle
    mur.data.update()
    return dict(muret_remplace=nom,longueur_m=round(L,4),chaperons=4,
                sommets_ajustes=angle,hauteurs_m=[haut,bas])


def construire(a):
    return dict(palier=pavage(a),rive=muret(a))

