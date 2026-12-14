"""Éclairage des baies et pièce extérieure des doubles lancettes du rond-point."""
import bmesh
import bpy
from mathutils import Vector

CADRES = 'Chevet • cadres des verrières et des chapelles'
MUR = 'Chevet • granite appareillé des baies'
NOM = 'Rond-point • meneaux et remplages extérieurs'
MARQUE = 'msm_lumiere_chevet'
# Atténuation RGB en fonction du cosinus d'incidence, soleil lié à 31,5.
K = (12.3, 8.15, 4.49)


def compenser(m, direction, volumes, remplage=False):
    """Un trajet caméra extérieur conserve le relief et le grain du granite."""
    a = m.node_tree
    out = next(n for n in a.nodes if n.type=='OUTPUT_MATERIAL' and n.is_active_output)
    sortie = out.inputs['Surface']
    bs = sortie.links[0].from_node
    x,y = out.location
    def ajout(typ,nom,dx,dy):
        n = a.nodes.new('ShaderNode'+typ)
        n.label = nom
        n.location = x+dx, y+dy
        return n

    # Le groupe de l'église délimite les volumes intérieurs, même en vol
    # rapproché. Garder les chemins d'éclairage actuels sur le parement.
    zone = ajout('Group','Volumes de référence de l’église',-380,340)
    zone.node_tree = volumes
    traj = ajout('LightPath','Caméra',-365,670)
    direct = ajout('Math','Vue extérieure directe',-120,540)
    direct.operation = 'MULTIPLY'
    a.links.new(zone.outputs['Extérieur'],direct.inputs[0])
    a.links.new(traj.outputs['Is Camera Ray'],direct.inputs[1])

    geo = ajout('NewGeometry','Normale de la maçonnerie',-220,-570)
    dot = ajout('VectorMath','Incidence du soleil lié',0,-570)
    dot.operation = 'DOT_PRODUCT'
    a.links.new(geo.outputs['True Normal'],dot.inputs[0])
    dot.inputs[1].default_value = direction
    face = ajout('Math','Cosinus positif',218,-570)
    face.operation = 'MAXIMUM'
    face.inputs[1].default_value = 0.
    a.links.new(dot.outputs['Value'],face.inputs[0])
    # Rapport entre énergie ambiante et énergie reçue. À incidence rasante,
    # le facteur tend vers 1. Les faces déjà dans l'ombre gardent leur teinte.
    gain = ajout('VectorMath','1 + incidence × excès de soleil',426,-570)
    gain.operation = 'MULTIPLY_ADD'
    gain.inputs[1].default_value = K
    gain.inputs[2].default_value = (1.,1.,1.)
    a.links.new(face.outputs[0],gain.inputs[0])
    albedo = ajout('VectorMath','Granite éclairé côté baie',670,-595)
    albedo.operation = 'DIVIDE'
    a.links.new(bs.inputs['Base Color'].links[0].from_socket,albedo.inputs[0])
    a.links.new(gain.outputs[0],albedo.inputs[1])
    diffuse = ajout('BsdfDiffuse','Parement sous le soleil lié',882,-378)
    a.links.new(albedo.outputs[0],diffuse.inputs['Color'])
    a.links.new(bs.inputs['Normal'].links[0].from_socket,diffuse.inputs['Normal'])
    # Suppression progressive du lobe spéculaire du projecteur intérieur.
    mix = ajout('MixShader','Pénombre',1110,-270)
    seuil = ajout('Math','Incidence rasante',680,-160)
    seuil.operation = 'MULTIPLY'
    seuil.inputs[1].default_value = 8.
    seuil.use_clamp = True
    a.links.new(face.outputs[0],seuil.inputs[0])
    a.links.new(seuil.outputs[0],mix.inputs[0])
    a.links.new(bs.outputs[0],mix.inputs[1])
    a.links.new(diffuse.outputs[0],mix.inputs[2])
    ray = ajout('MixShader','Traitement extérieur',1340,0)
    a.links.new(direct.outputs[0],ray.inputs[0])
    initial = ajout('BsdfTransparent','Doublure invisible depuis la nef',935,190) if remplage else bs
    a.links.new(initial.outputs[0],ray.inputs[1])
    a.links.new(mix.outputs[0],ray.inputs[2])
    out.location.x += 1600
    a.links.new(ray.outputs[0],sortie)


def doubler(ob, sommets, faces):
    """Relever les profils d'origine entre le vitrage et le nu intérieur."""
    m = ob.data
    k = m.materials.find(MUR)
    pierre = m.materials.find('Granit blond • piles du chœur • revers')
    fer = m.materials.find('Plombs et barlotières des vitraux')
    vitre = m.materials.find('Verre en losange • reflets ambrés et bleutés')
    tympan = next(f for f in m.polygons if f.material_index==k and f.loop_total==51)
    n = tympan.normal
    # Épaisseur de 56,2 cm dans choeur.window. Les profils en saillie côté
    # nef suivent le dernier plomb. Les moellons suivants sont derrière le nu.
    base = tympan.center.dot(n)-.562
    debut = max(f.index for f in m.polygons if f.material_index in (fer,vitre))+1
    profil = []
    for f in m.polygons[debut:]:
        if f.material_index!=pierre or f.center.dot(n)-base<-.009:
            break
        profil.append(f)
    if len(profil)!=1604:
        raise ValueError('Profil des lancettes non reconnu dans '+ob.name)
    ids = {}
    for f in profil:
        for i in f.vertices:
            if i not in ids:
                p = m.vertices[i].co
                d = p.dot(n)-base
                if not -.005<d<.221:
                    raise ValueError('Décalage du plan des verrières')
                # Retourner la moulure pour retrouver son arrondi à l'extérieur.
                # Le dos reste au-delà de 32 cm. Le verre est à 22,4 cm.
                ids[i] = len(sommets)
                sommets.append(ob.matrix_world @ (p+n*(.537-2*d)))
        faces.append([ids[i] for i in reversed(f.vertices[:])])


def appliquer():
    sc = bpy.context.scene
    frames = sc.objects[CADRES]
    if frames.get(MARQUE):
        return {}
    baies = [sc.objects[f'Élévation {i:02} • grande arcade, triforium et verrière']
             for i in range(2,9)]
    origine = baies[0].data.materials['Granit blond • piles du chœur • revers']
    refs = {n.label:n for n in origine.node_tree.nodes}
    direction = refs['Incidence du soleil lié'].inputs[1].default_value[:]
    volumes = refs['Volumes de référence de l’église'].node_tree
    sommets,faces = [],[]
    for ob in baies:
        doubler(ob,sommets,faces)
    me = bpy.data.meshes.new(NOM)
    me.from_pydata(sommets,[],faces)
    if me.validate():
        raise ValueError('Remplage extérieur invalide')
    b = bmesh.new()
    b.from_mesh(me)
    bmesh.ops.recalc_face_normals(b,faces=list(b.faces))
    b.to_mesh(me)
    b.free()
    me.update()
    mat = frames.data.materials[1].copy()
    mat.name = 'Chevet • granite des meneaux extérieurs'
    compenser(mat,direction,volumes,True)
    me.materials.append(mat)
    obj = bpy.data.objects.new(NOM,me)
    frames.users_collection[0].objects.link(obj)
    obj.visible_shadow = False
    obj.visible_diffuse = False
    obj.visible_glossy = False
    obj.visible_transmission = False
    obj.visible_volume_scatter = False

    # Un seul matériau dédié aux 47 ouvertures. En revanche les trois
    # matériaux des encadrements sont partagés avec les arcs et le transept.
    compenser(bpy.data.materials[MUR],direction,volumes)
    for i,m in enumerate(list(frames.data.materials)):
        copie = m.copy()
        copie.name = ('Chevet • appuis patinés','Chevet • moulures blondes','Chevet • claveaux gris')[i]
        compenser(copie,direction,volumes)
        frames.data.materials[i] = copie
    frames[MARQUE] = True
    return dict(objet=NOM,baies_jumelees=len(baies),faces=len(me.polygons),
                sommets=len(me.vertices),direction=direction,attenuation=K)
