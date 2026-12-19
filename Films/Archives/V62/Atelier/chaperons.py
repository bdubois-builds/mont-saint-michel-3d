"""Raccords bout à bout des murets anciens et des couvertines de courtine.

Les profils de Traverse/Historique/Marche/scripts/walls.py, line_mass,
dépassent la station théorique de 14 mm à chaque bout. Sur une courbe ces
recouvrements laissent le côté extérieur en dents de scie et le côté
intérieur en double. Seules les stations reconstituées à partir de deux
profils entiers de même section et même cote sont traitées.
"""
import json
from pathlib import Path
from math import acos, degrees
from collections import Counter
import numpy as np

MURETS = 'Murets, terrasses et garde-corps'
COURTINES = 'Courtines et mâchicoulis'
DEBORD = .014
TOL = .00025
DIST = np.linalg.norm


def axes(parcours=()):
    """Index en plan des voies et itinéraires de visite, toutes altitudes confondues."""
    chemins = json.loads(Path(__file__).with_name('voies-axes.json').read_text())['voies']
    p, q, l = [], [], []
    for r in [*chemins, *parcours]:
        pts = r['xyz'] if 'xyz' in r else r['points']
        p.extend(pts[:-1])
        q.extend(pts[1:])
        l.extend([r['largeur'] * .5 + .04] * (len(pts) - 1))
    p = np.asarray(p)[:, :2]
    d = np.asarray(q)[:, :2] - p
    r = np.asarray(l)
    n = np.maximum(.0000001, (d*d).sum(axis=1))
    # Indexer les segments sur des cases de deux mètres, avec leur marge.
    grid = {}
    mini = np.floor((np.minimum(p,p+d) - r[:,None] - .56) / 2.).astype(int)
    maxi = np.floor((np.maximum(p,p+d) + r[:,None] + .56) / 2.).astype(int)
    for i, ((a,b),(u,v)) in enumerate(zip(mini,maxi)):
        for x in range(a,u+1):
            for y in range(b,v+1):
                grid.setdefault((x,y),[]).append(i)

    def libre(o, rayon):
        # Le nouveau coin et tous ses parements restent dans ce disque.
        assert rayon < .56
        ids = grid.get(tuple(np.floor(o/2).astype(int)))
        if not ids:
            return True
        rel = o - p[ids]
        t = np.clip((rel*d[ids]).sum(axis=1)/n[ids],0.,1.)
        return bool(np.all(DIST(rel-t[:,None]*d[ids],axis=1) > r[ids]+rayon))
    return libre


def profils(xyz, faces):
    """Reconnaître le patron géométrique complet au lieu d'utiliser les indices V39."""
    # Un profil est formé par les côtés et le dessus du fût puis de la dalle.
    # Certains ont été recoupés ou remplacés depuis. On les laisse intacts.
    quads = np.array([f if len(f)==4 else (0,0,0,0) for f in faces],dtype=int)
    if len(quads)<10:
        return
    A,B,C,D = xyz[quads].transpose(1,0,2)
    w = DIST(A[:,:2]-D[:,:2],axis=1)
    v = ((A[:,2]-D[:,2])**2+(B[:,2]-C[:,2])**2 < TOL**2)
    v &= np.minimum.reduce([abs(w-x) for x in (.37,.475,.655)]) < TOL
    v &= abs(A[:,2]-np.roll(A[:,2],5)-.1) < TOL
    v &= abs(w - np.roll(w,5) - .085) < TOL
    for i in np.flatnonzero(v):
        if i<9 or any(len(f)!=4 for f in faces[i-9:i+1]):
            continue
        idx=quads[i-9:i+1]
        if len(np.unique(idx))!=16:
            continue
        blocs=xyz[idx].reshape(2,5,4,3)
        haut=blocs[:,4]
        flanc=blocs[:,:4]
        # Les deux profils doivent avoir des faces verticales contiguës.
        if (abs(flanc[:,:,2]-haut).max()>TOL or
                abs(flanc[:,:,3]-np.roll(haut,1,axis=1)).max()>TOL or
                abs(flanc[:,:,:2,:2]-flanc[:,:,3:1:-1,:2]).max()>TOL or
                abs(flanc[:,:,0]-np.roll(flanc[:,:,1],1,axis=1)).max()>TOL):
            continue
        base=flanc[0,:,1,2]
        if (base.max()-base.min()>TOL or min(haut[0,:,2])-base.max()<.025 or
                abs(haut[0,:,2]-flanc[1,:,1,2]).max()>TOL or
                abs(haut[0,:,2]+.1-haut[1,:,2]).max()>TOL):
            continue
        a,b,c,d=haut[1]
        p,q=(a+d)*.5,(b+c)*.5
        u=(q-p)[:2]
        L=DIST(u)
        if L<.07 or L>1.414:
            continue
        u=u/L
        n=np.array((u[1],-u[0]))
        widths=np.array((w[i]-.085,w[i]))
        ref=np.array([p[:2],q[:2],q[:2],p[:2]])
        if abs(haut[:,:,:2]-ref-widths[:,None,None]*np.array([n,n,-n,-n])*.5).max()>TOL:
            continue
        yield dict(id=int(i),idx=idx,haut=haut,u=u,L=L,largeur=widths,base=base[0],
                   p=p[:2]+DEBORD*u,q=q[:2]-DEBORD*u,z0=p[2],z1=q[2])


def plans(xyz,faces,libre):
    rangs=list(profils(xyz,faces))
    gardes=Counter()
    debut={}
    fin={}
    def cle(p):return tuple(np.floor(p/.005).astype(int))
    def voisins(dico,p):
        x,y=cle(p)
        for i in range(x-1,x+2):
            for j in range(y-1,y+2):
                for v,t in dico.get((i,j),()):
                    if DIST(p-v)<TOL:yield t
    for r in rangs:
        debut.setdefault(cle(r['p']),[]).append((r['p'],r))
        fin.setdefault(cle(r['q']),[]).append((r['q'],r))
    raccords=[]
    for a in rangs:
        suite=list(voisins(debut,a['q']))
        if not suite:continue
        if len(suite)!=1 or len(list(voisins(fin,a['q'])))!=1:
            gardes['jonctions multiples']+=1
            continue
        b=suite[0]
        if (abs(a['largeur']-b['largeur']).max()>TOL or abs(a['z1']-b['z0'])>TOL
                or abs(a['base']-b['base'])>TOL):
            gardes['ressauts ou sections distinctes']+=1
            continue
        cos=np.clip(a['u']@b['u'],-1.,1.)
        if cos<-.32:
            gardes['angle aigu']+=1
            continue
        o=(a['q']+b['p'])*.5
        bis=(a['u']+b['u'])/(1+cos)
        n=np.array([bis[1],-bis[0]])
        rive=o+a['largeur'][:,None,None]*np.array([n,-n])*.5
        avant=a['haut'][:,[1,2],:2]
        suite=b['haut'][:,[0,3],:2]
        dep=max(DIST(rive-avant,axis=2).max(),DIST(rive-suite,axis=2).max())
        if dep>min(.32,.34*min(a['L'],b['L'])):
            gardes['tronçon court']+=1
            continue
        if any((abs(r['z1']-r['z0'])/r['L'])*dep>.089 for r in (a,b)):
            gardes['pente marquée']+=1
            continue
        if not libre(o,DIST(n)*a['largeur'][1]*.5):
            gardes['près des passages']+=1
            continue
        # Un seul jeu de coordonnées partagées pour les deux embouts.
        hauteur=(a['z1']+b['z0'])*.5
        impact=DIST(avant[1]-suite[1],axis=1)
        # Sur la rive convexe, le débord de 14 mm peut encore masquer un
        # angle très ouvert. Ne pas confondre ce recouvrement avec une lacune.
        vide=max(0.,a['largeur'][1]*np.sqrt((1-cos)/2)-2*DEBORD*np.sqrt((1+cos)/2))
        raccords.append((a,b,rive,dict(x=float(o[0]),y=float(o[1]),z=float(hauteur),
            angle=round(degrees(acos(cos)),2),deplacement_mm=round(float(dep)*1000,1),
            ecart_initial_max_mm=round(float(impact.max())*1000,1),
            ouverture_exterieure_mm=round(float(vide)*1000,1))))
    return rangs,raccords,dict(gardes)

def raccorder(obj,libre):
    """Couper les embouts, fermer la sous-face et souder les abouts homologues."""
    import bmesh
    ma=obj.data
    M=np.array(obj.matrix_world)
    xyz=np.empty(len(ma.vertices)*3,np.float32)
    ma.vertices.foreach_get('co',xyz)
    xyz=xyz.reshape(-1,3)@M[:3,:3].T + M[:3,3]
    faces=[tuple(f.vertices)for f in ma.polygons]
    rangs,projets,exclus=plans(xyz,faces,libre)
    nv=np.bincount([i for f in faces for i in f],minlength=len(xyz))
    retenus=[]
    modifs={}
    retirer=set()
    jointes=set()
    cibles={}
    sortie=xyz.copy()
    for a,b,xy,info in projets:
        # Chaque extrémité se compose de quatre coins par bloc. Un
        # sommet partagé avec un ouvrage tiers interdit le raccord.
        if any(not (nv[r['idx'][j::5]]==[2,2,3,3]).all() for r,j in ((a,2),(b,0))):
            exclus['sommet partagé']=exclus.get('sommet partagé',0)+1
            continue
        for r,j in ((a,2),(b,0)):
            modifs[r['id']]=r
            jointes.add((r['id'],j))
            retirer.update((r['id']-9+j,r['id']-4+j))
        for k in (0,1):
            ids=a['idx'][2+5*k]
            correspond=b['idx'][5*k,[1,0,3,2]]
            for i,j,plan in zip(ids,correspond,xy[k,[0,1,1,0]]):
                assert j not in cibles and i not in cibles
                sortie[i,:2]=plan
                sortie[i,2]=(xyz[i,2]+xyz[j,2])*.5
                sortie[j]=sortie[i]
                cibles[int(j)]=int(i)
        retenus.append(info)
    bilan=dict(profils=len(rangs),exclus=exclus,raccords=len(retenus),
               angles=sum(q['angle']>=1 for q in retenus),
               ouvertures=sum(q['ouverture_exterieure_mm']>0 for q in retenus),
               ouverture_max_mm=max((q['ouverture_exterieure_mm']for q in retenus),default=0.),
               embouts_internes=len(retirer),sommets_soudes=len(cibles),
               sous_faces=2*len(modifs),details=retenus)
    if not retenus:return bilan
    bm=bmesh.new()
    try:
        bm.from_mesh(ma)
        bm.faces.ensure_lookup_table()
        bm.verts.ensure_lookup_table()
        # Empreinte de chaque lit avant modification. Toutes les vérifications
        # suivantes utilisent les positions monde, quelle que soit l’origine.
        pieces=[]
        for r in modifs.values():
            cle=r['id']
            retirer.add(cle-5)   # dessus du fût, intérieur à la pierre
            retirer.update([cle-4,cle-2])  # têtes de la couvertine
            for i in range(4):
                # La largeur du débord reste de 42,5 mm à l’aplomb de chaque parement.
                if i in (0,2) and (cle,i) in jointes:continue
                a,b=i-1,i
                ft=r['idx'][4]
                bas=r['idx'][5:9,1]
                haut=r['idx'][9]
                if i in (1,3):
                    idx=[bas[a],ft[a],ft[b],bas[b]]
                else:
                    idx=[bas[a],ft[a],ft[b],bas[b],haut[b],haut[a]]
                mat=bm.faces[cle-4+i].material_index
                pieces.append(([bm.verts[int(j)]for j in idx],idx,mat))
        liaison={bm.verts[j]:bm.verts[i]for j,i in cibles.items()}
        inv=np.linalg.inv(M)
        for j in set(cibles)|set(cibles.values()):
            bm.verts[j].co=inv[:3,:3]@sortie[j]+inv[:3,3]
        # Prolonger la texture UV par interpolation affine de chaque face.
        uv=list(bm.loops.layers.uv.values())
        if uv:
            ids=[j for r in modifs.values() for j in range(r['id']-9,r['id']+1) if j not in retirer]
            fi=np.array([faces[j] for j in ids],int)
            v=xyz[fi]
            # Les coordonnées héritées sont en simple précision. La troisième
            # direction d'un quad plan ne doit pas amplifier l'arrondi des UV.
            idx=np.linalg.pinv(v-v.mean(axis=1,keepdims=True),rcond=1.e-4)
            delta=(sortie[fi]-v)@idx
            boucles=[lp for j in ids for lp in bm.faces[j].loops]
            for couche in uv:
                old=np.array([lp[couche].uv[:]for lp in boucles]).reshape(-1,4,2)
                for lp,p in zip(boucles,(old+delta@old).reshape(-1,2)):
                    lp[couche].uv=p
        bmesh.ops.delete(bm,geom=[bm.faces[j]for j in retirer],context='FACES_ONLY')
        for sommets,ids,mat in pieces:
            f=bm.faces.new(sommets)
            f.material_index=mat
            pts=sortie[ids]
            if len(ids)==4:tex=pts[:,:2]
            else:
                u=pts[3,:2]-pts[0,:2]
                tex=np.column_stack((pts[:,:2]@(u/DIST(u)),pts[:,2]))
            for couche in uv:
                for lp,st in zip(f.loops,tex):lp[couche].uv=st
        bmesh.ops.weld_verts(bm,targetmap=liaison)
        libres=set(v for v in liaison.values() if v.is_valid)
        orphelines={e for v in libres for e in v.link_edges if not e.link_faces}
        if orphelines:bmesh.ops.delete(bm,geom=list(orphelines),context='EDGES')
        bm.normal_update()
        # Les pieds des soutènements restent ouverts sur le terrain comme
        # en V61. En tête, chaque arête doit unir deux parements opposés.
        controles={e for v in libres for e in v.link_edges
                   if all(len(t.link_faces)>2 for t in e.verts)}
        assert all(e.is_contiguous for e in controles),obj.name
        assert min(f.calc_area() for v in libres for f in v.link_faces)>1.e-8,obj.name
        assert len(bm.faces)==len(faces)-len(retirer)+len(pieces)
        bilan['aretes_verifiees']=len(controles)
        bm.to_mesh(ma)
        ma.update()
    finally:
        bm.free()
    return bilan


def construire(a):
    libre=axes(a.parcours)
    mesures={}
    points=[]
    for nom in (MURETS,COURTINES):
        if not a.obj(nom) or a.obj(nom).hide_render:continue
        b=raccorder(a.murs(nom),libre)
        mesures[nom]=b
        points.extend([[round(p[k],4)for k in 'xyz']for p in b['details']])
    return dict(points=points,ouvrages=mesures,
                raccords=sum(o['raccords']for o in mesures.values()),
                angles=sum(o['angles']for o in mesures.values()),
                ouvertures=sum(o['ouvertures']for o in mesures.values()))
