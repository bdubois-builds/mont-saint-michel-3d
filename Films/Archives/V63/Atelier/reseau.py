"""Contre-visite de l'ensemble des axes du village sur les maillages évalués.
Les lignes éditées dans le .blend priment sur les anciens axes du catalogue.
Exécution sous bpy 4.5 avec scipy. Le calcul ne modifie pas la scène.
"""
from pathlib import Path
import json, sys, math, time
from collections import Counter
import bpy
from mathutils import Vector, Matrix
from mathutils.bvhtree import BVHTree
import numpy as np
from scipy.spatial import cKDTree

D=Path(__file__).resolve().parent
BANDES=('axe','gauche','droite','rive_gauche','rive_droite')
PAS=.10
HAUT,BAS=1.80,.56
SEUIL=.24
def enregistrer(nom,r):
    p=Path('Controle',nom+'.json')
    p.parent.mkdir(exist_ok=True,parents=True)
    t=p.with_suffix('.part')
    t.write_text(json.dumps(r,ensure_ascii=False,separators=(',',':'),allow_nan=False),encoding='utf8')
    t.replace(p)

def axe(r):
    p=np.asarray(r['xyz'],float)
    # Espacement régulier en plan. Ignorer les points consécutifs identiques.
    d=np.linalg.norm(np.diff(p[:,:2],axis=0),axis=1)
    p=p[np.r_[True,d>1.e-7]]
    assert len(p)>1,r['id']
    arc=np.r_[0,np.cumsum(np.linalg.norm(np.diff(p[:,:2],axis=0),axis=1))]
    x=np.linspace(0,arc[-1],1+int(math.ceil(arc[-1]/PAS)))
    def pos(t):return np.column_stack([np.interp(t,arc,col) for col in p.T])
    q=pos(x)
    v=pos(x+.11)[:,:2]-pos(x-.11)[:,:2]
    t=np.column_stack((-v[:,1],v[:,0],np.zeros(len(q))))
    t/=np.maximum(np.linalg.norm(t,axis=1),1e-9)[:,None]
    w=.42*r['largeur']
    r.update(longueur=round(float(arc[-1]),4),stations=len(q))
    return q[:,None,:]+np.asarray([0.,.30,-.30,w,-w])[None,:,None]*t[:,None,:]

def itineraires(s):
    a=json.loads((D/'voies-axes.json').read_text(encoding='utf8'))
    rep={}
    for ob in s.objects:
        if ob.type!='CURVE' or not ob.get('source'):continue
        k=ob['source']
        if isinstance(k,str) and k.startswith('w'):
            assert k not in rep,k
            rep[k]=ob
    routes=a['voies']
    assert len(set(r['id'] for r in routes))==len(routes)
    for r in routes:
        ob=rep[r['id']]
        assert len(ob.data.splines)==1 and ob.data.splines[0].type=='POLY',r['id']
        r['xyz']=[[round(z,5)for z in ob.matrix_world@Vector(p.co[:3])] for p in ob.data.splines[0].points]
        r['revu_v59']=bool(ob.get('V59',False))
    return routes,a['licence']

def objets(s):
    def visiter(o,m,nom):
        if o.hide_render:return
        if o.instance_type=='COLLECTION' and o.instance_collection:
            c=o.instance_collection
            if c.hide_render:return
            t=m@Matrix.Translation(-c.instance_offset)
            for f in c.all_objects:
                yield from visiter(f,t@f.matrix_world,nom+' / '+f.name)
        elif o.type in ('MESH','CURVE','SURFACE','FONT'):
            yield o,m,nom
    for o in s.objects:
        if not o.hide_render and o.visible_get():
            yield from visiter(o,o.matrix_world.copy(),o.name)

def sonder(s,p):
    """Première surface par sonde. Index spatial des sondes, BVH de chaque objet voisin."""
    dg=bpy.context.evaluated_depsgraph_get()
    index=cKDTree(p)
    z=np.full(len(p),-np.inf)
    nz=np.zeros(len(p))
    ident=np.full(len(p),-1,dtype=int)
    noms=[]
    t=time.time()
    for o,m,nom in objets(s):
        e=o.evaluated_get(dg)
        if o.type=='MESH' and not len(e.data.polygons):continue
        M=np.array(m)
        box=np.asarray(e.bound_box)@M[:3,:3].T+M[:3,3]
        lo=box.min(0)-[1e-4,1e-4,HAUT+.0001]
        hi=box.max(0)+[1e-4,1e-4,BAS+.0001]
        ii=index.query_ball_point((lo+hi)*.5,np.linalg.norm(hi-lo)*.5001)
        if not ii:continue
        ii=np.asarray(ii)
        q=p[ii]
        ii=ii[np.all((q>=lo)&(q<=hi),axis=1)&(z[ii]<hi[2]-BAS)]
        if not len(ii):continue
        inv=m.inverted_safe()
        nrm=inv.to_3x3().transposed()
        d=inv.to_3x3()@Vector((0,0,-1))
        taille=(BAS+HAUT)*d.length
        if taille<1e-7:continue
        d.normalize()
        b=BVHTree.FromObject(o,dg)
        no=len(noms)
        noms.append(nom)
        for i in ii:
            a=Vector(p[i]);a.z+=HAUT
            h,n,_,_=b.ray_cast(inv@a,d,taille)
            if h is None:continue
            val=(m@h).z
            if val>z[i]:
                z[i]=val;nz[i]=abs((nrm@n).normalized().z);ident[i]=no
        del b
        if len(noms)%250==0:print('Objets sondés',len(noms),round(time.time()-t,1),flush=True)
    noms.append(None)
    return z,nz,ident,noms

def indices(g):
    return np.flatnonzero(g).tolist()

def points_contigus(a):
    ind=indices(a)
    if not ind:return
    debut=fin=ind[0]
    for i in ind[1:]:
        if i>fin+1:
            yield debut,fin
            debut=i
        fin=i
    yield debut,fin

def qualifier(r,p,z,nz,idx,noms,details):
    delta=z-p[:,:,2]
    code=np.full(z.shape,'sol',object)
    code[nz<.55]='pente'
    code[delta<-.36]='bas'
    code[delta>.402]='haut'
    code[~np.isfinite(z)]='vide'
    for i,j in zip(*np.where(code=='haut')):
        if any(x in noms[idx[i,j]].lower() for x in ('feuillu','arbre','arbuste','buisson','feuillage','hortensia','lierre','haie','fougère')):
            code[i,j]='vegetation'
    r['contacts']={b:dict(Counter(code[:,j]))for j,b in enumerate(BANDES)}
    # Ne pas assimiler un chanfrein de pavé ou un nez isolé à un obstacle.
    al=code[:,:3].copy()
    relief=np.zeros(al.shape)
    for j in range(3):
        for debut,fin in points_contigus(al[:,j]=='pente'):
            if debut==fin:al[debut,j]='sol'
        ok=(al[1:,j]=='sol')&(al[:-1,j]=='sol')
        for i in indices(ok):
            h=z[i+1,j]-z[i,j]
            if abs(h)>SEUIL:
                al[i+1,j]='ressaut'
                relief[i+1,j]=h
    def valeur(x):return round(float(x),4) if np.isfinite(x)else None
    def info(i,j):
        k=al[i,j]
        return dict(classe=k,station=i,xyz=[valeur(v) for v in p[i,0]],bande=BANDES[j],
                    objet=noms[idx[i,j]],ecart=valeur(relief[i,j] if k=='ressaut' else delta[i,j]))
    alertes=[]
    for j in range(3):
        for k in sorted(set(al[:,j])-{'sol'}):
            for a,b in points_contigus(al[:,j]==k):
                # La priorité porte sur la voie et pas sur les bandes de rive.
                fort=k in ('haut','vide','bas','ressaut') and (j==0 or b>a)
                i=max(range(a,b+1),key=lambda t:abs(relief[t,j] if k=='ressaut' else delta[t,j]))
                alertes.append(dict(info(i,j),debut=a,fin=b,prioritaire=bool(fort)))
                for n in range(a,b+1):
                    details.append(dict(info(n,j),id=r['id'],point=[valeur(v) for v in p[n,j]],
                        coupe=[[valeur(z[n,l]),valeur(nz[n,l]),noms[idx[n,l]]]for l in range(5)]))
    alertes.sort(key=lambda q:q['debut'])
    r['alertes']=alertes
    r['etat']='prioritaire' if any(a['prioritaire']for a in alertes) else 'a_verifier' if alertes else 'libre'
    r['profil']=[valeur(h) if code[i,0] in ('sol','pente')else None for i,h in enumerate(z[:,0])]

def relever(s,etape):
    t=time.time()
    assert bpy.context.scene==s
    bpy.context.view_layer.update()
    voies,licence=itineraires(s)
    data=[axe(r) for r in voies]
    p=np.vstack(data)
    print('Profils',len(voies),len(p),'stations',len(p)*5,'verticales',flush=True)
    z,nz,idx,noms=sonder(s,p.reshape(-1,3))
    k=0
    details=[]
    for r,P in zip(voies,data):
        n=len(P)
        qualifier(r,P,z.reshape(-1,5)[k:k+n],nz.reshape(-1,5)[k:k+n],idx.reshape(-1,5)[k:k+n],noms,details)
        k+=n
    alertes=[a for r in voies for a in r['alertes']]
    bilan=dict(voies=len(voies),longueur=round(sum(r['longueur'] for r in voies),3),stations=k,sondages=5*k,
        alertes=len(alertes),prioritaires=sum(a['prioritaire'] for a in alertes),
        etat=dict(Counter(r['etat'] for r in voies)),classe=dict(Counter(a['classe']for a in alertes)),
        objets=len(noms)-1,bandes={b:dict(sum((Counter(r['contacts'][b]) for r in voies),Counter()))for b in BANDES})
    enregistrer('details-'+etape,dict(bandes=BANDES,coupe=['z','normale_z_absolue','objet'],details=details))
    enregistrer('reseau-'+etape,dict(bilan=bilan,voies=voies,licence=licence,
        methode='Axes du fichier Blender, pas en plan ≤ 10 cm. Premier contact entre +1,80 m et −56 cm. Axe et bandes ±30 cm, rives indicatives à ±42 % de la largeur. Les rives ne déclenchent pas d’alerte. Seuils de −36 et +40,2 cm, ressaut >24 cm, pente si |normale Z| < 0,55 sur plusieurs stations. Les indices sont inclusifs à partir de zéro. Un contact isolé avec un chanfrein reste compté dans les contacts. Une alerte invite à contrôler le modèle et le tracé. Le sondage ne garantit ni accessibilité ni continuité entre les stations.'))
    print('Réseau',etape,bilan['etat'],bilan['classe'],round(time.time()-t,1),flush=True)
    return bilan

if __name__=='__main__':
    bpy.ops.wm.open_mainfile(filepath=str(Path(sys.argv[1]).resolve()),use_scripts=False,load_ui=False)
    assert not any(l.is_missing for l in bpy.data.libraries)
    relever(bpy.context.scene,sys.argv[2])
    print('FIN',flush=True)
