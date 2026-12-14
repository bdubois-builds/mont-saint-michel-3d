"""Tour de croisée de l’abbatiale : registre inférieur du clocher, d’après les photographies.

Le beffroi modélisé (« Tour de la croisée • Est/Nord/Ouest/Sud ») ne commence qu’à 104,95 m.
En dessous, la tour n’était représentée que par la bande sombre et floue du scan et par les faces
extérieures nues des murs intérieurs de la croisée. Les photographies (références
abbatiale-exterieur-fleche_048, _064, _071) montrent sous les grandes baies une corniche à modillons,
puis un second rang de trois fenêtres en plein cintre par face, plus petites, à colonnettes et
archivolte, et des chaînes d’angle. Le scan indique la hauteur de ces fenêtres (sommet vers 103,8 m).

Usage, dans une copie de travail : blender -b Traverse.blend --python-exit-code 1 -P tour_croisee.py
Le résultat est enregistré sous CIBLE (par défaut Traverse.blend dans le répertoire courant).
Le script est rejouable : il remplace son propre objet et ne retire du scan que des faces
situées à l’intérieur du prisme de la tour.
"""
import bpy, bmesh, math, os
import numpy as np
from mathutils import Vector
D=bpy.data
NOM='Tour de la croisée • registre inférieur'
COTES=('Sud','Nord','Ouest','Est')
Z0,Z1=98.40,104.95            # pied (caché par les toits) et base du beffroi
FEN=dict(l=.92,appui=101.05,naiss=103.30)   # largeur du jour, appui, naissance de l’arc
EBR=.55                       # profondeur de l’ébrasement

def monde(o):
    v=np.empty(len(o.data.vertices)*3); o.data.vertices.foreach_get('co',v); v=v.reshape(-1,3)
    M=np.array(o.matrix_world); return (np.c_[v,np.ones(len(v))]@M.T)[:,:3]

def repere():
    """Centre, axe est et plans des quatre murs, mesurés sur le beffroi existant."""
    P={c:monde(D.objects['Tour de la croisée • '+c]) for c in COTES}
    est=P['Est'][:,:2].mean(0)-P['Ouest'][:,:2].mean(0)
    a=math.atan2(est[1],est[0])
    ctr=(P['Est'][:,:2].mean(0)+P['Ouest'][:,:2].mean(0)+P['Nord'][:,:2].mean(0)+P['Sud'][:,:2].mean(0))/4
    ca,sa=math.cos(a),math.sin(a)
    loc=lambda w:np.c_[(w[:,0]-ctr[0])*ca+(w[:,1]-ctr[1])*sa,-(w[:,0]-ctr[0])*sa+(w[:,1]-ctr[1])*ca,w[:,2]]
    L={c:loc(P[c]) for c in COTES}
    tr=lambda c:L[c][(L[c][:,2]>106.)&(L[c][:,2]<106.3)]
    plans=dict(Sud=tr('Sud')[:,1].min(),Nord=tr('Nord')[:,1].max(),Ouest=tr('Ouest')[:,0].min(),Est=tr('Est')[:,0].max())
    # axes des trois grandes baies : jambages des abat-sons entre 107 et 109 m
    baies={}
    for c in COTES:
        s=L[c][(L[c][:,2]>107)&(L[c][:,2]<109)]
        x=np.sort(np.round(s[:,0 if c in('Sud','Nord') else 1],3))
        g=np.split(x,np.where(np.diff(x)>.3)[0]+1)
        j=[(k.min()+k.max())/2 for k in g]
        if len(j)==6: baies[c]=[(j[2*i]+j[2*i+1])/2 for i in range(3)]
        else: baies[c]=list(np.linspace(min(j),max(j),3)) if len(j)>=2 else [-2.9,0,2.9]
    return ctr,a,plans,baies,loc

def echelle_uv():
    o=D.objects['Tour de la croisée • Sud']; me=o.data; uv=me.uv_layers[0].data; r=[]
    for p in me.polygons[:4000]:
        if p.material_index or p.loop_total<3: continue
        i,j=p.loop_start,p.loop_start+1
        dw=(me.vertices[me.loops[i].vertex_index].co-me.vertices[me.loops[j].vertex_index].co).length
        if dw>.05: r.append((Vector(uv[i].uv)-Vector(uv[j].uv)).length/dw)
    return float(np.median(r)) if r else 1.0

class Maille:
    def __init__(s): s.v=[];s.f=[];s.m=[]
    def pt(s,p): s.v.append(Vector(p)); return len(s.v)-1
    def face(s,ids,mat,vers):
        a,b,c=(s.v[i] for i in ids[:3]); n=(b-a).cross(c-a)
        if n.length>1e-12 and n.dot(vers)<0: ids=ids[::-1]
        s.f.append(list(ids)); s.m.append(mat)
    def boite(s,c0,c1,mat):
        (x0,y0,z0),(x1,y1,z1)=c0,c1
        P=[s.pt(p) for p in [(x0,y0,z0),(x1,y0,z0),(x1,y1,z0),(x0,y1,z0),(x0,y0,z1),(x1,y0,z1),(x1,y1,z1),(x0,y1,z1)]]
        for q,n in [((0,3,2,1),(0,0,-1)),((4,5,6,7),(0,0,1)),((0,1,5,4),(0,-1,0)),((1,2,6,5),(1,0,0)),((2,3,7,6),(0,1,0)),((3,0,4,7),(-1,0,0))]:
            s.face([P[i] for i in q],mat,Vector(n))

# Repère d’une face : s le long du mur (vers la droite vu de dehors), n vers l’extérieur, z vertical.
def face_locale(m,cote,plan,smin,smax,baies,ech):
    """Construit dans un repère local (s,n,z) ; n=0 sur le parement, n>0 en saillie."""
    l,zs,zn=FEN['l'],FEN['appui'],FEN['naiss']; r=l/2
    pas=min(np.diff(baies)) if len(baies)>1 else 2.9
    b=min(pas,2.9)
    def P(s_,n_,z_): return m.pt((s_,n_,z_))
    def quad(a,b_,c,d,mat,vers): m.face([a,b_,c,d],mat,Vector(vers))
    out=(0,1,0)
    # bandes pleines entre les panneaux
    bords=[smin]+[x for s_ in baies for x in (s_-b/2,s_+b/2)]+[smax]
    for i in range(0,len(bords),2):
        a_,c_=bords[i],bords[i+1]
        if c_-a_>1e-3: quad(P(a_,0,Z0),P(c_,0,Z0),P(c_,0,Z1),P(a_,0,Z1),0,out)
    N=40
    for s0 in baies:
        # contour du jour : appui, jambage droit, arc, jambage gauche (sens trigonométrique vu de dehors)
        trou=[(s0-r,zs),(s0+r,zs),(s0+r,zn)]+[(s0+r*math.cos(math.pi*k/N),zn+r*math.sin(math.pi*k/N)) for k in range(1,N)]+[(s0-r,zn)]
        # cadre : chaque point du jour est projeté depuis le centre (s0,zn) sur le rectangle du panneau
        def proj(p):
            dx,dz=p[0]-s0,p[1]-zn
            t=[]
            if dx>1e-9:t.append((s0+b/2-s0)/dx)
            if dx<-1e-9:t.append((s0-b/2-s0)/dx)
            if dz>1e-9:t.append((Z1-zn)/dz)
            if dz<-1e-9:t.append((Z0-zn)/dz)
            k=min(t); return (s0+dx*k,zn+dz*k)
        ext=[proj(p) for p in trou]
        # les coins du panneau doivent apparaître dans le contour extérieur
        coins={(s0+b/2,Z0):1,(s0+b/2,Z1):None,(s0-b/2,Z1):None,(s0-b/2,Z0):0}
        ring_i=[P(p[0],0,p[1]) for p in trou]; ring_o=[P(p[0],0,p[1]) for p in ext]
        n_=len(trou)
        for i in range(n_):
            j=(i+1)%n_
            ids=[ring_i[i],ring_i[j],ring_o[j],ring_o[i]]
            # insérer un coin du panneau quand le contour extérieur change de côté
            ei,ej=ext[i],ext[j]
            extra=[]
            for (cs,cz) in [(s0+b/2,Z0),(s0+b/2,Z1),(s0-b/2,Z1),(s0-b/2,Z0)]:
                side_i=(abs(ei[0]-cs)<1e-6)+(abs(ei[1]-cz)<1e-6); side_j=(abs(ej[0]-cs)<1e-6)+(abs(ej[1]-cz)<1e-6)
                on_i=abs(ei[0]-cs)<1e-6 or abs(ei[1]-cz)<1e-6; on_j=abs(ej[0]-cs)<1e-6 or abs(ej[1]-cz)<1e-6
                if on_i and on_j and not (abs(ei[0]-ej[0])<1e-6 or abs(ei[1]-ej[1])<1e-6):
                    extra.append(P(cs,0,cz))
            if extra: ids=[ring_i[i],ring_i[j],ring_o[j]]+extra+[ring_o[i]]
            m.face(ids,0,Vector(out))
        # ébrasement et fond sombre
        back=[P(p[0],-EBR,p[1]) for p in trou]
        for i in range(n_):
            j=(i+1)%n_
            c=Vector(((trou[i][0]+trou[j][0])/2-s0,0,(trou[i][1]+trou[j][1])/2-zn))
            m.face([ring_i[i],ring_i[j],back[j],back[i]],0,-c)
        m.face(back,6,Vector(out))
        # appui saillant
        m.boite((s0-r-.22,-.02,zs-.14),(s0+r+.22,.09,zs),0)
        # colonnettes d’angle, chapiteaux et bases
        for sg in (-1,1):
            sc=s0+sg*(r+.11)
            cyl(m,(sc,-.02,zs+.13),(sc,-.02,zn-.27),.072,0)
            m.boite((sc-.11,-.13,zs),(sc+.11,.09,zs+.13),0)
            m.boite((sc-.10,-.12,zn-.27),(sc+.10,.08,zn-.06),0)
            m.boite((sc-.16,-.16,zn-.06),(sc+.16,.12,zn+.02),0)
        # archivolte : tore sur les colonnettes, puis bandeau extérieur
        arc_tore(m,s0,zn+.02,r+.11,.075,-.02,0)
        bandeau(m,s0,zn+.02,r+.26,r+.40,.07,0)
    # chaîne d’angle aux deux extrémités
    for se,sg in ((smin,1),(smax,-1)):
        m.boite((min(se,se+sg*.62),-.02,Z0),(max(se,se+sg*.62),.10,Z1-.34),0)
    # corniche à modillons sous la base du beffroi
    m.boite((smin,-.02,Z1-.10),(smax,.16,Z1),0)
    k=smin+.35
    while k<smax-.3:
        modillon(m,k,Z1-.10,0); k+=.62

def cyl(m,a,b,r,mat,n=10):
    A=[m.pt((a[0]+r*math.cos(2*math.pi*i/n),a[1]+r*math.sin(2*math.pi*i/n),a[2])) for i in range(n)]
    B=[m.pt((b[0]+r*math.cos(2*math.pi*i/n),b[1]+r*math.sin(2*math.pi*i/n),b[2])) for i in range(n)]
    for i in range(n):
        j=(i+1)%n; c=Vector((math.cos(2*math.pi*(i+.5)/n),math.sin(2*math.pi*(i+.5)/n),0))
        m.face([A[i],A[j],B[j],B[i]],mat,c)

def arc_tore(m,s0,zc,R,r,n0,mat,N=24,K=8):
    rings=[]
    for k in range(N+1):
        t=math.pi*k/N; ce=Vector((s0+R*math.cos(t),n0,zc+R*math.sin(t))); rad=Vector((math.cos(t),0,math.sin(t)))
        rings.append(([m.pt(ce+r*(rad*math.cos(2*math.pi*i/K)+Vector((0,1,0))*math.sin(2*math.pi*i/K))) for i in range(K)],ce))
    for k in range(N):
        for i in range(K):
            j=(i+1)%K
            (a,ca_),(b,cb)=rings[k],rings[k+1]
            mid=(m.v[a[i]]+m.v[a[j]]+m.v[b[i]]+m.v[b[j]])/4
            m.face([a[i],a[j],b[j],b[i]],mat,mid-(ca_+cb)/2)

def bandeau(m,s0,zc,R0,R1,ep,mat,N=24):
    F=[];B=[]
    for k in range(N+1):
        t=math.pi*k/N; c,sn=math.cos(t),math.sin(t)
        F.append((m.pt((s0+R0*c,ep,zc+R0*sn)),m.pt((s0+R1*c,ep,zc+R1*sn))))
        B.append((m.pt((s0+R0*c,-.01,zc+R0*sn)),m.pt((s0+R1*c,-.01,zc+R1*sn))))
    for k in range(N):
        t=math.pi*(k+.5)/N; rad=Vector((math.cos(t),0,math.sin(t)))
        m.face([F[k][0],F[k][1],F[k+1][1],F[k+1][0]],mat,Vector((0,1,0)))
        m.face([F[k][1],B[k][1],B[k+1][1],F[k+1][1]],mat,rad)
        m.face([F[k][0],F[k+1][0],B[k+1][0],B[k][0]],mat,-rad)

def modillon(m,s,ztop,mat):
    # corbeau en quart-de-rond simplifié : saillie de 0,24 m en haut, 0,08 m en bas
    a=[m.pt(p) for p in [(s-.08,-.01,ztop-.30),(s+.08,-.01,ztop-.30),(s+.08,.08,ztop-.30),(s-.08,.08,ztop-.30),
                         (s-.08,-.01,ztop),(s+.08,-.01,ztop),(s+.08,.24,ztop),(s-.08,.24,ztop)]]
    for q,n in [((0,1,2,3),(0,-.3,-1)),((4,7,6,5),(0,0,1)),((3,2,6,7),(0,1,-.6)),((0,3,7,4),(-1,0,0)),((1,5,6,2),(1,0,0))]:
        m.face([a[i] for i in q],mat,Vector(n))

INTERIEURS=('Arc triomphal • croisée et accès au transept','Arc oriental • accès au chœur gothique',
            'Croisée • supports des bras du transept','Croisée • supports des bras du transept.001')
COUVERTS=('Abbatiale','Couverture • chœur et abside')

def degager_murs_interieurs(loc,U0,U1,V0,V1,ctr,ang,zmin=96.,marge=.05,pas=.5):
    """Les murs intérieurs de la croisée dépassaient des toitures hors du prisme de la tour
    (arc triomphal jusqu’à 102,4 m et 9,7 m du centre, supports des bras du transept jusqu’à 101,6 m),
    formant un pan nu devant le registre inférieur. Les faces concernées sont d’abord recoupées
    (plans du prisme, puis un quadrillage de 0,5 m), puis on retire celles dont le centre est hors du
    prisme, au-dessus de zmin et sans aucune toiture au-dessus (lancer vertical)."""
    from mathutils.bvhtree import BVHTree
    dg=bpy.context.evaluated_depsgraph_get()
    arbres=[BVHTree.FromObject(D.objects[n],dg) for n in COUVERTS if n in D.objects]
    ca,sa=math.cos(ang),math.sin(ang)
    eu=Vector((ca,sa,0)); ev=Vector((-sa,ca,0)); C0=Vector((ctr[0],ctr[1],0))
    W=lambda u,v,z:C0+eu*u+ev*v+Vector((0,0,z))
    plans=[(W(U0-marge,0,0),eu),(W(U1+marge,0,0),eu),(W(0,V0-marge,0),ev),(W(0,V1+marge,0),ev)]
    plans+=[(W(0,0,z),Vector((0,0,1))) for z in np.arange(zmin+pas,107.,pas)]
    plans+=[(W(u,0,0),eu) for u in np.arange(-12.,12.01,pas)]+[(W(0,v,0),ev) for v in np.arange(-12.,12.01,pas)]
    out={}
    up=Vector((0,0,1))
    def lu(w): d=w-C0; return d.dot(eu),d.dot(ev)
    def hors(w):
        u,v=lu(w); return u<U0-marge or u>U1+marge or v<V0-marge or v>V1+marge
    for name in INTERIEURS:
        o=D.objects.get(name)
        if not o: continue
        M=o.matrix_world; Mi=M.inverted(); Mn=M.to_3x3().transposed()   # normale monde -> objet : transposée de M (et non de M⁻¹)
        bm=bmesh.new(); bm.from_mesh(o.data)
        n0=len(bm.faces)
        for co,no in plans:
            geom=[f for f in bm.faces if max((M@v.co).z for v in f.verts)>zmin and any(hors(M@v.co) for v in f.verts)]
            if not geom: break
            g=list({e for f in geom for e in f.edges})+list({v for f in geom for v in f.verts})+geom
            bmesh.ops.bisect_plane(bm,geom=g,plane_co=Mi@co,plane_no=(Mn@no).normalized(),dist=1e-4)
        kill=[]
        for f in bm.faces:
            c=M@f.calc_center_median()
            if c.z<=zmin or not hors(c): continue
            if not any(t.ray_cast(c+up*.03,up,40.)[0] is not None for t in arbres): kill.append(f)
        bmesh.ops.delete(bm,geom=kill,context='FACES')
        bm.to_mesh(o.data); bm.free(); o.data.update()
        out[name]=dict(retirees=len(kill),faces_avant=n0,faces_apres=len(o.data.polygons))
    return out

def construire():
    ctr,ang,plans,baies,loc=repere()
    ech=echelle_uv()
    ca,sa=math.cos(ang),math.sin(ang)
    W=lambda u,v,z:Vector((ctr[0]+u*ca-v*sa,ctr[1]+u*sa+v*ca,z))
    m=Maille()
    # chaque face est construite dans son repère, puis placée : (s,n,z) -> (u,v,z)
    U0,U1,V0,V1=plans['Ouest'],plans['Est'],plans['Sud'],plans['Nord']
    spec={'Sud':(lambda s,n,z:W(s,V0-n,z),U0,U1),
          'Nord':(lambda s,n,z:W(-s,V1+n,z),-U1,-U0),
          'Ouest':(lambda s,n,z:W(U0-n,-s,z),-V1,-V0),
          'Est':(lambda s,n,z:W(U1+n,s,z),V0,V1)}
    for c in COTES:
        f,smin,smax=spec[c]
        ax=baies[c]
        if c=='Nord': ax=[-x for x in ax]
        if c=='Ouest': ax=[-x for x in ax]
        loc_m=Maille(); face_locale(loc_m,c,0,smin,smax,sorted(ax),ech)
        off=len(m.v)
        m.v.extend(f(p.x,p.y,p.z) for p in loc_m.v)
        # le repère (s,n,z) est indirect : le placer est une symétrie, on inverse donc chaque face
        m.f.extend([[i+off for i in q[::-1]] for q in loc_m.f]); m.m.extend(loc_m.m)
    old=D.objects.get(NOM)
    if old: me_old=old.data; D.objects.remove(old,do_unlink=True); D.meshes.remove(me_old)
    me=D.meshes.new(NOM); me.from_pydata([tuple(v) for v in m.v],[],m.f)
    src=D.objects['Tour de la croisée • Sud']
    for mat in src.data.materials: me.materials.append(mat)
    me.polygons.foreach_set('material_index',m.m)
    uvl=me.uv_layers.new(name='Assises')
    for p in me.polygons:
        n=p.normal; t1=n.cross(Vector((0,0,1)))
        if t1.length<1e-3: t1=Vector((1,0,0))
        t1.normalize(); t2=t1.cross(n) if abs(n.z)>.7 else Vector((0,0,1))
        for li in p.loop_indices:
            co=me.vertices[me.loops[li].vertex_index].co
            uvl.data[li].uv=(co.dot(t1)*ech,co.dot(t2)*ech)
    me.validate(); me.update()
    for p in me.polygons: p.use_smooth=False
    ob=D.objects.new(NOM,me)
    for col in src.users_collection: col.objects.link(ob)
    # retirer du scan les faces enfermées dans le prisme de la tour, sous le beffroi
    retire={}
    for name,zmin,marge in (('Flèche et clocher',Z0,.45),('Abbatiale',Z0,.30)):
        o=D.objects.get(name)
        if not o: continue
        l=loc(monde(o))
        ins=(l[:,0]>=U0-marge)&(l[:,0]<=U1+marge)&(l[:,1]>=V0-marge)&(l[:,1]<=V1+marge)&(l[:,2]>=zmin)&(l[:,2]<Z1+.02)
        bm=bmesh.new(); bm.from_mesh(o.data)
        kill=[f for f in bm.faces if all(ins[v.index] for v in f.verts)]
        bmesh.ops.delete(bm,geom=kill,context='FACES')
        bm.to_mesh(o.data); bm.free(); o.data.update()
        retire[name]=len(kill)
    retire.update(degager_murs_interieurs(loc,U0,U1,V0,V1,ctr,ang))
    print('TOUR_CROISEE',dict(faces=len(me.polygons),sommets=len(me.vertices),plans={k:round(float(v),3) for k,v in plans.items()},baies={k:[round(float(x),2) for x in v] for k,v in baies.items()},uv=round(ech,3),retire=retire),flush=True)
    return ob

if __name__ in ('__main__','__fix__'):
    construire()
if __name__=='__main__' and os.getenv('ENREGISTRER','1')=='1':
    bpy.ops.wm.save_as_mainfile(filepath=os.path.abspath(os.getenv('CIBLE','Traverse.blend')),compress=True)
    print('Sauvegarde',os.getenv('CIBLE','Traverse.blend'))
