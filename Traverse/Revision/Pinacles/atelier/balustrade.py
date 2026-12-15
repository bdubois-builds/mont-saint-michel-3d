"""Balustrade basse des chapelles. Cotes du sol et de la main courante conservées."""
from math import atan2,cos,sin
import bpy,bmesh
from mathutils import Vector
from mathutils.bvhtree import BVHTree

SOURCE='Chevet • terrasse, balustrade et appuis des arcs-boutants'
NOM='Chevet • remplages de la terrasse des pinacles'
# Les points R sont les axes des dix dés, les autres ceux des plis de rive.
# Coordonnées de la coupe de la terrasse (Abbaye360/arcs_boutants.py et pinacles.py).
LIGNE=[
 (-.18,-13.95),(3.64,-13.95),(7.84,-13.95),(8.61,-13.95),
 (11.24,-13.95),(12.36,-13.65),(13.10,-14.12),
 (15.75,-13.88),(18.06,-12.42), # R01 R02
 (19.26,-9.80),(19.87,-9.87),
 (21.67,-8.41),(23.,-6.06), # R03 R04
 (22.46,-5.21),(21.94,-3.72),
 (25.16,-2.76),(27.02,-.77),(26.98,1.94),(24.98,3.74), # R05 à R08
 (22.15,3.78),(22.46,5.21),
 (22.80,6.94),(21.36,9.32), # R09 R10
 (19.95,9.91),(17.45,9.46),(16.72,10.33),
 (12.05,12.68),(11.12,13.17),(8.61,13.17),(7.28,13.17),
 (3.24,13.17),(-.18,13.17)]
DES=(7,8,11,12,15,16,17,18,21,22)
Z=Vector((0,0,1))

def reperes():
    angle=atan2(.102,.994)+.162
    u=Vector((cos(angle),sin(angle),0));v=Z.cross(u)
    o=Vector((-14.,26.96,0))+13.43*u-29.4*v
    p=[o+x*u+y*v for x,y in LIGNE]
    n=[Z.cross(b-a).normalized() for a,b in zip(p,p[1:])]
    m=[n[0]]+[(a+b)/(1+a.dot(b)) for a,b in zip(n,n[1:])]+[n[-1]]
    return [a+.133*b for a,b in zip(p,m)],m

def retirer(ob):
    # Les anciennes traverses, croix et montants sont des prismes indépendants.
    # Le reste de la dalle, les corniches et les socles ne sont pas touchés.
    geom=bmesh.new()
    geom.from_mesh(ob.data)
    geom.verts.ensure_lookup_table()
    anciens=[]
    cotes=[(90.788,91.702),(90.84,91.68),(90.82,91.69),(90.54,90.86),(91.63,91.82)]
    compte=[0]*5
    # Le premier volume est la terrasse (4 contours de 34 sommets).
    # Ensuite, chaque pan porte 4 lisses, un potelet terminal et 3 prismes par croix.
    depart=4*34
    fin=depart+8*(5*33+3*78)
    for debut in range(depart,fin,8):
        vs=geom.verts[debut:debut+8]
        bas,haut=min(v.co.z for v in vs),max(v.co.z for v in vs)
        for i,(a,b) in enumerate(cotes):
            if abs(bas-a)<.0001 and abs(haut-b)<.0001:
                assert all(debut<=e.other_vert(v).index<debut+8 for v in vs for e in v.link_edges)
                anciens.extend(vs)
                compte[i]+=1
                break
    assert compte==[156,78,33,33,33],compte
    bmesh.ops.delete(geom,geom=anciens,context='VERTS')
    geom.to_mesh(ob.data)
    geom.free()
    ob.data.update()
    return len(anciens)//8

class Tailleur:
    def __init__(self):
        self.ajours=[]
        self.v=[]
        self.f=[]
        self.pieces=0
        self.ids=[]
    def profil(self,anneaux):
        n=len(anneaux[0])
        a=anneaux[0][0]
        # Utiliser l'aire algébrique du profil, qui peut comprendre un cavet.
        normal=sum(((p-a).cross(q-a) for p,q in zip(anneaux[0],anneaux[0][1:])),Vector((0,0,0)))
        inverse=normal.dot(anneaux[1][0]-a)<0
        assert normal.length>1e-6
        def face(ix):
            self.f.append(ix[::-1] if inverse else ix)
            self.ids.append(self.pieces)
        start=len(self.v)
        face(list(range(start,start+n))[::-1])
        for k,A in enumerate(anneaux):
            i=len(self.v)
            self.v.extend(A)
            if k:
                for j in range(n):
                    p=i+j
                    q=i+(j+1)%n
                    face([p-n,q-n,q,p])
        face(list(range(i,i+n)))
        self.pieces+=1
    def moulure(self,p,m,cotes):
        self.profil([[a+x*n+z*Z for x,z in cotes] for a,n in zip(p,m)])
    def brin(self,pts,n,profondeur):
        # Octogone à deux larges plats et quatre chanfreins. La profondeur
        # varie peu, pour qu'une lumière rasante reste lisible des deux côtés.
        a=[p for p,w in pts]
        sections=[]
        for i,(p,r) in enumerate(pts):
            u=(a[min(i+1,len(a)-1)]-a[max(i-1,0)]).normalized().cross(n)
            sections.append([p+r*x*u+y*profondeur*n for x,y in
                [(-1,-.75),(-.65,-1),(.65,-1),(1,-.75),(1,.75),(.65,1),(-.65,1),(-1,.75)]])
        self.profil(sections)
    def ajour(self,A,B,n):
        def p(x,z):
            return A+(B-A)*x+Z*(90.86+.77*z)
        for x in (.32,.68):
            self.ajours.append((p(x,.49),n))
        # Quatre branches à double courbure, liées à la taille du motif.
        # Les deux redents axiaux et les deux latéraux découpent les jours.
        for sx in (-1,1):
            for sz in (-1,1):
                pts=[]
                for j in range(10):
                    t=j/9
                    u=1-t
                    x=3*u*u*t*.08+3*u*t*t*.39+t**3*.494
                    z=3*u*u*t*.234+3*u*t*t*.199+t**3*.565
                    pts.append((p(.5+sx*x,.49+sz*z),.033+.019*(2*t-1)**2))
                self.brin(pts,n,.074+(.0015*sx+.001*sz))
        for s in (-1,1):
            self.brin([(p(.5,.5+s*x),r) for x,r in
                      ((.295,.005),(.347,.04),(.394,.038),(.44,.064),(.522,.172))],n,.069)
            # Redents latéraux taillés en pointe.
            self.brin([(p(.5+s*x,.49),r) for x,r in
                      ((.346,.0035),(.397,.036),(.43,.034),(.49,.116))],n,.066)
    def construire(self):
        p,m=reperes()
        self.moulure(p,m,[(-.14,90.54),(.14,90.54),(.14,90.77),(.123,90.79),
                          (.123,90.818),(.132,90.829),(.132,90.846),(.105,90.86),
                          (-.105,90.86),(-.132,90.846),(-.132,90.829),(-.123,90.818),
                          (-.123,90.79),(-.14,90.77)])
        self.moulure(p,m,[(-.104,91.63),(.104,91.63),(.122,91.648),(.122,91.68),
                          (.139,91.704),(.139,91.78),(.1,91.82),(-.1,91.82),
                          (-.139,91.78),(-.139,91.704),(-.122,91.68),(-.122,91.648)])
        # Compléter le lit de dalle jusqu'à la rive des pinacles saillants.
        for a,b,largeur in ((11,13,.61),(16,19,1.02),(20,22,.40)):
            self.moulure(p[a:b+1],m[a:b+1],[(-.073,90.102),(largeur,90.102),
                (largeur,90.553),(-.136,90.553),(-.174,90.476),(-.174,90.402),
                (-.156,90.391),(-.156,90.34),(-.172,90.309),(-.172,90.248)])
        compte=[]
        for i,(u,v) in enumerate(zip(p,p[1:])):
            t=(v-u).normalized()
            n=Z.cross(t)
            a=u+(.323*t if i in DES else Vector())
            b=v-(.323*t if i+1 in DES else Vector())
            N=max(1,round((b-a).length/.96))
            compte.append(N)
            for x in (([a] if i in DES else [])+([b] if i+1 in DES else [])):
                self.brin([(x+z*Z,.044)for z in (90.848,91.646)],n,.086)
            for j in range(N):
                x=a+(b-a)*(j/N)
                y=a+(b-a)*((j+1)/N)
                if j or i not in DES:
                    w=.051 if j else .064
                    self.brin([(x+z*Z,w)for z in (90.845,91.649)],n,.093 if j else .102)
                self.ajour(x,y,n)
        self.brin([(p[-1]+z*Z,.064)for z in (90.845,91.649)],n,.102)
        return compte

def controler(m):
    bm=bmesh.new()
    bm.from_mesh(m)
    err=sum(not e.is_manifold or not e.is_contiguous for e in bm.edges)
    aire=min(f.calc_area()for f in bm.faces)
    volume=bm.calc_volume(signed=True)
    bm.free()
    assert err==0 and aire>1e-7 and volume>0,(err,aire,volume)
    return dict(aretes_invalides=err,aire_min_m2=aire,volume_brut_m3=volume)

def eprouver(m,g,base):
    """Vérifier les nouvelles pièces seules et leur engagement dans la terrasse."""
    arbre=BVHTree.FromPolygons(g.v,g.f)
    socle=BVHTree.FromPolygons([v.co for v in base.vertices],[p.vertices[:]for p in base.polygons])
    touches={g.ids[i]for i,j in arbre.overlap(socle)}
    liens=[set()for i in range(g.pieces)]
    for i,j in arbre.overlap(arbre):
        a,b=g.ids[i],g.ids[j]
        if a!=b:
            liens[a].add(b)
            liens[b].add(a)
    direct=len(touches)
    suivre=list(touches)
    while suivre:
        suite=liens[suivre.pop()]-touches
        suivre.extend(suite)
        touches.update(suite)
    assert len(touches)==g.pieces
    # Rayons transversaux courts, limités à l'objet du garde-corps.
    libres=sum(arbre.ray_cast(p+n*.24,-n,.48)[0] is None for p,n in g.ajours)
    assert libres==len(g.ajours)
    uv=m.uv_layers.active.data
    m.calc_loop_triangles()
    volumes=[0.]*g.pieces
    origine=[None]*g.pieces
    min_uv=float('inf')
    for f in m.loop_triangles:
        a,b,c=(uv[i].uv for i in f.loops)
        min_uv=min(min_uv,abs((b-a).cross(c-a))*.5)
        i=g.ids[f.polygon_index]
        if origine[i] is None:
            origine[i]=g.v[f.vertices[0]]
        a,b,c=(g.v[k]-origine[i]for k in f.vertices)
        volumes[i]+=a.dot(b.cross(c))/6.
    assert min(volumes)>1e-8 and min_uv>1e-9
    return dict(rayons_libres=libres,contacts_directs=direct,pieces_non_raccordees=g.pieces-len(touches),
                volume_min_m3=min(volumes),triangle_uv_min=min_uv)

def appliquer():
    s=bpy.context.scene
    assert NOM not in s.objects
    ref=s.objects[SOURCE]
    assert ref.data.users==1 and ref.matrix_world.is_identity
    mat=ref.material_slots[0].material
    g=Tailleur()
    compte=g.construire()
    m=bpy.data.meshes.new(NOM)
    m.from_pydata(g.v,[],g.f)
    assert not m.validate()
    m.materials.append(mat)
    m.update()
    bilan=controler(m)
    uv=m.uv_layers.new(name='Granite des balustrades')
    a,b=mat.get('msm_motif_metres',(1.,1.))
    for f in m.polygons:
        n=f.normal
        u=n.cross(Z)
        if u.length<.0001:
            u=n.cross(Vector((0,1,0)))
        u.normalize()
        v=u.cross(n)
        for j in f.loop_indices:
            co=g.v[m.loops[j].vertex_index]
            uv.data[j].uv=(u.dot(co)/a,v.dot(co)/b)
    m.update()
    o=bpy.data.objects.new(NOM,m)
    ref.users_collection[0].objects.link(o)
    o['Source']='Terrasse du chevet, photographie des quatre pinacles. Courbes des remplages interprétées.'
    retrait=retirer(ref)
    bilan['origine']=controler(ref.data)
    bilan.update(eprouver(m,g,ref.data))
    return dict(objet=NOM,source=SOURCE,prismes_retires=retrait,ajours=sum(compte),
                motifs_par_pan=compte,pieces=g.pieces,faces=len(m.polygons),
                sommets=len(m.vertices),matiere=mat.name,controle=bilan)
