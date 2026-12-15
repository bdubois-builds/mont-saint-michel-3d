"""Chemisage des arcades étagées du soubassement occidental, en mètres."""
from math import acos,cos,sin,hypot
import bpy
import numpy as np

RELEVE='Tribunes et bâtiments monastiques'
NOM='Terrasse ouest • claveaux et retours des arcades étagées'
# Repères tangentiels distincts mesurés dans le relevé. U croît vers l'est.
# V est positif vers la maçonnerie et la face visible est au sud.
REPERES={'bas':(-46.5,-27.32,-.265),'haut':(-44.,-25.50,-.11),
         'fond':(-48.65,-24.79,.26)}
# Repère, axe U, demi-jour, pied, départ, sommet, épaisseur de l'archivolte,
# projection frontale et pente en U, pente en Z, retour, divisions par moitié.
ARCS=(
    ('bas',-1.925,2.244,62.81,64.545,66.793,.332,-.121,0.,-.012,.395,11),
    ('bas',3.531,1.865,62.80,65.216,67.104,.326,-.114,0.,-.012,.403,10),
    ('haut',-4.826,1.821,71.221,74.34,76.845,.284,-.454,.136,-.021,.408,11),
    ('haut',1.369,1.165,71.961,74.778,76.292,.272,-.117,-.018,-.024,.414,9),
    ('fond',-.145,.703,72.403,74.471,75.213,.143,-.053,0.,-.006,.168,7),
    ('fond',5.414,.732,72.572,74.616,75.374,.147,-.971,.071,-.036,.190,7),
)


def _pierre(source,nom,facteur):
    m=source.copy()
    m.name=nom
    g=m.node_tree
    bs=next(n for n in g.nodes if n.type=='BSDF_PRINCIPLED')
    base=bs.inputs['Base Color']
    mix=g.nodes.new('ShaderNodeMixRGB')
    mix.blend_type='MULTIPLY'
    mix.location=(bs.location.x-238,bs.location.y-560)
    mix.label='Nuances de la pierre exposée'
    mix.inputs[0].default_value=1.
    g.links.new(base.links[0].from_socket,mix.inputs[1])
    patine=g.nodes.new('ShaderNodeAttribute')
    patine.attribute_name='Teinte'
    patine.location=(mix.location.x-254,mix.location.y)
    g.links.new(patine.outputs['Fac'],mix.inputs[2])
    g.links.new(mix.outputs[0],base)
    m.diffuse_color=tuple(c*facteur for c in m.diffuse_color[:3])+(1.,)
    return m


class _Arcades:
    def __init__(self):
        self.sommets=[]
        self.faces=[]
        self.mats=[]
        self.teintes=[]
        self.decal=[]
        self.natures=[]
        self.rng=np.random.default_rng(8108)

    def bloc(self,lignes,nature):
        # Les extrémités sont fermées indépendamment, y compris au droit
        # des deux demi-arcs dont le dernier lit est vertical.
        debut=len(self.sommets)
        n=len(lignes[0])
        for j,ligne in enumerate(lignes):
            self.sommets.extend(ligne)
            if j==0:
                self.faces.append(tuple(range(debut+n-1,debut-1,-1)))
            else:
                k=debut+j*n
                for i in range(n):
                    a,b=k+i,k+(i+1)%n
                    self.faces.append((a-n,b-n,b,a))
        self.faces.append(tuple(range(k,k+n)))
        nb=(len(lignes)-1)*n+2
        ton=.452 if nature=='joint' else self.rng.triangular(.604,.775,.934)
        self.mats.extend([int(nature=='joint')]*nb)
        self.teintes.extend([ton]*nb)
        self.decal.extend([self.rng.random(2)]*nb)
        self.natures.append(nature)

    def arcade(self,rep,c,r,bas,s,haut,w,f,du,dz,retour,nb):
        ox,oy,pente=REPERES[rep]
        norme=hypot(pente,1.)
        def point(u,v,z):
            v+=f+du*(u-c)+dz*(z-s)
            return (ox+(u-pente*v)/norme,oy+(u*pente+v)/norme,z)
        h=haut-s
        R=(r*r+h*h)/(2*r)
        # Les claveaux sont taillés dans deux arcs de cercle. Faire mourir
        # tous les rayons du profil sur le même plan vertical à la clef.
        def galbe(sens,t,prof):
            ligne=[]
            for k,v in prof:
                a=acos((R-r)/(R+k))*t
                u=c+sens*((R+k)*cos(a)-(R-r))
                ligne.append(point(u,v,s+(R+k)*sin(a)))
            return ligne
        def jambage(sens,z,prof):
            return [point(c+sens*(r+k),v,z)for k,v in prof]
        def profil():
            recul=self.rng.uniform(-.008,.008)
            e=w*self.rng.uniform(.066,.092)
            return [(e,recul),(w-e*.5,recul),(w,recul+e*.5),
                    (w,retour),(0.,retour),(0.,recul+e)]
        fond=[(.015,.043),(w-.016,.043),(w-.016,retour-.021),(.015,retour-.021)]
        mortier=[jambage(1,bas,fond)]
        mortier.extend(galbe(1,j/(3*nb),fond)for j in range(3*nb+1))
        mortier.extend(galbe(-1,j/(3*nb),fond)for j in range(3*nb-1,-1,-1))
        mortier.append(jambage(-1,bas,fond))
        self.bloc(mortier,'joint')
        pas=.0044/h
        for sens in (1,-1):
            # Le joint radial suit toute la profondeur du retour.
            for j in range(nb):
                a=j/nb+pas
                b=(j+1)/nb-pas
                prof=profil()
                lignes=[galbe(sens,t,prof)for t in np.linspace(a,b,5)]
                self.bloc(lignes[::sens],'claveau')
            rangs=max(2,round((s-bas)/(.245 if w<.2 else .327)))
            z=np.linspace(bas,s,rangs+1)
            z[1:-1]+=self.rng.uniform(-.027,.027,rangs-1)
            for a,b in zip(z,z[1:]):
                prof=profil()
                lignes=[jambage(sens,t,prof)for t in (a+.004,b-.004)]
                self.bloc(lignes[::sens],'assise')

    def assembler(self,source):
        m=bpy.data.meshes.new(NOM)
        m.from_pydata(self.sommets,[],self.faces)
        m.update()
        if m.validate() or len(m.polygons)!=len(self.faces):
            raise ValueError('Topologie des arcs à contrôler')
        refs=bpy.data.materials
        m.materials.append(_pierre(refs['Croisée • granite gris brun et lichens'],
                                   'Terrasse ouest • granit des claveaux',.775))
        m.materials.append(_pierre(refs['Village  •  Pierre taillée'],
                                   'Terrasse ouest • lit des joints',.452))
        m.polygons.foreach_set('material_index',np.array(self.mats,np.int32))
        m.attributes.new('Teinte','FLOAT','FACE').data.foreach_set('value',np.array(self.teintes,np.float32))
        uv=m.uv_layers.new(name='Pierre en mètres',do_init=False)
        for p,d in zip(m.polygons,self.decal):
            if p.area<.000001:
                raise ValueError('Face dégénérée au joint de clef')
            a,b,c=p.normal
            for i in p.loop_indices:
                x,y,z=self.sommets[m.loops[i].vertex_index]
                u,v=(x,y)if abs(c)>.76 else ((b*x-a*y)/hypot(a,b),z)
                uv.data[i].uv=(u+d[0],v+d[1])
        m.update()
        o=bpy.data.objects.new(NOM,m)
        source.users_collection[0].objects.link(o)
        return dict(arcades=self.natures.count('joint'),claveaux=self.natures.count('claveau'),
                    assises=self.natures.count('assise'),faces=len(m.polygons))


MASQUE='Granit du soubassement occidental'

def parement(ob):
    """Limiter les moellons au nu, épargner la végétation et les vides du relevé."""
    m=ob.data
    p=np.empty((len(m.vertices),3),np.float32)
    m.vertices.foreach_get('co',p.ravel())
    mat=np.array(ob.matrix_world)
    x,y,z=(p@mat[:3,:3].T+mat[:3,3]).T
    # Trois plans obliques et la joue ouest. Le plateau intermédiaire à +69,4
    # et les retraits profonds du rez-de-chaussée restent hors emprise.
    e=y+27.32+.265*(x+46.50)
    bas=np.minimum.reduce([(z-63.81)*1.6,(69.46-z)*3,(e+2.33)*1.6,(1.26-e)*2.3])
    e=y+25.50+.11*(x+44.)
    haut=np.minimum.reduce([(z-69.48)*2.3,(78.18-z)*2,(e+2.87)*1.9,(1.23-e)*2.4])
    e=y+24.79-.26*(x+48.65)
    fond=np.minimum.reduce([(z-71.92)*1.8,(77.49-z)*1.5,(e+1.28)*2.7,
                            (.34-e)*3.5,(x+51.25)*1.45,(-40.46-x)*1.7])
    aile=np.minimum.reduce([(-50.8-x)*1.4,(z-64.)*.5,(75-z)*.8,(y+28.6)*.8,(-25.7-y)*1.2])
    q=np.clip(np.minimum.reduce([(x+56.)*.61,(-37.1-x)*.57,
                                 np.maximum.reduce([bas,haut,fond,aile])]),0,1)
    # Soustraire les jours, le vide sous les arcs, et les deux touffes sur
    # les pierres effondrées. Les fenêtres à l'arrière sont peintes sur le scan.
    for cx,cz,w,h in ((-48.8,73.48,.79,1.45),(-43.08,73.76,.84,1.62),
                      (-53.83,73.25,.72,1.16),(-39.0,73.22,.85,1.3),
                      (-43.99,70.86,.55,.81),(-42.42,70.97,.51,.78),
                      (-48.76,70.46,.74,1.12),(-40.1,64.27,.65,1.12)):
        q*=np.clip(((((x-cx)/w)**4+((z-cz)/h)**4)**.25-.97)*2.3,0,1)
    for cx,cz in ((-49.11,71.61),(-40.29,70.99)):
        q*=np.clip((np.hypot(x-cx,z-cz)-.43)*2.3,0,1)
    q*=np.clip((np.hypot((x+46.22)*.67,z-63.34)-.69)*2.2,0,1)
    q=q.astype('f4')
    attr=m.attributes.new(MASQUE,'FLOAT','POINT')
    attr.data.foreach_set('value',q)
    r=np.empty(len(m.loops),'i4')
    m.loops.foreach_get('vertex_index',r)
    start=np.empty(len(m.polygons),'i4')
    m.polygons.foreach_get('loop_start',start)
    mask=np.maximum.reduceat(q[r],start)>0
    ids=np.empty(len(m.polygons),'i4')
    m.polygons.foreach_get('material_index',ids)
    compte={}
    for j in np.unique(ids[mask]):
        base=m.materials[j]
        if not base.name.startswith('Granite, ardoise et jardins'):continue
        filt=mask&(ids==j)
        alt=base.copy()
        alt.name='Terrasse ouest • joints du petit appareil '+str(j)
        nt=alt.node_tree
        lien=nt.links.new
        bs=next(n for n in nt.nodes if n.type=='BSDF_PRINCIPLED')
        u,v=bs.location
        bs.location.x+=670
        def node(k,nom,a,b):
            n=nt.nodes.new('ShaderNode'+k)
            n.label=nom
            n.location=(u+a,v+b)
            return n
        pt=node('NewGeometry','Repère métrique',-950,-925)
        axe=node('VectorRotate','Alignement du parement',-755,-925)
        axe.rotation_type='Z_AXIS'
        axe.inputs['Angle'].default_value=-.05494
        lien(pt.outputs['Position'],axe.inputs[0])
        rep=node('VectorMath','Appareil de 2,30 m',-522,-925)
        rep.operation='SCALE'
        rep.inputs[3].default_value=1/2.30
        lien(axe.outputs[0],rep.inputs[0])
        im=node('TexImage','Moellons et mortier',-305,-925)
        im.image=bpy.data.images['granit_couleur.jpg']
        im.projection='BOX'
        im.projection_blend=.24
        lien(rep.outputs[0],im.inputs[0])
        att=node('Attribute','Emprise de la reprise',-298,-670)
        att.attribute_name=MASQUE
        fac=node('Math','Préserver la patine du relevé',24,-586)
        fac.operation='MULTIPLY'
        fac.inputs[1].default_value=.63
        lien(att.outputs['Fac'],fac.inputs[0])
        teinte=node('MixRGB','Granit et relevé',323,9)
        lien(fac.outputs[0],teinte.inputs[0])
        lien(bs.inputs['Base Color'].links[0].from_socket,teinte.inputs[1])
        lien(im.outputs[0],teinte.inputs[2])
        lien(teinte.outputs[0],bs.inputs['Base Color'])
        rel=node('Bump','Joints des moellons',317,-405)
        rel.inputs['Distance'].default_value=.042
        rel.invert=True
        lien(fac.outputs[0],rel.inputs['Strength'])
        lien(bs.inputs['Normal'].links[0].from_socket,rel.inputs['Normal'])
        lien(im.outputs[0],rel.inputs['Height'])
        lien(rel.outputs[0],bs.inputs['Normal'])
        assert all(l.is_valid for l in nt.links)
        ids[filt]=len(m.materials)
        m.materials.append(alt)
        compte[alt.name]=int(filt.sum())
    assert compte
    m.polygons.foreach_set('material_index',ids)
    m.update()
    return compte

def appliquer():
    if NOM in bpy.context.scene.objects:
        return {'état':'déjà appliqué'}
    g=_Arcades()
    for ligne in ARCS:
        g.arcade(*ligne)
    source=bpy.context.scene.objects[RELEVE]
    controle=g.assembler(source)
    controle['texture']=parement(source)
    return controle
