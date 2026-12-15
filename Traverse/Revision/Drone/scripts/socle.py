"""Soubassement occidental de la Merveille. Reprise à partir des vues 130, 133 et 135."""
import math
import numpy as np
import bpy
from mathutils import Vector

PIGNON='Merveille ouest • Pignon sud'
MERVEILLE='Merveille'
TRIBUNES='Tribunes et bâtiments monastiques'
MARQUE='msm_assise_jardins_2026'
MASQUE='Jardins • masque du socle'
NOM='Jardins • assises et contreforts'
HAIE='Jardins • buis en retrait de l’allée'


def _masquer(o):
    """Masquer le débord du relevé dans le secteur repris, sur le seul domaine FACE."""
    m=o.data
    a=np.empty(len(m.polygons)*3,np.float32)
    m.polygons.foreach_get('center',a)
    mat=np.array(o.matrix_world)
    x,y,z=(a.reshape(-1,3)@mat[:3,:3].T+mat[:3,3]).T
    if o.name==MERVEILLE:
        devant=(x< -28.36)&(y<23.1)&(z>58.7)&(z<72.5)&(y<18.65+.475*(x+40))
        pan=(x< -30.0)&(y<18.3+.32*(x+36))&(z>=72.5)&(z<81.5)
        # L’ancienne haie du relevé s’interrompt net au milieu de la pelouse.
        bord=(x< -36.65)&(y>25.0)&(y<32.75)&(z>57.87)&(z<60.4)
        sel=devant|pan|bord
    else:
        sel=(x> -44.6)&(x< -35.58)&(y>10.55)&(z>60.)&(z<68.99)
    if not 30<sel.sum()<13000:
        raise ValueError('Vérifier le raccord du socle avant masquage')
    attr=m.attributes.new(MASQUE,'BOOLEAN','FACE')
    attr.data.foreach_set('value',sel)
    m.update()
    g=bpy.data.node_groups.new(MASQUE,'GeometryNodeTree')
    g.interface.new_socket(name='Géométrie',in_out='INPUT',socket_type='NodeSocketGeometry')
    g.interface.new_socket(name='Géométrie',in_out='OUTPUT',socket_type='NodeSocketGeometry')
    entree=g.nodes.new('NodeGroupInput')
    entree.location=(-470,140)
    val=g.nodes.new('GeometryNodeInputNamedAttribute')
    val.data_type='BOOLEAN'
    val.inputs['Name'].default_value=attr.name
    val.location=(-470,-60)
    retirer=g.nodes.new('GeometryNodeDeleteGeometry')
    retirer.domain='FACE'
    retirer.location=(-185,140)
    sortie=g.nodes.new('NodeGroupOutput')
    sortie.location=(74,140)
    g.links.new(entree.outputs[0],retirer.inputs['Geometry'])
    g.links.new(val.outputs['Attribute'],retirer.inputs['Selection'])
    g.links.new(retirer.outputs[0],sortie.inputs[0])
    o.modifiers.new(MASQUE,'NODES').node_group=g
    return int(sel.sum())


def _parement(source,nom,clair,sombre,frequence):
    """Garder l’appareil, le relief et les cartes de la pierre du site."""
    m=source.copy()
    m.name=nom
    tree=m.node_tree
    bs=next(n for n in tree.nodes if n.type=='BSDF_PRINCIPLED')
    base=bs.inputs['Base Color']
    fond=base.links[0].from_socket
    def node(typ,x,y):
        n=tree.nodes.new('ShaderNode'+typ)
        n.location=bs.location+Vector((x,y))
        return n
    geo=node('NewGeometry',-990,-930)
    bruit=node('TexNoise',-785,-930)
    bruit.inputs['Scale'].default_value=frequence
    bruit.inputs['Detail'].default_value=5
    bruit.inputs['Roughness'].default_value=.67
    tree.links.new(geo.outputs['Position'],bruit.inputs['Vector'])
    patine=node('ValToRGB',-555,-930)
    patine.color_ramp.elements[0].color=(*sombre,1)
    patine.color_ramp.elements[1].color=(*clair,1)
    patine.color_ramp.elements[0].position=.265
    patine.color_ramp.elements[1].position=.697
    tree.links.new(bruit.outputs['Fac'],patine.inputs[0])
    mel=node('MixRGB',-230,-835)
    mel.blend_type='MULTIPLY'
    mel.inputs[0].default_value=1.
    tree.links.new(fond,mel.inputs[1])
    tree.links.new(patine.outputs[0],mel.inputs[2])
    tree.links.new(mel.outputs[0],base)
    return m


class _Appareil:
    """Éléments fermés, coordonnées exprimées en mètres dans le plan du parement."""
    def __init__(self):
        self.pts=[]
        self.faces=[]
        self.mat=[]
        self.base(0,0,1,0)

    def base(self,x,y,a,b):
        k=math.hypot(a,b)
        self.x,self.y,self.a,self.b=x,y,a/k,b/k

    def p(self,u,v,z):
        return self.x+u*self.a-v*self.b,self.y+u*self.b+v*self.a,z

    def anneaux(self,bas,haut,m):
        i=len(self.pts)
        n=len(bas)
        self.pts.extend(bas+haut)
        self.faces.extend([tuple(range(i+n-1,i-1,-1)),tuple(range(i+n,i+2*n))])
        for j in range(n):
            a,b=i+j,i+(j+1)%n
            self.faces.append((a,b,b+n,a+n))
        self.mat.extend([m]*(n+2))

    def bloc(self,a,b,v0,v1,z0,z1,m=0,retrait=0.):
        assert b>a and v1>v0 and z1>z0 and v1-retrait>v0
        def niveau(z,v):
            return [self.p(x,y,z)for x,y in ((a,v0),(b,v0),(b,v),(a,v))]
        self.anneaux(niveau(z0,v1),niveau(z1,v1-retrait),m)

    def tranche(self,contour,v0,v1,m):
        # Contour en sens trigonométrique dans le plan abscisse / altitude.
        def plan(v):
            return [self.p(x,v,z)for x,z in contour]
        self.anneaux(plan(v1),plan(v0),m)

    def mur(self,g,d,p,f,bas,haut,jours,mat=0):
        """Jours cintrés en retrait dans un mur épais, voussoirs et appuis rapportés."""
        debut=g
        for cx,r,b,h in sorted(jours):
            assert debut<cx-r<cx+r<d and bas<b<h and h+r<haut
            self.bloc(debut,cx-r,p,f,bas,haut,mat)
            self.bloc(cx-r,cx+r,p,f,bas,b,mat)
            profondeur=min(.75*f,.35,(f-p)*.80)
            n=12
            def sommet(i,l=r):
                t=i*math.pi/n
                return (cx+l*math.cos(t),h+l*math.sin(t))
            for i in range(n):
                a,z=sommet(i+1)
                c,t=sommet(i)
                self.tranche([(a,z),(c,t),(c,haut),(a,haut)],p,f,mat)
            self.tranche([(cx-r,b),(cx+r,b)]+[sommet(i)for i in range(n+1)],p-.016,f-profondeur,3)
            # Chaînages des tableaux et claveaux selon la largeur.
            e=min(.172,r*.50)
            f1=f+.024
            for i in range(n):
                self.tranche([sommet(i),sommet(i,r+e),sommet(i+1,r+e),sommet(i+1)],f-.037,f1+.004*(i%3),1)
            n2=max(2,round((h-b)/.33))
            for i in range(n2):
                for k in (cx-r-e,cx+r):
                    self.bloc(k,k+e,f-.04,f1+.006*(i%2),b+i*(h-b)/n2,b+(i+1)*(h-b)/n2-.005,1)
            self.bloc(cx-r-e,cx+r+e,f-.08,f+.057,b-.115,b,1)
            debut=cx+r
        self.bloc(debut,d,p,f,bas,haut,mat)

    def sceller(self,owner,nom,materials):
        mesh=bpy.data.meshes.new(nom)
        mesh.from_pydata(self.pts,[],self.faces)
        mesh.update()
        if mesh.validate() or len(mesh.polygons)!=len(self.mat):
            raise ValueError('Topologie du soubassement à vérifier')
        for m in materials:
            mesh.materials.append(m)
        couche=mesh.uv_layers.new(name='Lits de pierre')
        for poly,i in zip(mesh.polygons,self.mat):
            poly.material_index=i
            if poly.area<1e-8:
                raise ValueError('Face nulle sur le soubassement')
            w,h=materials[i].get('msm_motif_metres',(1,1))
            a,b,c=poly.normal
            nx,ny=b,-a
            k=math.hypot(nx,ny)
            for j in poly.loop_indices:
                x,y,z=self.pts[mesh.loops[j].vertex_index]
                u,v=(x,y) if abs(c)>.74 else ((nx*x+ny*y)/k,z)
                couche.data[j].uv=(u/w,v/h)
        mesh.update()
        o=bpy.data.objects.new(nom,mesh)
        owner.users_collection[0].objects.link(o)
        o[MARQUE]=True
        return len(mesh.polygons)


def _soutenir(pignon):
    m=pignon.data.materials
    pierre=_parement(m[1],'Jardins • moellons et lichens', (1.03,1.04,1.00),(.48,.52,.44),.51)
    socle=_parement(m[1],'Jardins • granite des soubassements',(.76,.80,.78),(.21,.245,.254),.80)
    b=_Appareil()
    # Assise dans le prolongement du muret au-dessus des marches.
    b.base(-46.25,13.93,1,.475)
    b.bloc(.20,20.23,-1.62,1.32,57.84,62.92,2,.20)
    b.bloc(.16,20.26,-1.61,1.165,62.92,63.14,1,.055)
    b.bloc(.82,20.24,-1.79,1.08,63.14,64.47,2,.105)
    b.bloc(.79,20.27,-1.84,1.028,64.47,64.70,1,.085)
    b.bloc(4.65,20.23,-1.86,.75,64.69,65.02,0,.19)
    # Parement du ressaut médian et sa baie sombre.
    b.base(-38.03,16.42,1,.45)
    b.mur(-.20,10.86,-.72,.32,64.64,73.04,
          [(2.28,.53,69.06,70.56),(5.66,.091,71.82,72.38),(8.6,.355,68.57,70.97)])
    b.bloc(-.25,10.88,-.77,.362,73.04,73.27,1,.041)
    b.bloc(-.19,10.86,-1.34,.314,73.27,74.39,0,.28)
    b.bloc(-.21,10.9,-1.36,.092,74.39,74.59,1,.055)
    # Deux contreforts à glacis et cordons.
    for i,j in ((-.18,.90),(6.92,7.88)):
        b.bloc(i,j,-.26,.77,64.74,68.2,2,.07)
        b.bloc(i,j,-.12,.70,68.2,72.49,0,.025)
        b.bloc(i-.035,j+.035,-.12,.711,72.49,72.66,1)
        b.bloc(i,j,-.28,.68,72.66,73.67,0,.53)
    # Le mur supérieur suit le changement d’angle du relevé.
    b.base(-36.247,16.533,.949,.312)
    b.mur(-.06,9.07,-.35,.238,74.49,81.83,
          [(1.48,.18,80.36,80.98),(4.37,.18,80.36,80.98),(7.27,.18,80.36,80.98)])
    for z in [76.13,78.11]:
        b.bloc(-.073,9.09,-.09,.345,z-.08,z+.13,1,.05)
    # Reprise de l’écoinçon de terre entre la pente et le pied de maçonnerie.
    b.base(-38.01,16.45,.317,-.948)
    b.bloc(-.125,6.81,-1.61,.38,63.39,66.75,2,.085)
    b.bloc(-.14,6.83,-1.62,.346,66.75,67.01,1,.24)
    # Bord intérieur de l’allée. Recouvrir le raccord dentelé du gazon
    # entre le chemin et les redents du buis, sous le niveau des pavés.
    b.base(-57.9,47.35-.423*57.9,1,.423)
    b.bloc(0.,21.31,-1.80,.026,57.69,58.021,1)
    return b.sceller(pignon,NOM,[pierre,m[0],socle,m[6]])

def _buis(o):
    m=bpy.data.materials.new('Jardins • buis taillé')
    m.diffuse_color=(.061,.083,.024,1.)
    m.use_nodes=True
    t=m.node_tree
    s=next(n for n in t.nodes if n.type=='BSDF_PRINCIPLED')
    s.inputs['Roughness'].default_value=.78
    ge=t.nodes.new('ShaderNodeNewGeometry')
    ge.location=(-970,430)
    a=t.nodes.new('ShaderNodeTexNoise')
    a.location=(-755,390)
    a.inputs['Scale'].default_value=28.
    a.inputs['Detail'].default_value=3
    a.inputs['Roughness'].default_value=.74
    t.links.new(ge.outputs['Position'],a.inputs['Vector'])
    col=t.nodes.new('ShaderNodeValToRGB')
    col.location=(-493,403)
    col.color_ramp.elements[0].position=.28
    col.color_ramp.elements[0].color=(.010,.017,.005,1)
    col.color_ramp.elements[1].position=.70
    col.color_ramp.elements[1].color=(.145,.215,.055,1)
    t.links.new(a.outputs['Fac'],col.inputs[0])
    t.links.new(col.outputs[0],s.inputs['Base Color'])
    relief=t.nodes.new('ShaderNodeBump')
    relief.location=(-410,115)
    relief.inputs['Distance'].default_value=.027
    relief.inputs['Strength'].default_value=.68
    t.links.new(a.outputs['Fac'],relief.inputs['Height'])
    t.links.new(relief.outputs['Normal'],s.inputs['Normal'])
    # Cadre de la haie avec saillies en redents devant le chemin de ronde.
    b=_Appareil()
    b.base(-57.9,47.35-.423*57.9,1,.423)
    rng=np.random.default_rng(135)
    def tailler(a,c,axe):
        premier=len(b.pts)
        steps=max(4,round((c-a)/.069))
        section=[(-.33,57.75),(-.384,58.38),(-.374,58.74),(-.328,58.84),
                 (-.24,58.886),(-.088,58.899),(.061,58.899),(.25,58.889),
                 (.324,58.846),(.37,58.762),(.385,58.4),(.346,57.75)]
        n=len(section)
        for j,u in enumerate(np.linspace(a,c,steps+1)):
            for v,z in section:
                h=z+rng.uniform(-.029,.029)
                v+=rng.uniform(-.025,.025)
                b.pts.append(b.p(u,axe+v,h))
            if not j:continue
            for k in range(n):
                i=premier+(j-1)*n
                x,y=i+k,i+(k+1)%n
                b.faces.append((x,x+n,y+n,y))
                b.mat.append(0)
        b.faces.extend([tuple(range(premier,premier+n)),tuple(range(len(b.pts)-1,len(b.pts)-1-n,-1))])
        b.mat.extend([0,0])
    for j,(a,c)in enumerate(zip([0,4.32,8.63,12.95,17.27],[4.41,8.72,13.04,17.36,21.40])):
        tailler(a,c,-1.695-.31*(j%2))
    x,y,_=b.p(21.02,-1.55,0)
    b.base(x,y,.423,-1)
    tailler(.035,3.58,0.)
    return b.sceller(o,HAIE,[m])


def appliquer():
    d=bpy.context.scene.objects
    p=d[PIGNON]
    if p.get(MARQUE):
        return {'état':'déjà appliqué'}
    resultat={n:_masquer(d[n]) for n in (MERVEILLE,TRIBUNES)}
    resultat['faces_pierre']=_soutenir(p)
    resultat['faces_buis']=_buis(p)
    p[MARQUE]=True
    bpy.context.view_layer.update()
    return resultat
