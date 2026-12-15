"""Merveille. Profil des deux étages sous le cloître et le réfectoire, en mètres."""
from math import hypot, sin, cos, pi, sqrt
import bpy, bmesh
from collections import Counter

OUEST='Merveille • salle des Chevaliers'
EST='Merveille • réfectoire et salle des Hôtes'
PENTE=.104
K=hypot(1,PENTE)
AXES=((.54,-4.06,-7.9,-11.72,-15.56,-19.39,-23.21,-27.02,-31.58),
      (36.91,31.,25.93,20.88,15.77,10.82,5.71,.49))
FER,GRANIT,MOELLON,TAILLE,VERRE,CADRE,FOND,PLOMB,LOSANGE,LITS=range(10)
ORIGINE=(39.98,38.86)
def monde(est,x,z,d):
    return ((-x-PENTE*d)/K,ORIGINE[est]+(d-PENTE*x)/K,z)

def retrecir(o,bm,uv):
    """Ressaut des six contreforts des Chevaliers. Coordonnées locales en mètres."""
    # L'intervalle ne comprend ni les bandeaux ni les fenêtres basses.
    # Les deux contreforts d'angle ont une forme différente.
    bruts=list(bm.faces)[24:393]
    seuils=(70.87,71.,75.3,78.37)
    centres=(4.06,7.90,11.75,15.61,19.43,23.32)
    profonds=(1.62,1.65,1.67,1.69,1.70,1.71)
    coord=lambda v: (-(v.co.x+PENTE*(v.co.y-ORIGINE[0]))/K,
                     (v.co.y-ORIGINE[0]-PENTE*v.co.x)/K)
    valeurs=[]
    for j,(c,d) in enumerate(zip(centres,profonds)):
        origine=-AXES[0][j+1]*K
        faces=[f for f in bruts if all(abs(abs(coord(v)[0]-origine)-.62)<.001 for v in f.verts)]
        assert 39<=len(faces)<=43
        hauts={v for f in faces for v in f.verts if v.co.z>70.86}
        affectees={f for v in hauts for f in v.link_faces}
        assert all(f in faces for f in affectees)
        # Les petits arcs de la galerie cachent le niveau à 71 m des supports
        # centraux. La largeur vient du relevé au-dessus des dalles.
        niveaux=[(70.72, c-.605, c+.605, d),
                 (71.12, c-.441, c+.441, d-.03),
                 (75.04, c-.435, c+.445, d+.024),
                 (78.37, c-.407, c+.432, .75)]
        if j==0:
            niveaux[1]=(71.12,3.625,4.50,1.625)
            niveaux[2]=(75.04,3.64,4.636,1.664)
            niveaux[3]=(78.37,3.67,4.535,.75)
        for v in hauts:
            assert all(f in faces for f in v.link_faces)
            h=seuils.index(round(v.co.z,2))
            z,l,r,p=niveaux[h]
            x,a=coord(v)
            v.co=monde(0,l if x<origine else r,z,p if a>0 else -.42)
        # Dérouler chaque plan dans sa propre base orthonormée. Les assises
        # restent horizontales. La hauteur UV suit la pente réelle du ressaut.
        from mathutils import Vector
        erreurs=[]
        for f in affectees:
            f.normal_update()
            assert f.calc_area()>.01
            n=f.normal
            if abs(n.z)>.99999:
                u,v=Vector((1,0,0)),Vector((0,1,0))
            else:
                v=(Vector((0,0,1))-n*n.z).normalized()
                u=n.cross(v).normalized()
                if u[0 if abs(u.x)>abs(u.y) else 1]<0:u.negate()
            sx,sy=o.material_slots[f.material_index].material['msm_motif_metres']
            # Garder une phase proche du parement contigu.
            centre=f.calc_center_median()
            origine=centre.x if abs(u.x)>abs(u.y) else centre.y
            niveau=centre.y if abs(n.z)>.99999 else centre.z
            for l in f.loops:
                delta=l.vert.co-centre
                l[uv].uv=((origine+u.dot(delta))/sx,(niveau+v.dot(delta))/sy)
            for l in f.loops:
                for voisin in (l.link_loop_next,l.link_loop_next.link_loop_next):
                    a,b=l[uv].uv-voisin[uv].uv
                    reel=(l.vert.co-voisin.vert.co).length
                    erreurs.append(abs(hypot(a*sx,b*sy)/reel-1))
        assert max(erreurs)<.001, (j,max(erreurs))
        valeurs.append(dict(pile=j+1,sommets=len(hauts),faces=len(affectees),
                          profils_z_gauche_droite_saillie=niveaux,segments_uv=len(erreurs),
                          erreur_relative_uv_max=max(erreurs)))
    return valeurs

def deposer(o,est):
    """Retirer les anciennes pièces, en conservant les piédroits et les piédestaux.
    Les plages des trois arcs sont vérifiées sur le fichier de base signé.
    Rabattre la boîte du mur jusqu'au cordon, en interpolant aussi ses UV.
    """
    m=o.data
    assert m.users==1 and not m.shape_keys and len(m.polygons)==(6125,10349)[est]
    bm=bmesh.new()
    bm.from_mesh(m)
    bm.faces.ensure_lookup_table()
    uv=bm.loops.layers.uv.active
    piles=retrecir(o,bm,uv) if not est else []
    base=70.50
    # Le panneau des Hôtes a été découpé à 77,80 m lors de la
    # construction des grisailles. En conserver le pourtour exact.
    panneau=bm.faces[8633] if est else None
    mur=[] if est else list(bm.faces)[:6]
    points={v for f in mur for v in f.verts}
    assert all(f.material_index==GRANIT for f in mur)
    for f in mur:
        for l in f.loops:
            if l.vert.co.z>78:
                for voisin in (l.link_loop_prev,l.link_loop_next):
                    if voisin.vert.co.z<31:
                        a=(base-30)/(l.vert.co.z-30)
                        l[uv].uv=voisin[uv].uv.lerp(l[uv].uv,a)
    for v in points:
        assert all(q.index<6 for q in v.link_faces)
        if v.co.z>78:v.co.z=base
    retraits=[]
    ronds=set()
    # Entre le cordon et le sommet des arcs, les anciens vitrages forment
    # des volumes indépendants du mur principal, piédroits compris.
    for f in bm.faces:
        v=[a.co for a in f.verts]
        z=min(a.z for a in v)
        h=max(a.z for a in v)
        if not est and any(i<=f.index<i+440 for i in (3173,3849,4984)):
            assert z>61.9 and h<71.13 and f.material_index in (1,3)
            retraits.append(f)
        elif f.index>=(393,437)[est] and 71.22<z and h<77.34 and f.material_index in (0,3,4):
            assert f.material_index in (0,3,4)
            if not est and z>74.87 and -19.2<f.calc_center_median().x<-12.24:
                ronds.add(f)
            else:
                retraits.append(f)
    assert len(ronds)==(460,0)[est],len(ronds)
    for v in {v for f in ronds for v in f.verts}:
        assert set(v.link_faces)<=ronds
        v.co.x+=PENTE*.769/K
        v.co.y-=.769/K
    stats=Counter(f.material_index for f in retraits)
    assert stats[VERRE]==(354,204)[est],stats
    assert len(retraits)==(4258,2184)[est],len(retraits)
    if est:
        assert abs(panneau.calc_area()-300.4)<.4
        l=list(panneau.loops)
        dos=[bm.verts.new(v.vert.co-panneau.normal*.83) for v in l]
        def ajouter(pts,coords):
            f=bm.faces.new(pts)
            f.material_index=GRANIT
            for v,p in zip(f.loops,coords):v[uv].uv=p
        ajouter(dos,[v[uv].uv for v in l])
        sx,sy=o.material_slots[GRANIT].material['msm_motif_metres']
        for i,a in enumerate(l):
            j=(i+1)%4
            b=l[j]
            w=(a.vert.co-b.vert.co).length
            ajouter([a.vert,b.vert,dos[j],dos[i]],[(0,0),(w/sx,0),(w/sx,.83/sy),(0,.83/sy)])
        bm.faces.remove(panneau)
    bmesh.ops.delete(bm,geom=retraits,context='FACES')
    bm.normal_update()
    bm.to_mesh(m)
    bm.free()
    m.update()
    return dict(contreforts=piles,retrait=len(retraits),oculi=len(ronds)//230,faces_retires=dict(stats))

class Taille:
    """Volumes fermés, joints et tableaux. x traverse la façade d'est en ouest.
    d, positif vers la mer, mesure le recul depuis le nu du mur."""
    def __init__(self,est,mat):
        self.est=est
        self.mat=mat
        self.verts=[]
        self.polys=[]
        self.uv=[]
        self.index=[]
        self.sondes=[]
        self.c=0
    def piece(self,pts,d,e,mat=TAILLE,profil=False):
        # Dans la coupe d,z, le vecteur de la face externe est -x.
        assert e>d
        aire=sum(a*y-b*x for (a,b),(x,y) in zip(pts,pts[1:]+pts[:1]))
        assert abs(aire)>1e-7,pts
        if (aire<0)!=profil:pts=pts[::-1]
        j=len(self.verts)
        n=len(pts)
        for q in (d,e):
            self.verts.extend(monde(self.est,self.c+(q if profil else x),z,x if profil else q)for x,z in pts)
        sx,sy=self.mat[mat].get('msm_motif_metres',(1.,1.))
        def face(idx,uv):
            self.polys.append([j+k for k in idx])
            self.index.append(mat)
            self.uv.extend(((x+self.c)/sx,(z-70)/sy)for x,z in uv)
        face(range(n-1,-1,-1),pts[::-1])
        face(range(n,n*2),pts)
        s=0.
        for k,(x,z) in enumerate(pts):
            b=(k+1)%n
            t=s+hypot(x-pts[b][0],z-pts[b][1])
            assert t>s+1e-6
            face([k,b,b+n,k+n],[(d,s+70),(d,t+70),(e,t+70),(e,s+70)])
            s=t
    def rect(self,l,r,z,h,d,e,mat=TAILLE):
        assert l<r and z<h,(l,r,z,h)
        self.piece([(l,z),(r,z),(r,h),(l,h)],d,e,mat)
    def cote(self,l,r,pts,mat=TAILLE):
        self.piece(pts,l,r,mat,True)
    def sonde(self,nom,x,z,d,mat):
        self.sondes.append([nom,round(self.c+x,5),z,d,self.mat[mat].name])
    def creer(self,g,nom):
        m=bpy.data.meshes.new(nom)
        m.from_pydata(self.verts,[],self.polys)
        for mat in self.mat:m.materials.append(mat)
        m.polygons.foreach_set('material_index',self.index)
        uv=m.uv_layers.new()
        uv.data.foreach_set('uv',[v for p in self.uv for v in p])
        m.update()
        assert not m.validate(verbose=True)
        o=bpy.data.objects.new(nom,m)
        g.objects.link(o)
        o['msm_parement_mer']=True
        return dict(nom=nom,faces=len(m.polygons),sommets=len(m.vertices),sondes=self.sondes)

def teinte(nom,source,couleur,matite):
    m=source.copy()
    m.name=nom
    b=next(n for n in m.node_tree.nodes if n.type=='BSDF_PRINCIPLED')
    for k,v in [('Base Color',(*couleur,1)),('Roughness',matite),('Metallic',.04 if matite>.55 else .33)]:
        assert not b.inputs[k].is_linked
        b.inputs[k].default_value=v
    m.diffuse_color=(*couleur,1.)
    return m

def glacis_patine(source):
    """Même granite que les baies, assombri par l'humidité des pentes au nord."""
    m=source.copy()
    m.name='Merveille • dalles humides et lichen'
    nt=m.node_tree
    b=next(n for n in nt.nodes if n.type=='BSDF_PRINCIPLED')
    x,y=b.location
    port=b.inputs['Base Color']
    base=port.links[0].from_socket
    geo=nt.nodes.new('ShaderNodeNewGeometry')
    geo.location=(x-1030,y-730)
    n=nt.nodes.new('ShaderNodeTexNoise')
    n.location=(x-799,y-728)
    n.inputs['Scale'].default_value=6.5
    n.inputs['Detail'].default_value=6
    n.inputs['Roughness'].default_value=.72
    nt.links.new(geo.outputs['Position'],n.inputs['Vector'])
    rampe=nt.nodes.new('ShaderNodeValToRGB')
    rampe.location=(x-545,y-719)
    nt.links.new(n.outputs[0],rampe.inputs[0])
    rr=rampe.color_ramp
    rr.elements[0].position=.32
    rr.elements[0].color=(.265,.286,.228,1)
    rr.elements[1].position=.703
    rr.elements[1].color=(1.23,1.24,1.064,1)
    rr.elements.new(.48).color=(.409,.447,.378,1)
    rr.elements.new(.57).color=(.55,.59,.325,1)
    rr.elements.new(.617).color=(.72,.755,.354,1)
    rr.elements.new(.651).color=(.99,.86,.44,1)
    mel=nt.nodes.new('ShaderNodeMixRGB')
    mel.label='Patine des lits en pente'
    mel.location=(x-245,y-530)
    mel.blend_type='MULTIPLY'
    mel.inputs[0].default_value=1
    nt.links.new(base,mel.inputs[1])
    nt.links.new(rampe.outputs[0],mel.inputs[2])
    nt.links.new(mel.outputs[0],port)
    return m

def assises(source):
    """Lit de pose des pierres visibles sur M006 et M010, en mètres."""
    m=source.copy()
    m.name='Merveille • assises claires des tympans'
    nt=m.node_tree
    b=next(n for n in nt.nodes if n.type=='BSDF_PRINCIPLED')
    x,y=b.location
    def noeud(kind,u,v,nom):
        n=nt.nodes.new('ShaderNode'+kind)
        n.label=nom
        n.location=(x+u,y+v)
        return n
    uv=noeud('UVMap',-1190,-941,'Parement en mètres')
    assise=noeud('TexBrick',-908,-950,'Lits de 32 cm à joints alternés')
    assise.offset=.5
    assise.offset_frequency=2
    assise.squash=1
    nt.links.new(uv.outputs[0],assise.inputs[0])
    for cle,donnee in [('Color1',(.78,.75,.71,1)),('Color2',(.49,.488,.484,1)),
                       ('Mortar',(.285,.256,.229,1)),('Scale',1.0),('Mortar Size',.006),
                       ('Mortar Smooth',.68),('Brick Width',.672),('Row Height',.32)]:
        assise.inputs[cle].default_value=donnee
    mel=noeud('MixRGB',-568,-875,'Nuance des blocs')
    mel.blend_type='MULTIPLY'
    mel.inputs[0].default_value=.92
    teinte=b.inputs['Base Color']
    nt.links.new(teinte.links[0].from_socket,mel.inputs[1])
    nt.links.new(assise.outputs[0],mel.inputs[2])
    gain=noeud('HueSaturation',-308,-875,'Granite clair')
    gain.inputs['Value'].default_value=1.97
    nt.links.new(mel.outputs[0],gain.inputs['Color'])
    nt.links.new(gain.outputs[0],teinte)
    relief=noeud('Bump',-310,-1230,'Joint rentrant')
    relief.invert=True
    relief.inputs['Strength'].default_value=.63
    relief.inputs['Distance'].default_value=.007
    nt.links.new(assise.outputs['Fac'],relief.inputs['Height'])
    nt.links.new(b.inputs['Normal'].links[0].from_socket,relief.inputs['Normal'])
    nt.links.new(relief.outputs['Normal'],b.inputs['Normal'])
    return m

def grisaille(original):
    # Tracé des petits losanges en coordonnées métriques. Même BRDF que les
    # autres fenêtres, réseau sans émission ni émission inversée à contre-jour.
    m=original.copy()
    m.name='Hôtes • petits plombs en losange'
    nt=m.node_tree
    b=next(n for n in nt.nodes if n.type=='BSDF_PRINCIPLED')
    def noeud(t,x,y):
        n=nt.nodes.new('ShaderNode'+t)
        n.location=(b.location.x+x,b.location.y+y)
        return n
    def calcul(op,a,v,x,y):
        n=noeud('Math',x,y)
        n.operation=op
        nt.links.new(a,n.inputs[0])
        if isinstance(v,float):n.inputs[1].default_value=v
        else:nt.links.new(v,n.inputs[1])
        return n.outputs[0]
    u=noeud('UVMap',-1610,-700)
    a=noeud('SeparateXYZ',-1410,-700)
    nt.links.new(u.outputs[0],a.inputs[0])
    x=calcul('MULTIPLY',a.outputs[0],1/.104,-1210,-530)
    y=calcul('MULTIPLY',a.outputs[1],1/.144,-1210,-780)
    traits=[]
    for i,op in enumerate(('ADD','SUBTRACT')):
        z=-530-250*i
        t=calcul(op,x,y,-1010,z)
        t=calcul('FRACT',t,0.,-810,z)
        traits.append(calcul('LESS_THAN',t,.073,-610,z))
    f=calcul('MAXIMUM',*traits,-410,-630)
    mix=noeud('MixRGB',-210,-570)
    mix.label='Résille des Hôtes'
    nt.links.new(f,mix.inputs[0])
    entree=b.inputs['Base Color']
    if entree.is_linked:
        e=noeud('HueSaturation',-466,-967)
        e.inputs['Value'].default_value=1.28
        e.label='Reflet à l’ombre du réfectoire'
        nt.links.new(entree.links[0].from_socket,e.inputs['Color'])
        nt.links.new(e.outputs[0],mix.inputs[1])
    else:mix.inputs[1].default_value=entree.default_value
    mix.inputs[2].default_value=(.008,.009,.012,1)
    nt.links.new(mix.outputs[0],entree)
    return m

def cintre(t,x,r,s,h,haut,arriere,nu,tour=.16,saillie=.058,n=17,brise=False,base=GRANIT):
    """Arc surbaissé, plein cintre ou deux arcs de cercle tangents aux piédroits."""
    def profil(i,w):
        a=i/n
        if brise:
            # Le centre de chaque arc est sur la ligne d'imposte.
            from math import atan2
            rayon=(r*r+h*h)/(2*r)
            angle=atan2(h,rayon-r)*min(a,1-a)*2
            return (x+(-1 if a<.5 else 1)*(r-rayon+rayon*cos(angle))*(1+w/r),
                    s+h*(1+w/r)*rayon*sin(angle)/h)
        return (x-(r+w)*cos(a*pi),s+(h+w)*sin(a*pi))
    arc=[profil(i,0) for i in range(n+1)]
    for i,(a,b) in enumerate(zip(arc,arc[1:])):
        t.piece([a,b,(b[0],haut),(a[0],haut)],arriere,nu,base)
        if tour:
            w=tour+(.036 if i==n//2 and n%2 else 0)
            j=.003*n/(r*pi)
            t.piece([profil(i+j,0),profil(i+1-j,0),profil(i+1-j,w),profil(i+j,w)],
                    nu-.13,nu+saillie+.003*sin(i*7.3+t.c))
    return arc

def croisee(t,x,r,bas,haut,d,vitrail=False,arc=None):
    """Châssis mince, filet sur le tableau, vergettes devant la verrière."""
    verre=LOSANGE if vitrail else VERRE
    if arc is None:
        arc=[(x-r,haut),(x+r,haut)]
    t.piece([(x-r,bas),(x+r,bas)]+arc[::-1],d-.062,d,verre)
    cadre=CADRE if not vitrail or len(arc)==2 else FER
    for k in [-1,1]:
        u=x+k*(r-.018)
        t.rect(u-.024,u+.024,bas,haut,d-.012,d+.056,cadre)
    t.rect(x-r,x+r,bas,bas+.041,d-.027,d+.058,cadre)
    if len(arc)==2:
        t.rect(x-r,x+r,haut-.041,haut,d-.027,d+.058,cadre)
    else:
        for (a,z),(b,h) in zip(arc,arc[1:]):
            t.piece([(a,z),(b,h),(b,h-.025),(a,z-.025)],d-.023,d+.035,cadre)
    n=round((haut-bas)/.57)
    for i in range(1,n+1):
        z=bas+(haut-bas)*i/(n+(len(arc)==2))
        t.rect(x-r,x+r,z-.013,z+.013,d-.014,d+.031,FER)
    if not vitrail:
        t.rect(x-.009,x+.009,bas,haut-.02,d+.008,d+.041,FER)
    t.sonde('lancette' if vitrail else 'châssis',x+.105,bas+.19,d,verre)

def meneau(t,x,r,bas,h,d,e):
    t.rect(x-r,x+r,bas,h,d,e-.025)
    n=round((h-bas)/.39)
    for j in range(n):
        a=bas+(h-bas)*j/n
        b=bas+(h-bas)*(j+1)/n
        t.rect(x-r+.018,x+r-.018,a+.005,b-.005,e-.029,e+.008*cos(j+t.c))
    for z in (bas,h-.082):
        t.rect(x-r-.018,x+r+.018,z,z+.082,d+.015,e+.034)

def chevaliers(t,j,a,b):
    # Les deux vrais oculi sont les volumes d'origine, reculés dans le mur.
    rond=j in (3,4)
    rayon=1.07 if rond else (1.002 if j==0 else 1.105)
    pan={1:1,2:-1,5:1,6:-1}.get(j,0)
    s=76.11 if rond else 76.21 if j==0 else 76.16
    bas=74.99
    fond=-.846
    # Recul du nu derrière le glacis commun. Deux rouleaux décalés, le
    # premier en retrait au droit de la vitre et le second sous la corniche.
    nu=-.324
    for u,v in ((a,-rayon),(rayon,b)):
        t.rect(u,v,74.46,77.86,fond,nu,GRANIT)
        t.cote(u,v,[(-.46,74.46),(.009,74.46),(-.324,74.851),(-.46,74.851)],GRANIT)
    n=14 if rond else 17
    arc=cintre(t,0,rayon,s,rayon,77.86,fond,-.624,tour=.152,n=n)
    cintre(t,0,rayon+.145,s,rayon+.145,77.86,-.665,nu,.155,.05,n)
    t.cote(a,b,[(-.56,77.742),(nu,77.742),(.018,77.863),(-.56,77.863)])
    if rond:
        for (x,z),(y,h) in zip(arc,arc[1:]):
            t.piece([(x,74.46),(y,74.46),(y,2*s-h),(x,2*s-z)],fond,nu,GRANIT)
        # Un second rouleau suit exactement l'anneau de 28 secteurs conservé.
        for i in range(14):
            def point(q,r):
                return (r*cos(pi*q/14),s-r*sin(pi*q/14))
            t.piece([point(i+.016,1.07),point(i+.984,1.07),
                     point(i+.984,1.23),point(i+.016,1.23)],nu-.184,nu+.042)
        t.sonde('oculus',.17,s+.13,-.731,VERRE)
        return
    l=-rayon+(.39 if pan<0 else 0)
    r=rayon-(.39 if pan>0 else 0)
    t.cote(-rayon,rayon,[(fond,74.46),(.015,74.46),(.015,74.57),(-.245,bas-.045),(-.254,bas),(fond,bas)],PLOMB)
    for k,u in ((-1,l),(1,r)):
        v=k*rayon
        t.piece([(u,bas),(v,s),(v+k*.142,s),(u+k*.142,bas)],-.78,nu+.038)
        if abs(v-u)>.01:
            t.piece([(v,bas),(u,bas),(v,s)],fond,nu)
    d=-.783
    t.piece([(l,bas),(r,bas)]+arc[::-1],fond,d,VERRE)
    for i in range(1,5):
        x=-rayon+2*rayon*i/5
        haut=s+sqrt(rayon**2-x**2)
        t.rect(x-.013,x+.013,bas,haut,d-.02,d+.035,FER)
    for i in range(1,6):
        z=bas+i*(s+rayon-bas)/6
        q=sqrt(rayon**2-max(0,z-s)**2)
        f=max(0,(s-z)/(s-bas))
        t.rect(-q+(l+rayon)*f,q+(r-rayon)*f,z-.012,z+.012,d,d+.049,FER)
    t.sonde('verrière',.042,75.21,d,VERRE)

def paires(t,j,a,b):
    # Les fenêtres jumelées sont légèrement déportées des conduits.
    x={0:-.012,1:-.456,2:.346,6:.269}[j]
    r={0:.833,1:.656}.get(j,.756)
    bas=71.43 if j!=6 else 71.37
    s=73.825 if j!=6 else 73.40
    d={0:-.50,1:-.47,2:-.46,6:-.44}[j]
    t.rect(a,x-r,70.50,74.46,-.844,0,GRANIT)
    t.rect(x+r,b,70.50,74.46,-.844,0,GRANIT)
    t.cote(x-r,x+r,[(-.844,70.50),(0,70.50),(0,70.89),(-.39,bas),(-.844,bas)])
    # Le nez biseauté dépasse la base du meneau et rejoint le glacis.
    t.cote(x-r-.065,x+r+.065,[(-.574,bas-.123),(-.193,bas-.123),
                              (-.127,bas-.061),(-.127,bas-.012),(-.146,bas),(-.574,bas)])
    meneau(t,x,.104,bas,s+.024,-.63,-.186)
    for k in [-1,1]:
        cx=x+k*(r+.104)/2
        largeur=(r-.104)/2
        h=cintre(t,cx,largeur,s,.112,74.46,-.846,-.137,.098,.037,9,base=TAILLE)
        croisee(t,cx,largeur,bas,s,d,arc=h)
    # Sommiers et haut linteau légèrement bombé
    t.rect(x-.105,x+.105,s,74.46,-.846,-.135)
    t.rect(x-r,x+r,s+.196,74.46,-.14,-.001,GRANIT)
    for k in [-1,1]:
        u=x+k*(r+.069)
        t.rect(u-.069,u+.069,bas-.12,s+.21,-.59,.028)
    t.rect(x-r-.12,x+r+.12,s+.196,s+.32,-.185,.037)

def glacis(t,a,b,z0,z1,p,q,n):
    """Table en pente et lits successifs légèrement débordants."""
    t.cote(a,b,[(-.72,z0-.04),(p,z0),(q,z1),(-.72,z1)],MOELLON)
    for i in range(n):
        y=p+(q-p)*i/n
        u=p+(q-p)*(i+1)/n
        z=z0+(z1-z0)*i/n
        h=z0+(z1-z0)*(i+1)/n
        # Joints décalés et nez de dalle biseautés, avec un léger débord.
        coupe=[(y-.128,z-.028),(y+.052,z-.028),(y+.064,z-.011),
               (y+.062,z+.005),(u+.004,h),(u-.106,h)]
        for k in range(-1,5):
            l=max(a,a+(k+.5*(i%2))*.917)
            r=min(b,a+(k+1+.5*(i%2))*.917)
            if r-l<.013:continue
            j=len(t.uv)
            t.cote(l+.003,r-.003,coupe,PLOMB)
            for w in range(j,len(t.uv)):
                xx,yy=t.uv[w]
                t.uv[w]=(xx+.319*i,yy+.471*i+.28*k)

def galerie(t,j,a,b):
    # Deux files de cinq petites arcatures par côté du massif central.
    if j==4:
        t.rect(a,b,70.5,74.46,-.844,.009,GRANIT)
    else:
        t.rect(a,b,72.96,74.46,-.844,.009,GRANIT)
    if j!=4:
        r=1.232
        cintre(t,0,r,68.61,1.16,70.62,-.041,1.66,.189,.031,19)
        for l,u in [(a,-r),(r,b)]:
            t.rect(l,u,62.50,70.62,.008,1.659,GRANIT)
        t.rect(a,b,70.59,72.98,-.473,-.231,FOND)
        for rang,(z,s,haut) in enumerate(((70.70,71.358,71.66),(71.72,72.281,72.96))):
            for k in range(-2,3):
                x=k*.553
                cintre(t,x,.184,s,.209,haut,-.26,1.686,.066,.027,n=8,brise=True,base=LITS)
                # L'arrière non aménagé reste en ombre derrière le jour.
                t.sonde('jour de galerie',x,z+.27,-.231,FOND)
            bords=[(a,-1.29),(1.29,b)]+[(k*.553+.184,(k+1)*.553-.184)for k in range(-2,2)]
            for l,u in bords:
                t.rect(l,u,z,haut,-.248,1.686,LITS)
                if abs(l)<1.27:
                    t.rect(l-.013,u+.013,s-.057,s,.748,1.71)
            t.rect(a,b,z-.108,z,-.256,1.746)
    else:
        t.rect(a,b,70.17,73,-.165,1.22,FOND)
        t.rect(a,b,70.165,71.25,1.21,1.667,GRANIT)
        t.rect(a,b,72.413,73,1.21,1.667,GRANIT)
        for l,u in [(a,-1.013),(-.904,.904),(1.013,b)]:
            t.rect(l,u,71.25,72.413,1.21,1.667,GRANIT)
        for k in [-1,1]:
            t.sonde('fente',.96*k,71.9,1.22,FOND)
            t.rect(.96*k-.107,.96*k+.107,71.196,71.25,1.18,1.715)
        t.rect(a,b,62.49,70.22,1.503,1.664,GRANIT)
    t.rect(a,b,72.926,73.094,-.102,1.746)
    glacis(t,a,b,73.094,74.38,1.68,-.028,9)

def hotes(t,j,a,b):
    d=(-.33,-.29,-.30,-.31,-.53,-.33,-.37)[j]
    seuil=73.49 if j==4 else 73.04
    if j==4:
        t.rect(a,b,70.171,70.386,-.265,1.765,GRANIT)
        t.rect(a,b,70.36,70.462,-.112,1.816)
        t.rect(a,b,70.50,73.49,-.83,-.051,GRANIT)
        glacis(t,a,b,70.449,73.418,1.735,-.315,13)
        t.rect(-.856,.856,73.386,seuil,-.625,-.242)
    else:
        # Dormants bordeaux, visibles uniquement au registre inférieur.
        retrait=(-.25,-.22,-.23,-.23,0,-.27,-.30)[j]
        t.rect(a,-.739,70.50,72.79,-.832,0,GRANIT)
        t.rect(.739,b,70.50,72.79,-.832,0,GRANIT)
        t.rect(-.835,.835,70.526,70.657,-.42,.087)
        meneau(t,0,.154,70.657,72.79,-.39,.019)
        for k in [-1,1]:
            croisee(t,k*.4465,.2925,70.657,72.786,retrait,True)
        t.rect(a,b,72.79,seuil,-.831,0,GRANIT)
        t.rect(-.864,.864,72.788,72.97,-.504,.11)
        t.rect(-.891,.891,72.954,seuil,-.51,.151)
    # Arc de décharge brisé. Tympan plein sous la pointe, au-dessus des deux jours.
    r=.859
    nu=d+.163
    t.rect(a,-r,seuil,77.80,-.829,0,GRANIT)
    t.rect(r,b,seuil,77.80,-.829,0,GRANIT)
    arc=cintre(t,0,r,76.02,1.125,77.8,-.832,0,.192,.055,18,True)
    # Les écoinçons rejoignent le tympan à la cote 76,245.
    # Les premiers secteurs de l'arc descendent plus bas sur les côtés.
    t.piece([(-r,76.02)]+arc[1:-1]+[(r,76.02)],-.822,d-.044,LITS)
    interieur=[(x,z)for x,z in arc if z>76.245]
    a0,z0=arc[1]
    a1,z1=arc[2]
    x0=a0+(a1-a0)*(76.245-z0)/(z1-z0)
    t.piece([(x0,76.245)]+interieur+[(-x0,76.245)],d-.067,nu-.014,LITS)
    for k in [-1,1]:
        x=k*.394
        h=cintre(t,x,.224,75.789,.348,76.245,d-.07,nu+.011,.100,.026,10,True,LITS)
        croisee(t,x,.224,seuil,75.789,d,True,h)
        l,u=sorted([k*.618,k*r])
        t.rect(l,u,seuil,76.245,d-.087,nu+.012,LITS)
    meneau(t,0,.170,seuil,76.245,d-.077,nu+.027)

def retour(t):
    """Dernière arcade aveugle sous le petit pignon. Deux paires trilobées."""
    t.c=28.86
    u,v=27.28-t.c,32.40-t.c
    r=1.042
    s=71.179
    for l,b in [(u,-r),(r,v)]:
        t.rect(l,b,68.38,s,-.025,1.686,GRANIT)
    cintre(t,0,r,s,1.017,73.66,.021,1.686,.188,.031,19)
    t.rect(u,-r,s,73.66,.021,1.686,GRANIT)
    t.rect(r,v,s,73.66,.021,1.686,GRANIT)
    # Petite lumière verticale au fond de la niche.
    t.rect(.694,.813,70.89,71.482,-.108,.071,FOND)
    t.sonde('arcade du retour',.037,71.326,0,GRANIT)
    t.rect(u,v,73.66,78.243,-.017,1.610,GRANIT)
    milieux=[28.52-t.c,31.179-t.c]
    a=u
    for x in milieux:
        t.rect(a,x-.458,73.66,78.243,1.601,1.686,GRANIT)
        t.rect(x-.458,x+.458,73.66,74.016,1.604,1.687,GRANIT)
        for k in (-1,1):
            c=x+k*.259
            arc=cintre(t,c,.174,75.742,.297,76.183,1.602,1.684,.095,.032,10,True,LITS)
            croisee(t,c,.174,74.016,75.742,1.618,False,arc)
        meneau(t,x,.085,74.016,76.183,1.607,1.695)
        t.rect(x-.479,x+.479,73.921,74.016,1.595,1.753)
        for k in [-1,1]:
            c=x+k*.473
            t.rect(c-.04,c+.04,74.012,76.194,1.601,1.706)
        t.rect(x-.46,x+.46,76.183,78.243,1.608,1.687,GRANIT)
        def trefle(i,w):
            angle=2*pi*i/42
            rayon=.298-.051*sin(3*angle)+w
            return (x+rayon*cos(angle),76.528+rayon*sin(angle))
        t.piece([trefle(i,0) for i in range(42)],1.681,1.693,VERRE)
        for i in range(42):
            t.piece([trefle(i,0),trefle(i+1,0),trefle(i+1,.079),trefle(i,.079)],1.669,1.732)
        t.sonde('trèfle',x,76.528,1.693,VERRE)
        a=x+.458
    t.rect(a,v,73.66,78.243,1.601,1.686,GRANIT)

def appliquer():
    sc=bpy.context.scene
    assert not any(o.get('msm_parement_mer')for o in sc.objects)
    mat=[v.material for v in sc.objects[OUEST].material_slots]
    mat.extend([teinte('Merveille • dormant lie-de-vin',mat[FER],(.204,.041,.035),.62),
                teinte('Merveille • fond des jours',mat[FER],(.018,.015,.014),.86),
                glacis_patine(mat[TAILLE]),
                grisaille(mat[VERRE]),
                assises(mat[TAILLE])])
    resultat={}
    for est,nom in enumerate([OUEST,EST]):
        o=sc.objects[nom]
        rapport=resultat[nom]=deposer(o,est)
        g=o.users_collection[0]
        s=[-x*K for x in AXES[est]]
        t=Taille(est,mat)
        if est:
            t.rect(-36.778,-1.808,69.21,70.50,-.831,.001,GRANIT)
        else:
            t.rect(s[0]-.82,s[8]+1.68,70.50,77.85,-2,-.834,GRANIT)
            t.rect(s[0]-.82,s[8]+1.68,77.85,78.33,-2,0,GRANIT)
            t.rect(s[0]-.82,s[0],70.50,77.85,-.84,0,GRANIT)
            t.rect(s[7],s[8]+1.68,70.50,77.85,-.84,0,GRANIT)
        rapport['ouvrages']=[t.creer(g,'Merveille • '+('mur des Hôtes' if est else 'mur des Chevaliers'))]
        for j in range(7):
            t=Taille(est,mat)
            t.c=(s[j]+s[j+1])*.5
            # Le contour central des travées est recalé au sein des piles
            # historiques, sans déplacer le soubassement ni les contreforts.
            t.c+=((.664,0,0,0,0,0,0),(.476,-.06,-.106,-.215,-.231,-.291,-.37))[est][j]
            a=s[j]-t.c
            b=s[j+1]-t.c
            if est:
                hotes(t,j,max(a,-36.778-t.c),min(b,-1.808-t.c))
            else:
                chevaliers(t,j,a,b)
                if 3<=j<=5:galerie(t,j,a,b)
                else:paires(t,j,a,b)
            nom='Hôtes' if est else 'Chevaliers'
            rapport['ouvrages'].append(t.creer(g,f'Merveille • {nom} • travée {j+1}'))
        if not est:
            t=Taille(est,mat)
            retour(t)
            rapport['ouvrages'].append(t.creer(g,'Merveille • arcade du retour et trèfles'))
    return resultat
