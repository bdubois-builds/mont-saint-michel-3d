"""Jardin haut, P049. Raccord de l'arrivée pavée au degré et recul du lit intérieur."""
import numpy as np
import bpy
from mathutils import Vector

LIT='V26 • Jardin haut • parement sous la promenade'
VOIE='Pavés et marches • réseau public'
PIGNON='V26 • Jardin haut • lits du pignon'
PIERRES='Pavés des venelles et courtines • '

def deplacer(a,nom,regle,axe):
    orig=a.obj(nom)
    dg=bpy.context.evaluated_depsgraph_get()
    e=orig.evaluated_get(dg) if orig.modifiers else orig
    m=e.data
    matrice=np.array(e.matrix_world)
    xyz=np.empty(len(m.vertices)*3,'f')
    m.vertices.foreach_get('co',xyz)
    p=xyz.reshape(-1,3)@matrice[:3,:3].T+matrice[:3,3]
    delta=regle(*p.T)
    masque=np.abs(delta)>1e-5
    if not masque.any():return None
    o=a.murs(nom)
    m=o.data
    assert len(m.vertices)==len(p)
    idx=np.empty(len(m.loops),'i')
    start=np.empty(len(m.polygons),'i')
    m.loops.foreach_get('vertex_index',idx)
    m.polygons.foreach_get('loop_start',start)
    ids=np.flatnonzero(np.logical_or.reduceat(masque[idx],start))
    ancien={int(j):(m.polygons[int(j)].area,m.polygons[int(j)].normal.copy()) for j in ids}
    inv=o.matrix_world.inverted()
    p[:,axe]+=delta
    for i in np.flatnonzero(masque):
        m.vertices[int(i)].co=inv@Vector(p[i])
    m.update()
    for j,(area,n) in ancien.items():
        f=m.polygons[j]
        if area>1e-7:
            assert f.area>area*.13 and n.dot(f.normal)>.50,(nom,j,area,f.area,n.dot(f.normal))
    return dict(objet=nom,sommets=int(masque.sum()),faces=len(ids),deport_max_m=round(float(abs(delta).max()),5))

def seuil(x,y,z):
    # Plan local. u suit la descente, v l’axe de l’arrivée.
    u=-.9208*(x+34.069)-.39*(y-33.828)
    v=.39*(x+34.069)-.9208*(y-33.828)
    s=np.clip((1.5-v)/1.01,0,1)*np.clip((1.2-u)/.68,0,1)
    return -.080*np.clip(u+.815,0,1.28)*s*((z>59.835)&(z<60.27)&(v>-.28))

def retrait(x,y,z):
    # L’assise déborde sur les dalles. Resserrer sa face intérieure en
    # gardant les cotes de la tablette et la largeur du soutènement porteur.
    dedans=(y-(49.49+.423*x))<-.12
    return np.interp(x,[-38.45,-37.95,-37.457,-37.007,-36.538],[0.,.34,.285,.073,0.])*dedans*((z>57.4)&(z<58.94))

def construire(a):
    palier=[]
    for nom in [VOIE,PIGNON]+[n for n in sorted(a.anciens) if n.startswith(PIERRES)]:
        r=deplacer(a,nom,seuil,2)
        if r:palier.append(r)
    parement=deplacer(a,LIT,retrait,1)
    assert len(palier)>=4 and parement
    return dict(palier=palier,parement=parement,liaison=lier(a))

MURET='Murets, terrasses et garde-corps'
ORIGINE=np.array([-35.884,34.65])
T=np.array([.92399,.38241])
T/=np.linalg.norm(T)
N=np.array([-T[1],T[0]])

def profils(mur):
    """Faces supérieures V62 des deux couronnements. Garder les retours d’angle."""
    m=mur.data
    tr=np.asarray(mur.matrix_world)
    v=np.empty(len(m.vertices)*3,'f')
    m.vertices.foreach_get('co',v)
    p=v.reshape(-1,3)@tr[:3,:3].T+tr[:3,3]
    p[:,:2]=(p[:,:2]-ORIGINE)@np.column_stack([T,N])
    sections=[[],[]]
    for f in m.polygons:
        if f.material_index!=2 or len(f.vertices)!=4:continue
        q=p[list(f.vertices)]
        t,w,h=q.mean(0)
        if not (-34.5<t<0 and -.70<w<.1 and 58.4<h<59.5):continue
        if np.ptp(q[:,0])<1.17 or abs(np.ptp(q[:,1])-.37)>.007:continue
        if np.cross(q[1]-q[0],q[2]-q[0])[2]<.1:continue
        j=int(w>-.3)
        rive=q[np.argsort(q[:,1])[0:2] if j else np.argsort(q[:,1])[2:]]
        sections[j].append(rive[np.argsort(rive[:,0])])
    def joindre(tab):
        tab=sorted(tab,key=lambda q:q[0,0])
        e=[tab[0][0]]
        for prev,suiv in zip(tab,tab[1:]):
            # Certains abouts V62 débordent de 14 mm. À la moitié du
            # recouvrement les deux pierres ont la même cote théorique.
            assert abs(prev[1,0]-suiv[0,0])<.030
            assert abs(prev[1,2]-suiv[0,2])<.003
            e.append((prev[1]+suiv[0])/2)
        return np.asarray(e+[tab[-1][1]])
    return [joindre(tab) for tab in sections]

def lier(a):
    """Tablette entre le soutènement w41668720 et le mur w949712893.

    Les deux ouvrages et les retours sont conservés. La liaison, proposée
    dans la seule largeur libre, suit les pentes de chaque rive mesurée.
    """
    mur=a.obj(MURET)
    A,B=profils(mur)
    return tablette(a,A,B,ORIGINE,T,N,'du jardin haut',['w41668720','w949712893'],pente=.20)

def tablette(a,A,B,origine,tangente,normale,lieu,sources,pente=None):
    """Calepinage commun. Les cotes sont relevées sur les deux chants en place."""
    mur=a.obj(MURET)
    debut=max(A[0,0],B[0,0])
    fin=min(A[-1,0],B[-1,0])
    def interpoler(t,P):
        return np.array([np.interp(t,P[:,0],P[:,j]) for j in (1,2)])
    stations=sorted({t for t in [*A[:,0],*B[:,0]] if debut<=t<=fin})
    largeur=[interpoler(t,B)[0]-interpoler(t,A)[0] for t in stations]
    denivele=max(abs(interpoler(t,B)[1]-interpoler(t,A)[1]) for t in stations)
    assert .21<min(largeur) and max(largeur)<.28,(min(largeur),max(largeur))
    # Poser des dalles suivant le calepinage de la rive intérieure.
    # Une légère réserve de mortier de 5 mm sépare les dalles en long.
    pas=np.diff(A[:,0]).mean()/2
    joints=np.linspace(debut,fin,round((fin-debut)/pas)+1)
    sites={*stations,*[x+u for x in joints[1:-1] for u in (-.0025,.0025)]}
    def remontee(t):
        if pente is None:return 0.
        w,z=interpoler(t,A)
        v,h=interpoler(t,B)
        return z-h-pente*(v-w)
    # Quand le soutènement descend sous le parapet, former un chant
    # vertical vers l'extérieur. Couper exactement à la naissance du chant.
    if pente is not None:
        for s,t in zip(stations,stations[1:]):
            a0,a1=remontee(s),remontee(t)
            for d in (0.,.004):
                if min(a0,a1)<d<max(a0,a1):
                    sites.add(s+(t-s)*(d-a0)/(a1-a0))
    sites=sorted(sites)
    pts=[]
    faces=[]
    mats=[]
    chants=[]
    for t in sites:
        r=max(0.,remontee(t))
        for bande in (A,B):
            w,z=interpoler(t,bande)
            for d in (.004-(r if bande is B else 0.),.090):
                pts.append([*(origine+t*tangente+w*normale),z-d])
    for i,t in enumerate(sites):
        j=i*4+2
        h=interpoler(t,B)[1]
        if pts[j][2]>h+.00001:
            chants.append(len(pts))
            pts.append([*pts[j][:2],h])
        else:
            chants.append(j)
    def panneau(face,slot):
        faces.append(face)
        mats.append(slot)
    for i,(s,t) in enumerate(zip(sites,sites[1:])):
        j=4*i
        k=j+4
        mat=0 if np.min(abs(joints[1:-1]-(s+t)/2))<.0025 else 1
        # Les deux chants longitudinaux sont directement plaqués contre
        # les flancs existants. Ne pas dupliquer les faces au contact.
        panneau([j,k,k+2],mat)
        panneau([j,k+2,j+2],mat)
        panneau([j+1,j+3,k+3,k+1],0)
        bas=list(dict.fromkeys([j+2,k+2,chants[i+1],chants[i]]))
        if len(bas)>2:panneau(bas,mat)
    panneau(list(dict.fromkeys([0,2,chants[0],3,1])),0)
    j=4*(len(sites)-1)
    panneau(list(dict.fromkeys([j,j+1,j+3,chants[-1],j+2])),0)
    m=bpy.data.meshes.new('V65 • Tablette '+lieu)
    m.from_pydata(pts,[],faces)
    for i in (1,2):
        m.materials.append(mur.material_slots[i].material)
    m.polygons.foreach_set('material_index',mats)
    m.update()
    uv=m.uv_layers.new()
    for f in m.polygons:
        for i in f.loop_indices:
            p=np.asarray(pts[m.loops[i].vertex_index])
            if abs(f.normal.z)>.3:uv.data[i].uv=(tangente@p[:2],normale@p[:2])
            else:uv.data[i].uv=((tangente if abs(normale@np.array(f.normal[:2]))>.5 else normale)@p[:2],p[2])
    assert not m.validate()
    a.coll.objects.link(bpy.data.objects.new(m.name,m))
    return dict(sources=sources,dalles=len(joints)-1,denivele_max_m=round(float(denivele),4),
                troncons=[len(A)-1,len(B)-1],largeur_m=[round(float(x),4)for x in (min(largeur),max(largeur))],
                longueur_m=round(float(fin-debut),4))
