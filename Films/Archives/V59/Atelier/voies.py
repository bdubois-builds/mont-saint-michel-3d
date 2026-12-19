"""Granit du village, joints de rive et relevé des chaussées. Blender 4.5.
Le relief chargé reste lié à la génération antérieure. Les variantes de
matériaux sont portées par des objets locaux qui gardent le même maillage.
"""
import json
import math
import random
from pathlib import Path
from collections import Counter, defaultdict

import bpy
import numpy as np
from mathutils import Vector as V
from mathutils.bvhtree import BVHTree
from scipy.spatial import cKDTree
from scipy.ndimage import gaussian_filter

D = Path(__file__).resolve().parent
Z = V((0, 0, 1))
H = .27   # demi-fenêtre de recherche verticale, en mètres
ORIGINE = (-130., -130.)
TAILLE = (278., 222.)
FAMILLES = ('lit', 'grande_rue', 'venelles', 'sentiers_dalles', 'marches', 'ronde', 'seuils',
            'allees_sud', 'pelouse_sud', 'paves_des_tours')
PREFIXES = {
    0: ('Pavés et marches • réseau public', 'V41 • Coupe 01 • Pavés et marches'),
    1: ('Pavés taillés • Avancée et Grande Rue',),
    2: ('Pavés des venelles et courtines', 'V41 • Coupe 06 • Pavés des', 'V41 • Coupe 07 • Pavés des',
        'V41 • Coupe 08 • Pavés des', 'V41 • Coupe 09 • Pavés des'),
    3: ('Pierres de sentier •', 'Dalles de passage •', 'Placettes •'),
    4: ('Marches • pierres et nez adoucis',),
    5: ('V25 • Dalles de schiste', 'V25 • Rive • fil d’eau', 'V41 • Coupe 20 • V25 • Dalles',
        'Ronde • douze coupes', 'V58 • Ronde • fil d’eau', 'V57 • Gabriel • Chemin de ronde',
        'V57 • Fanils • Pavés de cour'),
    6: ('Regards • devant la Poste', 'Liberté • lit de pose', 'V24 • 09   Rampe • douze marches',
        'V24 • 01   Allées de granite', 'V33 • 31 • Pavés et caniveaux',
        'Marches • trois volées et paliers', 'V29 • Nez de marches', 'V43 • 04 · Dalles et nez',
        'V44 • 05 · Dallage et collecte', 'V45 • 07 · Chemin de ronde',
        'V41 • Tour Basse • dallage', 'V27 • Degré des jardins • seuil', 'V42 • 10 · Dallage',
        'V42 • 03 · Sol de la cour basse', 'V47 • 10 · Allée en sable', 'V46 • 04 · Allées en sable',
        'V26 • Jardin haut • sablé', 'V50 • 09 · Marches', 'V50 • 10 · Marches',
        'Jardins • dalles et emmarchement est', 'Passage haut · barbacane',
        'Passages piétons • tablier, galerie, tour et coursive', 'Pont-levis   ·   platelage de chêne',
        'V57 • Gabriel • Dalles du moulin'),
    7: ('Sud • Pré, quatre dégagements et deux allées',),
    9: ('Tours, échauguettes et clochetons',),
}


def famille(o):
    if o.type != 'MESH' or o.hide_render:
        return -1
    return next((j for j, prefix in PREFIXES.items() if o.name.startswith(prefix)), -1)


def voies():
    source = json.loads((D / 'voies-axes.json').read_text(encoding='utf8'))
    traces = source['voies']
    coords, tang, largeurs, troncons, segments = [], [], [], [], []
    for i, r in enumerate(traces):
        p = np.asarray(r['xyz'], dtype=float)
        v = np.gradient(p[:, :2], axis=0)
        v /= np.maximum(np.linalg.norm(v, axis=1)[:, None], 1.e-8)
        coords.append(p)
        tang.append(v)
        largeurs.extend([r['largeur']] * len(p))
        troncons.extend([i] * len(p))
        segments.append(float(np.linalg.norm(np.diff(p[:, :2], axis=0), axis=1).sum()))
    return traces, np.vstack(coords), np.vstack(tang), np.array(largeurs), np.array(troncons), segments


def carte(xyz, largeur):
    """Champ d'usage packé. R = axe, V = lisière, B = cote du passage.
    La dernière composante coupe la projection sur un étage différent.
    """
    w, h = 2502, 1998
    b = np.empty((h, w, 4), 'f')
    # Voie complétée par les milieux des petits segments pour limiter le feston.
    voisin = np.linalg.norm(np.diff(xyz, axis=0), axis=1) < .36
    c = np.vstack([xyz, ((xyz[:-1] + xyz[1:]) * .5)[voisin]])
    large = np.r_[largeur, largeur[:-1][voisin]]
    arbre = cKDTree(c[:, :2])
    x = ORIGINE[0] + (np.arange(w)+.5) * (TAILLE[0]/w)
    y = ORIGINE[1] + (np.arange(h)+.5) * (TAILLE[1]/h)
    for j in range(0, h, 48):
        xx, yy = np.meshgrid(x, y[j:j+48])
        distance, k = arbre.query(np.stack((xx, yy), axis=-1), distance_upper_bound=3.5)
        valid = k < len(c)
        k[~valid] = 0
        dist = np.minimum(distance, 3.5) / (large[k] * .5)
        r = np.exp(-np.power(dist/.62, 2.4))
        v = np.exp(-np.square((dist-1.01)/.51))
        b[j:j+48, :, 0] = np.where(valid, r, 0)
        b[j:j+48, :, 1] = np.where(valid, v, 0)
        b[j:j+48, :, 2] = np.where(valid, np.clip(c[k, 2]/70., 0, 1), 0)
    b[:, :, 3] = 1
    for i in (0, 1):
        b[:, :, i] = gaussian_filter(b[:, :, i], .64)
    m = bpy.data.images.new('V59 • Passage, lisières et cote des voies', width=w, height=h,
                            alpha=False, float_buffer=False, is_data=True)
    m.colorspace_settings.name = 'Non-Color'
    m.pixels.foreach_set(b.ravel())
    m.update()
    m.pack()
    assert m.packed_file, 'Champ de voirie non intégré au fichier Blender'
    return m


def patiner(original, groupe, empreinte):
    mat = original.copy()
    mat.name = 'V59 • ' + groupe + ' • ' + original.name
    nt = mat.node_tree
    bs = next(n for n in nt.nodes if n.type == 'BSDF_PRINCIPLED')
    base = bs.inputs['Base Color']
    rough = bs.inputs['Roughness']
    normal = bs.inputs['Normal']
    ancien = base.links[0].from_socket if base.is_linked else tuple(base.default_value)
    rug = rough.links[0].from_socket if rough.is_linked else rough.default_value
    x, y = bs.location

    def node(t, u, v):
        n = nt.nodes.new('ShaderNode' + t)
        n.location = (x+u, y+v)
        return n

    def put(n, a, val):
        if isinstance(val, bpy.types.NodeSocket):
            nt.links.new(val, n.inputs[a])
        else:
            n.inputs[a].default_value = val

    def calcul(op, a, b, u, v):
        n = node('Math', u, v)
        n.operation = op
        put(n, 0, a)
        put(n, 1, b)
        return n.outputs[0]

    def remap(f, lo, hi, a, b, u, v):
        n = node('MapRange', u, v)
        n.clamp = True
        for j, val in enumerate((f,lo,hi,a,b)):
            put(n,j,val)
        return n.outputs[0]

    def teinte(col, poids, rgb, u, v):
        n = node('MixRGB',u,v)
        n.blend_type = 'MULTIPLY'
        put(n,0,poids)
        put(n,1,col)
        put(n,2,(*rgb,1.))
        return n.outputs[0]

    geo = node('NewGeometry', -2760, -1050)
    uv = node('VectorMath', -2530, -1050)
    uv.operation = 'MULTIPLY_ADD'
    put(uv, 0, geo.outputs['Position'])
    put(uv, 1, (1/TAILLE[0],1/TAILLE[1],0))
    put(uv, 2, (-ORIGINE[0]/TAILLE[0],-ORIGINE[1]/TAILLE[1],0))
    carte_sol = node('TexImage', -2310, -1050)
    carte_sol.label = 'Emprise en plan • hauteur du passage'
    carte_sol.image = empreinte
    carte_sol.extension = 'CLIP'
    put(carte_sol, 0, uv.outputs['Vector'])
    canaux = node('SeparateXYZ', -1990, -1050)
    put(canaux,0,carte_sol.outputs[0])
    hauteur = node('SeparateXYZ', -1990, -1370)
    put(hauteur,0,geo.outputs['Position'])
    z = calcul('MULTIPLY', canaux.outputs[2], 70., -1790, -1260)
    e = calcul('SUBTRACT', z, hauteur.outputs[2], -1600, -1260)
    ecart = calcul('ABSOLUTE', e, 0., -1410, -1260)
    masque = remap(ecart, .42, 1.2, 1., 0., -1220, -1260)
    noise = node('TexNoise', -1800, -1590)
    put(noise,0,geo.outputs['Position'])
    put(noise,'Scale',4.3)
    put(noise,'Detail',5.1)
    put(noise,'Roughness',.69)
    mouille = remap(noise.outputs[0],.34,.66,.14,1.,-1580,-1590)
    rives = calcul('MULTIPLY',canaux.outputs[1],masque,-1010,-1250)
    mousse = calcul('MULTIPLY',rives,mouille,-830,-1330)
    milieu = calcul('MULTIPLY',canaux.outputs[0],masque,-1010,-1030)
    facteurs = {
        'Montée': ((.64,.66,.57),(.64,.69,.48),(.99,.99,1.01),.128),
        'Venelles': ((.65,.68,.60),(.68,.74,.50),(1.01,1.02,1.02),.13),
        'Sentiers': ((.74,.76,.65),(.73,.76,.59),(1.06,1.02,.95),.08),
        'Grande Rue': ((.78,.80,.79),(.83,.84,.72),(1.06,1.08,1.08),.15),
        'Joints': ((.75,.77,.67),(.67,.76,.53),(.98,.98,.98),.038),
    }
    rive, vert, poli, usure = facteurs[groupe]
    a = teinte(ancien,rives,rive,-760,-880)
    b = teinte(a,mousse,vert,-540,-880)
    c = teinte(b,milieu,poli,-320,-880)
    put(bs,'Base Color',c)
    r = calcul('MULTIPLY', milieu, usure, -760, -1110)
    g = calcul('SUBTRACT', rug,r,-540,-1110)
    put(bs,'Roughness',calcul('MAXIMUM',.28,g,-320,-1110))
    grain = node('TexNoise', -910, -1640)
    put(grain,0,geo.outputs['Position'])
    put(grain,'Scale',158.)
    put(grain,'Detail',2.)
    bump = node('Bump', -450, -1550)
    put(bump,'Height',grain.outputs[0])
    put(bump,'Distance',.0014)
    put(bump,'Strength',.26)
    if normal.is_linked:
        put(bump,'Normal',normal.links[0].from_socket)
    put(bs,'Normal',bump.outputs[0])
    return mat


def actualiser(s, masque):
    """Substituer uniquement les objets, en partageant chaque mesh et ses modificateurs."""
    avant = set(s.objects)
    changer = {}
    etats = {}
    noms = []
    total = 0
    for o in sorted(avant, key=lambda o:o.name):
        fam = famille(o)
        if fam not in (0,1,2,3,4) and not o.name.startswith('Passages piétons • tablier'):
            continue
        profil = {1:'Grande Rue',2:'Venelles',3:'Sentiers',4:'Montée'}.get(fam,'Joints')
        neuf = o.copy()
        assert neuf.library is None and neuf.data == o.data
        for i,slot in enumerate(o.material_slots):
            m = slot.material
            if not m or not m.use_nodes or not m.name.startswith(('Sols • granit de chaussée', 'Montée • pavés ressuyés', 'Montée • granit bouchardé', 'Pavage • sable des joints')):
                continue
            groupe = 'Joints' if m.name.startswith('Pavage • sable des joints') else profil
            cle = (m, groupe)
            if cle not in etats:
                etats[cle] = patiner(m, groupe, masque)
            neuf.material_slots[i].link = 'OBJECT'
            neuf.material_slots[i].material = etats[cle]
            assert o.material_slots[i].material == m
            total += 1
        changer[o] = neuf
        noms.append([o.name, neuf.name])

    ancetres = {}
    def remplacer(c):
        if c in ancetres:
            return ancetres[c]
        objets = [o for o in c.objects if o in changer]
        enfants = [(f, remplacer(f)) for f in c.children]
        enfants = [(a,b) for a,b in enfants if a != b]
        if not objets and not enfants:
            ancetres[c] = c
            return c
        resultat = c if c == s.collection else c.copy()
        assert resultat.library is None
        for o in objets:
            resultat.objects.unlink(o)
            resultat.objects.link(changer[o])
        for a,b in enfants:
            resultat.children.unlink(a)
            resultat.children.link(b)
        ancetres[c] = resultat
        return resultat

    remplacer(s.collection)
    bpy.context.view_layer.update()
    apres = set(s.objects)
    assert len(avant) == len(apres)
    assert avant - apres == set(changer)
    assert apres - avant == set(changer.values())
    assert all(o.data == n.data and o.matrix_world == n.matrix_world for o,n in changer.items())
    assert len(changer) >= 32 and total >= 32
    return dict(objets_locaux=len(changer), maillages_partages=len(changer),
                groupes_locaux=sorted(c.name for c,n in ancetres.items() if c!=n),
                objets_avant=len(avant), objets_apres=len(apres), affectations=total,
                materiaux=sorted(m.name for m in etats.values()), correspondance=sorted(noms))


def sondes(centres, tang, largeur):
    # Trois profils de mesure, deux recherches de joints en bordure puis une passe
    # répartie dans huit bandes transversales, sans biais périodique sur les pavés.
    lateral = np.c_[-tang[:,1], tang[:,0], np.zeros(len(tang))]
    rng = np.random.default_rng(59112)
    p = [centres + t * largeur[:,None] * lateral for t in (0.,-.24,.24,-.425,.425)]
    for j in range(8):
        offset = .123*(rng.random(len(centres))+j-4)
        delta = rng.uniform(-.13,.13,len(centres))[:,None]
        p.append(centres + (offset*largeur)[:,None]*lateral + delta*np.c_[tang,np.zeros(len(tang))])
    return np.vstack(p)


def sonder(s, p):
    """Chercher les surfaces évaluées. Séparer les lits de pose des pierres pour repérer les joints."""
    dg = bpy.context.evaluated_depsgraph_get()
    alt = np.full(len(p), -np.inf)
    code = np.full(len(p), -1, dtype=int)
    dessus = np.full(len(p), -np.inf)
    base = np.full(len(p), -np.inf)
    sable = np.zeros(len(p), dtype=bool)
    normal = np.zeros((len(p),3))
    # Accumuler la distance de chaque position nue au pavé le plus proche, avec un index par lot.
    distance = np.full(len(p), .18)
    noms = Counter()
    for o in sorted((o for o in s.objects if famille(o)>=0), key=lambda o:(famille(o),o.name)):
        fam = famille(o)
        ob = o.evaluated_get(dg)
        matrice = ob.matrix_world.copy()
        limites = np.asarray([matrice @ V(pt) for pt in ob.bound_box])
        borne = np.array([.18,.18,H+.18])
        ind = np.where(((p >= limites.min(0)-borne)&(p <= limites.max(0)+borne)).all(1))[0]
        if not len(ind):
            continue
        noms[FAMILLES[fam]] += 1
        bv = BVHTree.FromObject(o, dg)
        inverse = matrice.inverted_safe()
        verticale = inverse.to_3x3() @ -Z
        facteur = verticale.length
        if facteur<.00001:
            continue
        tr = inverse.to_3x3().transposed()
        ids = {i for i,x in enumerate(o.material_slots) if x.material and 'Pavage • sable des joints' in x.material.name}
        gazon = {i for i,x in enumerate(o.material_slots) if x.material and 'Pré tondu' in x.material.name}
        pave = {i for i,x in enumerate(o.material_slots) if x.material and x.material.name.endswith('Pavés de la rue')}
        for i in ind:
            point = V(p[i])
            point.z += H
            hit,norm,face,dist = bv.ray_cast(inverse @ point, verticale, 2*H*facteur)
            if hit is None:
                continue
            if fam == 9 and ob.data.polygons[face].material_index not in pave:
                continue
            n = (tr @ norm).normalized()
            if abs(n.z)<.51:
                continue
            z = (matrice @ hit).z
            if z>alt[i]:
                alt[i] = z
                code[i] = fam
                if fam == 7 and ob.data.polygons[face].material_index in gazon:
                    code[i] = 8
            if fam == 0 and z > base[i]:
                base[i] = z
                normal[i] = n if n.z>0 else -n
                sable[i] = 0<=face<len(ob.data.polygons) and ob.data.polygons[face].material_index in ids
            if fam>0 and z>dessus[i]:
                dessus[i] = z
        if fam>0:
            # La distance à la pierre la plus proche borne le rayon de toute insertion.
            libres = ind[(sable[ind]) & (base[ind] > dessus[ind]+.0045) & (distance[ind]>.007)]
            for i in libres:
                point = V((p[i,0],p[i,1],base[i]+.006))
                result = bv.find_nearest(inverse @ point,float(distance[i]+.002))
                if result[0] is not None:
                    distance[i] = min(distance[i], (matrice @ result[0]-point).length)
        del bv
    return alt,code,dessus,base,sable,normal,distance,dict(noms)


def voisins(traces, xyz, route):
    """Contre-épreuve aux joints et le long des trois ouvrages remaniés après le tracé."""
    points, index = [], []
    def ajouter(i,x=0.,y=0.,z=0.):
        points.append(xyz[i]+[x,y,z])
        index.append(i)
    # Joints isolés du sondage initial, tous situés sur le lit sablé.
    for i in (442,1337,2344,2565,4635,5423,7129,7131,8788,9521,10042):
        for d in (.01,.06):
            for x,y in ((d,0.),(-d,0.),(0.,d),(0.,-d)):
                ajouter(i,x,y)
    for i,k in enumerate(route):
        w=traces[k]['id']
        if w == 'w948343156':
            ajouter(i,z=.20)
        if w in ('w41667881','w948249092','w1279858824'):
            for d in (.01,.06,.14,.25,.4,.55):
                for j in range(8):
                    t=j*math.pi*.25
                    ajouter(i, d*math.cos(t), d*math.sin(t))
    return np.asarray(points), index


def rapprocher(xyz, p, index, alt, code):
    """Ne jamais augmenter les taux d'appui sur axe à l'aide des contre-épreuves."""
    resultats={}
    for j,i in enumerate(index):
        if code[i]>=0 or i in resultats:
            continue
        k=len(code)-len(index)+j
        if code[k]>=0:
            d=float(np.linalg.norm(p[j,:2]-xyz[i,:2]))
            resultats[i]=[round(d,3),round(float(alt[k]-xyz[i,2]),4),FAMILLES[code[k]]]
    return dict(sondages=len(index), format=['index_global','distance_xy_m','delta_z_m','support'],
                hors_axe_avec_appui=[[i,*r]for i,r in sorted(resultats.items())],
                a_un_cm=sum(r[0]==.01 for r in resultats.values()),
                en_altitude_seule=sum(r[0]==0. for r in resultats.values()),
                a_revoir=[int(i)for i in np.flatnonzero(code[:len(xyz)]<0)if int(i)not in resultats],
                limites="Les points complémentaires restent séparés des taux sur axe. Sondage des joints à 1 et 6 cm, surélévation de la fenêtre du pré sud de 20 cm et cercles de 1 à 55 cm autour du degré et du moulin de Gabriel et du court embranchement du rempart est. Un support voisin ne prouve pas une largeur de passage.")


def bilan(traces, xyz, route, longueurs, echantillons, alt, code):
    n = len(xyz)
    stat = (code>=0).reshape(-1,n)
    centre = stat[0]
    voisin = stat[:3].any(axis=0)
    ecarts = np.abs(alt[:n]-xyz[:,2])
    resume = []
    indices = np.flatnonzero(~centre)
    for i,t in enumerate(traces):
        index = np.flatnonzero(route==i)
        mesures = ecarts[index][centre[index]]
        q = Counter(FAMILLES[j] for j in code[index] if j>=0)
        resume.append(dict(id=t['id'],nom=t['nom'],type=t['type'],longueur_m=round(longueurs[i],3),
                    points=len(index),support_axe=int(centre[index].sum()),
                    support_proche=int(voisin[index].sum()),
                    support_axe_et_2_cotes=int(stat[:3,index].all(axis=0).sum()),
                    familles=dict(q),ecart_median_m=round(float(np.median(mesures)),4) if len(mesures) else None,
                    ecart_max_m=round(float(np.max(mesures)),4) if len(mesures) else None,
                    hors_fenetre=[int(j) for j in np.flatnonzero(~centre[index])]))
    absent = [[traces[route[j]]['id'],int(j),*xyz[j].tolist()] for j in indices]
    return dict(troncons=len(traces), noms=len(set(t['nom']for t in traces if t['nom'])),
                escaliers=sum(t['type']=='steps'for t in traces), longueur_projetee_m=round(sum(longueurs),2),
                points=n, sondages=len(echantillons), sondes_profil=3*n, sondes_joints=len(echantillons)-3*n,
                appuis_sur_herbe=int((code[:n]==8).sum()), points_sur_axe=int(centre.sum()),
                points_sur_profil=int(voisin.sum()), points_3_lignes=int(stat[:3].all(axis=0).sum()),
                troncons_axe_complet=sum(r['support_axe']==r['points'] for r in resume),
                troncons_profil_complet=sum(r['support_proche']==r['points'] for r in resume),
                limites="Réseau du projet et non relevé neuf. Recherche verticale à ±0,27 m sur l’axe et à ±24 % de la largeur. Deux sondes à ±42,5 % et huit points répartis par bandes guident les joints. Un appui sur herbe au jardin sud indique le sol sous l’ancien parcours de terre. Les profils ne contrôlent pas les obstacles ni les largeurs utiles. Les écarts peuvent signaler une autre altitude, un passage couvert ou un revêtement hors des familles analysées.",
                hors_fenetre=absent, releve=resume)


class Detail:
    """Fragments de granite et petites mousses sur joints réellement exposés."""
    def __init__(self):
        self.sommets, self.faces, self.indices = [], [], []
        self.r = random.Random(595165)

    def face(self, f, k):
        self.faces.append(f)
        self.indices.append(k)

    def eclat(self, c, u, v, n, d, k, h):
        a = len(self.sommets)
        cotes = self.r.randint(5,8)
        base = []
        for i in range(cotes):
            t = (i+self.r.uniform(-.18,.18)) * math.tau/cotes
            base.append(d * self.r.uniform(.74,1) * (u*math.cos(t)+v*.76*math.sin(t)))
        for rang,z in [(1.,-.004),(.96,h*.72),(.81,h)]:
            for x in base:
                self.sommets.append(tuple(c + x*rang + n*z))
        self.face(tuple(range(a+cotes-1,a-1,-1)),k)
        self.face(tuple(range(a+cotes*2,a+cotes*3)),k)
        for f in range(2):
            for i in range(cotes):
                p = a+f*cotes+i
                q = a+f*cotes+(i+1)%cotes
                self.face((p,q,q+cotes,p+cotes),k)

    def coussin(self, c, u, v, n, d):
        self.eclat(c,u,v,n,.89*d,5,.004)
        for j in range(self.r.randint(9,17)):
            t = j*2.4
            bras = u*math.cos(t) + v*math.sin(t)
            travers = -u*math.sin(t) + v*math.cos(t)
            pied = c + bras*(d*self.r.uniform(.05,.42)) + n*.001
            fin = pied + bras*(d*self.r.uniform(.24,.49)) + n*self.r.uniform(.006,.017)
            milieu = pied.lerp(fin,.61) + n*.002
            r = min(.0032, .11*d)
            a = len(self.sommets)
            self.sommets.extend(tuple(x) for x in (pied,milieu-travers*r,fin,milieu+travers*r,milieu+n*.001))
            self.face((a,a+1,a+2,a+4),self.r.choice((5,6,7)))
            self.face((a,a+4,a+2,a+3),self.r.choice((6,7,8)))

    def finir(self, coll):
        if not self.faces:
            return None
        m = bpy.data.meshes.new("V59 • Coupes et joints de rive")
        m.from_pydata(self.sommets,[],self.faces)
        for i,col in enumerate(((.146,.138,.127),(.182,.173,.164),(.207,.175,.133),(.124,.125,.119),(.232,.219,.196),
                                  (.033,.043,.009),(.048,.069,.016),(.104,.135,.047),(.153,.175,.038))):
            mat = bpy.data.materials.new(('V59 • Granite de joint ' if i<5 else 'V59 • Mousse de rive ') + str(i+1))
            mat.diffuse_color=(*col,1.)
            mat.use_nodes=True
            nt=mat.node_tree
            bs=next(n for n in nt.nodes if n.type=='BSDF_PRINCIPLED')
            bs.inputs['Roughness'].default_value=.71
            g=nt.nodes.new('ShaderNodeNewGeometry')
            g.location=(-1200,0)
            no=nt.nodes.new('ShaderNodeTexNoise')
            no.location=(-980,0)
            no.inputs['Scale'].default_value=155.
            no.inputs['Detail'].default_value=3.4
            nt.links.new(g.outputs['Position'],no.inputs[0])
            mix=nt.nodes.new('ShaderNodeMixRGB')
            mix.location=(-690,290)
            mix.inputs[1].default_value=(*(u*.48 for u in col),1.)
            mix.inputs[2].default_value=(*(u*1.44 for u in col),1.)
            nt.links.new(no.outputs[0],mix.inputs[0])
            nt.links.new(mix.outputs[0],bs.inputs['Base Color'])
            relief=nt.nodes.new('ShaderNodeBump')
            relief.location=(-460,-180)
            relief.inputs['Distance'].default_value=.0012
            relief.inputs['Strength'].default_value=.39
            nt.links.new(no.outputs[0],relief.inputs['Height'])
            nt.links.new(relief.outputs[0],bs.inputs['Normal'])
            m.materials.append(mat)
        m.polygons.foreach_set('material_index',np.asarray(self.indices,dtype='i'))
        m.update()
        assert not m.validate()
        obj=bpy.data.objects.new('V59 • Voies • éclats de granite et joints végétalisés',m)
        coll.objects.link(obj)
        return obj.name


def joindre(s, coll, p, traces, route, dessus, base, sable, normal, distances):
    rng = np.random.default_rng(5901)
    n = len(route)
    dg = bpy.context.evaluated_depsgraph_get()
    lot = Detail()
    effectifs = Counter()
    retraits = Counter()
    poses = []
    espaces = defaultdict(list)
    groupe = np.repeat(np.arange(len(p)//n),n)
    # Les terrassements volontairement nus et les réseaux hydrauliques restent libres.
    ok = sable & (normal[:,2]>.91) & (base>dessus+.0045) & (distances>.008) & (distances<.142)
    indices = np.flatnonzero(ok)
    rng.shuffle(indices)
    for i in indices[:1050]:
        k = int(route[i % n])
        r = traces[k]
        if r['surface'] in ('dirt','compacted','unpaved','pebblestone','wood','rock','concrete'):
            continue
        if r['nom'] in ('Chemin des Remparts', 'Impasse de la Tour Boucle'):
            continue
        x,y = p[i,:2]
        z = float(base[i])
        d = float(distances[i])
        plantes = groupe[i] in (3,4,5,12) and r['nom']!='Grande Rue' and lot.r.random()<.36
        trame = min(.028 if plantes else .065, .75*d)
        if not plantes and d<.011:
            continue
        c = V((x,y,z))
        cle = (math.floor(x*4), math.floor(y*4))
        if any((c-point).length<.02+rad+trame for a in (-1,0,1) for b in (-1,0,1)
               for point,rad in espaces.get((cle[0]+a,cle[1]+b),[])):
            continue
        # Le fragment est ancré au niveau du lit de pose, jamais contre une marche ou un obstacle.
        trouve,pt,nor,_,o,_ = s.ray_cast(dg, c+Z*.63, -Z, distance=.66)
        if not trouve or famille(o)!=0 or abs(pt.z-z)>.001:
            retraits['masque_ou_hors_voirie'] += 1
            continue
        direction = lot.r.uniform(-math.pi,math.pi)
        w = V(normal[i]).normalized()
        u = V((math.cos(direction),math.sin(direction),0))
        v = w.cross(u).normalized()
        u = v.cross(w).normalized()
        if plantes:
            lot.coussin(c,u,v,w,trame)
            typ = 'mousse'
        else:
            lot.eclat(c,u,v,w,trame,lot.r.randrange(5),min(.011,.27*trame+.003))
            typ = 'eclat'
        espaces[cle].append((c,trame))
        effectifs[typ] += 1
        poses.append([r['id'],typ,*[round(float(t),4) for t in c],round(trame,4)])
    obj = lot.finir(coll)
    return dict(objet=obj, figures=len(lot.faces), sondes_eligibles=len(indices),
                non_poses=dict(retraits), compte=dict(effectifs),
                format_pose=['id','nature','x','y','z','rayon_m'], poses=poses)


def construire(s,coll):
    assert s==bpy.context.scene and s.frame_current==398
    print('Voies • calcul du champ d’usure',flush=True)
    traces, xyz, tang, largeurs, route, longueurs = voies()
    champ = carte(xyz,largeurs)
    substitutions = actualiser(s, champ)
    print('Voies • matériaux locaux',substitutions['objets_locaux'],flush=True)
    p = sondes(xyz,tang,largeurs)
    q,index = voisins(traces,xyz,route)
    alt,code,dessus,base,sable,normal,distance,comptes = sonder(s,np.vstack([p,q]))
    stats = bilan(traces,xyz,route,longueurs,p,alt[:len(p)],code[:len(p)])
    stats['contre_epreuve']=rapprocher(xyz,q,index,alt,code)
    print('Voies • contrôles axe / profil / étudiés',stats['points_sur_axe'],stats['points_sur_profil'],stats['points'],flush=True)
    ajouts = joindre(s,coll,p,traces,route,dessus[:len(p)],base[:len(p)],sable[:len(p)],normal[:len(p)],distance[:len(p)])
    print('Voies • compléments',ajouts['compte'],flush=True)
    bpy.context.view_layer.update()
    return dict(audit=stats, objets_sondes=comptes, reprises=substitutions, joints=ajouts,
                sources=['voies-axes.json','R117','R192','R255','R257','R264','R295','P224','P444'],
                portee="Schéma d’usure interprété d’après le réseau historique du projet et les photographies. La carte intégrée distingue le passage et les rives par largeur et altitude. Les fragments de granite occupent des joints ouverts repérés sur le lit de pose. Les profils antérieurs restent en place.")

