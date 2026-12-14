"""Saint-Pierre, parvis et aile de service de Traverse-150-lancette."""
import bmesh
import bpy
from mathutils import Vector

NEF = "Saint-Pierre • Nef, bas-côtés et portail"
MURETS = "Murets, terrasses et garde-corps"
NOM = "Saint-Pierre • Parvis et fenêtres jumelles"
# Repère repris de Historique/Marche/facades/eglise.py.
O = Vector((95.112, -4.635, 0))
X = Vector((.99371, -.112, 0))
Y = Vector((.112, .99371, 0))
Z = Vector((0, 0, 1))
FAITE = -1.16


def local(p):
    v = p - O
    return Vector((v.dot(X) / X.length_squared, v.dot(Y) / Y.length_squared, v.z))


def monde(p):
    return O + X*p[0] + Y*p[1] + Z*p[2]


def reprendre_nef(nef):
    """Une croupe remplace le triangle vertical. Les deux rampants sont conservés."""
    bm = bmesh.new()
    bm.from_mesh(nef.data)
    bm.faces.ensure_lookup_table()
    cote = bm.faces[53]
    pan = bm.faces[71]
    # Vérification de la version du maillage avant toute édition.
    if len(bm.faces) != 4801 or any(abs(local(v.co).x-2.64)>.001
                                   for face in (cote, pan) for v in face.verts):
        bm.free()
        raise ValueError("Version inattendue du mur de Saint-Pierre")
    uv = bm.loops.layers.uv.active
    pente = bm.loops.layers.float["Haut de pente"]
    haut = max(pan.verts, key=lambda v: v.co.z)
    haut.co = monde((FAITE,15.92,29.34))
    pan.material_index = 0
    for face in (bm.faces[56], bm.faces[57]):
        for loop in face.loops:
            if loop.vert == haut:
                loop[uv].uv.x = FAITE / 3 * (1 if face.index == 56 else -1)
    for loop in pan.loops:
        p = local(loop.vert.co)
        loop[uv].uv = (p.y / 3, (p - Vector((2.64,p.y,26.50))).length / 2.7)
        loop[pente] = 1. if loop.vert == haut else 0.
    # Plier le faîtage de plomb au droit de la nouvelle tête.
    for v in {v for i in range(96,102) for v in bm.faces[i].verts}:
        p = local(v.co)
        if p.x > 2.63:
            v.co = monde((FAITE,p.y,p.z))
    # L'ancienne baie cintrée et les deux rampants en pierre sont indépendants.
    anciens = [bm.faces[i] for i in (*range(72,84),*range(112,497))]
    if not all(2.55 < local(v.co).x < 2.85 for f in anciens for v in f.verts):
        bm.free()
        raise ValueError("Contours des baies inattendus")
    coins = {tuple(round(c,3) for c in local(v.co)): v for v in cote.verts}
    bmesh.ops.delete(bm, geom=anciens+[cote], context="FACES")

    def face(points, mat=5):
        for p in points:
            if p not in coins:
                coins[p] = bm.verts.new(monde(p))
        f = bm.faces.new([coins[p] for p in points])
        f.material_index = mat
        # Conserver les coordonnées des joints en façade et le long des retours.
        for loop,(x,y,z) in zip(f.loops,points):
            v = x if len({p[2] for p in points}) == 1 else z
            u = x if len({p[1] for p in points})==1 else y
            loop[uv].uv = (u/2.3,v/2.3)

    # Réemployer les quatre arêtes du mur. Les tableaux et les fonds ferment
    # chaque embrasure derrière les pierres saillantes, sans faces superposées.
    a,b,c,d = [(2.64,y,z) for y,z in ((13.12,17),(17.92,17),(17.92,26.5),(13.12,26.5))]
    bas,haut = [[(2.64,y,z) for y in (15.984,16.636,16.814,17.466)]
                for z in (24.744,26.126)]
    face([a,b,*bas[::-1]])
    face([*haut,c,d])
    face([a,bas[0],haut[0],d])
    face([b,c,haut[3],bas[3]])
    face([bas[1],bas[2],haut[2],haut[1]])
    for i in (0,2):
        contour = [bas[i],bas[i+1],haut[i+1],haut[i]]
        fond = [(2.354,y,z) for x,y,z in contour]
        face(fond,6)
        for j in range(4):
            face([contour[j-1],contour[j],fond[j],fond[j-1]],7)
    bm.normal_update()
    bm.to_mesh(nef.data)
    bm.free()
    nef.data.update()


def assise(terrain):
    # Sous les dalles et sous le plancher de la chapelle, la pente brute du
    # relevé montait 70 cm au-dessus du parvis à gauche du socle.
    n = 0
    for v in terrain.data.vertices:
        if not (22.75 < v.co.z < 24 and 100 < v.co.x < 106):
            continue
        x,y,z = local(v.co)
        if 5.4 < x < 7.72 and 14.3 < y < 16.8:
            v.co.z = 22.75
            n += 1
    terrain.data.update()
    return n


def ardoises(obj):
    # Raccourcir aussi le couvre-joint supérieur, objet distinct de la nef.
    n = 0
    for v in obj.data.vertices:
        x,y,z = local(v.co)
        if -6.15<x<2.65 and 15.73<y<16.11 and 29.10<z<29.47:
            v.co = monde((-6.14+(x+6.14)*(FAITE+6.14)/8.78,y,z))
            n += 1
    obj.data.update()
    return n


class Pierres:
    def __init__(self):
        self.verts = []
        self.faces = []
        self.mats = []

    def bloc(self, mat, centre, a, b, c):
        k = len(self.verts)
        for i,j,h in ((-1,-1,-1),(1,-1,-1),(1,1,-1),(-1,1,-1),
                      (-1,-1,1),(1,-1,1),(1,1,1),(-1,1,1)):
            self.verts.append(Vector(centre) + .5*(i*a+j*b+h*c))
        for face in [(3,2,1,0),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)]:
            self.faces.append(tuple(i+k for i in face))
            self.mats.append(mat)

    def rect(self,mat,a,b,c,d,e,f):
        self.bloc(mat,((a+b)/2,(c+d)/2,(e+f)/2),Vector((b-a,0,0)),
                  Vector((0,d-c,0)),Vector((0,0,f-e)))

    def tige(self,mat,p,q,w):
        a = Vector(q)-Vector(p)
        b = a.cross(Z).normalized() * w
        self.bloc(mat,(Vector(p)+Vector(q))*.5,a,b,a.cross(b).normalized()*w)

    def toit(self):
        # Deux arêtiers et l'égout au-dessus du linteau.
        for y in (13.12,17.92):
            self.tige(9,(2.64,y,26.51),(FAITE,15.92,29.35),.091)
        self.rect(9,2.585,2.741,13.12,17.93,26.425,26.528)
        self.rect(7,2.611,2.685,15.47,17.90,26.339,26.426)

    def fenetres(self):
        # Tableaux en pierre, fond sombre et verre gris dans les feuillures.
        for y in (15.891,16.725,17.559):
            w = .105 if y == 16.725 else .109
            for k in range(4):
                z = 24.76+k*.3375
                self.rect(7,2.37,2.666,y-w,y+w,z,z+.3375)
        self.rect(7,2.358,2.69,15.74,17.71,24.653,24.76)
        self.rect(7,2.358,2.676,15.76,17.69,26.11,26.257)
        for y in (16.31,17.14):
            self.rect(8,2.381,2.399,y-.316,y+.316,24.747,26.123)
            # Losanges des plombs, coupés aux bords du vitrage.
            for sens in (-1,1):
                for i in range(-4,14):
                    z = 24.76+i*.136
                    u,v = sorted(((24.76-z)/(sens*1.32),(26.11-z)/(sens*1.32)))
                    a,b = max(-.31,u),min(.31,v)
                    if b-a>.005:
                        self.tige(4,(2.403,y+a,z+sens*1.32*a),
                                  (2.403,y+b,z+sens*1.32*b),.009)
            for d in (-.282,-.141,0,.141,.282):
                self.rect(4,2.514,2.536,y+d-.011,y+d+.011,24.753,26.117)
            for z in (24.835,25.935,26.07):
                self.rect(4,2.535,2.56,y-.325,y+.325,z-.014,z+.014)
                for d in (-.282,-.141,0,.141,.282):
                    self.rect(4,2.559,2.568,y+d-.018,y+d+.018,z-.018,z+.018)
        # Panneau d'affichage du parvis, sans inventer d'inscription.
        self.rect(9,2.638,2.69,15.97,17.47,23.59,24.49)
        self.rect(4,2.689,2.697,16.,17.44,23.62,24.46)
        for y0,y1,z0,z1 in ((16.052,16.34,23.98,24.36),(16.39,17.23,23.83,24.34)):
            self.rect(10,2.696,2.699,y0,y1,z0,z1)

    def marches(self):
        # Chaque ligne recouvre le nez de la marche antérieure. À gauche,
        # le nu des contremarches se prolonge sous le piédestal.
        for i in range(6):
            y = 17.688 - i*.245
            z = 22.994 + i*.161
            debut = y-.245 if i < 5 else 16.072
            coupe = 4.74 if i % 2 else 4.056
            self.rect(7,2.73+i*.0002,6.061-i*.0002,debut-.005,y-.001,22.35,z-.013)
            self.rect(7,2.728,coupe-.002,debut,y,z-.168,z)
            self.rect(7,coupe+.002,6.064,debut,y,z-.168,z)
        # Raccord de la nouvelle rive gauche au pavage de la rue.
        for i in range(4):
            x = 5.19+i*.417
            self.rect(7,x,x+.414,17.679,18.34,22.31,22.873-.009*i)
        # Palier entre la joue de la volée et le mur de la niche. Le bord
        # externe rejoint les pavés au niveau haut, avant le passage inférieur.
        for i in range(3):
            x = 6.065 + i*.553
            for j in range(4):
                y = 15.142+j*.634
                self.rect(7,x,x+.55,y,y+.631,21.93,22.849-i*.006+j*.001)
        self.rect(7,6.853,7.368,17.678,18.341,21.91,22.838)
        self.rect(7,2.642,3.83,17.681,18.31,22.37,22.893)
        # Remplir les interstices du dallage sans marches supplémentaires.
        self.rect(7,6.057,7.719,15.139,17.680,21.89,22.827)
        self.rect(7,7.718,8.150,15.142,16.115,21.46,22.825)
        self.rect(7,7.718,8.138,16.116,17.064,21.47,22.822)
        self.rect(7,5.196,7.361,17.676,18.338,21.88,22.829)

    def finir(self,nef):
        mesh = bpy.data.meshes.new(NOM)
        mesh.from_pydata([monde(v) for v in self.verts],[],self.faces)
        for mat in nef.data.materials:
            mesh.materials.append(mat)
        # Reflets atténués sur le verre de l'annexe. Ne pas modifier les
        # vitrages des autres édifices qui partagent le matériau de départ.
        verre = mesh.materials[8].copy()
        verre.name = "Saint-Pierre • verre gris des deux baies"
        n = next(n for n in verre.node_tree.nodes if n.type=="BSDF_PRINCIPLED")
        n.inputs["Metallic"].default_value = .055
        n.inputs["Roughness"].default_value = .33
        n.inputs["Specular IOR Level"].default_value = .245
        n.inputs["Base Color"].default_value = (.067,.078,.096,1.)
        mesh.materials[8] = verre
        feuille = bpy.data.materials.new("Saint-Pierre • papier du panneau")
        feuille.use_nodes = True
        n = next(n for n in feuille.node_tree.nodes if n.type=="BSDF_PRINCIPLED")
        n.inputs[0].default_value = (.28,.28,.26,1.)
        mesh.materials.append(feuille)
        uv = mesh.uv_layers.new()
        mesh.update()
        for f,mat in zip(mesh.polygons,self.mats):
            f.material_index = mat
            p = [self.verts[i] for i in f.vertices]
            a = (p[1]-p[0]).normalized()
            b = (p[3]-p[0]).normalized()
            # Maintenir le fil de la pierre horizontal dans les tableaux.
            if abs(a.z)>.98:
                a,b = b,-a
            for i,v in zip(f.loop_indices,p):
                uv.data[i].uv = (v.dot(a),v.dot(b))
        if mesh.validate():
            raise ValueError("Géométrie de Saint-Pierre invalide")
        obj = bpy.data.objects.new(NOM,mesh)
        nef.users_collection[0].objects.link(obj)
        chanfrein = obj.modifiers.new("Arêtes des pierres","BEVEL")
        poids = mesh.attributes.new("bevel_weight_edge","FLOAT","EDGE")
        for e in mesh.edges:
            # Réserver le chanfrein aux pierres et aux arêtiers.
            mat = self.mats[(e.vertices[0]//8)*6]
            poids.data[e.index].value = 1.0 if mat in (7,9) else 0.
        chanfrein.limit_method = "WEIGHT"
        chanfrein.width = .004
        chanfrein.segments = 2
        chanfrein.use_clamp_overlap = False
        return obj


def appliquer():
    if NOM in bpy.data.objects:
        return {"objet": NOM, "déjà_appliqué": True}
    nef = bpy.data.objects[NEF]
    murs = bpy.data.objects[MURETS]
    # Seul le muret court qui traversait la nouvelle rive de la volée.
    ids = {i for f in murs.data.polygons[32608:32618] for i in f.vertices}
    points = [local(murs.data.vertices[i].co) for i in ids]
    if len(ids)!=16 or not all(5.8<x<6.25 and 16.19<y<17.56 for x,y,z in points):
        raise ValueError("Muret du parvis non reconnu")
    reprendre_nef(nef)
    n = ardoises(bpy.data.objects["Couverture · "+NEF])
    sol = assise(bpy.data.objects["Versants et grève du Mont"])
    groupe = murs.vertex_groups.new(name="Saint-Pierre • dépose du retour")
    groupe.add(sorted(ids),1.,"REPLACE")
    masque = murs.modifiers.new(groupe.name,"MASK")
    masque.vertex_group = groupe.name
    masque.invert_vertex_group = True
    p = Pierres()
    p.toit()
    p.fenetres()
    p.marches()
    obj = p.finir(nef)
    return {"objet":obj.name, "baies":2, "marches":6, "sommets_faîtage":n,
            "largeur_m":3.336, "assise":sol, "faces":len(obj.data.polygons), "muret_masqué":len(ids)}
