"""Audit en perspective. La marge autour du rectangle utile vaut environ 7 % par bord."""
from vues import *
import ctypes as ct, numpy as np
def unitaire(v):return v/np.linalg.norm(v)
def lentille(n,largeur=512):
    r,f,v,c=vues[n];d=unitaire(np.subtract(c,v));u=unitaire(np.cross(d,[0,0,1]))
    k=.884*largeur*f/36
    m=np.array([u*k,np.cross(d,u)*k,d])
    return np.c_[m,-m@v]
def calcul(sc,label,cles):
    from inventaire import objets
    import bpy
    from degager import array
    obs=objets(sc)
    for o in obs:
        if o.hide_viewport or o.hide_get():o.hide_viewport=False;o.hide_set(False)
        for mod in o.modifiers:mod.show_viewport=mod.show_render
    bpy.context.view_layer.update();dg=bpy.context.evaluated_depsgraph_get()
    raster=ct.CDLL(str(D/'lentille.so')).cadrer
    raster.argtypes=[ct.c_int]*5+[ct.c_void_p]*6;raster.restype=None
    w=512
    r=np.ascontiguousarray([lentille(n,w)for n in cles],'f')
    z=np.zeros((len(r),w,w),'f');i=np.zeros(z.shape,'I')
    noms=['Ciel'];compte=[0]
    for o in obs:
        if o.name=='Atmosphère de l’abbatiale':continue
        a=o.evaluated_get(dg)
        m=a.data if a.type=='MESH'else a.to_mesh()
        if not len(m.loop_triangles):continue
        t=array(m.loop_triangles,'vertices',3)
        M=np.asarray(a.matrix_world,dtype='f')
        v=np.ascontiguousarray(array(m.vertices,'co',3,'f')@M[:3,:3].T+M[:3,3])
        ids=np.full(len(t),len(noms),'I')
        noms.append(o.name);compte.append(len(t))
        raster(len(v),len(t),len(r),w,w,*(p.ctypes.data for p in (r,v,t,ids,z,i)))
        if o.type!='MESH':a.to_mesh_clear()
        if len(noms)%500==0:print('plans',len(noms))
    # Inclure les arbres distribués par les collections d'instances, dans
    # un tampon séparé pour ne pas perdre le contexte bâti vu entre les feuilles.
    naturel=[]
    for el in dg.object_instances:
        if not el.is_instance or el.object.type!='MESH' or el.object.hide_render or not el.object.visible_camera:continue
        if not el.object.name.startswith(('Arbre type','Silhouette','Gabarit','Fournil')):continue
        if not el.parent or el.parent.original.name not in sc.objects:continue
        parent=el.parent.original.name
        M=np.array(el.matrix_world);q=np.array(el.object.bound_box)
        v=q@M[:3,:3].T+M[:3,3]
        if not np.isfinite(v).all():continue
        naturel.append((parent,el.object.name,len(el.object.data.loop_triangles),v.min(0).tolist(),v.max(0).tolist()))
    (D/'Mesures'/('arbres-'+label+'.json')).write_text(json.dumps(naturel,ensure_ascii=False))
    print('Instances situées',len(naturel),flush=True)
    fiches={}
    for n,b in zip(cles,i):
        h=w*.5*min(vues[n][0],1/vues[n][0])
        u=b[round(w/2-h):round(w/2+h)]if vues[n][0]>=1 else b[:,round(w/2-h):round(w/2+h)]
        a,p=np.unique(u,return_counts=True)
        fiches[n]={noms[j]:[int(t),compte[j]]for j,t in zip(a,p)if j}
        print(n,len(fiches[n]),sum(t for _,t in fiches[n].values()))
    np.savez_compressed('cadres-'+label+'.npz',z=z,i=i,noms=np.array(noms),cles=cles)
    (D/'Mesures'/('visibles-'+label+'.json')).write_text(json.dumps(fiches,ensure_ascii=False))
if __name__=='__main__':
    from inventaire import charger
    calcul(charger(sys.argv[1]),sys.argv[2],sys.argv[3:]or list(vues))

