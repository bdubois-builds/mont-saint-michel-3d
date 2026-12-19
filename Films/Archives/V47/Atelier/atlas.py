"""Diagnostic orthographique du Mont. Exécuter après compilation de relief.cpp."""
from inventaire import *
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
 w,h,e=1960,1780,6
 return w,h,[vise(180,90,[0,-8,0],w,h,e)]+[vise(i,26,[0,-6,60],w,h,e)for i in range(0,360,45)]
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
    if not (o.name.startswith('V47')) and any(z.startswith('Granite, ardoise et jardins')for z in mats)or o.name=='Versants et grève du Mont':
        l=str(len(infos)-1)
        zones[l+'v']=v;zones[l+'t']=t;zones[l+'m']=mat.astype('B')
    raster(len(v),n,len(r),w,h,*(z.ctypes.data for z in (r,v,t,codes,dep,idx)))
    if o.type!='MESH':a.to_mesh_clear()
    if j%1000==0:print('Inspection',j,N)
 print(len(infos)-1,'objets',N,'triangles')
 np.savez_compressed(nom+'.npz',ids=idx,d=dep,r=r)
 if zones:np.savez_compressed(nom+'-surface.npz',**zones)
 Path(nom+'.json').write_text(json.dumps(infos,ensure_ascii=False))
if __name__=='__main__':
 calcul(charger(sys.argv[1]),sys.argv[2],'--proche'in sys.argv)

