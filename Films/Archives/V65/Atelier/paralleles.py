"""Croiser les têtes de murs du réseau et les lignes de marche réellement chargées.
python Atelier/paralleles.py Village/Scenes/Retouches.blend avant
python Atelier/paralleles.py Village/Scenes/Passages.blend apres
Les distances sont en mètres. Le calcul ne modifie aucun objet.
"""
from pathlib import Path
from collections import Counter, defaultdict
import json, sys, hashlib
import numpy as np
from scipy.spatial import cKDTree

RESEAU='Murets, terrasses et garde-corps'
COURTINES='Courtines et mâchicoulis'
SITES=('Saint-Pierre • Cimetière et garde-corps','Remblais et soutènements ouest',
       'Tour du Roy • enceinte et parapet')
CIMES=('Sud • Chaperons à coupe commune','V57 • Jardin sud • Chaperons et joints',
       'V57 • Gabriel • Couvrement de la courtine','V41 • Bastion • chape du parapet',
       'V42 • 05 · Parapet et couvertines','V64 • Saint-Pierre • Joue et quatre',
       'V56 • 27 · Chaperons de rive')
NORM=np.linalg.norm

def cible(n):
    return n in (RESEAU,COURTINES,*SITES) or n.startswith(('Murs • ','V29 • Parement • ',*CIMES))

def matiere(n,mat,i):
    if n.startswith('Murs • '):return mat.endswith(' • coupes')
    if n.startswith('V29 • Parement • '):return mat.endswith(' • Chaperon')
    if n in SITES:return mat.endswith('Pierre taillée')
    if n in (RESEAU,COURTINES):return i==2
    if n.startswith('V64 • Saint-Pierre'):return i==1
    return n.startswith(CIMES)

def lecture(scene):
    import bpy
    dg=bpy.context.evaluated_depsgraph_get()
    for o in sorted(scene.objects,key=lambda o:o.name):
        if o.type!='MESH' or o.hide_render or not cible(o.name):continue
        ev=o.evaluated_get(dg)
        m=ev.data
        if not len(m.polygons):continue
        M=np.asarray(ev.matrix_world)
        xyz=np.empty(len(m.vertices)*3,dtype='f')
        m.vertices.foreach_get('co',xyz)
        v=xyz.reshape(-1,3)@M[:3,:3].T+M[:3,3]
        yield o.name,v,[list(f.vertices)for f in m.polygons],[f.material_index for f in m.polygons],[p.name if p else '' for p in m.materials]

def couronnement(v,f,m):
    # Les anciens linéaires de la courtine sont doubles par construction.
    # La galerie repose sur une ligne de fondation 1,35 ou 1,46 m plus bas.
    # Exclure les consoles de mâchicoulis et l’assise sous le chemin.
    centres={}
    for i,idx in enumerate(f):
        if m[i]!=2 or len(idx)!=4:continue
        a,b,c,d=v[idx]
        if abs(a[2]-d[2])+abs(b[2]-c[2])>.002:continue
        u=(b+c-a-d)[:2]*.5
        if NORM(u)<.1:continue
        n=np.array([-u[1],u[0]])/NORM(u)
        if max(abs((d-a)[:2]@n-.655),abs((c-b)[:2]@n-.655))<.012:
            centres[i]=(a+b+c+d)*.25
    if not centres:return set()
    x=np.array(list(centres.values()))
    a=cKDTree(x[:,:2])
    return {k for k,p in centres.items() if not any(1.29<x[j,2]-p[2]<1.52 for j in a.query_ball_point(p[:2],.78))}

def tables(donnees):
    # Uniquement les chaperons. Exclure parements, fausses assises et soubassements.
    triangles=[]; refs=[]; objets={}
    for n,v,f,m,mats in donnees:
        choix={i for i,t in enumerate(mats) if matiere(n,t,i)}
        if not choix:continue
        etage=couronnement(v,f,m) if n==COURTINES else None
        deb=len(triangles)
        for i,idx in enumerate(f):
            if etage is not None and i not in etage:continue
            if m[i] not in choix or len(idx) not in (3,4):continue
            if n==SITES[0]:
                # Le cimetière regroupe les tombes et le mur d’enceinte.
                # Seuls les trois chaperons filants de 40 cm portent la grille.
                X=v[idx,:2]
                longueurs=NORM(X-np.roll(X,1,axis=0),axis=1)
                if longueurs.max()<3 or abs(longueurs.min()-.40)>.01:continue
            for j in range(1,len(idx)-1):
                t=v[[idx[0],idx[j],idx[j+1]]]
                a,b=t[1]-t[0],t[2]-t[0]
                z=a[0]*b[1]-a[1]*b[0]
                if z<.001:continue
                # Profil vers le haut, au plus 55° de pente, sans flanc de mur.
                if z*z<.33*((a[1]*b[2]-a[2]*b[1])**2+(a[2]*b[0]-a[0]*b[2])**2+z*z):continue
                triangles.append(t)
                refs.append((n,i))
        if len(triangles)>deb:objets[n]=len(triangles)-deb
    return np.asarray(triangles),refs,objets

def clip(p,d):
    """Coupe convexe. Le signe est celui de la distance au demi-plan."""
    ok=d>=0
    if ok.all():return p
    if not ok.any():return p[:0]
    r=[]
    for i,b in enumerate(ok):
        if b!=ok[i-1]:
            r.append(p[i-1]+d[i-1]/(d[i-1]-d[i])*(p[i]-p[i-1]))
        if b:r.append(p[i])
    return np.asarray(r)

def aires(p):
    if len(p)<3:return 0.
    x,y=p.T
    return .5*abs(x@np.roll(y,-1)-y@np.roll(x,-1))

def voisins(xy,dist):
    lo=xy.min(axis=1);hi=xy.max(axis=1)
    c=(lo+hi)*.5;r=NORM((hi-lo)*.5,axis=1)
    arbre=cKDTree(c)
    # Regrouper par circonrayon pour éviter les recherches quadratiques.
    classes=np.maximum(0,np.ceil(np.log2(np.maximum(r,.25)/.25))).astype(int)
    for k in np.unique(classes):
        ids=np.flatnonzero(classes==k)
        # Un grand élément interroge toutes les classes inférieures.
        for debut in range(0,len(ids),450):
            sl=ids[debut:debut+450]
            liste=arbre.query_ball_point(c[sl],2*r[sl]+dist+.0001)
            i=np.repeat(sl,[len(g) for g in liste])
            j=np.fromiter((u for g in liste for u in g),int)
            ok=((r[i]>r[j])|((r[i]==r[j])&(i<j)))
            ok&=np.all(np.maximum(lo[i],lo[j])<=np.minimum(hi[i],hi[j])+dist,axis=1)
            if ok.any():yield i[ok],j[ok]

def recouvrements(t,refs,bilan):
    # La cote de chaque triangle est une fonction affine de XY. Deux coupes
    # supplémentaires donnent la surface exacte pour |Z1 − Z2| ≤ seuil.
    mat=np.column_stack((t[:,:,:2].reshape(-1,2),np.ones(len(t)*3))).reshape(-1,3,3)
    coeff=np.linalg.solve(mat,t[:,:,2,None])[:,:,0]
    for I,J in voisins(t[:,:,:2],0.):
        for i,j in zip(I,J):
            if refs[i]==refs[j]:continue
            p=t[i,:,:2]
            for a,b in zip(t[j],t[j,[1,2,0]]):
                p=clip(p,(p[:,1]-a[1])*(b[0]-a[0])-(p[:,0]-a[0])*(b[1]-a[1]))
                if len(p)<3:break
            surface=aires(p)
            if surface<.0001:continue
            bilan['intersections_xy']+=1
            a,b,c=coeff[i]-coeff[j]
            for seuil in (.20,.03):
                p=clip(p,seuil-(p[:,0]*a+p[:,1]*b+c))
                p=clip(p,seuil+(p[:,0]*a+p[:,1]*b+c))
                if seuil==.20:
                    s20=aires(p)
                    if s20<.0001:break
                    q=p.mean(0)
                    h=np.r_[q,1]@((coeff[i]+coeff[j])*.5)
                    z=abs(q[0]*a+q[1]*b+c)
                else:
                    yield ('recouvrement',np.r_[q,h],i,j,s20,aires(p),z,0.)

def rives(t,refs,bilan):
    # Les arêtes communes des triangulations sont internes. Ne pas assimiler
    # les deux côtés d'un même chaperon à deux ouvrages différents.
    pts=t[:,[[0,1],[1,2],[2,0]]].reshape(-1,2,3)
    cles=[tuple(sorted(p.tobytes() for p in e)) for e in np.rint(pts*1000).astype('i4')]
    comptes=Counter(cles)
    keep=np.array([comptes[k]==1 for k in cles])&(NORM(pts[:,1,:2]-pts[:,0,:2],axis=1)>=.18)
    seg=pts[keep]
    bilan['rives']=len(seg)
    if not len(seg):return
    src=np.flatnonzero(keep)//3
    p=seg[:,0,:2];v=seg[:,1,:2]-p
    L=NORM(v,axis=1);u=v/L[:,None]
    centres=t[:,:,:2].mean(axis=1)
    rayon=NORM(t[:,:,:2]-centres[:,None],axis=2).max(axis=1)
    index=cKDTree(centres)
    inv=np.linalg.inv(t[:,1:,:2]-t[:,0:1,:2])
    def libre(q):
        ids=np.array(index.query_ball_point(q[:2],rayon.max()+.001),int)
        ids=ids[NORM(centres[ids]-q[:2],axis=1)<=rayon[ids]+.001]
        if not len(ids):return True
        uv=np.einsum('ij,ijk->ik',q[:2]-t[ids,0,:2],inv[ids])
        masque=(uv.min(axis=1)>-.0001)&(uv.sum(axis=1)<1.0001)
        z=t[ids,0,2]+(uv*(t[ids,1:,2]-t[ids,0:1,2])).sum(axis=1)
        return not np.any(masque & (abs(z-q[2])<=.20))
    for I,J in voisins(seg[:,:,:2],.44):
        cos=(u[I]*u[J]).sum(axis=1)
        ok=cos<-np.cos(np.radians(8.))
        i,j=I[ok],J[ok]
        if not len(i):continue
        # Arêtes de sens contraire séparées par un intervalle vide en plan.
        d=(u[i]-u[j]);d/=NORM(d,axis=1)[:,None]
        n=np.column_stack((d[:,1],-d[:,0]))
        s=(p[j]-p[i]);dt=(s*d).sum(axis=1)
        A=(v[i]*d).sum(axis=1); B=(v[j]*d).sum(axis=1)
        lo=np.maximum(0.,dt+B);hi=np.minimum(A,dt)
        ok=hi-lo>=.18
        for a in (lo,hi):
            ta=a/A;tb=(a-dt)/B
            gap=((s+tb[:,None]*v[j]-ta[:,None]*v[i])*n).sum(axis=1)
            zi=seg[i,0,2]+ta*(seg[i,1,2]-seg[i,0,2])
            zj=seg[j,0,2]+tb*(seg[j,1,2]-seg[j,0,2])
            ok&=(gap>=.02)&(gap<=.44)&(abs(zi-zj)<=.20)
        mid=(lo+hi)*.5
        P=seg[i,0]+(mid/A)[:,None]*(seg[i,1]-seg[i,0])
        Q=seg[j,0]+((mid-dt)/B)[:,None]*(seg[j,1]-seg[j,0])
        for k in np.flatnonzero(ok):
            if not libre((P[k]+Q[k])*.5):continue
            yield ('proximite',(P[k]+Q[k])*.5,src[i[k]],src[j[k]],hi[k]-lo[k],
                   0.,abs(P[k,2]-Q[k,2]),NORM(P[k,:2]-Q[k,:2]))

def reperer(routes):
    # Associer une voie de même niveau en privilégiant le couloir du piéton.
    lignes=[]; ids=[]
    for r in routes:
        q=np.array(r['xyz'])
        for x,y in zip(q,q[1:]):
            k=max(1,int(np.ceil(NORM(y[:2]-x[:2])/.25)))
            lignes.extend(np.linspace(x,y,k+1));ids.extend([r]*(k+1))
    q=np.asarray(lignes)
    tree=cKDTree(q[:,:2])
    def voie(p):
        near=tree.query_ball_point(p[:2],6.)
        valid=[i for i in near if -.4<=p[2]-q[i,2]<=2.5]
        if not valid:return None
        i=min(valid,key=lambda j:(NORM(q[j,:2]-p[:2]),j))
        r=ids[i]
        return dict(id=r['id'],nom=r['nom'],axe=q[i].round(4).tolist(),
                    distance_xy_m=round(float(NORM(q[i,:2]-p[:2])),3),
                    hauteur_relative_m=round(float(p[2]-q[i,2]),3))
    return voie

def regrouper(cas,refs,voie):
    lots=defaultdict(list)
    for kind,p,i,j,*mesures in cas:
        (a,b),(c,d)=sorted((refs[i],refs[j]))
        lots[kind,a,c].append((p,b,d,*mesures))
    res=[]
    for (kind,a,b),grp in lots.items():
        xyz=np.array([g[0]for g in grp]);racine=list(range(len(grp)))
        def ref(i):
            while racine[i]!=i:i=racine[i]
            return i
        # La diagonale choisie pour trianguler un quad ne doit pas diviser
        # la rencontre en plusieurs groupes, même sur une longue dalle.
        premier={}
        for j,g in enumerate(grp):
            i=premier.setdefault(g[1:3],j)
            racine[j]=i
        for i,j in cKDTree(xyz).query_pairs(.76):
            u,v=ref(i),ref(j);racine[max(u,v)]=min(u,v)
        for k in sorted(set(map(ref,range(len(grp))))):
            tab=[g for i,g in enumerate(grp) if ref(i)==k]
            total=sum(q[3]for q in tab);proche=sum(q[4]for q in tab)
            if total<(.04 if kind=='recouvrement' else .75):continue
            p,x,y,*_=max(tab,key=lambda q:q[3])
            info=dict(type=kind,ouvrages=[a,b],faces=[x,y],xyz=p.round(4).tolist(),
                      voie=voie(p),paires=len(tab),ecart_z_med_m=round(float(np.median([q[5]for q in tab])),4))
            if kind=='recouvrement':info.update(surface_20cm_m2=round(total,4),surface_3cm_m2=round(proche,4))
            else:info.update(longueur_m=round(float(total),4),intervalle_med_m=round(float(np.median([q[6]for q in tab])),4))
            res.append(info)
    return sorted(res,key=lambda x:(not x['voie'],-x.get('surface_3cm_m2',0),-x.get('surface_20cm_m2',0),-x.get('longueur_m',0)))

def analyser(donnees,routes):
    t,refs,compte=tables(donnees)
    bilan=Counter()
    contacts=list(recouvrements(t,refs,bilan))+list(rives(t,refs,bilan))
    groupes=regrouper(contacts,refs,reperer(routes))
    bilan.update(dict(triangles=len(t),maillages=len(compte),groupes=len(groupes),
                      pres_des_voies=sum(bool(x['voie'])for x in groupes)))
    bilan.update(Counter(g['type'] for g in groupes))
    return dict(bilan=dict(bilan),groupes=groupes,triangles_par_ouvrage=compte)

if __name__=='__main__':
    import bpy
    from reseau import itineraires
    chemin,version=sys.argv[1:]
    bpy.ops.wm.open_mainfile(filepath=str(Path(chemin).resolve()),load_ui=False,use_scripts=False)
    scene=bpy.context.scene
    scene.frame_set(1)
    assert not any(lib.is_missing for lib in bpy.data.libraries)
    routes,licence=itineraires(scene)
    doc=analyser(lecture(scene),routes)
    with open(chemin,'rb') as f:doc['scene']=hashlib.file_digest(f,'sha256').hexdigest()
    doc['licence']=licence
    doc['methode']=("Sélection des chaperons par nom et matériau sur les maillages évalués, sans instanciation. Triangles montants d’au moins 5 cm². Les recouvrements sont additionnés par paires de faces, puis par proximité spatiale de 76 cm et par paire de maillages. Les seuils de 3 et 20 cm portent sur la distance verticale entre surfaces. Les contacts élémentaires inférieurs à 1 cm² et les groupes sous 400 cm² sont ignorés. Filtre des consoles et fondations basses de la courtine et des sépultures de Saint-Pierre. Rives opposées de 18 cm au moins, écart angulaire sous 8°, intervalle de 2 à 44 cm, dénivelé maximal 20 cm, intervalle libre en son centre, longueur cumulée minimale 75 cm. Rattachement indicatif au point de voie le plus proche à moins de 6 m en plan et de −40 cm à +2,5 m en hauteur relative. Une jonction ou un joint de construction peut déclencher le contrôle. Un ouvrage sans chaperon identifiable peut lui échapper.")
    path=Path('Controle')/('paralleles-'+version+'.json')
    path.parent.mkdir(exist_ok=True)
    path.write_text(json.dumps(doc,ensure_ascii=False,indent=1,allow_nan=False),encoding='utf-8')
    print('Parallèles',version,doc['bilan'],flush=True)
