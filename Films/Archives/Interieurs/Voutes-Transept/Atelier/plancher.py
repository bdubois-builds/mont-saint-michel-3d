"""Doublage des bras du transept et blocages au-dessus des deux berceaux."""
from parametres import *
import bmesh
from mathutils.bvhtree import BVHTree
def dallage(o):
    # Aucune retaille des 557 dalles. Reprise du seul lit de pose aux deux extrémités.
    t=o.copy();t.name='VT • '+DALLE;t.data=o.data.copy()
    bm=bmesh.new();bm.from_mesh(t.data)
    M=ref()@fixe(o);bm.transform(M)
    for y in (-10.18,-9.73,10.70,11.15):
        # Les faces du lit monolithique sont les seules à descendre sous la cote 80,50.
        faces=[f for f in bm.faces if min(v.co.z for v in f.verts)<80.5]
        g=set(faces)
        for f in faces:g.update(f.verts);g.update(f.edges)
        bmesh.ops.bisect_plane(bm,geom=list(g),plane_co=(0,y,0),plane_no=(0,1,0),dist=.00001)
    for v in bm.verts:
        if v.co.z<80.4 and (v.co.y>11.14 or v.co.y< -10.17):v.co.z=80.225
    bm.transform(M.inverted());bm.normal_update();bm.to_mesh(t.data);bm.free();t.data.update()
    t['Ouvrage']='Lit de pose épaissi de 85 mm sous les bras, pente de raccord sur 450 mm'
    return t
def structure(nom):
    V=[];F=[];n=0
    for o in scene(0).objects:
        if not o.name.startswith(enveloppe(nom)):continue
        v,t=geometrie(o,ref(),True)
        V.append(v);F.append(t+n);n+=len(v)
    return BVHTree.FromPolygons(np.concatenate(V),np.concatenate(F),all_triangles=True)
def reins(k,S,T):
    # Fond déterminé par sondage réel. Ruptures aux flancs des doubleaux.
    a=structure(k)
    N=14.7078 if k=='TC' else -14.3944
    # L'emprise est volontairement limitée à la partie régulière des travées.
    L,R,W=(-4.45,3.70,3.00) if k=='TC' else (-4.10,3.70,4.10)
    xs=np.linspace(L,R,1+round((R-L)/.050))
    ys=np.linspace(N-W,N+W,1+round(2*W/.050))
    if k=='SM':
        # Ligne d'arrêt à X local 3,49 m. Les deux lèvres encadrent la face verticale à ± 0,011 mm.
        xs=np.sort(np.r_[xs,3.574,3.580])
    nx,ny=len(xs),len(ys)
    v=[];f=[];tol=[]
    def fond(x,y):
        q=a.ray_cast((x,y,80.21),(0,0,-1),7.5)[0]
        assert q is not None,(k,x,y)
        r=a.ray_cast((x,y,74.3),(0,0,1),7.5)[0]
        tol.append(80.225-q.z)
        # À la sortie de la travée, un parement à une seule peau ne reçoit pas de pénétration.
        if r and q.z-r.z<.025:return q.z+.00075
        return q.z-.006
    def pt(x,y):
        if k=='SM' and 3.57<x<3.59:
            M=ref()@fixe(S)
            x=M.translation.x+3.49/M[0][0]+M[0][1]*(y-M.translation.y)/M[0][0]+(x-3.577)*.0035
        return (x,y,fond(x,y))
    for x in xs:
        for y in ys:v.append(pt(x,y))
    # Affiner aux ruptures de pente, en partageant les nœuds de chaque arête.
    coupes={}
    def arete(i,j):
        k=(min(i,j),max(i,j))
        if k not in coupes:
            x,y,z=[.5*(a+b) for a,b in zip(v[i],v[j])]
            h=fond(x,y)
            if abs(h-z)>(.00025 if x>3.55 else .0026):
                coupes[k]=[len(v)];v.append((x,y,h))
            else:coupes[k]=[]
        return [i]+coupes[k]
    def contour(l):
        return [r for i,j in zip(l,l[1:]+l[:1]) for r in arete(i,j)]
    for i in range(nx-1):
        for j in range(ny-1):
            l=i*ny+j;q=[l,l+1,l+ny+1,l+ny]
            bord=contour(q)
            x,y,z=[.5*(a+b) for a,b in zip(v[l],v[l+ny+1])]
            z2=.5*(v[l+1][2]+v[l+ny][2])
            h=fond(x,y)
            if len(bord)==4 and max(abs(z-h),abs(z2-h))<(.00025 if x>3.55 else .0025):f.append(bord)
            else:
                m=len(v);v.append((x,y,h))
                for r,s in zip(bord,bord[1:]+bord[:1]):f.append([r,s,m])
    bord=contour([i*ny for i in range(nx)]+[(nx-1)*ny+r for r in range(1,ny)]+[i*ny+ny-1 for i in reversed(range(nx-1))]+list(range(ny-2,0,-1)))
    m=len(v);q=len(bord)
    for j,r in enumerate(bord):
        v.append((*v[r][:2],80.225))
        f.append([r,bord[(j+1)%q],m+(j+1)%q,m+j])
    # Éventail pour conserver chaque arête de la rive.
    v.append(((L+R)/2,N,80.225))
    for j in range(q):f.append([m+j,m+(j+1)%q,m+q])
    name='VT • Reins et blocage • '+('Trente-Cierges' if k=='TC' else 'Saint-Martin')
    me=bpy.data.meshes.new(name)
    me.from_pydata(v,[],f);me.update()
    assert min(tol)>.12 and not me.validate()
    bm=bmesh.new();bm.from_mesh(me)
    assert all(e.is_manifold and e.is_contiguous for e in bm.edges)
    volume=bm.calc_volume(signed=True);assert volume>0;bm.free()
    joint=scene(0).objects[ESC if k=='TC' else 'V • CR • SM • Joints • corps des murs'].data.materials[0]
    me.materials.append(joint)
    o=bpy.data.objects.new(name,me);o.matrix_world=ref().inverted()
    o['Statut']='Volume de raccord hypothétique, en appui sur la partie courante de la voûte'
    o['Volume de raccord m3']=volume
    print('Blocage',k,len(v),min(tol),volume)
    return o
