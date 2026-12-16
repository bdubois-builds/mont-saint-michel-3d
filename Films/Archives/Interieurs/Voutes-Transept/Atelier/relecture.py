"""Relire le fichier livré, la continuité du transept et les deux abouts."""
from plancher import *
from profils import evaluer
from section import coupe
from mathutils.kdtree import KDTree
from trajets import DEC
ouvre(Path(os.getenv("VERIFIER_BLEND",dst)))
assert len(bpy.data.scenes)==32 and len(bpy.data.libraries)==9
sc=scene(0);M=ref()
q=sc.objects['VT • '+DALLE]
rapport=dict(scenes=len(bpy.data.scenes),fichiers=len(bpy.data.libraries),borne=[],sommets=evaluer()[0])
data={}
def arbre(o):
    v,t=geometrie(o,M,True)
    return BVHTree.FromPolygons(v,t,all_triangles=True)
def z(a,x,y,z,s):
    r=a.ray_cast((x,y,z),(0,0,s),11)
    if not r[0]:return None
    return r[0].z
A=arbre(q)
# Indépendance des 557 dalles par rapport au profil du support.
lib=next(l for l in bpy.data.libraries if l.filepath.endswith('Notre-Dame.blend'))
old=next((o for o in bpy.data.objects if o.name==DALLE and o.library),None)
if not old:
    with bpy.data.libraries.load(bpy.path.abspath(lib.filepath),link=True,relative=False) as (r,w):w.objects=[DALLE]
    old=w.objects[0]
def dalles(o):
    v=geometrie(o,M)
    print('Z du sol',len(v),collections.Counter(v[:,2].round(3)).most_common(7))
    return v[(v[:,2]>80.5)&(np.abs(v[:,2]-80.604)>.0005)]
a,b=dalles(old),dalles(q)
assert len(a)==len(b)==4456
tree=KDTree(len(a))
for i,v in enumerate(a):tree.insert(v,i)
tree.balance()
delta=max(tree.find(v)[2] for v in b)
assert delta<.0002
rapport['dessus']=dict(nombre=len(b),max=delta)
print('Dallage',len(b),delta)
for e in [-2.,.002,2.]:
    coupe_e={}
    for o in sc.objects:
        if o.type!='MESH':continue
        k=next((k for k in ['TC','SM'] if o.name.startswith(enveloppe(k))),None)
        if o==q:k='dalle'
        if o.name.startswith('V • TC • Dallage'):k='TC'
        if o.name.startswith(('V • SM • Dallage','V • SM • Lit de sable')):k='SM'
        if o.name.startswith('VT • Reins et blocage'):k='reins'
        if k:
            v,t=geometrie(o,M,True)
            coupe_e.setdefault(k,[]).extend(coupe(v,t,0,e,(1,2),(-22,69,22,82)))
    data[str(e)]=coupe_e
(p/'Coupes.json').write_text(json.dumps(data,separators=(',',':')))
for k,e,N,nom in [('TC',(-4.45,3.7,3.),14.7078,'Trente-Cierges'),('SM',(-4.10,3.7,4.10),-14.3944,'Saint-Martin')]:
    vout=structure(k)
    r=sc.objects['VT • Reins et blocage • '+nom]
    V=arbre(r)
    bm=bmesh.new();bm.from_mesh(r.data)
    assert all(e.is_manifold and e.is_contiguous for e in bm.edges)
    vol=bm.calc_volume(signed=True);bm.free()
    assert vol>0
    # Décaler d'un demi-pas pour mesurer l'interpolation entre sommets.
    w=[]
    for x in np.arange(e[0]+.025,e[1],.05):
        for y in np.arange(N-e[2]+.025,N+e[2],.05):
            bot=z(V,x,y,74.3,1);haut=z(V,x,y,80.51,-1)
            intr=z(vout,x,y,74.3,1);extr=z(vout,x,y,80.21,-1)
            sol=z(A,x,y,81.2,-1);sous=z(A,x,y,80,1)
            assert None not in [bot,haut,intr,extr,sol,sous],(k,x,y)
            if bot-intr<-.0001 or bot-extr>.010 or bot-extr<-.03:print('Rive à examiner',k,x,y,bot,extr,intr)
            w.append((sous-extr,sous-haut,bot-extr,bot-intr,sol))
    w=np.array(w)
    rapport[k]=dict(n=len(w),volume=vol,mini=w.min(0).round(6).tolist(),maxi=w.max(0).round(6).tolist(),p99=np.percentile(w,99,axis=0).round(6).tolist(),lacunes_10mm=int((w[:,2]>.010).sum()),penetrations=int((w[:,3]<-.001).sum()))
    print(k,rapport[k])
    assert w[:,0].min()>.40 and np.abs(w[:,1]).max()<.0001 and w[:,3].min()>-.001 and w[:,2].max()<=.010
(p/'Relecture.json').write_text(json.dumps(rapport,indent=2,ensure_ascii=False))
# Sondes de l'axe de chaque volée et de ses deux côtés.
S=ref()@fixe(sc.objects[SM])
limite=[-8.7,-3.605,-2.,6.,3.92,9.]
B=fixe(sc.objects[SM]).inverted()
v=[];f=[];u=0
for o in sc.objects:
    if o.type!='MESH' or o.hide_render or not o.data.vertices:continue
    bb=boite(o,B)
    if np.any(bb.max(0)<limite[:3]) or np.any(bb.min(0)>limite[3:]):continue
    vt,tr=geometrie(o,B,True)
    st=vt[tr];sel=((st.min(1)<limite[3:])&(st.max(1)>limite[:3])).all(1)
    if not sel.any():continue
    v.append(vt);f.append(tr[sel]+u);u+=len(vt)
V=BVHTree.FromPolygons(np.concatenate(v),np.concatenate(f),all_triangles=True)
with (p/'Seuils.csv').open('w') as f:
    c=csv.writer(f);c.writerow(['seuil','retrait','X_SM','sol','cle','libre'])
    for k,x0,x1,y in [('Est',5.49,3.21,3.065),('Ouest',-4.,-8.47,-2.233)]:
        for d in [0.,-.32,.32]:
            t=[]
            for x in np.arange(x0+.001,x1,-.01):
                a=z(V,x,y+d,.94,-1);b=z(V,x,y+d,.94,1)
                if a is None or b is None:raise ValueError((x,y,d,a,b))
                t.append([x,a+SOL_S,b+SOL_S,b-a]);c.writerow([k,d,*np.round(t[-1],4)])
            t=np.array(t);ch=np.diff(t[:,1])
            j=[round(float(h),4) for h in ch[abs(ch)>.06]]
            assert len(j)==(5 if k=='Est' else 2) and min(t[:,3])>2.1
            rapport['borne'].append([k,d,float(t[:,3].min()),j]);print(k,d,'échappée',round(t[:,3].min(),4),'marches',j)
(p/'Relecture.json').write_text(json.dumps(rapport,indent=2,ensure_ascii=False))
print('Fin des contrôles')
