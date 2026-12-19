"""Diagnostic orthographique du Mont. Exécuter après compilation de relief.cpp."""
from inventaire import *
from repere import local
import hashlib,re
def etiquette(n):
 return bool(re.search('feuill|plante|herbes?|prairie|rosier|lierre|fleurs?|arbre|arbust|rameau|houppi|branch|fronde|frondaison|gramin|brin|fusain|ramure|haie|buisson|hortensia|buis |bosquet|végét|tronc|tilleul|charme|tamaris|érable|verdure|rosette',n,re.I)) and not re.search('m[oô]ellon|mur |pierre|pavé|motif|chapiteau|sculpt|arcade|dallag|terre|socle|pignon|dalle|sol |maçonnerie|logis • maçonnerie|taille|corniche|couverture|tablier|étage|toiture|plancher|grille|muret|trottoir|créneau|seuil',n,re.I)
def images(mat):
 if not mat or not mat.use_nodes:return 'sans nœuds',[]
 vus=set();img=[];noeuds=set()
 def f(t):
    if not t or t.name in vus:return
    vus.add(t.name)
    for n in t.nodes:
        noeuds.add(n.type)
        if n.type=='GROUP':f(n.node_tree)
        if n.type=='TEX_IMAGE' and n.image:img.append(n.image.name)
 f(mat.node_tree)
 if mat.name.startswith('Granite, ardoise et jardins'):ty='relevé'
 elif img:ty='images'
 elif any(k.startswith('TEX_')for k in noeuds):ty='procédural'
 else:ty='autre'
 return ty,sorted(set(img))
def inventaire(sc,nom):
 d={'nom':sc.name,'objets':len(sc.objects),'types':dict(Counter(o.type for o in sc.objects)),'images':{},'materiaux':{}}
 for a in bpy.data.images:
    if a.source!='FILE':continue
    x=bpy.path.abspath(a.filepath,library=a.library)
    d['images'][a.name]=('embarquée' if a.packed_file else 'disque' if Path(x).is_file() else 'absente')
 for a in bpy.data.materials:d['materiaux'][a.name]=images(a)
 d['repartitions']={o.name:[o.type,sorted(c.name for c in o.users_collection),o.hide_render,o.visible_camera]for o in sc.objects}
 Path(nom+'-materiaux.json').write_text(json.dumps(d,ensure_ascii=False))
 print('Inventaire',d['nom'],d['objets'],d['types'],Counter(d['images'].values()),Counter(x[0]for x in d['materiaux'].values()))

import json,math,ctypes as ct,os
from pathlib import Path
D=Path(__file__).resolve().parent.parent
raster=ct.CDLL(str(D/'relief.so')).projet
raster.argtypes=[ct.c_int]*5+[ct.c_void_p]*6;raster.restype=None
def array(r,k,n=1,dtype='i'):
 a=np.empty(len(r)*n,dtype);r.foreach_get(k,a)
 return a if n==1 else a.reshape(-1,n)
def vise(az,ele,centre,w,h,e):
 t,b=np.radians([az,ele]);x,y=np.sin(t),np.cos(t)
 a=np.array([[-y,x,0],[x*np.sin(b),y*np.sin(b),-np.cos(b)],[x*np.cos(b),y*np.cos(b),np.sin(b)]])
 a[:2]*=e
 return np.column_stack([a,np.array([w*.5-.5,h*.5-.5,0])-a@centre])
def general():
 w,h,e=2160,1860,5.3
 return w,h,[vise(180,90,[0,-8,0],w,h,e)]+[vise(i,26,[0,-6,60],w,h,e)for i in range(0,360,45)]+[vise(i+22.5,10,[0,-6,52],w,h,e)for i in range(0,360,45)]
def calcul(s,nom,precision=False):
 w,h,cams=general()
 if precision:
    w,h,e=2180,1560,15
    cams=[vise(180,90,[-6,2,72],w,h,e)]+[vise(i,47,[-6,2,85],w,h,e)for i in range(0,360,45)]
 r=np.ascontiguousarray(cams,'f')
 dep=np.full((len(r),h,w),-1e4,'f');idx=np.zeros(dep.shape,'I')
 obs=objets(s);infos=[['vide',[],0]]
 for o in obs:
    if o.hide_viewport or o.hide_get():
        o.hide_viewport=False;o.hide_set(False)
    for mod in o.modifiers:
        if mod.show_render!=mod.show_viewport:mod.show_viewport=mod.show_render
 bpy.context.view_layer.update()
 dg=bpy.context.evaluated_depsgraph_get()
 N=0;zones={}
 wt=3640;ht=3500
 rt=np.ascontiguousarray([vise(180,90,[0,0,0],wt,ht,10)],'f')
 dd=np.full((ht,wt),-1e4,'f');ii=np.zeros(dd.shape,'I')
 catalogue=[]
 def entrees():
    for o in obs:
        if o.name!='Atmosphère de l’abbatiale':
            a=o.evaluated_get(dg)
            yield a,a.matrix_world
    for el in dg.object_instances:
        if el.is_instance and el.object.type=='MESH' and not el.object.hide_render and el.object.visible_camera:
            yield el.object,el.matrix_world
 for j,(a,trans) in enumerate(entrees()):
    o=a
    if o.type=='MESH':m=a.data
    else:m=a.to_mesh()
    n=len(m.loop_triangles)
    if not n:continue
    M=np.asarray(trans,dtype='f')
    v=np.ascontiguousarray(array(m.vertices,'co',3,'f')@M[:3,:3].T+M[:3,3])
    if precision:
        if (v.min(0)>[100,100,164]).any()or(v.max(0)<[-100,-100,32]).any():continue
    t=array(m.loop_triangles,'vertices',3)
    mat=array(m.polygons,'material_index')[array(m.loop_triangles,'polygon_index')].astype('I')
    mats=[p.name if p else '-'for p in m.materials]or ['-']
    assert mat.max()<4096
    codes=mat+len(infos)*4096
    infos.append([o.name,mats,n]);N+=n
    b=v.min(0);h1=v.max(0);centre=local((b+h1)*.5)
    # Deux objets ne sont déclarés identiques que si les sommets et triangles évalués le sont au mm et dans le même ordre.
    hh=hashlib.sha256(np.rint(v*1000).astype('i').tobytes());hh.update(t.tobytes())
    mm=np.bincount(mat.astype(int))
    absents=sum(int(q)for k,q in enumerate(mm)if k>=len(mats) or mats[k]=='-')
    photo=sum(int(q)for k,q in enumerate(mm)if k<len(mats) and mats[k].startswith('Granite, ardoise et jardins'))
    veg=etiquette(o.name)
    catalogue.append([len(infos)-1,o.name,n,absents,photo,int(bool(m.uv_layers.active)),int(veg),*np.round(b,3),*np.round(h1,3),*np.round(centre,3),hh.hexdigest()])
    if not veg and b[2]<170 and h1[2]>0 and not (b[:2]>[182,175]).any() and not (h1[:2]<[-182,-175]).any():
        raster(len(v),n,1,wt,ht,*(z.ctypes.data for z in (rt,v,t,codes,dd,ii)))
    if not (o.name.startswith('V48')) and any(z.startswith('Granite, ardoise et jardins')for z in mats)or o.name=='Versants et grève du Mont':
        l=str(len(infos)-1)
        zones[l+'v']=v;zones[l+'t']=t;zones[l+'m']=mat.astype('B')
    raster(len(v),n,len(r),w,h,*(z.ctypes.data for z in (r,v,t,codes,dep,idx)))
    if o.type!='MESH':a.to_mesh_clear()
    if j%1000==0:print('Inspection',j,N)
 with (D/'Mesures'/('objets-'+nom+'.csv')).open('w',newline='')as f:
    out=csv.writer(f);out.writerow(['id','nom','triangles','sans_matiere','releve','uv','plantes','xmin','ymin','zmin','xmax','ymax','zmax','u_nef','v_nord','z','signature_mm']);out.writerows(catalogue)
 np.savez_compressed(nom+'-z.npz',z=dd,i=ii,r=rt)
 print(len(infos)-1,'objets',N,'triangles')
 np.savez_compressed(nom+'.npz',ids=idx,d=dep,r=r)
 if zones:np.savez_compressed(nom+'-surface.npz',**zones)
 Path(nom+'.json').write_text(json.dumps(infos,ensure_ascii=False))

if __name__=='__main__':
 s=charger(sys.argv[1]);nom=sys.argv[2]
 inventaire(s,nom)
 calcul(s,nom)
