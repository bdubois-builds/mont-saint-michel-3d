"""Claveaux et jouées des onze grandes arcades du chœur, en mètres.

Les axes suivent planchoeur.P (Corroyer, fig. 17). Le profil est prélevé sur
chaque arc déjà assemblé afin de conserver la portée et les pénétrations.
"""
import bpy
import numpy as np

P = [(0.,5.),(3.75,5.),(7.25,5.),(9.99,5.),(12.41,3.68),(13.79,1.364)]
P = np.array(P+[(x,-y) for x,y in reversed(P)])
MARQUE = 'msm_ogival_choeur'
PREFIXE = 'Chœur • appareil de la grande arcade '


def _contour(me):
    # Dans la première bande de pierre de taille, la voussure entière est
    # encore un seul solide à 49 sections de 64 sommets, sans lit radial.
    ids = np.empty(len(me.polygons),np.int32)
    me.polygons.foreach_get('material_index',ids)
    taille = next(i for i,m in enumerate(me.materials) if m.name.startswith('Taille fine • granit'))
    chaux = next(i for i,m in enumerate(me.materials) if m.name.startswith('Joints clairs •'))
    granit = next(i for i,m in enumerate(me.materials) if m.name.startswith('Granit blond •'))
    debut = int(np.flatnonzero(ids==taille)[0])
    fin = debut+3074
    if not np.all(ids[debut:fin]==taille) or ids[fin]!=chaux:
        raise ValueError('Section des claveaux inattendue sur '+me.name)
    i = min(me.polygons[debut].vertices)
    pts = np.empty(3*len(me.vertices),np.float32)
    me.vertices.foreach_get('co',pts)
    arc = pts.reshape(-1,3)[i:i+49*64].reshape(49,64,3)
    return arc, (taille,granit,chaux),debut,fin,i


def _section(rows):
    # Interpoler les coordonnées normales dans chaque section, y compris
    # sur l’onglet de la clef. Relever un listel fin du côté de l’extrados.
    c = rows[:,0,(0,2)]
    u = (rows[:,31,(0,2)]-c)/.427
    t = np.linalg.norm(rows[0,:32][:,(0,2)]-c[0],axis=1)
    y = rows[0,:32,1]
    if not np.allclose([t[-1],y[0],y[-1]],[.427,.008262,.280908],atol=.0001):
        raise ValueError('Profil de voussure non reconnu')
    demi = np.vstack((np.column_stack((t,y))[:-1],
                      [(.368,.282),(.374,.287),(.377,.303),(.381,.307),
                       (.395,.307),(.400,.303),(.403,.292),(.412,.282),(.427,y[-1])]))
    profil = np.vstack((demi,demi[::-1]*(1.,-1.)))
    # Normales d’onglet. Le profil source tourne en sens horaire.
    v = np.roll(profil,-1,axis=0)-profil
    n = v[:,::-1]*(-1,1)/np.linalg.norm(v,axis=1)[:,None]
    a = np.roll(n,1,axis=0)
    normales = (a+n)/(1+(a*n).sum(axis=1)[:,None])
    return c,u,profil,normales


class _Appareil:
    def __init__(self,indice):
        p,q = P[indice],P[indice+1]
        self.portee = float(np.linalg.norm(q-p))
        x,y = (q-p)/self.portee
        self.base = np.array(((x,-y,0.),(y,x,0.),(0.,0.,1.)))
        self.centre = np.r_[.5*(p+q),0.]
        self.points,self.faces,self.mats,self.tons = [],[],[],[]
        self.rng = np.random.default_rng(69077+indice)

    def ajouter(self,rangs,mat,ton):
        debut = len(self.points)
        n = len(rangs[0])
        for j,ligne in enumerate(rangs):
            i = debut+j*n
            self.points.extend(ligne)
            if j:
                for k in range(n):
                    a,b = i+k,i+(k+1)%n
                    self.faces.append((a-n,b-n,b,a))
        self.faces.append(tuple(range(debut+n-1,debut-1,-1)))
        self.faces.append(tuple(range(i,i+n)))
        nb = (len(rangs)-1)*n+2
        self.mats.extend([mat]*nb)
        self.tons.extend([ton]*nb)

    def claveaux(self,c,u,profil,normales):
        # La chaux occupe tout le noyau antérieur. Le chant de chaque
        # pierre descend à 1 mm au joint et remonte sur un petit chanfrein.
        def ligne(position,rehaut):
            i = min(47,int(position))
            k = position-i
            centre = c[i]*(1.-k)+c[i+1]*k
            axe = u[i]*(1.-k)+u[i+1]*k
            x,y = (profil+rehaut*normales).T
            p = centre+axe*x[:,None]
            return np.column_stack((p[:,0],y,p[:,1]))[::-1]
        for i in range(0,48,3):
            ep = self.rng.uniform(.00425,.0053)
            lignes = [ligne(i+.032,.0012),ligne(i+.076,ep),
                      ligne(i+1,ep),ligne(i+2,ep),
                      ligne(i+2.924,ep),ligne(i+2.968,.0012)]
            self.ajouter(lignes,0,self.rng.triangular(-.252,-.036,.196))

    def ecoincons(self,c,u):
        # Au départ la maçonnerie de la travée s’arrêtait en escalier.
        # Ajuster les lits à la courbe réelle et les prolonger jusqu’au
        # milieu du faisceau de piles, de part et d’autre de la voussure.
        courbe = c[:25]+.414*u[:25]
        def dedans(z):
            return float(np.interp(z,courbe[:,1],courbe[:,0],right=0.))
        def borner(poly,x,signe):
            ret = []
            for i,p in enumerate(poly):
                q = poly[i-1]
                a,b = (p[0]-x)*signe,(q[0]-x)*signe
                if a*b<0:
                    ret.append((x,q[1]+(p[1]-q[1])*b/(b-a)))
                if a>=0:
                    ret.append(p)
            return ret
        nb = 0
        limite = self.portee*.5-.025
        for cote in (-1,1):
            haut = 10.190
            while haut>courbe[0,1]+.06:
                bas = max(courbe[0,1]+.018,haut-self.rng.uniform(.286,.355))
                z0,z1 = bas+.0035,haut-.0035
                largeur = .624
                decal = self.rng.uniform(.15,.55)
                # Au-dessus de la clef le calepinage passe sans rupture
                # d'un côté à l'autre. Dans le lit de clef, tailler le V.
                d,e = dedans(z0),dedans(z1)
                if z0>=courbe[-1,1]:
                    contours = [[(-limite,z0),(limite,z0),(limite,z1),(-limite,z1)]]
                else:
                    bord = [(d,z0)]+[(x,z) for x,z in courbe if z0<z<z1]
                    if z1>courbe[-1,1]:
                        contours = [[(-limite,z0)]+[(-x,z)for x,z in bord]
                                    +bord[-2::-1]+[(limite,z0),(limite,z1),(-limite,z1)]]
                    else:
                        droite = [(d,z0),(limite,z0),(limite,z1),(e,z1)]+bord[:0:-1]
                        contours = [droite,[(-x,z)for x,z in droite[::-1]]]
                for contour in contours:
                    for a in np.arange(-limite-decal,limite,largeur):
                        poly = borner(borner(contour,a+.0035,1),a+largeur-.0035,-1)
                        if len(poly)<3:
                            continue
                        poly = np.array(poly)
                        if np.any(poly[:,0]>limite+.0001):
                            continue
                        # Éviter les esquilles lors d’une coupe rasante.
                        if min(np.ptp(poly,axis=0))<.014:
                            continue
                        def plan(d):
                            return [(x,d,z) for x,z in poly]
                        d = cote*self.rng.uniform(.241,.249)
                        fond = cote*.194
                        self.ajouter([plan(max(d,fond)),plan(min(d,fond))],
                                     1,self.rng.triangular(-.285,-.045,.210))
                        nb += 1
                haut = bas
        return nb

    def assembler(self,nom,source,mats):
        m = bpy.data.meshes.new(nom)
        pts = np.array(self.points)@self.base.T+self.centre
        m.from_pydata(pts.tolist(),[],self.faces)
        m.update()
        if m.validate() or len(m.polygons)!=len(self.mats):
            raise ValueError('Topologie à contrôler sur '+nom)
        for mat in mats:
            m.materials.append(mat)
        m.polygons.foreach_set('material_index',np.asarray(self.mats,np.int32))
        m.attributes.new('Nuance','FLOAT','FACE').data.foreach_set('value',np.asarray(self.tons,np.float32))
        # Dépliage métrique dans le plan tangent de chaque face.
        axes = np.empty(len(m.polygons)*3,np.float32)
        m.polygons.foreach_get('normal',axes)
        a = axes.reshape(-1,3)
        ref = np.eye(3)[np.argmin(np.abs(a),axis=1)]
        h = np.cross(ref,a)
        h /= np.linalg.norm(h,axis=1)[:,None]
        k = np.cross(a,h)
        uv = m.uv_layers.new(name='Pierre en mètres',do_init=False)
        ids = np.repeat(np.arange(len(self.faces)),list(map(len,self.faces)))
        v = np.empty(len(m.loops),np.int32)
        m.loops.foreach_get('vertex_index',v)
        coords = np.column_stack([(pts[v]*t[ids]).sum(axis=1) for t in (h,k)])
        uv.data.foreach_set('uv',coords.astype(np.float32).ravel())
        m.update()
        objet = bpy.data.objects.new(nom,m)
        source.users_collection[0].objects.link(objet)
        objet.parent = source
        return len(m.polygons)


def appliquer():
    sc = bpy.context.scene
    bilan = dict(travees=0,naissances=0,claveaux=0,pierres_ecoincons=0,faces_ajoutees=0)
    for i in range(11):
        o = sc.objects[f'Élévation {i:02d} • grande arcade, triforium et verrière']
        if o.get(MARQUE):
            continue
        arr,indices,a,b,premier = _contour(o.data)
        g = _Appareil(i)
        local = (arr-g.centre)@g.base
        c,u,profil,normales = _section(local)
        # L’onglet du premier segment laissait un jour triangulaire au
        # contact de chaque montant. Rendre la coupe horizontale et loger
        # le noyau de chaux de 2 mm dans le dernier lit du piédroit.
        for j in (0,48):
            niveau = float(c[j,1])
            if abs(niveau - (7.315 if g.portee<3. else 6.898))>.0001:
                raise ValueError('Naissance hors repère sur '+o.name)
            for k in range(premier+j*64,premier+(j+1)*64):
                o.data.vertices[k].co.z = niveau-.002
            u[j,1] = 0.
        g.claveaux(c,u,profil,normales)
        bilan['pierres_ecoincons'] += g.ecoincons(c,u)
        mat = o.data.materials
        bilan['faces_ajoutees'] += g.assembler(PREFIXE+f'{i:02d}',o,[mat[k] for k in indices[:2]])
        # Réaffectation circonscrite au seul noyau de la grande arcade.
        for j in range(a,b):
            o.data.polygons[j].material_index = indices[2]
        o.data.update()
        o[MARQUE] = True
        bilan['travees'] += 1
        bilan['claveaux'] += 16
        bilan['naissances'] += 2
    return bilan


def sonder(observer=None):
    """Contrôler les raccords sur les volumes d’origine, même sans leurs parements.

    Les piles contiguës et les pierres rapportées ne peuvent pas masquer un
    défaut du noyau dans ce contrôle. L'unité de travail est le mètre.
    """
    from mathutils import Vector
    from mathutils.bvhtree import BVHTree
    resultats = {}
    for i in range(11):
        o = bpy.context.scene.objects[f'Élévation {i:02d} • grande arcade, triforium et verrière']
        m = o.data
        verts = np.empty(len(m.vertices)*3,np.float32)
        m.vertices.foreach_get('co',verts)
        tri = np.empty(len(m.loop_triangles)*3,np.int32)
        m.loop_triangles.foreach_get('vertices',tri)
        g = _Appareil(i)
        niveau = 7.315 if g.portee<3. else 6.898
        p = (verts.reshape(-1,3)-g.centre)@g.base
        t = tri.reshape(-1,3)
        t = t[(p[t,2].min(axis=1)<niveau+.013)&(p[t,2].max(axis=1)>niveau-.013)]
        bvh = BVHTree.FromPolygons(p,t,all_triangles=True)
        d = Vector((0.,1.,0.))
        for j,signe in enumerate((-1,1)):
            x = signe*(g.portee/2-.237)
            ouverts = 0
            for k in range(422):
                u = x+(k-210.5)*.001
                for l in range(48):
                    z = niveau+(l-23.5)*.0005
                    if bvh.ray_cast(Vector((u,-.5,z)),d,1.)[0] is None:
                        ouverts += 1
                        if observer is not None:
                            observer(i,j,k,l)
            resultats[f'{i:02d}-{"G" if not j else "D"}'] = ouverts
    return dict(rayons=len(resultats)*422*48,traversants=sum(resultats.values()),detail=resultats)
