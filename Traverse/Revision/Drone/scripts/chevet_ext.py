"""Parement et moulures extérieurs sur les ouvertures existantes du chœur."""
from math import ceil
import bpy
from mathutils import Vector
from transept import Remplage, C, S

NOM = 'Chevet • cadres des verrières et des chapelles'
Z = Vector((0.,0.,1.))


def appareil(granit):
    """Joints et variation de teinte par pierre, coordonnées UV en mètres."""
    m = granit.copy()
    m.name = 'Chevet • granite appareillé des baies'
    nt = m.node_tree
    def add(t, label, x, y):
        n = nt.nodes.new('ShaderNode'+t)
        n.label = label
        n.location = x,y
        return n

    bs = next(n for n in nt.nodes if n.type=='BSDF_PRINCIPLED')
    col, normal = bs.inputs['Base Color'], bs.inputs['Normal']
    x,y = bs.location
    # Reprendre couleur, rugosité et normales de la croisée dans leur repère.
    iduv = next(n for n in nt.nodes if n.name=='MSM_UV')
    tex = add('TexBrick','Assises de 32 cm',x-780,y-670)
    nt.links.new(iduv.outputs[0],tex.inputs['Vector'])
    tex.offset = .5
    tex.offset_frequency = 2
    for k,v in {'Color1':(.69,.65,.63,1.), 'Color2':(1.48,1.43,1.33,1.),
                'Mortar':(.27,.249,.223,1.),'Scale':1.,'Mortar Size':.008,
                'Mortar Smooth':.74,'Brick Width':.672,'Row Height':.32}.items():
        tex.inputs[k].default_value = v
    teinte = add('MixRGB','Pierres de taille et mortier',x-300,y-665)
    teinte.blend_type = 'MULTIPLY'
    teinte.inputs[0].default_value = 1.
    nt.links.new(col.links[0].from_socket,teinte.inputs[1])
    nt.links.new(tex.outputs['Color'],teinte.inputs[2])
    nt.links.new(teinte.outputs[0],col)
    j = add('Bump','Joint en retrait',x-300,y-885)
    j.invert = True
    j.inputs['Strength'].default_value = .52
    j.inputs['Distance'].default_value = .007
    nt.links.new(normal.links[0].from_socket,j.inputs['Normal'])
    nt.links.new(tex.outputs['Fac'],j.inputs['Height'])
    nt.links.new(j.outputs[0],normal)
    return m


def projeter(m, faces):
    # Les modèles intérieurs du maître n'ont pas d'UV. Ne pas toucher aux
    # matériaux intérieurs ou aux coordonnées préexistantes des vitrages.
    layer = m.uv_layers.active or m.uv_layers.new(name='Taille en mètres')
    for f in faces:
        u = f.normal.cross(Z)
        u = u.normalized() if u.length>.001 else Vector((C,S,0))
        v = u.cross(f.normal)
        for i in f.loop_indices:
            co = m.vertices[m.loops[i].vertex_index].co
            layer.data[i].uv = (co.dot(u),co.dot(v))


def encadrer(g, m, face, seuil):
    # Dans le maître les élévations ont le même repère local que la nef,
    # avec une cote d'origine 80,08 m. Relever chacun des intrados en place.
    nu = face.normal.copy()
    axe = nu.cross(Z).normalized()
    centre = face.center.copy()
    centre.z = 0.
    def point(x, d, z):
        p = centre+x*axe+d*nu
        return p.x,p.y,80.08+z

    pts = [m.vertices[k].co for k in face.vertices]
    haut = max(v.z for v in pts)
    ligne = sorted(((v-centre).dot(axe),v.z) for v in pts if v.z<haut-.001)
    gauche,droite = ligne[0][0],ligne[-1][0]
    bas = min(m.vertices[k].co.z for k in seuil.vertices)
    if not (len(ligne)==len(pts)-2 and bas < ligne[0][1]):
        raise ValueError('Intrados non reconnu dans '+m.name)
    # La pierre encadre le vitrage sans réduire le clair de baie. Le bandeau
    # suit les petits arcs en anse de panier comme les grandes ogives.
    sections = []
    largeur = .168 if droite-gauche>1.48 else .136
    prof = [(.029,-.055),(largeur,-.055),(largeur,.047),(largeur-.019,.072),
            (.088,.072),(.071,.047),(.056,.05),(.029,.013)]
    hauteur = ligne[0][1]-bas-.01
    segments = max(2,ceil(hauteur/.387))
    niveaux = [bas+.01+i*hauteur/segments for i in range(segments)]
    ligne = [(gauche,h) for h in niveaux]+ligne+[(droite,h) for h in reversed(niveaux)]
    vec = [Vector(p) for p in ligne]
    dirs = [(q-p).normalized() for p,q in zip(vec,vec[1:])]
    for i,p in enumerate(vec):
        a,b = dirs[max(0,i-1)],dirs[min(i,len(dirs)-1)]
        n = (a+b)/(1+a.dot(b))
        sections.append([point(p.x-r*n.y,d,p.y+r*n.x) for r,d in prof])

    # Un claveau pour quatre segments de courbe, puis les pierres des jambages.
    # Recul de trois millimètres de chaque côté du lit de pose.
    def joint(i,j):
        t = .003/(vec[i]-vec[j]).length
        return [Vector(a).lerp(Vector(b),t) for a,b in zip(sections[i],sections[j])]

    fin = len(sections)-1
    pas = 4
    joints = list(range(segments))+list(range(segments,fin-segments,pas))+list(range(fin-segments,fin+1))
    for i,k in zip(joints,joints[1:]):
        g.bloc([joint(i,i+1)]+sections[i+1:k]+[joint(k,k-1)],g.taille())
    glacis = [(-.060,-.155),(.106,-.155),(.119,-.089),(.109,-.062),(-.060,-.028)]
    g.bloc([[point(x,d,bas+z) for d,z in glacis]
            for x in (gauche-largeur-.026,droite+largeur+.026)],0)


def reprendre(ob, granit, g):
    m = ob.data
    groupes = []
    # Un tympan de choeur.py comprend les deux angles d'arase et
    # respectivement 33 ou 49 points. L'envers suit le nu extérieur.
    for f in m.polygons:
        n = f.loop_total
        if n not in (35,51) or f.material_index!=4:
            continue
        autre = m.polygons[f.index+1]
        if autre.loop_total!=n or f.normal.dot(autre.normal)>-.999:
            continue
        if abs(f.normal.z)>.001:
            raise ValueError('Tympan incliné inattendu sur '+ob.name)
        # Trois volumes à six faces précèdent les voussoirs, dans l'ordre
        # de construction du maître (allège, jambage gauche, jambage droit).
        depart = f.index-n-18
        cadre = m.polygons[depart:f.index+1]
        if any(p.material_index!=4 for p in cadre):
            raise ValueError('Ordre des pierres modifié dans '+ob.name)
        encadrer(g,m,f,m.polygons[depart+6])
        groupes.append([p for p in cadre if p.normal.dot(f.normal)>-.55])
    if not groupes:
        raise ValueError('Aucun tympan sur '+ob.name)
    faces = [f for groupe in groupes for f in groupe]
    projeter(m,faces)
    idx = len(m.materials)
    m.materials.append(granit)
    for f in faces:
        f.material_index = idx
    m.update()
    return len(groupes),len(faces)


def appliquer():
    sc = bpy.context.scene
    if sc.objects.get(NOM):
        return {}
    trav = [f'Élévation {i:02} • grande arcade, triforium et verrière' for i in range(11)]
    trav += [f'Travée {i:02} • '+('chapelle axiale' if i==5 else 'chapelles du déambulatoire')
             for i in range(1,10)]
    granit = bpy.data.materials['Croisée • granite gris brun et lichens']
    teinte = appareil(granit)
    g = Remplage()
    bilan = {n:reprendre(sc.objects[n],teinte,g) for n in trav}
    me = bpy.data.meshes.new(NOM)
    me.from_pydata(g.verts,[],g.faces)
    for mat in (granit,bpy.data.materials['Tailloirs et claveaux • granite blond'],
                bpy.data.materials['Moellons du transept • croûtes et lichens']):
        me.materials.append(mat)
    me.polygons.foreach_set('material_index',g.indices)
    if me.validate():
        raise ValueError('Cadres du chevet invalides')
    me.update()
    projeter(me,me.polygons)
    me.update()
    obj = bpy.data.objects.new(NOM,me)
    sc.objects[trav[0]].users_collection[0].objects.link(obj)
    return dict(objet=NOM,baies=sum(v[0] for v in bilan.values()),
                faces_parement=sum(v[1] for v in bilan.values()),
                pierres=g.pierres,faces=len(me.polygons),sommets=len(me.vertices),detail=bilan)
