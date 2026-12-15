"""Granite du portail du Grand Degré. Retouches des matériaux sur deux objets."""
import bpy

SUPPORT = 'Portail sud de l’abbatiale • trumeau et archivoltes'
RELIEF = 'Voussures • portail du Grand Degré'
SIGNATURE = 'accord_portail_sud'
AXE = 36.182427861 - 32.4375


def retouche(source, nom, type_pierre):
    m = source.copy()
    m.name = 'Grand Degré • '+nom
    m[SIGNATURE] = True
    arbre = m.node_tree
    bs = next(n for n in arbre.nodes if n.type=='BSDF_PRINCIPLED')
    pos = next(n for n in arbre.nodes if n.type=='TEX_COORD').outputs['Object']
    couleur = bs.inputs['Base Color']
    ancien = couleur.links[0].from_socket

    def node(code, titre, x, y, valeurs=()):
        n = arbre.nodes.new('ShaderNode'+code)
        n.label = titre
        n.location = bs.location.x+x*235, bs.location.y+510+y*295
        for i,v in enumerate(valeurs):
            if isinstance(v,bpy.types.NodeSocket):
                arbre.links.new(v,n.inputs[i])
            else:
                n.inputs[i].default_value = v
        return n

    def plage(titre, x, y, *args):
        n = node('MapRange',titre,x,y,args)
        n.clamp = True
        return n.outputs[0]

    def operation(code, titre, x, y, *args):
        n = node('Math',titre,x,y,args)
        n.operation = code
        return n.outputs[0]

    def mel(titre, x, y, fac, a, b, mode='MIX'):
        n = node('MixRGB',titre,x,y,(fac,a,b))
        n.blend_type = mode
        return n.outputs[0]

    def bruit(titre, x, y, echelle, detail):
        n = node('TexNoise',titre,x,y,(pos,))
        n.inputs['Scale'].default_value = echelle
        n.inputs['Detail'].default_value = detail
        n.inputs['Roughness'].default_value = .57
        return n.outputs['Fac']

    # Correspondance métrique exacte entre les deux maillages. Le support
    # contient aussi les contreforts voisins et le garde-corps. Les exclure.
    x,y,z = node('SeparateXYZ','Coordonnées communes',-11,3,(pos,)).outputs
    dx = operation('SUBTRACT','Axe du trumeau',-10,4,x,AXE)
    u = operation('ABSOLUTE','Deux côtés du portail',-9,4,dx)
    cote = plage('Fin aux retours',-8,4,u,2.37,2.485,1.,0.)
    devant = plage('Garder le revers',-8,3,y,-9.16,-9.015,1.,0.)
    sous = plage('Sous la balustrade',-8,2,z,88.79,88.93,1.,0.)
    facade = operation('MULTIPLY','Tableaux',-7,3,cote,devant)
    masque = operation('MULTIPLY','Portail seul',-6,3,facade,sous)

    if type_pierre=='chaux':
        # Fond clair au creux des assises. L'occlusion réelle des joints subsiste.
        clair = mel('Chaux grasse',-3,2,.46,ancien,(.65,.568,.462,1))
        arbre.links.new(mel('Joints du portail',-1,2,masque,ancien,clair),couleur)
        return m

    # Le piquetage en trois dimensions laissait de grandes faces presque lisses.
    # Placer les éclats sur le plan du tympan et garder les chants en retrait.
    if type_pierre=='tympan':
        cellules = next(n for n in arbre.nodes if n.type=='TEX_VORONOI')
        cellules.voronoi_dimensions = '2D'
        cellules.inputs['Scale'].default_value = 9.55
        plan = node('CombineXYZ','Plan des assises',-9,5,(x,z,0.))
        arbre.links.new(plan.outputs[0],cellules.inputs['Vector'])
        impact = next(l.to_node for l in cellules.outputs['Distance'].links if l.to_node.type=='MAP_RANGE')
        impact.inputs[1].default_value = .074
        impact.inputs[2].default_value = .196
        impact.inputs[3].default_value = .86

    # Fond chaud des grains de feldspath, inclusions sombres et éclats de quartz.
    # Les nuances du bloc et la patine d'origine restent à la base du calcul.
    chaud = mel('Granite blond',-8,.55,.39,ancien,(1.235,1.093,.964,1.),'MULTIPLY')
    marbrure = bruit('Plages du granite',-10,.5,4.9,3.7)
    variation = plage('Nuance locale',-8,-.6,marbrure,.30,.70,.885,1.126)
    fond = mel('Veines',-7,.6,1.,chaud,variation,'MULTIPLY')
    grain = bruit('Grain du granite',-10,-1.6,31.2,2.4)
    taches = plage('Inclusions',-7,-1.5,grain,.257,.433,.4,0.)
    quartz = plage('Quartz',-6,-.6,grain,.595,.75,0.,.26 if type_pierre!='tympan' else .14)
    gris = mel('Mica',-5,-.6,taches,fond,(.036,.029,.025,1.))
    roche = mel('Éclats clairs',-4,.6,quartz,gris,(.75,.686,.576,1.))

    # Liseré humide irrégulier au bas des fûts et des petites arcatures.
    humidite = operation('MULTIPLY','Variation au pied',-6,1.65,marbrure,.65)
    niveau = operation('SUBTRACT','Pied des fûts',-5,1.65,z,humidite)
    bas = plage('Capillarité',-4,1.85,niveau,79.94,80.91,.33,0.)
    pierre = mel('Patine basse',-3,1.85,bas,roche,(.38,.30,.212,1.),'MULTIPLY')
    arbre.links.new(mel('Raccord',-1,1.85,masque,ancien,pierre),couleur)

    # Normal perturbée localement, sans déplacement des sommets.
    normale = bs.inputs['Normal']
    ancien_n = normale.links[0].from_socket
    force = operation('MULTIPLY','Relief limité au portail',-3,-.6,masque,.36)
    relief = node('Bump','Grain de taille',-1,-.6)
    relief.inputs['Distance'].default_value = .003
    arbre.links.new(force,relief.inputs['Strength'])
    arbre.links.new(grain,relief.inputs['Height'])
    arbre.links.new(ancien_n,relief.inputs['Normal'])
    arbre.links.new(relief.outputs['Normal'],normale)
    return m


def appliquer():
    objets = bpy.context.scene.objects
    support,relief = objets[SUPPORT],objets[RELIEF]
    if relief.material_slots[0].material.get(SIGNATURE):
        return {}
    if any(abs(a-b)>1.e-5 for ligne,autre in zip(support.matrix_world,relief.matrix_world)
           for a,b in zip(ligne,autre)):
        raise ValueError('Les deux repères du portail ne coïncident plus')
    recettes = [('pierre de taille','pierre'),('granite piqué','tympan'),
                ('joint de chaux','chaux'),('granite patiné','patine')]
    teintes = [retouche(relief.material_slots[i].material,*recette)
               for i,recette in enumerate(recettes)]
    for objet,ids in ((support,(0,3)),(relief,(0,1,2,3))):
        for i in ids:
            slot = objet.material_slots[i]
            slot.link = 'OBJECT'
            slot.material = teintes[i]
    return dict(objets=[support.name,relief.name],materiaux=[m.name for m in teintes],
                emplacements=6)
