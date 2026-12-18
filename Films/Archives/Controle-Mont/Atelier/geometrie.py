"""Lecture en mémoire du master et de l'option du jardin. Ne sauvegarde aucune scène."""
from inventaire import *
import ctypes as ct,hashlib,json,re
from collections import defaultdict
src=Path(sys.argv[1]).resolve()
def empreinte(p):
 with p.open('rb')as f:return hashlib.file_digest(f,'sha256').hexdigest()
assert empreinte(src)=='8790991f39f391c8f132d29b0c880e7d8e1a3e20fc8444438c8b7f90b2507144'
assert empreinte(src.parents[2]/'Tournage/Traverse-Tournage.blend')=='56f5fe6c65264c4000b9693725eda16e9725f662e18ddef27b4bb1b3d4112bf5'
sc=charger(src)
assert len(sc.objects)==6452
sys.path.insert(0,str(Path(sys.argv[2]).resolve()))
import terrasse_sud as jardin
from calage import MUR,SOL,MOD
objects=objets(sc)
# Aligner le graphe de calcul sur les réglages de visibilité du rendu.
for o in objects:
 if o.hide_viewport or o.hide_get():
    print('rétabli',o.name)
    o.hide_viewport=False;o.hide_set(False)
 for mod in o.modifiers:
    if mod.show_render!=mod.show_viewport:
        print('réglage',o.name,mod.name,mod.show_render)
        mod.show_viewport=mod.show_render
bpy.context.view_layer.update()
def zeros():return np.zeros((3000,3200),'f'),np.zeros((3000,3200),'uint16')
ids=['vide'];seen={};doubles=[];vues=Counter();top=[];top0=[];tab={};count=Counter();conflits=[];allmesh={};alt=[]
proj=ct.CDLL('./vue.so').projet
proj.argtypes=[ct.c_int,ct.c_int]+4*[ct.c_void_p]
proj.restype=None
def array(r,k,n=1,dtype='i'):
 a=np.empty(len(r)*n,dtype);r.foreach_get(k,a)
 return a if n==1 else a.reshape(-1,n)
def libelle(pts):return np.round(pts.mean(axis=0),4).tolist()
def etat(o,m,pts):
 f=m.polygons
 n=array(f,'loop_total');debut=array(f,'loop_start')
 norm=array(f,'normal',3,'f')
 aire=array(f,'area',1,'f')
 v=array(m.loops,'vertex_index')
 return n,debut,norm,aire,v
def signature(P):
 # Sommets classés, sans orientation, grille de 1 mm.
 Q=np.rint(P*1000).astype('i')
 return Q[np.lexsort(Q.T)].tobytes()
def anciens(o):
 m=o.data
 n,debut,norm,aire,v=etat(o,m,None)
 pt=array(m.vertices,'co',3,'f')
 mat=array(m.polygons,'material_index')
 for i in np.where((n==4)&(norm[:,2]>.01)&(mat==2))[0]:
    p=pt[v[debut[i]:debut[i]+4]]
    tab[signature(p)]=int(i)
 print('faces de référence',len(tab),o.matrix_world)
anciens(sc.objects[MUR])
couches=defaultdict(list)
pans=[]
def ctrl(o,m,P,phase):
 nom=o.name
 if not len(m.polygons):return
 idx=ids.index(nom)
 n,debut,norm,aire,v=etat(o,m,P)
 M=np.asarray(o.matrix_world)[:3,:3]
 N=norm@np.linalg.pinv(M)
 e=np.linalg.norm(N,axis=1)
 nz=N[:,2]/(e+1.e-12)
 aire=aire*e*abs(np.linalg.det(M))
 if phase!=0:
    count['objets_mailles']+=1
    count['polygones']+=len(n)
    if aire.sum()>.25:
        key=hashlib.blake2b(np.round(P,4).tobytes()+n.tobytes()+v.tobytes(),digest_size=16).hexdigest()
        if key in allmesh:conflits.append([allmesh[key],nom,len(n)])
        else:allmesh[key]=nom
    # Recherche séparée sur tout objet maillé, intérieurs compris.
    ix=np.where((abs(nz)<.12)&(aire>=.15))[0]
    count['faces_verticales']+=len(ix)
    for i in ix:
        p=P[v[debut[i]:debut[i]+n[i]]]
        if len(p)==4 and np.ptp(p[:,2])>=.74 and abs(nz[i])<.045:
            vect=N[i,:2]/np.linalg.norm(N[i,:2]);u=np.array([-vect[1],vect[0]])
            d=p[:,:2]@u
            if np.ptp(d)>=.56:
                left=np.argsort(d)
                ls,rs=p[left[:2]],p[left[2:]]
                if max(abs(np.diff(np.sort(d))[[0,2]]))<.08:
                    pans.append([idx,i,*ls[:,:2].mean(axis=0),*rs[:,:2].mean(axis=0),ls[:,2].min(),rs[:,2].min(),ls[:,2].max(),rs[:,2].max()])
        k=signature(p)
        if k in seen:
            j,h,U=seen[k]
            doubles.append([j,h,idx,int(i),float(aire[i]),*libelle(p),int(np.sign(U@N[i]))])
        else:seen[k]=(idx,int(i),N[i].copy())
 if nom==MUR:
    ix=np.where((n==4)&(nz>.01)&(array(m.polygons,'material_index')==2))[0]
    K=[]
    for i in ix:
        p=P[v[debut[i]:debut[i]+4]]
        ref=tab.get(signature(p),-1)
        assert ref>=0
        K.append([ref,*p.flatten()])
    np.savetxt('brut%d.txt'%phase,K,fmt='%.6f')
    print(len(K),'couronnements',phase)
 elif phase!=0:
    # Balayage indépendant des bandes supérieures sur tous les maillages.
    ix=np.where((n==4)&(nz>.48)&(aire>.031)&(aire<28))[0]
    if len(ix):
        Q=P[v[debut[ix,None]+np.arange(4)]]
        L=np.linalg.norm(np.diff(Q[:,:3,:2],axis=1),axis=2)
        w=L.min(axis=1);l=L.max(axis=1)
        sel=(w>=.115)&(w<1.14)&(l>.18)&(l<24)&(Q[:,:,2].min(axis=1)>5.9)
        if sel.any():top.append(np.c_[np.full(sel.sum(),idx),ix[sel],Q[sel].reshape(-1,12)].astype('f'))
def passe(obs,phase,buf):
 deps=bpy.context.evaluated_depsgraph_get()
 for k,o in enumerate(obs):
    if not k%800:print('lot',k,len(obs))
    if o.type!='MESH' or o.name=='Atmosphère de l’abbatiale':continue
    nom=o.name
    oe=o.evaluated_get(deps); m=oe.data
    if not len(m.polygons):continue
    ids.append(nom)
    P=array(m.vertices,'co',3,'f')
    M=np.asarray(oe.matrix_world,dtype='float64')
    P=np.ascontiguousarray(P@M[:3,:3].T+M[:3,3],dtype='f')
    ctrl(o,m,P,phase)
    if re.search('Pleine mer|marée|^Pelouse tondue|Sud • Massif fleuri|V33 • (22|23|24|25|26|27|28|29|30|33|35|42) •|V32 • (02|03|05) •|brins de fétuque|feuillage du jardin|feuillage •|ramures|hortensias|prairie rase|fougères|lierre|yuccas|bu[iî]s|couvre-sol|herbes et vivaces|graminées|arbu[s]|érable|floraisons|massifs du versant|floraison|^Sud • .*(feuill|buisson|fleur|brins|arbuste|végét|plantation|haie|ramure|herbe)',nom,re.I):continue
    triangles=array(m.loop_triangles,'vertices',3)
    if not len(triangles):continue
    count['triangles_projection']+=len(triangles)
    proj(len(triangles),len(ids)-1,P.ctypes.data,triangles.ctypes.data,buf[0].ctypes.data,buf[1].ctypes.data)
    x0,y0=P[:,:2].min(axis=0); x1,y1=P[:,:2].max(axis=0)
    for x,y in [(138.88,-34.74),(126.38,-19.93),(131.79,-17.93),(-92.87,-70.38),(84.78,21.60),(41.42,47.51),(102.18,-71.57),(47.44,18.67)]:
        if x0<x<x1 and y0<y<y1:
            t=P[triangles]
            a,b,c=t[:,0],t[:,1]-t[:,0],t[:,2]-t[:,0]
            den=b[:,0]*c[:,1]-b[:,1]*c[:,0]
            den[abs(den)<1e-9]=np.nan
            l=((x-a[:,0])*c[:,1]-(y-a[:,1])*c[:,0])/den
            k=(b[:,0]*(y-a[:,1])-b[:,1]*(x-a[:,0]))/den
            hit=(l>=0)&(k>=0)&(l+k<=1)
            if hit.any():
                z=(a[:,2]+l*b[:,2]+k*c[:,2])[hit]
                couches[str((x,y))].append([nom,phase,sorted(set(np.round(z,3).tolist()),reverse=True)[:10]])
def sortie(path,b):
 np.savez_compressed(path,z=np.rint(b[0]*100).astype('uint16'),obj=b[1])
print(Counter((o.name.split(' • ')[0][:20],o.instance_type) for o in sc.objects if o.instance_type!='NONE').most_common(20))
print('écarts de visibilité',sum(o.hide_viewport or o.hide_get() for o in objects),sum(t.show_render!=t.show_viewport for o in objects for t in o.modifiers))
fixe=zeros()
var={MUR,SOL,'Pavés et marches • réseau public'}
passe([o for o in objects if o.name not in var],-1,fixe)
print(count)
ref=[x.copy()for x in fixe]
passe([sc.objects[n]for n in sorted(var)],0,ref)
sortie('v39',ref);del ref
print('Jardin')
jardin.appliquer(sc)
bpy.context.view_layer.update()
passe([o for o in objets(sc) if o.name in var or o.name in sc.collection.children[jardin.COL].objects],1,fixe)
sortie('jardin',fixe)
np.savez_compressed('dessus',q=np.vstack(top),pans=np.array(pans,dtype='f'))
print(count,len(top),len(doubles),len(conflits))
Path('couches.json').write_text(json.dumps(couches,ensure_ascii=False,indent=1))
Path('controle.json').write_text(json.dumps(dict(noms=ids,faces=doubles,objets=conflits,compte=count),ensure_ascii=False))
