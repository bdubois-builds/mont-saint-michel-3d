"""Mesure directe sur le nouveau master aux repères des 13 raccords, indépendamment des trajectoires."""
from repere import *
from mortier import ouvrir,out,bpy,Matrix,BVHTree
ouvrir(out)
s=next(s for s in bpy.data.scenes if s.name.startswith('00 •'))
r=json.loads((root/'Reperes.json').read_text())
T=Matrix(r['vers_HT'])
pts=[];names=[]
for k,d in r['raccords'].items():
    for i,p in enumerate(d['seuils']):
        pts.append(p);names.append((k,i+1))
for y,z in [(5.2,70.35),(-15.6,70.35),(-39.96,71.05)]:
    names.append(('Transversale T',len(pts)-127));pts.append((11.2,y,z))
arr=np.array(pts);u=np.arange(8)*np.pi/4
sig=np.r_[[[0.,0.,0.]],np.c_[.05*np.cos(u),.05*np.sin(u),u*0]]
sig=np.r_[sig,sig[1:]*2,sig[1:]*3,sig[1:]*4]
p=(arr[:,None,:]+sig[None,:,:]).reshape(-1,3);p[:,2]+=1.34
m=len(p);dx=np.full(m,4.);up=np.full(m,14.);obj=['']*m;sup=['']*m
for o in sorted(s.objects,key=lambda i:i.name):
    if o.type!='MESH' or o.hide_render or not len(o.data.vertices) or o.name.startswith('Atmosphère de l’abbatiale'):continue
    bb=boite(o,T);l,h=bb.min(0)-.001,bb.max(0)+.001
    ii=np.flatnonzero((p[:,:2]>l[:2]).all(1)&(p[:,:2]<h[:2]).all(1)&(l[2]<p[:,2]+up)&(h[2]>p[:,2]-dx))
    if not len(ii):continue
    v,t=geometrie(o,T,True)
    b=BVHTree.FromPolygons(v.tolist(),t.tolist(),all_triangles=True)
    for j in ii:
        a=b.ray_cast(p[j],(0,0,-1),dx[j])[3]
        if a!=None:dx[j]=a;obj[j]=o.name
        a=b.ray_cast(p[j],(0,0,1),up[j])[3]
        if a!=None:up[j]=a;sup[j]=o.name
    del b
values=(1.34-dx).reshape(-1,len(sig));ee=values[:,:9]
with (root/'Controle-seuils.csv').open('w',encoding='utf-8-sig',newline='') as f:
    w=csv.writer(f)
    w.writerow('Raccord,Rang,X_HT,Y_HT,Z_prevu,Z_sol,Delta_m,Delta_abs_min_rayon_5cm_m,Sol_min_m,Sol_max_m,H_libre_m,Appui,Dessus'.split(','))
    for i,(k,j) in enumerate(names):
        h=arr[i,2];a=ee[i];u=len(sig)*i
        row=[k,j,*np.round(arr[i],4),*np.round([h+a[0],a[0],abs(a).min(),h+a.min(),h+a.max()],4),round(dx[u]+up[u],4) if sup[u] and obj[u] else '',obj[u],sup[u]]
        w.writerow(row)
        if k.startswith('Trans') or abs(a[0])>.035:print(*row[:11],obj[u])
print('max',abs(ee[:,0]).max(),'min',abs(ee).min(1).max(),'absents',obj.count(''),sup.count(''),'<35mm',np.sum(abs(ee[:128,0])<=.035))

assert all(obj) and all(sup)
# Les points destinés à la lecture sont indépendants des seuils de construction.
mov={}
with (root/'Appuis.csv').open('w',encoding='utf-8-sig',newline='') as f:
    w=csv.writer(f)
    w.writerow('Raccord,Rang,X_HT,Y_HT,Z_theorique,Z_mesure,Delta_m,Deport_m,Support'.split(','))
    for i,(k,j) in enumerate(names[:128]):
        v=values[i];use=abs(v)<.035
        e=0
        if not use[0]:
            # Si le repère est sur le nez, viser d’abord la même assise à 5 cm, sinon à 10 cm.
            g=np.flatnonzero(use);e=min(g,key=lambda a:(int((a-1)//8),abs(v[a])))
        q=arr[i]+sig[e];h=q[2]+v[e];depl=np.linalg.norm(sig[e])
        assert abs(v[e])<.035
        w.writerow([k,j,*q.round(6),round(h,6),round(v[e],6),round(depl,3),obj[i*len(sig)+e]])
        if e:mov[k+' / '+str(j)]=[round(depl,3),round(v[e],4),q.round(5).tolist()]
print('Décalages',len(mov),max(a[0] for a in mov.values()),mov.get('CH-CL / 50'))

