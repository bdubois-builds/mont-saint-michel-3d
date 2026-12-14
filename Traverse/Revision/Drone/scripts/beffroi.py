"""Triplets de la croisée, vus depuis les toits de la Merveille. Repère du relevé B03."""
import math, random
import bmesh, bpy
from mathutils import Vector
import numpy as np

C=Vector((.29,.46,0.))
U=Vector((math.cos(.256),math.sin(.256),0.))
Z=Vector((0,0,1))
V=Z.cross(U)
COTES=[('Sud',-V,6.14,5.235,3.06),('Nord',V,6.14,5.235,3.06),('Ouest',-U,5.235,6.14,2.66),('Est',U,5.235,6.14,2.66)]
MARQUE='msm_abat_son'
ORIG='Croisée • granite gris brun et lichens'
NOM='Croisée • embrasures, plancher et abat-son'

def masquer(o):
    """Masque indépendant des attributs du premier relevé, conservé en amont."""
    m=o.data
    if o.name=='Flèche et clocher':
        co=np.empty((len(m.polygons),3),'f')
        m.polygons.foreach_get('center',co.ravel())
        choix=(co[:,2]>105.86)&(co[:,2]<112.88)
        assert 10<choix.sum()<90000
    else:
        mi=np.empty(len(m.polygons),'i')
        m.polygons.foreach_get('material_index',mi)
        choix=mi==m.materials.find('Croisée • profondeur des baies')
        assert 150<choix.sum()<600
    sel=m.attributes.new(MARQUE,'BOOLEAN','FACE')
    sel.data.foreach_set('value',choix)
    m.update()
    nom='Croisée • ouverture des triplets'
    g=bpy.data.node_groups.get(nom)
    if not g:
        g=bpy.data.node_groups.new(nom,'GeometryNodeTree')
        for io in ['INPUT','OUTPUT']:
            g.interface.new_socket(name='Géométrie',in_out=io,socket_type='NodeSocketGeometry')
        entree=g.nodes.new('NodeGroupInput'); entree.location=(-436,140)
        masque=g.nodes.new('GeometryNodeInputNamedAttribute'); masque.data_type='BOOLEAN'
        masque.inputs['Name'].default_value=MARQUE; masque.location=(-436,-60)
        retrait=g.nodes.new('GeometryNodeDeleteGeometry'); retrait.domain='FACE';retrait.location=(-136,140)
        sortie=g.nodes.new('NodeGroupOutput');sortie.location=(95,140)
        g.links.new(entree.outputs[0],retrait.inputs['Geometry'])
        g.links.new(masque.outputs['Attribute'],retrait.inputs['Selection'])
        g.links.new(retrait.outputs[0],sortie.inputs[0])
    o.modifiers.new(nom,'NODES').node_group=g
    return int(choix.sum())

def patine(couronne):
    m=bpy.data.materials[ORIG].copy()
    m.name='Croisée • granite et lichen gris' if couronne else 'Chevet • oxydes et lichen doré'
    t=m.node_tree
    p={k.label:k for k in t.nodes}
    p['Colonies de lichens'].inputs['Scale'].default_value=6.25 if couronne else 5.9
    clair=p['Lichen clair'].inputs
    clair['From Min'].default_value=.586
    clair['From Max'].default_value=.62
    clair['To Max'].default_value=.72
    p['Éclaircies'].inputs[2].default_value=(.52,.538,.473,1.)
    # Les glacis inclinés et les dessus de bandeaux sont les plus colonisés.
    ocre=p['Lichen ocre']; gras=ocre.inputs
    gras['From Min'].default_value=.40 if couronne else .425
    gras['From Max'].default_value=.36 if couronne else .37
    gras['To Max'].default_value=.58 if couronne else .81
    if not couronne:
        poids=t.nodes.new('ShaderNodeMath');poids.operation='MULTIPLY_ADD'
        poids.label='Lichen sur les glacis';poids.location=ocre.location+Vector((-260,-235))
        t.links.new(t.nodes['Math.005'].outputs[0],poids.inputs[0]);poids.inputs[1].default_value=-.097
        t.links.new(gras[0].links[0].from_socket,poids.inputs[2]);t.links.new(poids.outputs[0],gras[0])
        p['Ocres'].inputs[2].default_value=(.459,.238,.022,1.)
    p['Humidité du parement'].inputs[0].default_value=.72
    return m

class Ossature:
    def __init__(self):
        self.verts=[]; self.faces=[];self.mi=[]

    def bloc(self,p,q,mat=0):
        k=len(self.verts)
        self.verts.extend(p+q)
        faces=[(0,1,2,3),(7,6,5,4)]+[(i,i+4,(i+1)%4+4,(i+1)%4) for i in range(4)]
        self.faces.extend(tuple(k+j for j in f) for f in faces)
        self.mi.extend([mat]*6)

    def construire(self):
        def cadre(a,b,t,u,d,e,mat=0):
            forme=[(a,t),(b,t),(b,u),(a,u)]
            self.bloc(*[[O+X*x+Z*z-W*r for x,z in forme]for r in (d,e)],mat)
        for nom,W,L,H,pas in COTES:
            O=C+W*H
            X=Z.cross(W)
            r=pas*.22
            x0=-L+.4
            for x in (-pas,0,pas):
                # Le parement d'origine se termine à 97 cm dans les piédroits.
                cadre(x0,x-r,106.155,112.97,.939,1.409)
                x0=x+r
                def arc(theta):
                    return x+r*math.cos(theta),111.06+r*math.sin(theta)
                for i in range(24):
                    a,b=[arc(k*math.pi/24)for k in (i+1,i)]
                    p=[a,b,(b[0],112.97),(a[0],112.97)]
                    self.bloc(*[[O+X*h+Z*z-W*d for h,z in p]for d in (.889,1.412)])
                # Lames inclinées, avec un jour jusqu'au plein cintre.
                for j in range(8):
                    z=106.175+j*.265
                    section=[(.808,z),(.808,z+.065),(1.15,z+.29),(1.15,z+.225)]
                    self.bloc(*[[O+X*h+Z*u-W*d for d,u in section]for h in (x-r-.023,x+r+.023)],1)
                cadre(x-r-.034,x+r+.034,108.301,108.386,.758,1.236,1)
            cadre(x0,L-.4,106.155,112.97,.94,1.405)
            # Cours supérieures et sous-face de la toiture.
            cadre(-L+.4,L-.4,112.947,114.53,.595,1.412)
        W=V; X=U; O=C
        cadre(-4.974,4.974,105.85,106.147,-3.987,3.987,1)
        cadre(-5.236,5.236,112.57,112.91,-4.141,4.141,1)
        for y in (-1.55,1.55):
            cadre(-4.908,4.908,112.13,112.59,y-.16,y+.16,1)
            for x in (-3.82,3.82):
                cadre(x-.153,x+.153,106.11,112.15,y-.158,y+.158,1)
        return self

    def creer(self,col,mats,nom=NOM):
        m=bpy.data.meshes.new(nom)
        m.from_pydata(self.verts,[],self.faces)
        for mat in mats:m.materials.append(mat)
        m.polygons.foreach_set('material_index',np.array(self.mi,'i'))
        bm=bmesh.new();bm.from_mesh(m)
        bmesh.ops.recalc_face_normals(bm,faces=list(bm.faces))
        assert all(e.is_manifold for e in bm.edges)
        bm.to_mesh(m);bm.free();m.update()
        uv=m.uv_layers.new(name='Appareil et fil du chêne')
        hasard=random.Random(221)
        for p in m.polygons:
            a,b=sorted(range(3),key=lambda i:abs(p.normal[i]))[:2]
            a,b=sorted([a,b])
            w,h=mats[p.material_index].get('msm_motif_metres',[1.,1.])
            x,y=hasard.random(),hasard.random()
            for k in p.loop_indices:
                v=m.vertices[m.loops[k].vertex_index].co
                uv.data[k].uv=(v[a]/w+x,v[b]/h+y)
        m['msm_uv_normalises']=True
        assert not m.validate()
        col.objects.link(bpy.data.objects.new(nom,m))
        return len(m.polygons)

def sonder():
    """Au-dessus des lames, une sonde traverse les deux façades, sans tester les toitures voisines."""
    deps=bpy.context.evaluated_depsgraph_get()
    cibles=[bpy.data.objects['Tour de la croisée • '+t[0]].evaluated_get(deps) for t in COTES]
    cibles+=[bpy.data.objects[t].evaluated_get(deps) for t in (NOM,'Flèche et clocher')]
    ok=total=0
    for _,axe,L,H,pas in COTES[::2]:
        for x in (-pas,0,pas):
            for u in (-.31,0,.31):
                for z in [108.62,109.61,110.79,111.38]:
                    q=C+axe*(H+.6)+Z*z+Z.cross(axe)*(x+u)
                    total+=1
                    if not any(o.ray_cast(q,-axe,distance=2*H+1.2)[0]for o in cibles):
                        ok+=1
    assert total==ok,(ok,total)
    return [ok,total]

def appliquer():
    if bpy.context.scene.get(MARQUE):return {}
    clochers=['Tour de la croisée • '+u[0] for u in COTES]
    faces={n:masquer(bpy.data.objects[n])for n in clochers+['Flèche et clocher']}
    gris,ocre=patine(True),patine(False)
    modifies=[]
    for o in bpy.context.scene.objects:
        if o.type!='MESH':continue
        if not (o.name in clochers or o.name.startswith(('Arcs-boutants •','Chevet •','Clair-étage •','Pinacles •'))):continue
        i=o.data.materials.find(ORIG)
        if i>=0:
            o.data.materials[i]=gris if o.name in clochers else ocre
            modifies.append(o.name)
    nb=Ossature().construire().creer(bpy.data.objects[clochers[0]].users_collection[0],[gris,bpy.data.materials['Village  •  Bois ancien']])
    bpy.context.view_layer.update()
    res=sonder()
    bpy.context.scene[MARQUE]=True
    return {'retraits':faces,'surfaces':nb,'tests_traversee':res,'pierres':modifies}
