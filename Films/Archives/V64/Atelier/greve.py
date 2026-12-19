"""Les Fanils, F13. Relever l'accotement et raccorder les granulats au sable humide.

La grève est le maillage de terrain existant. Les cotes des deux voies,
les pavés et le niveau de la baie ne sont pas modifiés. Le profil de
raccord est une hypothèse, inspirée par remparts-tours_008.jpg.
"""
from math import sin, cos, tau
from random import Random
import bpy
import numpy as np
from mathutils.bvhtree import BVHTree

TERRE = 'Versants et grève du Mont'
VOIES = 'Pavés et marches • réseau public'
POIDS = 'V64 • Granulats de rive'


def points(o):
    xyz = np.empty((len(o.data.vertices), 3), 'f4')
    o.data.vertices.foreach_get('co', xyz.ravel())
    m = np.array(o.matrix_world)
    return xyz @ m[:3, :3].T + m[:3, 3]


def bande(xyz):
    x,y,z = xyz.T
    return (x > -47) & (x < -13) & (y > -123) & (y < -108) & (z > 5.92) & (z < 8.65)


def adoucir(t):
    t = np.clip(t,0.,1.)
    return t*t*(3.-2.*t)


def limite(p):
    x,y,z = p
    # Raccord progressif avant l'eau, le mur de l'Avancée et la porte.
    return adoucir(min((x+45.6)/3.,(-14.1-x)/3.,(y+122.6)/1.65,
                       (-109.4-y)/1.6,(z-6.04)/.48,(8.52-z)/.30))


def triangles(o, xyz, dessus=False):
    # Réduire la construction des arbres aux seules faces du secteur.
    tri = o.data.loop_triangles
    faces = np.empty((len(tri),3),'i4')
    tri.foreach_get('vertices',faces.ravel())
    sel = faces[bande(xyz)[faces].any(axis=1)]
    a,b,c = xyz[sel].transpose(1,0,2)
    if dessus:
        # Exclure les joues verticales, les affleurements disjoints et les
        # triangles de découpe de surface nulle.
        n = np.cross(b-a,c-a)
        sel = sel[(n[:,2] > .000002) & (n[:,2] > .8*np.linalg.norm(n,axis=1))]
    return sel


def arbre(v, f):
    idx, ti = np.unique(f.ravel(),return_inverse=True)
    return BVHTree.FromPolygons(v[idx].tolist(),ti.reshape(-1,3).tolist(),all_triangles=True)


def profil(voie):
    v = points(voie)
    f = triangles(voie,v,True)
    assert len(f)>100
    plat = arbre(v*[1,1,0],f)
    # Chaque triangle définit la cote et le dévers de sa rive. Borner
    # l'extrapolation dans la pointe du Y, où les dévers changent de sens.
    a,b,c = v[f].transpose(1,0,2)
    n = np.cross(b-a,c-a)
    pente = -n[:,:2]/n[:,2,None]
    def hauteur(p):
        x,y,z = p
        q,_,k,d = plat.find_nearest((x,y,0.))
        h = a[k,2]+(np.array(q[:2])-a[k,:2])@pente[k]
        talus = np.clip((p[:2]-q[:2])@pente[k],-.048,.024)
        return float(d),float(h+talus)
    # Bords libres du réseau, mesurés au milieu de chaque arête. Réunir
    # les sommets de coordonnées identiques séparés par la découpe UV.
    _,ids = np.unique(v.round(3),axis=0,return_inverse=True)
    edges = np.vstack((f[:,[0,1]],f[:,[1,2]],f[:,[2,0]]))
    _,pos,nb = np.unique(np.sort(ids.ravel()[edges],axis=1),axis=0,
                         return_index=True,return_counts=True)
    rives = v[edges[pos[nb==1]]]
    pts = rives.mean(axis=1)
    l = np.linalg.norm(rives[:,0]-rives[:,1],axis=1)
    pts = np.array([p for p,d in zip(pts,l) if d>.035 and limite(p)>.999])
    assert len(pts)>70
    return hauteur,pts


def mesurer(sol, pts):
    dz = []
    for x,y,z in pts:
        p = sol.ray_cast((x,y,11.),(0,0,-1),7.)[0]
        assert p is not None
        dz.append(z-p.z)
    return dict(zip(['min_m','mediane_m','p95_m','max_m'],
                    [round(float(v),4) for v in np.percentile(dz,[0,50,95,100])]))


def reprise(relief,voie):
    hauteur,rives = profil(voie)
    v = points(relief)
    f = triangles(relief,v)
    avant = mesurer(arbre(v,f),rives)
    granulats = np.zeros(len(v),'f4')
    modification = np.zeros(len(v))
    for k in np.flatnonzero(bande(v)):
        p = v[k]
        w = limite(p)
        if w==0:
            continue
        d, niveau = hauteur(p)
        if d>2.3 or abs(niveau-p[2])>.66:
            continue
        # Sur les dalles de 60 cm, le lit s'arrête quelques centimètres
        # sous la voie. Ne pas projeter la grève par-dessus le chemin.
        target = niveau-.033-.046*d
        modification[k] = w*adoucir((2.25-d)/1.72)*(target-p[2])
        granulats[k] = w*adoucir((1.20-d)/.89)
    v[:,2] += modification
    sol = arbre(v,f)
    apres = mesurer(sol,rives)
    assert apres['p95_m']<avant['p95_m']*.5 and apres['min_m']>-.010, (avant,apres)
    M = np.linalg.inv(np.array(relief.matrix_world))
    for k in np.flatnonzero(modification):
        relief.data.vertices[k].co = M[:3,:3]@v[k]+M[:3,3]
    relief.data.update()
    rapport = dict(sommets=int(np.count_nonzero(modification)),rives=len(rives),
                   denivele_avant=avant,denivele_apres=apres,
                   delta_max_m=round(float(abs(modification).max()),4))
    return rapport,granulats,sol,hauteur

def melange(sable):
    """Conserver les noeuds de marée, y compris l'humidité de l'estran."""
    m = sable.copy()
    m.name = 'V64 • Grève • Béton lavé et langue de sable'
    m.use_nodes = True
    m.diffuse_color = (.166,.149,.122,1.)
    t = m.node_tree
    sortie = next(n for n in t.nodes if n.type=='OUTPUT_MATERIAL' and n.is_active_output)
    estran = sortie.inputs['Surface'].links[0].from_socket
    def noeud(nom,x,y):
        n = t.nodes.new('ShaderNode'+nom)
        n.location = (x,y)
        return n
    def lier(prise,entree):
        t.links.new(prise,entree)
    mix = noeud('MixShader',480,-180)
    sable = noeud('Attribute',-1600,-510)
    sable.attribute_name = POIDS
    coord = noeud('NewGeometry',-1600,-820).outputs['Position']
    def bruit(y,frequence):
        n = noeud('TexNoise',-1320,y)
        n.inputs['Scale'].default_value = frequence
        n.inputs['Detail'].default_value = 3.6
        lier(coord,n.inputs['Vector'])
        return n.outputs['Fac']
    def palette(val,x,y,tons):
        n = noeud('ValToRGB',x,y)
        rampe = n.color_ramp
        for j,(p,c) in enumerate(tons):
            a = rampe.elements[j] if j<2 else rampe.elements.new(p)
            a.position = p
            a.color = (*c,1.)
        lier(val,n.inputs['Fac'])
        return n.outputs[0]
    def produit(x,y,a,b):
        n = noeud('MixRGB',x,y)
        n.blend_type='MULTIPLY'
        n.inputs[0].default_value=1.
        lier(a,n.inputs[1]);lier(b,n.inputs[2])
        return n.outputs[0]
    eau = bruit(-440,1.29)
    gravier = bruit(-820,61.)
    grains = bruit(-1210,205.)
    # Laisser des poches de sable entre les gravillons en lisière.
    prop = noeud('Math',-1010,-350)
    prop.operation='ADD'
    lier(sable.outputs['Fac'],prop.inputs[0]);lier(eau,prop.inputs[1])
    trans = noeud('MapRange',-540,-320)
    trans.inputs['From Min'].default_value=.70
    trans.inputs['From Max'].default_value=1.28
    trans.clamp=True
    lier(prop.outputs[0],trans.inputs[0])
    lier(trans.outputs[0],mix.inputs[0])
    lier(estran,mix.inputs[1])
    base = palette(eau,-960,-670,[(.21,(.067,.059,.046)),(.70,(.19,.178,.150))])
    grains_c = palette(gravier,-960,-960,[(.23,(.31,.32,.32)),(.60,(1.16,1.16,1.17)),(.73,(1.8,1.84,1.89))])
    eclats = palette(grains,-960,-1240,[(.28,(.39,.41,.42)),(.71,(1.55,1.52,1.49))])
    nuance = produit(-355,-755,produit(-580,-755,base,grains_c),eclats)
    bs = noeud('BsdfPrincipled',66,-592)
    lier(nuance,bs.inputs['Base Color'])
    bs.inputs['Roughness'].default_value=.69
    bump = noeud('Bump',-340,-1070)
    bump.inputs['Distance'].default_value=.0037
    bump.inputs['Strength'].default_value=.54
    lier(produit(-590,-1180,gravier,grains),bump.inputs['Height'])
    lier(bump.outputs[0],bs.inputs['Normal'])
    lier(bs.outputs[0],mix.inputs[2])
    lier(mix.outputs[0],sortie.inputs['Surface'])
    sortie.location=(725,-180)
    return m


def accotement(m,granulats):
    materiaux = {v.name:k for k,v in enumerate(m.materials) if v}
    gres = materiaux['Passerelle • gres']
    bord = materiaux['Pavage • sol stabilisé']
    index = len(m.materials)
    m.materials.append(melange(m.materials[gres]))
    champ = m.attributes.new(POIDS,'FLOAT','POINT')
    champ.data.foreach_set('value',granulats)
    n = 0
    # Fond de sable identique à la périphérie, avec poids ramené à zéro.
    # Éviter d'écrire dans les autres secteurs du même objet.
    for p in m.polygons:
        if p.material_index not in (gres,bord):
            continue
        if any(granulats[v]>0 for v in p.vertices):
            p.material_index=index
            n+=1
    assert n>230
    m.update()
    return n


def galets(a,sol,hauteur):
    """Éclats de grès et galets de l'estran sur les deux côtés de la rive."""
    r = Random(6413)
    verts,faces,indices = [],[],[]
    poses = []
    def face(ix,mat):
        faces.append(ix)
        indices.append(mat)
    for _ in range(72):
        x,y = r.uniform(-43.,-31.),r.uniform(-119.1,-110.75)
        for _ in range(r.randrange(4,18)):
            px,py = r.gauss(x,.36),r.gauss(y,.25)
            q,n,_,_ = sol.ray_cast((px,py,11.),(0.,0.,-1.),7.)
            if q is None or n.z<.89 or limite(q)<.9:
                continue
            d,h = hauteur(np.asarray(q))
            if not .53<d<1.95 or abs(h-q.z)>.31:
                continue
            rayon = .014+.058*r.random()**2
            if any((px-x0)**2+(py-y0)**2 < (r0+rayon)**2 for x0,y0,r0 in poses):
                continue
            poses.append((px,py,rayon))
            k = len(verts)
            c = r.randrange(5,9)
            angle = r.random()*tau
            mat = r.randrange(4)
            z = r.uniform(.18,.56)
            b = r.uniform(.5,.91)
            for j in range(3):
                for i in range(c):
                    t = angle + tau*i/c
                    e = rayon*(.87,1.,.66)[j]*r.uniform(.84,1.)
                    dx,dy = cos(t)*e,sin(t)*e*b
                    dz = -(dx*n.x+dy*n.y)/n.z + rayon*(-.6,z*.35,z)[j]
                    verts.append((px+dx,py+dy,q.z+dz))
            face(tuple(range(k+c-1,k-1,-1)),mat)
            face(tuple(range(k+2*c,k+3*c)),mat)
            for u in (k,k+c):
                for i in range(c):
                    f,g = u+i,u+(i+1)%c
                    face((f,g,g+c,f+c),mat)
    assert len(poses)>45
    nom = 'V64 • Grève • Éclats de grès et galets'
    mesh = bpy.data.meshes.new(nom)
    mesh.from_pydata(verts,[],faces)
    for i,c in enumerate([(.087,.069,.054),(.054,.048,.041),(.133,.125,.106),(.197,.160,.118)]):
        m = bpy.data.materials.new('V64 • Galet %d' % (i+1))
        m.use_nodes=True
        m.diffuse_color=(*c,1)
        bs=next(n for n in m.node_tree.nodes if n.type=='BSDF_PRINCIPLED')
        bs.inputs['Base Color'].default_value=(*c,1.)
        bs.inputs['Roughness'].default_value=.49
        mesh.materials.append(m)
    mesh.polygons.foreach_set('material_index',np.array(indices,'i4'))
    mesh.polygons.foreach_set('use_smooth',np.ones(len(indices),bool))
    mesh.update()
    assert not mesh.validate()
    a.coll.objects.link(bpy.data.objects.new(nom,mesh))
    return len(poses)


def construire(a):
    relief = a.murs(TERRE)
    bilan,granulats,sol,hauteur = reprise(relief,a.obj(VOIES))
    bilan['faces_de_transition'] = accotement(relief.data,granulats)
    bilan['galets'] = galets(a,sol,hauteur)
    return bilan
