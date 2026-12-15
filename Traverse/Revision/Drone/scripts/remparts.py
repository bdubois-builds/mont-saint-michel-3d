"""Couronnement de la tour de la Reine et logette de la tour Boucle.
Repères et dimensions propres à Traverse-150-lancette, Blender 4.5.
"""
import bmesh
import bpy
import numpy as np

REINE='Courtines et mâchicoulis'
BOUCLE='Tours, échauguettes et clochetons'
BASTION='097   Bastion de la Tour Boucle'
MARQUE='msm_drone_remparts_v1'


class Ouvrage:
    """Conserver les autres secteurs du maillage et leur dépliage d'origine."""
    def __init__(self,objet):
        self.o=objet
        self.mesh=objet.data
        self.b=bmesh.new()
        self.b.from_mesh(self.mesh)
        self.b.faces.ensure_lookup_table()
        self.b.verts.ensure_lookup_table()
        self.uv=self.b.loops.layers.uv.active
        self.tag=self.b.faces.layers.int.new('MSM • parement drone')
        self.inv=objet.matrix_world.inverted()
        self.faces=[]
        self.cache={}
        self.p=np.array([tuple(objet.matrix_world@v.co) for v in self.b.verts])

    def mat(self,ma):
        i=self.mesh.materials.find(ma.name)
        if i<0:
            i=len(self.mesh.materials)
            self.mesh.materials.append(ma)
        return i

    def face(self,points,mi,uv=None):
        from mathutils import Vector
        vs=[]
        p=np.asarray(points,dtype=float)
        for q in p:
            k=tuple(q.round(6))
            if k not in self.cache:
                self.cache[k]=self.b.verts.new(self.inv@Vector(q))
            vs.append(self.cache[k])
        f=self.b.faces.new(vs)
        f.material_index=mi
        if uv is None:
            n=np.cross(p[1]-p[0],p[-1]-p[0])
            n/=np.linalg.norm(n)
            a=np.cross([0,0,1] if abs(n[2])<.94 else [0,1,0],n)
            a/=np.linalg.norm(a)
            uv=p@np.array([a,np.cross(n,a)]).T
        scale=self.mesh.materials[mi].get('msm_motif_metres',(1.,1.))[:2]
        for l,t in zip(f.loops,np.array(uv)/scale):
            l[self.uv].uv=t
        self.faces.append(f)
        f[self.tag]=1

    def anneau(self,a,b,i,uv=False):
        for j in range(len(a)):
            self.face([a[j-1],a[j],b[j],b[j-1]],i)

    def fermer(self):
        bmesh.ops.recalc_face_normals(self.b,faces=self.faces)
        self.b.normal_update()
        if any(f.calc_area()<1.e-7 for f in self.faces):
            raise ValueError('Pièce de surface nulle')
        self.b.to_mesh(self.mesh)
        self.b.free()
        self.mesh.update()
        return len(self.faces)


def parement(source):
    """Patine chaude sur le parement du couronnement, en conservant la
    rugosité et les normales du granit embarqué."""
    m=source.copy()
    m.name='Remparts • couronnement en granit roux'
    g=m.node_tree
    bs=next(n for n in g.nodes if n.type=='BSDF_PRINCIPLED')
    base=bs.inputs['Base Color']
    x,y=bs.location
    tc=g.nodes.new('ShaderNodeTexCoord')
    tc.location=(x-1100,y-1030)
    bruit=g.nodes.new('ShaderNodeTexNoise')
    bruit.location=(x-880,y-1030)
    bruit.inputs['Scale'].default_value=.82
    bruit.inputs['Detail'].default_value=5.5
    g.links.new(tc.outputs['Object'],bruit.inputs[0])
    pat=g.nodes.new('ShaderNodeValToRGB')
    pat.location=(x-650,y-1030)
    a,b=pat.color_ramp.elements
    a.position=.29
    a.color=(.41,.37,.304,1.)
    b.position=.71
    b.color=(1.05,.955,.85,1.)
    g.links.new(bruit.outputs[0],pat.inputs[0])
    teinte=g.nodes.new('ShaderNodeMixRGB')
    teinte.location=(x-310,y-1020)
    teinte.blend_type='MULTIPLY'
    teinte.inputs[0].default_value=.82
    g.links.new(base.links[0].from_socket,teinte.inputs[1])
    g.links.new(pat.outputs[0],teinte.inputs[2])
    g.links.new(teinte.outputs[0],base)
    return m


def reine(o,pierre):
    g=Ouvrage(o)
    # Les tables des couronnements suivent l'arc relevé, avec un fruit et
    # une différence d'altitude entre l'amorce ouest et le retour est.
    tables=[]
    anciens=[]
    niveaux=[]
    for f in g.b.faces:
        if not 3023<=f.index<=4211:
            continue
        if f.material_index==1:
            anciens.append(f)
        if f.material_index!=2 or len(f.verts)!=4:
            continue
        q=g.p[[v.index for v in f.verts]]
        if q[:,2].min()<=15.94 or np.linalg.norm(q[2,:2]-q[1,:2])<=.64 or np.linalg.norm(q[1,:2]-q[0,:2])<=.68:
            continue
        tables.append(q)
        corps=[g.b.faces[i] for i in range(f.index-9,f.index+1)]
        niveaux.append(min(g.p[v.index,2] for v in corps[0].verts))
        anciens.extend(corps)
    if len(tables)!=31 or abs(tables[0][0,0]-106.29)>.01 or abs(tables[-1][1,1]+85.456)>.01:
        raise ValueError('Arc de la Reine non reconnu')
    bmesh.ops.delete(g.b,geom=anciens,context='FACES')
    pi=g.mat(pierre)
    taille=g.mesh.materials.find('Estran • Pierres de taille')
    # Régulariser les raccords entre claveaux voisins. L'arête extérieure
    # s'aligne sur le débord qui restait au-dessus des consoles existantes.
    jonctions=[tables[0][[0,3],:2]]
    for a,b in zip(tables,tables[1:]):
        jonctions.append((a[[1,2],:2]+b[[0,3],:2])*.5)
    jonctions.append(tables[-1][[1,2],:2])
    departs=np.r_[niveaux[0],np.minimum(niveaux[1:],niveaux[:-1]),niveaux[-1]]
    stations=[]
    for q,z in zip(jonctions,departs):
        axe=q[1]-q[0]
        axe/=np.linalg.norm(axe)
        stations.append((q[0],axe,z-.024,17.43+.82*(z-14.642)))
    def point(i,t,d,z):
        def xy(s):
            a,b=stations[s][:2]
            return a+b*d
        return np.r_[xy(i)*(1-t)+xy(i+1)*t,z]

    # Les deux ouvertures à l'amorce ouest sont visibles en détail sur
    # 081. Les autres reprennent le rythme alterné vu depuis la grève.
    jours={1:(.72,False),4:(.34,True),7:(.55,False),10:(.5,True),
           14:(.5,False),17:(.5,True),20:(.5,False),23:(.5,True),26:(.5,False),29:(.5,True)}
    ds=[0.,.813]
    distance=0.
    for i in range(len(tables)):
        a,b=stations[i:i+2]
        longueur=np.linalg.norm(a[0]-b[0])
        bas=[a[2],b[2]]
        epaule=[a[3]-.545,b[3]-.545]
        cote=[]
        for d in ds:
            cote.append([(0.,d,bas[0]),(1.,d,bas[1]),(1.,d,epaule[1]),(0.,d,epaule[0])])
        def rang(q,mi):
            g.face([point(i,*p) for p in q],mi,[(distance+u*longueur,z) for u,d,z in q])
        if i in jours:
            centre,large=jours[i]
            z0=(bas[0]+bas[1])*.5
            z=z0+(.995 if large else 1.47)
            # Ébrasement, linteau et retours réels sur toute l'épaisseur.
            def trou(d,r,h,alt):
                r/=longueur
                return [(u,d,v) for u,v in [(centre-r,alt-h),(centre+r,alt-h),
                                            (centre+r,alt+h),(centre-r,alt+h)]]
            r,h=(.239,.317) if large else (.145,.236)
            cadre=trou(0.,r+.072,h+.079,z)
            jour=trou(0.,r,h,z)
            dedans=trou(ds[1],r*.74,h*.81,z+(.097 if large else 0.))
            for p,q,mi in ((cote[0],cadre,pi),(cadre,jour,taille),(cote[1],dedans,pi)):
                for j in range(4):
                    rang([p[j-1],p[j],q[j],q[j-1]],mi)
            g.anneau([point(i,*p) for p in jour],[point(i,*p) for p in dedans],taille)
        else:
            for p in cote:
                rang(p,pi)
        profils=[]
        for j,s in enumerate((a,b)):
            profils.append([point(i,j,d,h) for d,h in [(0.,bas[j]),(0.,epaule[j]),(.39,s[3]),(.813,s[3]),(.813,epaule[j]),(.813,bas[j])]])
        for j in (1,2,3,5):
            k=(j+1)%6
            pts=[profils[0][j],profils[1][j],profils[1][k],profils[0][k]]
            u=np.linalg.norm(pts[3]-pts[0])
            # Continuité horizontale des lits sur l'arrondi.
            g.face(pts,pi,[(distance,0.),(distance+longueur,0.),(distance+longueur,u),(distance,u)])
        if i==0:
            g.face(profils[0],pi)
        if i==len(tables)-1:
            g.face(profils[1],pi)
        distance+=longueur
    return dict(troncons=len(tables),arc_m=round(distance,3),jours=len(jours),
                faces_deposees=len(anciens),faces_ajoutees=g.fermer())

def boucle(o,bastion,pierre):
    from mathutils import Vector
    g=Ouvrage(o)
    ardoise=g.mat(bastion.data.materials[0])
    ciment=g.mat(bastion.data.materials[3])
    noir=g.mat(bastion.data.materials[4])
    pi=g.mat(pierre)
    bois=g.mesh.materials.find('Village  •  Bois ancien')
    taille=g.mesh.materials.find('Estran • Pierres de taille')
    if min(bois,taille)<0 or len(g.b.faces)!=1874:
        raise ValueError('Maillage des tours non reconnu')
    p=g.p[[v.index for v in g.b.faces[1773].verts]]
    if not np.allclose(p[1],[141.963,45.604,20.3],atol=.002,rtol=0):
        raise ValueError('Emprise de la logette non reconnue')
    # Reprendre les quatre coins du bâti et le socle de la terrasse. Les
    # murs bas ne sont déplacés ni horizontalement ni dans leurs fondations.
    for i in range(1774,1778):
        for v in g.b.faces[i].verts:
            q=g.p[v.index]
            if q[2]>20.2:
                v.co=g.inv@Vector((q[0],q[1],17.825))
    anciens=[g.b.faces[i] for i in [1773,*range(1778,1840)]]
    bmesh.ops.delete(g.b,geom=anciens,context='FACES')

    def repere(u,d,z):
        a,b=u/2.22,d/2.4
        xy=(1-b)*((1-a)*p[1,:2]+a*p[2,:2])+b*((1-a)*p[0,:2]+a*p[3,:2])
        return (*xy,z)
    def pol(points,mi,uv=None):
        g.face([repere(*q) for q in points],mi,uv)
    def extrusion(contour,offset,mi):
        a=[repere(*v) for v in contour]
        b=[repere(*v) for v in np.array(contour)+offset]
        g.face(a,mi)
        g.face(b,mi)
        g.anneau(a,b,mi)
    def boite(u,v,d,e,z,h,mi):
        extrusion([(u,d,z),(v,d,z),(v,e,z),(u,e,z)],(0,0,h-z),mi)
    def baie(u,v,z,h,gauche,droite,bas,haut,mi,fond):
        def quad(a,b,k,l,d=0):
            return [repere(x,d,y) for x,y in ((a,k),(b,k),(b,l),(a,l))]
        ex=quad(u,v,z,h)
        tr=quad(gauche,droite,bas,haut)
        fu=quad(gauche,droite,bas,haut,.177)
        g.anneau(ex,tr,mi)
        g.anneau(tr,fu,taille if mi==pi else bois)
        g.face(fu,fond)

    # Le pignon saillant et le pan de bois se partagent la face regardant
    # la terrasse. Trois tableaux distincts en retrait, dont la baie haute.
    boite(0,2.22,.188,2.40,17.805,20.87,pi)
    baie(0,1.185,17.805,20.87,.445,.642,20.13,20.38,pi,noir)
    boite(2.035,2.22,0,.196,17.803,20.884,pi)
    baie(1.185,2.035,17.805,19.615,1.255,1.966,17.9,19.451,pi,noir)
    baie(1.185,2.035,19.615,20.87,1.459,1.759,20.313,20.632,ciment,noir)
    for x in (1.185,1.424,1.793,2.032):
        boite(x-.034,x+.034,-.06,.034,19.613,20.9,bois)
    for z in (19.618,20.833):
        boite(1.153,2.069,-.069,.032,z-.043,z+.043,bois)
    for z in (20.313,20.632):
        boite(1.424,1.793,-.057,.033,z-.028,z+.028,bois)
    boite(1.118,2.117,-.071,.165,19.448,19.598,taille)
    for x in (1.224,1.998):
        boite(x-.045,x+.045,-.023,.175,17.875,19.448,taille)
    # Continuité des deux jouées verticales et fermeture de l'espace sous
    # les rampants. Le grand pan se termine contre une joue de pierre.
    boite(0,.081,.003,.191,17.82,20.864,pi)
    boite(.075,2.036,.002,.19,20.846,20.886,bois)
    for x in (0.,2.055):
        extrusion([(x,0.,20.866),(x,1.26,21.945),(x,2.4,20.866)],(.165,0,0),pi)
    extrusion([(0.,-.022,20.85),(1.207,-.022,20.85),(0.,-.022,21.965)],(0,.177,0),pi)
    # Ardoises du grand pan, croupe biaise puis revers. Les UV suivent
    # chaque rampant en unités métriques, avec les lits parallèles au faîte.
    a=(.055,1.26,21.962)
    b=(2.114,1.26,21.962)
    c=(1.26,-.072,20.868)
    e=(2.114,-.072,20.868)
    f=(.055,-.072,21.962)
    h=(.055,2.483,20.819)
    j=(2.114,2.483,20.819)
    for pts,uv in [([c,e,b,a],[(1.26,0),(2.114,0),(2.114,1.724),(.055,1.724)]),
                   ([f,c,a],[(0,1.627),(0,0),(1.332,1.627)]),
                   ([a,b,j,h],[(.055,1.675),(2.114,1.675),(2.114,0),(.055,0)])]:
        pol(pts,ardoise,uv)
        for k in range(len(pts)):
            v,w=pts[k-1],pts[k]
            if (v in (a,b,c) and w in (a,b,c)):
                continue
            pol([v,w,np.array(w)-(0,0,.063),np.array(v)-(0,0,.063)],ardoise)
    # Rives de granite au retour du pan, petit faîtage de pierre.
    rive=[(2.091,-.056,20.908),(2.091,1.26,22.044),(2.091,2.455,20.905)]
    extrusion(rive+[(x,y,z-.155) for x,y,z in rive[::-1]],(.153,0,0),taille)
    boite(.006,2.212,1.206,1.321,21.914,21.998,taille)

    # Souche étroite au retour du pignon principal, repérée sur 075,
    # 078, 082 et 088. Aucun déplacement de la charpente ou des cheminements.
    def assise(z,r):
        return [(135.68+x*r,41.48+y*r,z) for x,y in ((-1,-1),(1,-1),(1,1),(-1,1))]
    formes=[assise(z,r) for z,r in ((22.90,.461),(24.118,.461),(24.19,.483),
            (24.24,.483),(24.807,.282),(26.508,.282),(26.548,.356),
            (26.644,.356),(26.666,.312),(26.811,.241))]
    for k,(a,b) in enumerate(zip(formes,formes[1:])):
        g.anneau(a,b,taille if k in (1,2,5,6,7) else pi)
    g.face(formes[0],pi)
    g.anneau(formes[-1],assise(26.811,.14),taille)
    g.anneau(assise(26.811,.14),assise(26.425,.14),pi)
    g.face(assise(26.425,.14),noir)
    return dict(faces_deposees=len(anciens),faces_ajoutees=g.fermer(),jours=2,
                porte=1,hauteur_faitage_m=21.998,souche_m=26.811)


def appliquer():
    s=bpy.context.scene.objects
    if s[REINE].get(MARQUE):
        return {}
    bpy.context.view_layer.update()
    pierre=parement(s[BOUCLE].data.materials[5])
    ret={'reine':reine(s[REINE],pierre),'boucle':boucle(s[BOUCLE],s[BASTION],pierre)}
    s[REINE][MARQUE]=True
    bpy.context.view_layer.update()
    return ret
