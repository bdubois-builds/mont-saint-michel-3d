"""Volumes en coordonnées du parvis. Les faces d'un même bloc ont des arêtes communes."""
import numpy as np, math, random
from collections import Counter,defaultdict
from repere import monde
from shapely import Polygon, orient_polygons, constrained_delaunay_triangles as tri
class Lot:
    def __init__(self):
        self.V=[];self.T=[];self.M=[];self.idx={};self.nb=0
    def vertex(self,u,v,z):
        i=len(self.V);self.V.append((float(u),float(v),float(z)));return i
    def commun(self,p,z):
        a=(*p,round(z,7))
        if a not in self.idx:self.idx[a]=self.vertex(*a)
        return self.idx[a]
    def face(self,indices,m):
        assert len(indices)>=3 and len(set(indices))==len(indices)
        self.T.append(indices);self.M.append(m)
    def pierre(self,p,h,profondeur,m,r,usure=.012,bev=.004):
        # Chanfrein du lit haut, quatre arêtes d'angle rabattues irrégulièrement.
        q=np.array(orient_polygons(p).exterior.coords[:-1])
        u=np.roll(q,1,axis=0)-q;v=np.roll(q,-1,axis=0)-q
        C=np.linalg.norm(u,axis=1);B=np.linalg.norm(v,axis=1)
        if min(C)<.0003:return False
        contour=[]
        for i,a in enumerate(q):
            d=u[i]/C[i];e=v[i]/B[i]
            if d[0]*e[1]-d[1]*e[0]<-.45 and min(C[i],B[i])>.060 and usure:
                b=min(usure*r.uniform(.46,1.58),.2*C[i],.2*B[i])
                contour.extend([a+d*b,a+e*b*r.uniform(.62,1.08)])
            else:contour.append(a)
        xy=np.array(contour)
        alpha=xy.mean(0)
        delta=xy-alpha
        # Pour les pierres de retour concaves, conserver exactement le contour.
        if abs(p.convex_hull.area-p.area)>.00001:
            xy=q
            delta=xy*0
        n=len(xy)
        k=min(.08,2*bev/max(np.ptp(xy,axis=0).min(),.05))
        xy2=xy-delta*np.minimum(k,bev*1.42/np.maximum(.02,np.linalg.norm(delta,axis=1)))[:,None]
        z=[h(*a)for a in xy]
        bas=[self.vertex(*a,ha-profondeur)for a,ha in zip(xy,z)]
        bord=[self.vertex(*a,ha-bev)for a,ha in zip(xy,z)]
        haut=[self.vertex(*a,h(*a))for a in xy2]
        self.face(bas[::-1],m);self.face(haut,m)
        for i in range(n):
            j=(i+1)%n
            self.face([bas[i],bas[j],bord[j],bord[i]],m)
            self.face([bord[i],bord[j],haut[j],haut[i]],m)
        self.nb+=1
        return True
    def panneau(self,a,b,normal,bot,top,e,m,chanf=.004):
        # Un bloc en parement avec ses deux lits et un chanfrein continu sur le pourtour vu.
        a=np.asarray(a);b=np.asarray(b);v=b-a;d=v/np.linalg.norm(v)
        c=min(chanf,np.linalg.norm(v)*.19,min(top[0]-bot[0],top[1]-bot[1])*.22)
        def cadre(g,t):
            A=a+g*d+t*normal;B=b-g*d+t*normal
            return [self.vertex(*A,bot[0]+g),self.vertex(*B,bot[1]+g),
                self.vertex(*B,top[1]-g),self.vertex(*A,top[0]-g)]
        p=cadre(0,-.006);q=cadre(0,e-c);s=cadre(c,e)
        # De petites épaufrures évitent des chanfreins de largeur identique.
        if not m.startswith('marche'):
            for i,j in enumerate(s):
                x,y,z=self.V[j];facteur=.0027*(1+math.sin(13.61*x-21.84*y+5.93*z))
                decal=(1 if i in (0,3) else -1)*facteur
                self.V[j]=(x+d[0]*decal,y+d[1]*decal,z+(1 if i<2 else -1)*facteur)
        self.face(p[::-1],m);self.face(s,m)
        for i in range(4):
            j=(i+1)%4
            self.face([p[i],p[j],q[j],q[i]],m);self.face([q[i],q[j],s[j],s[i]],m)
        self.nb+=1
    def controle(self):
        e=Counter()
        for f in self.T:
            for a,b in zip(f,f[1:]+f[:1]):e[min(a,b),max(a,b)]+=1
        erreurs=[(self.V[i],self.V[j],t)for (i,j),t in e.items()if t!=2]
        assert not erreurs,(len(erreurs),erreurs[:3])
        return len(e)
    def blender(self,col,nom,mat):
        import bpy,bmesh
        self.controle()
        v=np.asarray(self.V);v[:,:2]=monde(v)
        me=bpy.data.meshes.new(nom);me.from_pydata(v.tolist(),[],self.T)
        noms=list(dict.fromkeys(self.M))
        for n in noms:me.materials.append(mat[n])
        me.polygons.foreach_set("material_index",np.array([noms.index(k)for k in self.M],'i'))
        bm=bmesh.new();bm.from_mesh(me)
        bmesh.ops.recalc_face_normals(bm,faces=list(bm.faces))
        assert all(e.is_manifold and e.is_contiguous for e in bm.edges)
        volume=bm.calc_volume(signed=True);assert volume>0
        bm.to_mesh(me);bm.free()
        # Projection métrique sur le plan principal de chaque face.
        n=np.empty(len(me.polygons)*3,'f');me.polygons.foreach_get('normal',n)
        nt=np.empty(len(me.polygons),'i');me.polygons.foreach_get('loop_total',nt)
        ids=np.empty(len(me.loops),'i');me.loops.foreach_get('vertex_index',ids)
        dom=np.repeat(abs(n.reshape(-1,3)).argmax(1),nt)
        uv=v[ids[:,None],np.stack([(dom+1)%3,(dom+2)%3],axis=1)]
        layer=me.uv_layers.new(name="UVMap")
        layer.data.foreach_set("uv",uv.astype('f').ravel());me.update()
        assert not me.validate()
        ob=bpy.data.objects.new(nom,me);col.objects.link(ob)
        ob['source']='Atelier • V50 • terrasse ouest';ob['elements']=self.nb
        return [nom,len(v),len(me.polygons),self.nb,round(volume,5)]

