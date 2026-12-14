"""Verrières du rond-point, du triforium et des chapelles rayonnantes.

Calage sur les plans et les losanges présents dans Traverse-Drone. Seule
la branche de visibilité directe des vitres est retouchée.
"""
import math

import bpy
import numpy as np


VERRE = 'Verre en losange • reflets ambrés et bleutés'
CADRE = 'Chevet • granite appareillé des baies'
TRAME = 'Choeur_Trame'
MARQUE = 'msm_verrieres_choeur_v1'
# Dimensions de Construction historique, choeur.window_glass et choeur.window.
LARGEUR, HAUTEUR = .153, .214
JOUR = 2.08


def _valeurs(blocs, clef, taille=1, typ='i4'):
    res = np.empty((len(blocs), taille), dtype=typ)
    blocs.foreach_get(clef, res.ravel())
    return res if taille>1 else res.ravel()


def _repere(ob):
    """Deux axes métriques par baie et un poids de coloration au bord du jour.

    L'attribut de coins n'altère ni le dépliage de la pierre, ni les couleurs
    par face, ni la topologie. Les diagonales se recoupent même sur les
    losanges coupés par les deux centres de l'ogive.
    """
    m = ob.data
    mi = _valeurs(m.polygons, 'material_index')
    taille = _valeurs(m.polygons, 'loop_total')
    verre = np.flatnonzero(mi==m.materials.find(VERRE))
    if not len(verre) or 'Nuance' not in m.attributes:
        raise ValueError('Losanges manquants sur '+ob.name)
    arches = np.flatnonzero((mi==m.materials.find(CADRE)) & np.isin(taille,(35,51)))
    if not len(arches):
        raise ValueError('Tympan sans repère sur '+ob.name)
    co = _valeurs(m.vertices,'co',3,'f4').astype(float)
    starts = _valeurs(m.polygons,'loop_start')
    index = _valeurs(m.loops,'vertex_index')
    coins = np.concatenate([np.arange(starts[i],starts[i]+taille[i]) for i in verre])
    p = co[index[coins]]
    trame = np.zeros((len(m.loops),3),dtype='f4')
    nb = np.zeros(len(coins),dtype='i2')
    mesures = []
    for i in arches:
        f = m.polygons[int(i)]
        n = np.asarray(f.normal)
        t = np.array([n[1],-n[0],0.])
        pf = co[list(f.vertices)]
        arc = taille[i]==35
        # Plaque vitrée à 16 cm du nu au triforium, 33,8 cm ailleurs.
        plan = pf[0]@n-(.16 if arc else .338)
        u = pf@t
        a = np.ptp(u)
        x0 = .5*(u.max()+u.min())
        choix = (abs(p@n-plan)<.0001)&(abs(p@t-x0)<a/2+.005)
        if not choix.any():
            raise ValueError('Vitrage décalé dans '+ob.name)
        nb[choix] += 1
        x, z = p[choix]@t-x0, p[choix,2]
        h = z-z.min()
        echelle = x/LARGEUR+h/HAUTEUR
        autre = x/LARGEUR-h/HAUTEUR
        # Tout sommet situé à l'intérieur du panneau appartient à l'une
        # des deux familles de plomb. Les sommets du gabarit en sont exclus.
        ecart = np.minimum(abs(echelle-np.rint(echelle)),abs(autre-np.rint(autre)))
        rectangle = (h>.0001)&(z<pf[:,2].min()-.0001)&(abs(x)<a*.5-.001)
        erreur = float(np.max(ecart[rectangle], initial=0))/math.hypot(1/LARGEUR,1/HAUTEUR)
        if erreur>.0002:
            raise ValueError('Réseau des plombs décalé sur '+ob.name)
        # Liseré miel visible en particulier sur les trois doubles baies
        # centrales (024). Il s'atténue au départ des réseaux flamboyants.
        haut = ob.name.startswith('Élévation ')
        nb_jours = 3 if a>2.15 else 2
        distance = np.minimum(h,np.min(abs(x[:,None]-np.linspace(-a/2,a/2,nb_jours+1)),axis=1))
        force = .1 if arc else (.72 if haut and ob.name[10:12] in ('04','05','06') else .24)
        bord = force*np.exp(-(distance/.112)**2)*np.clip((pf[:,2].min()+.44-z)/.44,0,1)
        trame[coins[choix]] = np.stack([x,h,bord],axis=1)
        mesures.append(('triforium' if arc else ('haut' if haut else 'chapelle'),erreur))
    if not np.all(nb==1):
        raise ValueError('Affectation ambiguë sur '+ob.name)
    attr = m.attributes.new(TRAME,'FLOAT_VECTOR','CORNER')
    attr.data.foreach_set('vector',trame.ravel())
    m.update()
    valeurs = _valeurs(m.attributes['Nuance'].data,'value',typ='f4')[verre]
    return mesures, valeurs


def _echelle(noeud, valeurs):
    rampe = noeud.color_ramp
    rampe.interpolation = 'LINEAR'
    e = rampe.elements
    while len(e)>1:
        e.remove(e[-1])
    for i,(place,couleur) in enumerate(valeurs):
        element = e.new(place) if i else e[0]
        element.position = place
        element.color = (*couleur,1.)


def _atelier():
    """Groupe isolé pour éditer les cames, les soudures et la grisaille."""
    a = bpy.data.node_groups.new('Chœur • losanges et filet de bordure','ShaderNodeTree')
    sorties = [('Jour','Color'),('Plombs','Float'),('Nuance','Float'),('Relief','Float')]
    for nom,typ in sorties:
        a.interface.new_socket(name=nom, in_out='OUTPUT', socket_type='NodeSocket'+typ)
    sortie = a.nodes.new('NodeGroupOutput')
    sortie.location = 1680,100

    def node(typ,nom,x,y):
        n = a.nodes.new('ShaderNode'+typ)
        n.label,n.location = nom,(x,y)
        return n

    def lien(src,dst):
        if isinstance(src,bpy.types.NodeSocket):
            a.links.new(src,dst)
        else:
            dst.default_value = src

    def op(code,nom,x,y,*args):
        n = node('Math',nom,x,y)
        n.operation = code
        for i,v in enumerate(args):
            lien(v,n.inputs[i])
        return n.outputs[0]

    def bande(nom,x,y,d,p,q):
        n = node('MapRange',nom,x,y)
        n.interpolation_type = 'SMOOTHSTEP'
        n.clamp = True
        for i,val in enumerate([d,p,q,1.,0.]):
            lien(val,n.inputs[i])
        return n.outputs[0]

    # Distance normale à la came la plus proche, en mètres. PINGPONG(t,0.5)
    # donne la distance à l'entier le plus proche, y compris pour t négatif.
    tr = node('Attribute','Repère de la baie',-1540,-195)
    tr.attribute_name = TRAME
    coords = node('SeparateXYZ','Abscisse, hauteur, bord',-1320,-195)
    lien(tr.outputs['Vector'],coords.inputs[0])
    x = op('DIVIDE','Largeur',-1120,-170,coords.outputs[0],LARGEUR)
    z = op('DIVIDE','Hauteur',-1120,-380,coords.outputs[1],HAUTEUR)
    d = []
    for y,code in ((-170,'ADD'),(-390,'SUBTRACT')):
        p = op(code,'Diagonale',-910,y,x,z)
        d.append(op('PINGPONG','Écart au plomb',-700,y,p,.5))
    echelle = math.hypot(1/LARGEUR,1/HAUTEUR)
    fil = op('MINIMUM','Came',-480,-180,*d)
    point = op('MAXIMUM','Croisement',-480,-400,*d)
    trait = bande('Plomb de 7,6 mm',-230,-125,fil,.0023*echelle,.0053*echelle)
    soudure = bande('Point de soudure',-230,-460,point,.0077*echelle,.0113*echelle)
    came = op('MAXIMUM','Sertissage',35,-225,trait,soudure)
    lien(came,sortie.inputs['Plombs'])

    # Les 47 panneaux partagent la même distribution de nuances signées.
    # Les fréquences lentes donnent les irrégularités du verre soufflé.
    att = node('Attribute','Nuance signée',-1540,730)
    att.attribute_name = 'Nuance'
    variation = op('MULTIPLY_ADD','Ramener dans [0, 1]',-1300,730,
                   att.outputs['Fac'],1/.811,.425/.811)
    tex = node('TexCoord','Repère de la pierre',-1540,420)
    bruit = node('TexNoise','Ondes du verre soufflé',-1260,420)
    lien(tex.outputs['Object'],bruit.inputs['Vector'])
    bruit.inputs['Scale'].default_value = 12.3
    bruit.inputs['Detail'].default_value = 3.5
    bruit.inputs['Roughness'].default_value = .65
    grain = op('MULTIPLY','Faible modulation',-950,430,bruit.outputs['Fac'],.115)
    nuance = op('MULTIPLY_ADD','Nuance par pièce',-710,660,variation,.885,grain)
    lien(nuance,sortie.inputs['Nuance'])
    lien(bruit.outputs['Fac'],sortie.inputs['Relief'])

    jour = node('ValToRGB','Grisaille, bleu d’eau et paille',-430,730)
    _echelle(jour,[(0.,(.215,.458,.617)),(.28,(.474,.721,.827)),
                    (.53,(.807,.862,.836)),(.74,(.921,.846,.676)),
                    (1.,(.958,.731,.385))])
    lien(nuance,jour.inputs['Fac'])
    bord = node('MixRGB','Bord miel des lancettes',10,605)
    lien(coords.outputs[2],bord.inputs[0])
    lien(jour.outputs['Color'],bord.inputs[1])
    lien((.97,.588,.205,1.),bord.inputs[2])
    # Les plombs physiques restent en place. Un faible débord diffus sur
    # les bords réduit la disparition du trait à contre-jour.
    assise = bande('Lisière de la came',375,205,fil,.0036*echelle,.0077*echelle)
    liseret = op('MAXIMUM','Soudures incluses',620,340,assise,soudure)
    journee = node('MixRGB','Lumière entre les cames',1010,570)
    lien(liseret,journee.inputs[0])
    lien(bord.outputs[0],journee.inputs[1])
    lien((.014,.017,.018,1.),journee.inputs[2])
    lien(journee.outputs[0],sortie.inputs['Jour'])
    return a


def _materiau(source):
    # La tourelle d'escalier utilise aussi le verre d'origine. Réserver le
    # nouveau matériau aux fenêtres dont le réseau a été mesuré.
    m = source.copy()
    m.name = 'Verre en losange • chœur, triforium et chapelles'
    a = m.node_tree
    n = {k.label:k for k in a.nodes}
    def nouveau(typ,label,x,y):
        k = a.nodes.new('ShaderNode'+typ)
        k.label,k.location = label,(x,y)
        return k
    groupe = nouveau('Group','Coupe et patine des losanges',-150,-1480)
    groupe.node_tree = _atelier()
    groupe.width = 265
    em = n['Jour diffus à travers les carreaux']
    a.links.new(groupe.outputs['Jour'],em.inputs['Color'])
    em.inputs['Strength'].default_value = JOUR
    rampe = n['Nuance du verre par losange']
    rampe.location = 275,-1140
    _echelle(rampe,[(0.,(.004,.009,.014)),(.27,(.008,.022,.037)),
                    (.56,(.013,.024,.033)),(.8,(.022,.024,.023)),
                    (1.,(.032,.025,.017))])
    a.links.new(groupe.outputs['Nuance'],rampe.inputs['Fac'])
    a.links.new(groupe.outputs['Nuance'],n['Irrégularité'].inputs[0])
    a.links.new(groupe.outputs['Relief'],n['Ondulation de surface'].inputs['Height'])
    n['Poli'].inputs[1].default_value = .274
    n['Ondulation de surface'].inputs['Distance'].default_value = .00085
    # Le treillis de la maquette est du côté intérieur du verre. Sa lèvre
    # extérieure, à même la face, utilise sa largeur et son pas véritables.
    fer = nouveau('BsdfPrincipled','Cames patinées côté baie',2130,-1200)
    fer.inputs['Base Color'].default_value = (.024,.023,.022,1.)
    fer.inputs['Metallic'].default_value = .68
    fer.inputs['Roughness'].default_value = .58
    fer.inputs['Specular IOR Level'].default_value = .21
    surface = nouveau('MixShader','Réseau extérieur et verre filtré',2470,-755)
    a.links.new(groupe.outputs['Plombs'],surface.inputs[0])
    branche = n['Reflet et lumière'].inputs[2]
    a.links.new(branche.links[0].from_socket,surface.inputs[1])
    a.links.new(fer.outputs[0],surface.inputs[2])
    a.links.new(surface.outputs[0],branche)
    n['Reflet et lumière'].location = 2780,-380
    n['Lisibilité des losanges'].location = 3040,80
    next(k for k in a.nodes if k.type=='OUTPUT_MATERIAL' and k.is_active_output).location = 3320,80
    return m


def appliquer():
    scene = bpy.context.scene
    if scene.get(MARQUE):
        return {}
    noms = [f'Élévation {i:02} • grande arcade, triforium et verrière' for i in range(11)]
    noms += [f'Travée {i:02} • '+('chapelle axiale' if i==5 else 'chapelles du déambulatoire')
             for i in range(1,10)]
    objets = [scene.objects[n] for n in noms]
    panneaux,nuances = [],[]
    for ob in objets:
        releves,tons = _repere(ob)
        panneaux.extend(releves)
        nuances.append(tons)
    if len(panneaux)!=47:
        raise ValueError('47 panneaux attendus sur le chevet du maître')
    mat = _materiau(bpy.data.materials[VERRE])
    for ob in objets:
        slots = ob.data.materials
        slots[slots.find(VERRE)] = mat
    scene[MARQUE] = True
    tons = np.concatenate(nuances)
    return dict(materiau=mat.name, maillages=len(objets),
                baies={k:sum(n==k for n,_ in panneaux) for k in ('haut','triforium','chapelle')},
                carreaux=len(tons), anciens_tons_negatifs=int((tons<0).sum()),
                plage=[float(tons.min()),float(tons.max())],
                diagonales_m=[LARGEUR,HAUTEUR], emission_directe=JOUR,
                ecart_max_mm=max(e for _,e in panneaux)*1000)
