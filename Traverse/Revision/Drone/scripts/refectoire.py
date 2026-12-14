"""Réfectoire. Réfection de la façade et des retours dans le repère de la salle.
Blender 4.5, appliquer une fois sur la copie Traverse-150-lancette.
"""
import bmesh
import bpy
import numpy as np
from mathutils import Vector

NORD='Mur nord • réfectoire'
SUD='Mur sud et chaire • réfectoire'
OUEST='Porte du cloître'
EST='Mur de la croix'
LOGIS='Merveille • logis et contreforts à l’est'
FACE='Merveille • réfectoire et salle des Hôtes'
PIGNON='Pignon du réfectoire • oculus, tourelle et cheminées'
MASQUE='msm_refectoire_revers'
MARQUE='msm_drone_refectoire_v1'


def tableau(seq, key='co', dtype='f4'):
    p=np.empty((len(seq),3),dtype)
    seq.foreach_get(key,p.ravel())
    return p


def reperer(o,mur):
    m=np.linalg.inv(np.array(mur.matrix_world)) @ np.array(o.matrix_world)
    return tableau(o.data.vertices) @ m[:3,:3].T + m[:3,3], m


def degager(o,mur):
    """Écarter le revers du relevé qui passe devant les vitrages.
    Attribut par polygone source, propagé par les deux modificateurs amont.
    Le maillage de base et ses clés de forme restent intacts.
    """
    p,_=reperer(o,mur)
    m=o.data
    m.calc_loop_triangles()
    t=tableau(m.loop_triangles,'vertices','i4')
    bas,haut=p[t].min(1),p[t].max(1)
    def zone(a,b):
        return ((bas < b) & (haut > a)).all(1)
    sud=zone([22.21,-3.21,1.91],[50.37,-1.68,5.55])
    est=zone([51.7,-.01,2.12],[52.66,.96,8.27]) | zone([51.7,6.04,2.12],[52.66,7.01,8.27])
    index=np.empty(len(t),'i4')
    m.loop_triangles.foreach_get('polygon_index',index)
    mask=np.zeros(len(m.polygons),bool)
    mask[index[sud|est]]=1
    attr=m.attributes.new(MASQUE,'BOOLEAN','FACE')
    attr.data.foreach_set('value',mask)
    g=bpy.data.node_groups.new('Réfectoire • retrait du doublon photogrammétrique','GeometryNodeTree')
    g.interface.new_socket(name='Relevé',in_out='INPUT',socket_type='NodeSocketGeometry')
    g.interface.new_socket(name='Relevé',in_out='OUTPUT',socket_type='NodeSocketGeometry')
    a=g.nodes.new('NodeGroupInput')
    b=g.nodes.new('NodeGroupOutput')
    c=g.nodes.new('GeometryNodeInputNamedAttribute')
    c.data_type='BOOLEAN'
    c.inputs['Name'].default_value=attr.name
    f=g.nodes.new('GeometryNodeDeleteGeometry')
    f.domain='FACE'
    f.mode='ALL'
    a.location=(-420,120)
    c.location=(-420,-40)
    b.location=(100,120)
    f.location=(-130,120)
    g.links.new(a.outputs[0],f.inputs[0])
    g.links.new(c.outputs['Attribute'],f.inputs['Selection'])
    g.links.new(f.outputs[0],b.inputs[0])
    o.modifiers.new('Réfectoire • baies sud et pignon est','NODES').node_group=g
    return dict(sud=int(sud.sum()),est=int(est.sum()),polygones_source_masques=int(mask.sum()))


def vitrages(o,axe):
    # Toutes les baies d'un mur sont dans le même plan, y compris les meneaux.
    # On relève le tracé des vitrages d'origine, de la tablette à la clé.
    i=next(i for i,m in enumerate(o.data.materials) if 'grisaille' in m.name.lower())
    p=tableau(o.data.vertices)
    r=[]
    for f in o.data.polygons:
        if f.material_index!=i:
            continue
        a=p[list(f.vertices)][:,[axe,2]].astype(float)
        if (a[:,0]*np.roll(a[:,1],-1)-a[:,1]*np.roll(a[:,0],-1)).sum()<0:
            a=a[::-1]
        a=np.roll(a,-np.argmax(a[:,0]-a[:,1]),axis=0)
        r.append(a)
    return i,sorted(r,key=lambda a:a[:,0].mean())


class Facade:
    """U horizontal, D profondeur croissante vers la mer, Z vertical."""
    def __init__(self,o,mur,nord):
        self.nord=nord
        self.mesh=o.data
        self.b=bmesh.new()
        self.b.from_mesh(self.mesh)
        self.b.verts.ensure_lookup_table()
        self.uv=self.b.loops.layers.uv.active
        self.p,m=reperer(o,mur)
        self.inv=np.linalg.inv(m)
        self.motif={i:ma.get('msm_motif_metres',(1.,1.))[:2] for i,ma in enumerate(self.mesh.materials)}
        self.pierre=3 if nord else 5
        self.granit=1 if nord else 2
        self.cache={}
        self.n=0

    def point(self,p):
        return self.inv[:3,:3] @ p+self.inv[:3,3]

    def face(self,points,mi):
        pp=np.asarray(points,dtype=float)
        if not self.nord:
            pp=pp[:,[1,0,2]]
        vs=[]
        for q in pp:
            key=tuple(q.round(6))
            if key not in self.cache:
                self.cache[key]=self.b.verts.new(self.point(q))
            vs.append(self.cache[key])
        f=self.b.faces.new(vs)
        f.material_index=mi
        # Dépliage métrique dans le plan propre de la face. Pour les murs
        # verticaux, garder des assises horizontales jusque dans les tableaux.
        n=np.cross(pp[1]-pp[0],pp[-1]-pp[0])
        n/=np.linalg.norm(n)
        a=np.cross([0,0,1],n) if abs(n[2])<.96 else np.cross([0,1,0],n)
        a/=np.linalg.norm(a)
        b=np.cross(n,a)
        uv=pp @ np.array([a,b]).T/self.motif[mi]
        for l,u in zip(f.loops,uv):
            l[self.uv].uv=u
        self.n+=1

    def rectangle(self,u0,u1,d,z0,z1,mi):
        pts=[(u0,d,z0),(u1,d,z0),(u1,d,z1),(u0,d,z1)]
        self.face(pts[::-1] if self.nord else pts,mi)

    def bloc(self,u0,u1,d0,d1,z0,z1,mi):
        a,b,c,d=[(u0,d0,z0),(u1,d0,z0),(u1,d1,z0),(u0,d1,z0)]
        e,f,g,h=[(x,y,z1) for x,y,z in (a,b,c,d)]
        for pts in [[d,c,b,a],[e,f,g,h],[a,b,f,e],[b,c,g,f],[c,d,h,g],[d,a,e,h]]:
            self.face(pts if self.nord else pts[::-1],mi)

    def baie(self,v,profils,limites):
        # Anneaux successifs autour d'une même ogive, avec feuillure,
        # ébrasement et retour en pierre. Aucun deuxième panneau en façade.
        u0,u1,z0,z1=limites
        c=(v[:,0].min()+v[:,0].max())*.5
        x=(v[:,0]-c)/(v[:,0].max()-c)
        z=(v[:,1]-v[:,1].min())/np.ptp(v[:,1])
        prev=None
        for profondeur,rayon,appui,sommet,mi in profils:
            h=appui+(sommet-appui)*z
            if not self.nord and rayon>1.6:
                # La grande arcade porte plus haut que la baie. Sa flèche
                # excède le demi-jour, comme sur la vue basse côté est.
                h[1:-1]=sommet-1.17*rayon*(1-z[1:-1])/(1-z[1])
            ar=np.column_stack([c+rayon*x,np.full(len(x),profondeur),h])
            if prev is not None:
                for i in range(len(ar)):
                    pts=[prev[i-1],ar[i-1],ar[i],prev[i]]
                    self.face(pts[::-1] if self.nord else pts,mi)
            prev=ar
        # Écoinçons, trumeaux, allège.
        d=ar[0,1]
        l,r=ar[-1,0],ar[0,0]
        for a,b,h in [(u0,l,z1),(l,r,ar[0,2]),(r,u1,z1)]:
            self.rectangle(a,b,d,z0,h,self.granit)
        for a,b in zip(ar[1:-2],ar[2:-1]):
            pts=[a,(a[0],d,z1),(b[0],d,z1),b]
            self.face(pts[::-1] if self.nord else pts,self.granit)

    def finir(self):
        self.b.normal_update()
        self.b.to_mesh(self.mesh)
        self.b.free()
        self.mesh.update()
        return self.n


def nord(o,mur,vitres):
    f=Facade(o,mur,True)
    retire=[]
    for face in f.b.faces:
        v=f.p[[p.index for p in face.verts]]
        # Faux rang d'arcades de l'ancien niveau de détail et fond plein.
        if (face.material_index in (0,3,4) and v[:,2].min()>.85 and v[:,2].max()<6.18
            or face.material_index==1 and face.calc_area()>230 and v[:,2].max()>6.4):
            retire.append(face)
    if sum(p.material_index==4 and len(p.verts)==15 for p in retire)!=56:
        raise ValueError('La façade nord a changé')
    # Les têtes des six éperons centraux se raccordent à l'appui, sous le
    # verre. Leurs pieds et les deux contreforts d'angle restent en place.
    ids={v.index for face in f.b.faces if face.material_index==2 for v in face.verts}
    for i in ids:
        x,y,z=f.p[i]
        if 19.<x<48. and z>.8:
            z=1.43 if z>3 else 1.19
            f.b.verts[i].co=f.point((x,y,z))
    bmesh.ops.delete(f.b,geom=retire,context='FACES')
    profils=[(10.19,.192,1.97,5.51,3),(10.275,.209,1.94,5.54,3),
             (10.485,.321,1.59,5.89,1),(10.521,.344,1.555,5.93,3),
             (10.59,.347,1.54,5.935,3),(10.625,.381,1.496,5.99,3)]
    centres=[(v[:,0].min()+v[:,0].max())*.5 for v in vitres]
    bornes=[16.95]+[(a+b)*.5 for a,b in zip(centres,centres[1:])]+[51.92]
    for a,b,vitre in zip(bornes,bornes[1:],vitres):
        f.baie(vitre,profils,(a,b,-.365,6.403))
    for x in (16.95,51.92):
        f.bloc(x-.04,x+.04,9.77,10.628,-.36,6.403,1)
    f.bloc(16.92,51.94,9.84,10.725,6.398,6.51,3)
    f.bloc(16.92,51.94,9.84,10.747,-.41,-.298,3)
    return dict(deposes=len(retire),baies=len(vitres),faces=f.finir())


def est(o,mur,vitres):
    f=Facade(o,mur,False)
    # Abaisser l'arase du mur de la salle des Hôtes : elle traversait les
    # deux lancettes supérieures sur près de deux mètres de hauteur.
    for i,(x,y,z) in enumerate(f.p):
        if z>3.99 and -2.8<y<11 and x<53.7:
            f.b.verts[i].co=f.point((x,y,1.52 if z>4.03 else 1.50))
    profils=[(51.875,.45,2.16,8.235,5),(52.356,.485,2.12,8.29,5),
             (52.515,.572,2.04,8.415,5),(52.564,.635,1.99,8.49,5),
             (52.566,1.707,1.93,8.91,2),(53.083,1.77,1.87,9.03,5),
             (53.155,1.84,1.80,9.12,5)]
    for v,(a,b) in zip(vitres,[(-1.67,3.5),(3.5,9.64)]):
        f.baie(v,profils,(a,b,1.516,9.175))
    # Jouées des grandes arcatures et talus du contrefort médian.
    for a,b in ((-1.72,-1.66),(9.63,9.75)):
        f.bloc(a,b,51.92,53.161,1.49,9.182,2)
    f.bloc(-1.74,9.76,51.92,53.19,9.17,9.27,5)
    f.bloc(3.446,4.797,52.7,53.492,1.495,6.67,3)
    f.face([(3.446,53.492,6.67),(4.797,53.492,6.67),
            (4.797,53.12,7.84),(3.446,53.12,7.84)],3)
    for u in (3.446,4.797):
        pts=[(u,53.492,6.67),(u,53.12,7.84),(u,53.12,6.67)]
        f.face(pts if u==3.446 else pts[::-1],3)
    return dict(baies=len(vitres),faces=f.finir())

def noeud(g,titre,etiquette,x,y):
    n=g.nodes.new('ShaderNode'+titre)
    n.label=etiquette
    n.location=(x,y)
    return n


def grisaille(base,o,i,axe,nom):
    """La direction incidente sépare les deux côtés même en contre-jour.
    Le Principled d'origine reste la source du transport lumineux intérieur.
    """
    m=base.copy()
    m.name='Réfectoire • grisaille • '+nom
    g=m.node_tree
    out=next(v for v in g.nodes if v.type=='OUTPUT_MATERIAL' and v.is_active_output)
    ancien=out.inputs[0].links[0].from_node
    out.location=(1800,130)
    geo=noeud(g,'NewGeometry','Orientation du rayon',-520,-1100)
    dot=noeud(g,'VectorMath','Normale extérieure du mur',-305,-1100)
    dot.operation='DOT_PRODUCT'
    dot.inputs[1].default_value=(o.matrix_world.to_3x3()@Vector(axe)).normalized()
    g.links.new(geo.outputs['Incoming'],dot.inputs[0])
    test=noeud(g,'Math','Observateur extérieur',-80,-1100)
    test.operation='GREATER_THAN'
    test.inputs[1].default_value=0.
    g.links.new(dot.outputs['Value'],test.inputs[0])
    path=noeud(g,'LightPath','Rayons visibles et réfléchis',-510,680)
    vue=noeud(g,'Math','Caméra ou reflet',-240,680)
    vue.operation='MAXIMUM'
    for j,k in enumerate(('Is Camera Ray','Is Glossy Ray')):
        g.links.new(path.outputs[k],vue.inputs[j])
    # Une petite fraction de transmission côté mer, en conservant la
    # couleur propre du verre. Le métal des barlotières reste géométrique.
    ext=noeud(g,'BsdfPrincipled','Reflet de la baie',465,-1280)
    ext.inputs['Base Color'].default_value=(.028,.047,.071,1.)
    ext.inputs['Metallic'].default_value=.19
    ext.inputs['Specular IOR Level'].default_value=.25
    ext.inputs['Roughness'].default_value=.285
    ext.inputs['Alpha'].default_value=.955
    g.links.new(ancien.inputs['Normal'].links[0].from_socket,ext.inputs['Normal'])
    # Reprendre la cadence des barlotières sur le revers du verre.
    # Une couleur de surface évite d'empiler une deuxième grille de barres.
    tc=next(n for n in g.nodes if n.type=='TEX_COORD')
    pos=noeud(g,'SeparateXYZ','Coordonnées de la baie',-1050,-1830)
    g.links.new(tc.outputs['Object'],pos.inputs[0])
    freq=noeud(g,'Math','Entraxe des barlotières',-855,-1830)
    freq.operation='MULTIPLY_ADD'
    pas,depart=(.6584,1.981) if axe[1] else (.69,2.179)
    freq.inputs[1].default_value=1./pas
    freq.inputs[2].default_value=-depart/pas
    g.links.new(pos.outputs['Z'],freq.inputs[0])
    barre=noeud(g,'Math','Distance aux fers',-665,-1830)
    barre.operation='PINGPONG'
    barre.inputs[1].default_value=.5
    g.links.new(freq.outputs[0],barre.inputs[0])
    gris=noeud(g,'ValToRGB','Fers et reflet extérieur',-441,-1830)
    fer,vitre=gris.color_ramp.elements
    fer.position=.012
    fer.color=(.006,.007,.009,1.)
    vitre.position=.028
    vitre.color=(.03,.049,.074,1.)
    g.links.new(barre.outputs[0],gris.inputs[0])
    g.links.new(gris.outputs[0],ext.inputs['Base Color'])
    # Un opalin moins éblouissant sur les rayons vus de la salle.
    jour=noeud(g,'Emission','Grisaille diffusante',450,400)
    jour.inputs['Color'].default_value=(.72,.85,1.,1.)
    jour.inputs['Strength'].default_value=1.68
    faces=noeud(g,'MixShader','Intérieur et extérieur',970,110)
    final=noeud(g,'MixShader','Éclairage préservé',1430,110)
    for j,port in enumerate((test.outputs[0],jour.outputs[0],ext.outputs[0])):
        g.links.new(port,faces.inputs[j])
    for j,port in enumerate((vue.outputs[0],ancien.outputs[0],faces.outputs[0])):
        g.links.new(port,final.inputs[j])
    g.links.new(final.outputs[0],out.inputs[0])
    o.data.materials[i]=m


def couverture(o,plomb):
    """Quatre faces couvrent les deux versants. Projection métrique le long
    du rampant et vieillissement indépendant de la répétition des ardoises.
    """
    m=bpy.data.materials.new('Réfectoire • ardoises à pureau décalé')
    m.use_nodes=True
    m.diffuse_color=(.082,.092,.118,1.)
    g=m.node_tree
    bs=g.nodes.get('Principled BSDF')
    bs.inputs['Roughness'].default_value=.58
    bs.inputs['Specular IOR Level'].default_value=.29
    tc=noeud(g,'TexCoord','Repère des versants',-1620,200)
    xyz=noeud(g,'SeparateXYZ','Hauteur et faîtage',-1410,220)
    g.links.new(tc.outputs['Object'],xyz.inputs[0])
    mul=noeud(g,'Math','Projection du pureau sur la pente',-1210,130)
    mul.operation='MULTIPLY'
    mul.inputs[1].default_value=np.hypot(6.44,8.64)/8.64
    g.links.new(xyz.outputs['Z'],mul.inputs[0])
    coords=noeud(g,'CombineXYZ','Coordonnées en mètres',-970,240)
    g.links.new(xyz.outputs['X'],coords.inputs['X'])
    g.links.new(mul.outputs[0],coords.inputs['Y'])
    ar=noeud(g,'TexBrick','Ardoise • 22 cm, pureau 15 cm',-740,165)
    ar.offset=.5
    ar.offset_frequency=2
    g.links.new(coords.outputs[0],ar.inputs[0])
    for k,v in {'Color1':(.055,.068,.092,1.),'Color2':(.123,.136,.168,1.),
                'Mortar':(.034,.041,.056,1.),'Scale':1.,'Mortar Size':.0031,
                'Mortar Smooth':.58,'Brick Width':.22,'Row Height':.15}.items():
        ar.inputs[k].default_value=v
    bruit=noeud(g,'TexNoise','Patine et efflorescences',-1050,690)
    bruit.inputs['Scale'].default_value=.86
    bruit.inputs['Detail'].default_value=6.
    bruit.inputs['Roughness'].default_value=.72
    g.links.new(tc.outputs['Object'],bruit.inputs[0])
    pat=noeud(g,'ValToRGB','Variations dues aux intempéries',-760,685)
    a,b=pat.color_ramp.elements
    a.position=.3
    a.color=(.47,.5,.56,1.)
    b.position=.74
    b.color=(1.65,1.50,1.28,1.)
    g.links.new(bruit.outputs[0],pat.inputs[0])
    teinte=noeud(g,'MixRGB','Nuances d’ardoise',-340,380)
    teinte.blend_type='MULTIPLY'
    teinte.inputs[0].default_value=.83
    g.links.new(ar.outputs['Color'],teinte.inputs[1])
    g.links.new(pat.outputs[0],teinte.inputs[2])
    g.links.new(teinte.outputs[0],bs.inputs['Base Color'])
    bump=noeud(g,'Bump','Recul des joints',-365,-370)
    bump.inputs['Strength'].default_value=.52
    bump.inputs['Distance'].default_value=.0035
    bump.invert=True
    g.links.new(ar.outputs['Fac'],bump.inputs['Height'])
    g.links.new(bump.outputs[0],bs.inputs['Normal'])
    mesh=o.data
    slot=mesh.materials.find('Ardoise bleue du clocher')
    assert slot>=0
    mesh.materials[slot]=m
    idx=len(mesh.materials)
    mesh.materials.append(plomb)
    b=bmesh.new()
    b.from_mesh(mesh)
    nb=retours=0
    coins=[]
    for f in b.faces:
        if f.material_index!=slot:
            continue
        nb+=1
        if f.normal.z<0:
            f.normal_flip()
            retours+=1
        for v in f.verts:
            x,y,z=v.co
            if 16.485<x<16.525:
                v.co.x=16.505
            if x>51.94:
                v.co.x=52.17
            v.co.z=15.009 if z>10 else 6.369
            coins.append(v)
    assert (nb,retours)==(4,2)
    bmesh.ops.remove_doubles(b,verts=coins,dist=.0001)
    # Couvre-joint de faîtage sur les deux versants.
    rives=[]
    for x in (14.86,52.17):
        rives.append([b.verts.new((x,3.51+y,z)) for y,z in
                      [(-.134,14.815),(-.134,14.924),(-.044,15.057),(.044,15.057),(.134,14.924),(.134,14.815)]])
    a,c=rives
    for i in range(len(a)):
        b.faces.new([a[i-1],c[i-1],c[i],a[i]]).material_index=idx
    b.faces.new(a).material_index=idx
    b.faces.new(c[::-1]).material_index=idx
    b.normal_update()
    b.to_mesh(mesh)
    b.free()
    mesh.update()
    return dict(versants=2,faces_ardoises=nb,normales_retournees=retours,faitage_m=37.31)


def appliquer():
    s=bpy.context.scene
    o=s.objects
    if o[FACE].get(MARQUE):
        return {}
    bpy.context.view_layer.update()
    mur=o[EST]
    baies={n:vitrages(o[n],0 if n in (NORD,SUD) else 1) for n in (NORD,SUD,EST,OUEST)}
    if [len(a) for i,a in baies.values()]!=[31,27,2,4]:
        raise ValueError('Verrières de référence absentes')
    base=mur.data.materials[baies[EST][0]]
    bilan={'masque':degager(o['Merveille'],mur),
           'nord':nord(o[FACE],mur,baies[NORD][1]),
           'est':est(o[LOGIS],mur,baies[EST][1]),
           'couverture':couverture(o[PIGNON],bpy.data.materials['Noues de plomb oxydées'])}
    for n,axe,nom in ((NORD,(0,1,0),'nord'),(SUD,(0,-1,0),'sud'),
                      (EST,(1,0,0),'est'),(OUEST,(-1,0,0),'ouest')):
        grisaille(base,o[n],baies[n][0],axe,nom)
    bilan['vitrages']=sum(len(v) for _,v in baies.values())
    o[FACE][MARQUE]=True
    bpy.context.view_layer.update()
    return bilan
