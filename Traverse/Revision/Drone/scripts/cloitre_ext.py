"""Cloître, côté mer. Travail en mètres dans le repère du contre-mur nord.

X vers le réfectoire, Y vers la mer, Z en altitude du projet. Sur le relevé
commun, seules les affectations et UV de faces locales sont modifiées.
"""
import math
import bpy
import numpy as np
from mathutils import Vector


MUR = 'Contre-mur nord • banquettes, embrasures et pierres de taille'
OUEST = 'Merveille ouest • Chevaliers et arcades sur la mer'
PIGNON = 'Merveille ouest • Pignon nord'
MARQUE = 'msm_cloitre_cote_mer_drone'
# Centres des 18 groupes de triangles vitrés complets. La dernière fente,
# à x = 14,27 m, est coupée par le raccord avec le réfectoire.
JOURS = (-10.946, -9.957, -8.993, -7.008, -5.984, -5.018, -3.043, -2.046,
         -1.070, .884, 1.877, 2.834, 4.823, 5.802, 8.788, 9.767, 11.768, 12.723)
SOUCHES = ((-8.04, 11.62, 89.07), (7.30, 11.62, 89.12))


def _lire(seq, nom, dim=1, dtype=np.float32):
    a = np.empty((len(seq),dim), dtype=dtype)
    seq.foreach_get(nom, a.ravel())
    return a if dim > 1 else a.ravel()


def _materiaux(ouest, pignon):
    """Verre extérieur vu sur fond sombre et plombs. Pas de lumière ajoutée."""
    m = ouest.data.materials
    verre = m['Chevaliers • verre bleu fumé'].copy()
    verre.name = 'Cloître • reflets des vitrages côté mer'
    bs = next(n for n in verre.node_tree.nodes if n.type == 'BSDF_PRINCIPLED')
    bs.inputs['Roughness'].default_value = .296
    bs.inputs['Metallic'].default_value = .065
    bs.inputs['Specular IOR Level'].default_value = .43
    bs.inputs['Base Color'].default_value = (.092, .133, .151, 1)
    verre.diffuse_color = (.092, .133, .151, 1)
    # Nuances de verre continues à l'échelle de la baie et de ses châssis.
    nodes, links = verre.node_tree.nodes, verre.node_tree.links
    geo = nodes.new('ShaderNodeNewGeometry')
    bruit = nodes.new('ShaderNodeTexNoise')
    rampe = nodes.new('ShaderNodeValToRGB')
    geo.location = (bs.location.x-880, bs.location.y+270)
    bruit.location = (bs.location.x-680, bs.location.y+270)
    rampe.location = (bs.location.x-350, bs.location.y+270)
    bruit.inputs['Scale'].default_value = 1.35
    bruit.inputs['Detail'].default_value = 3.1
    c, f = rampe.color_ramp.elements
    c.position, c.color = .29, (.048, .071, .084, 1)
    f.position, f.color = .73, (.119, .159, .178, 1)
    links.new(geo.outputs['Position'], bruit.inputs['Vector'])
    links.new(bruit.outputs['Fac'], rampe.inputs['Fac'])
    links.new(rampe.outputs['Color'], bs.inputs['Base Color'])
    plomb = m['L’atelier • fer'].copy()
    plomb.name = 'Cloître • cames patinées'
    bs = next(n for n in plomb.node_tree.nodes if n.type == 'BSDF_PRINCIPLED')
    bs.inputs['Base Color'].default_value = (.038, .040, .039, 1)
    bs.inputs['Metallic'].default_value = .62
    bs.inputs['Roughness'].default_value = .54
    for o in (ouest, pignon):
        o.material_slots['Chevaliers • verre bleu fumé'].material = verre
        o.material_slots['L’atelier • fer'].material = plomb
    return dict(pierre=m['Croisée • granite gris brun et lichens'],
                mur=m['Village  •  Moellons de granit'],
                toit=m['Village  •  Ardoises bleu foncé'],
                verre=verre, plomb=plomb)


def _releve(scan, repere, materiaux):
    """Reprendre les deux souches pâles et le raccord de la couverture.

    Le relevé a d'autres utilisateurs. On ne touche ni à ses clés de forme,
    ni à la topologie, ni aux atlas des élévations voisines.
    """
    me = scan.data
    t = np.asarray(repere.inverted() @ scan.matrix_world, dtype=np.float32)
    def local(a):
        return a @ t[:3,:3].T + t[:3,3]
    x,y,z = local(_lire(me.polygons,'center',3)).T
    mi = _lire(me.polygons,'material_index',dtype=np.int32)
    atlas = np.isin(mi, [i for i,m in enumerate(me.materials) if m and
                         m.name.startswith('Granite, ardoise et jardins')])
    souche = np.zeros(len(mi), dtype=bool)
    for a,b,h in SOUCHES:
        souche |= (np.abs(x-a)<.96)&(y>10.68)&(y<12.56)&(z>81.79)&(z<h+.12)
    # Le versant ouest s'arrête contre un petit rampant à x = -13,2.
    retour = (x>-18.49)&(x<-11.60)&(y>7.92)&(y<13.45)&(z>81.32)&(z<85.69)
    # Ne pas modifier la couverture du préau, en retrait de la rive.
    retour &= (x<-13.14)|(y>11.32)
    # Le relevé affleure encore de 1 à 2 cm au sud du petit pignon.
    # Reprendre ce retour et le dessus du contrefort sans déplacer le scan.
    retour |= (x>-18.49)&(x<-13.77)&(y>5.96)&(y<8.35)&(z>67.31)&(z<82.76)
    # Anciens aplats vitrés des embrasures remplacés par les panneaux et
    # tableaux du relevé. La fente tronquée et les autres vitrages restent.
    avant = mi == me.materials.find('L’atelier • vitre')
    nord = (x>-11.59)&(x<13.45)&(y>10.9)&(y<11.19)
    angle = (x>-16.14)&(x<-14.93)&(y>12.58)&(y<12.96)
    derriere = avant & (nord|angle) & (z>79.) & (z<80.99)
    roche = (retour & atlas) | derriere
    cheminees = souche & atlas
    uv = next(u for u in me.uv_layers if u.active_render)
    coords = _lire(uv.data, 'uv', 2)
    pts = local(_lire(me.vertices, 'co', 3))
    iv = _lire(me.loops, 'vertex_index', dtype=np.int32)
    nl = _lire(me.polygons, 'loop_total', dtype=np.int32)
    normales = _lire(me.polygons,'normal',3) @ np.linalg.inv(t[:3,:3])
    axes = np.argmax(np.abs(normales), axis=1)
    for masque,cle in ((roche,'mur'), (cheminees,'pierre')):
        mat = materiaux[cle]
        if mat.name not in me.materials:
            me.materials.append(mat)
        mi[masque] = me.materials.find(mat.name)
        for axe,pair in enumerate(((1,2),(0,2),(0,1))):
            s = np.repeat(masque & (axes==axe), nl)
            coords[s] = pts[iv[s]][:,pair] / tuple(mat['msm_motif_metres'])
    uv.data.foreach_set('uv', coords.ravel())
    me.polygons.foreach_set('material_index', mi)
    me.update()
    return {'faces des souches':int(cheminees.sum()),
            'faces du retour ouest':int((retour & atlas).sum()),
            'faces des anciens fonds vitrés':int(derriere.sum())}


class Ouvrage:
    """Prismes fermés. Projection en mètres selon le plan de chaque face."""
    def __init__(self, mats):
        self.mats = mats
        self.pts, self.faces, self.cles = [], [], []

    def prisme(self, contour, v, cle='pierre'):
        p = [Vector(q) for q in contour]
        v = Vector(v)
        if (p[1]-p[0]).cross(p[2]-p[0]).dot(v) > 0:
            p.reverse()
        i, n = len(self.pts), len(p)
        self.pts.extend(p + [q+v for q in p])
        self.faces.extend((tuple(range(i,i+n)), tuple(range(i+2*n-1,i+n-1,-1))))
        for j in range(n):
            a,b = i+j, i+(j+1)%n
            self.faces.append((b,a,a+n,b+n))
        self.cles.extend([cle]*(2+n))

    def bloc(self, a,b,c,d,z,h, cle='pierre'):
        self.prisme(((a,c,z),(b,c,z),(b,d,z),(a,d,z)), (0,0,h-z), cle)

    def arc(self, x,y,z,r,w,haut,segments=9):
        """Claveaux légèrement disjoints sur le retour nord."""
        def point(t,l):
            return x+math.cos(t)*(r+l), y, z+math.sin(t)*(haut+l)
        for i in range(segments):
            a = math.pi*i/segments+.007
            b = math.pi*(i+1)/segments-.007
            p = (point(a,0), point(b,0), point(b,w), point(a,w))
            self.prisme(p,(0,-.155,0))

    def creer(self, nom, repere, col):
        me = bpy.data.meshes.new(nom)
        me.from_pydata(self.pts, [], self.faces)
        me.update()
        for k in dict.fromkeys(self.cles):
            me.materials.append(self.mats[k])
        uv = me.uv_layers.new(name='Lits en mètres')
        for p,k in zip(me.polygons,self.cles):
            mat = self.mats[k]
            p.material_index = me.materials.find(mat.name)
            w,h = mat.get('msm_motif_metres',(1.,1.))
            n = p.normal
            a = max(range(3), key=lambda i:abs(n[i]))
            u,v = ((1,2),(0,2),(0,1))[a]
            pente = k=='toit' and abs(n.z)>.3 and abs(n.y)>.3
            for j in p.loop_indices:
                q = self.pts[me.loops[j].vertex_index]
                if pente:
                    # Les deux pentes ont le même pureau en vraie grandeur.
                    uv.data[j].uv = q.x/w, (q.z-82.63)*math.hypot(1,2.48/2.72)/h
                else:
                    uv.data[j].uv = q[u]/w, q[v]/h
        me['msm_uv_normalises'] = True
        me.update()
        ob = bpy.data.objects.new(nom,me)
        col.objects.link(ob)
        ob.matrix_world = repere
        ob[MARQUE] = True
        return len(me.polygons)


def _couverture(g):
    # Le nu du pignon ajouté arrive à z=85,49. Le relevé sous-jacent plafonne
    # à 84 m. Les deux versants ferment le vide sans décaler les arases.
    y, z = 10.554, 85.35
    for s in (-1,1):
        bas = y+s*2.48
        g.prisme([(-18.22,y,z),(-13.26,y,z),(-13.26,bas,82.63),
                  (-18.22,bas,82.63)], (0,0,-.145),'toit')
        # Arases par blocs sur la rive.
        a,b = sorted((bas-.135,bas+.135))
        for i in range(9):
            x = -18.39+i*.539
            g.bloc(x, x+.535, a,b,82.53,82.741)
    # Fermeture du rampant est, sous le faîtage.
    g.prisme([(-13.32,y-2.51,82.5),(-13.32,y+2.51,82.5),(-13.32,y,85.32)],
             (-.21,0,0),'mur')
    g.prisme([(-18.22,y-.109,z-.089),(-18.22,y,z+.051),
              (-18.22,y+.109,z-.089),(-18.22,y,z-.13)], (4.95,0,0),'plomb')
    # Le couronnement continue sur le flanc sud. Ce flanc s'arrêtait à
    # 82,60 m contre une pente dont le bord inférieur arrive à 82,63 m.
    g.bloc(-18.23,-13.70,7.953,8.19,82.32,82.59,'mur')


def _arcades(g):
    # Six évidements repérés au-dessus des deux lancettes. Conserver la
    # profondeur réelle sous les arcs, sans plaquer de fausses fenêtres.
    for i in range(6):
        x = -17.305 + i*.646
        g.arc(x,13.156,81.962,.217,.082,.217)
        for s in (-1,1):
            a,b = sorted((x+s*.217,x+s*.299))
            g.bloc(a,b,12.99,13.156,81.54,81.962)
            g.bloc(a-.012,b+.012,12.99,13.171,81.898,81.952)
    g.bloc(-17.69,-13.74,13.009,13.197,81.441,81.554)


def _jours(g):
    # L'intérieur est indépendant. Aucun ajout du côté des trois baies libres.
    for x in JOURS:
        y = 11.284 if x<.4 or x>4 else 11.303
        g.bloc(x-.132,x+.132,y-.061,y,79.266,80.267,'verre')
        for s in (-1,1):
            a,b = sorted((x+s*.114,x+s*.237))
            for j in range(3):
                bas = 79.268+j*.332
                g.bloc(a,b,11.126,11.344+.008*(j%2),bas,bas+.328)
            g.bloc(x+s*.108-.009,x+s*.108+.009,y-.01,y+.023,79.27,80.265,'plomb')
        g.bloc(x-.259,x+.259,11.12,11.37,79.152,79.269)
        g.bloc(x-.254,x+.254,11.12,11.353,80.256,80.412)
        for z in (79.596,79.922):
            g.bloc(x-.115,x+.115,y-.01,y+.019,z-.009,z+.009,'plomb')
    # Les deux lancettes du retour nord ont une autre proportion.
    for x in (-15.857,-15.26):
        p = [(x+.176,13.022,79.035)]
        p += [(x+.176*math.cos(i*math.pi/14),13.022,
              80.475+.19*math.sin(i*math.pi/14)) for i in range(15)]
        p.append((x-.176,13.022,79.035))
        g.prisme(p,(0,-.090,0),'verre')
        for s in (-1,1):
            a,b = sorted((x+s*.172,x+s*.283))
            for i in range(4):
                z = 79.047 + .357*i
                g.bloc(a,b,12.952,13.155,z,z+.353)
        g.arc(x,13.155,80.475,.172,.111,.19)
        g.bloc(x-.263,x+.263,12.948,13.181,78.936,79.048)
        for z in (79.405,79.761,80.117,80.473):
            g.bloc(x-.172,x+.172,13.01,13.048,z-.012,z+.012,'plomb')


def _souches(g):
    # Fûts octogonaux et assises débordantes d'après le relevé et la photo 030.
    for x,y,h in SOUCHES:
        for a,b,r in ((-1.22,-.94,.598),(-.94,-.899,.621),(-.899,-.628,.582),
                      (-.628,-.573,.606),(-.573,-.305,.558),(-.305,-.249,.593),
                      (-.249,-.058,.535),(-.058,.039,.579)):
            p = [(x+r*math.cos((2*i+1)*math.pi/8),
                  y+r*math.sin((2*i+1)*math.pi/8), h+a) for i in range(8)]
            g.prisme(p,(0,0,b-a))


def appliquer():
    d = bpy.context.scene.objects
    ouest, pignon, scan = d[OUEST], d[PIGNON], d['Merveille']
    if ouest.get(MARQUE):
        return {}
    t = d[MUR].matrix_world.copy()
    t.translation.z = 0.
    mats = _materiaux(ouest,pignon)
    bilan = _releve(scan,t,mats)
    for nom, creer in (('Couverture du petit pignon',_couverture),
                       ('Six arcades du retour',_arcades),
                       ('Jours du nord et paire de lancettes',_jours),
                       ('Couronnement des deux souches',_souches)):
        g = Ouvrage(mats)
        creer(g)
        bilan[nom] = g.creer('Cloître • '+nom,t,ouest.users_collection[0])
    ouest[MARQUE] = True
    return bilan
