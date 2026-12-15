"""Lisière occidentale. Seuls les points des quatre plantations changent."""
def appliquer(s):
    import bpy, math, random
    from mathutils import Vector, kdtree, bvhtree
    if 'lisiere_saint_aubert_v20' in s:
        return dict(s['lisiere_saint_aubert_v20'])
    rng = random.Random(20446)
    sol = s.objects['Versants et grève du Mont']
    dg = bpy.context.evaluated_depsgraph_get()
    terrain = bvhtree.BVHTree.FromObject(sol, dg)
    verts = {i for i,m in enumerate(sol.data.materials) if m.name.startswith('Versants •')}
    # Les bâtiments, marches et murets restent dégagés jusque dans les retours.
    limites = []
    for nom in ('Murets, terrasses et garde-corps', 'Tribunes et bâtiments monastiques',
                'Pavés et marches • réseau public', 'Tours, échauguettes et clochetons',
                '103   Maison', 'Chapelle Saint-Aubert', 'Fontaine Saint-Aubert'):
        o = s.objects[nom]
        limites.append((bvhtree.BVHTree.FromObject(o,dg), o.matrix_world.inverted()))
    # Dans la scène de tournage la carte de promenade est externe. Se protéger
    # sur les bords réels du dallage et les talus, sans dépendance au fichier.
    for o in s.objects:
        if o.type == 'MESH' and o.name.startswith(('Pierres de sentier •', 'Talus de raccordement • sentiers', 'Placettes •')):
            limites.append((bvhtree.BVHTree.FromObject(o,dg), o.matrix_world.inverted()))

    def libre(p, largeur, hauteur):
        x,y,z = p
        if not (-132<x<-69 and -8<y<82 and 9.7<z<49):
            return False
        rayon = 1.16*largeur + .11*hauteur
        if x < -114+rayon and 47-rayon<y<69+rayon and z<20+rayon:
            return False
        centre = p+Vector((0,0,.65*hauteur))
        encombrement = math.hypot(rayon,.84*hauteur)+.14
        return all(arbre.find_nearest(inv@centre, encombrement)[0] is None for arbre,inv in limites)

    massifs = [s.objects['Broussailles %d'%i].data for i in range(4)]
    ajout = [[] for m in massifs]
    positions = [v.co.copy() for m in massifs for v in m.vertices]
    existants = kdtree.KDTree(len(positions))
    for i,p in enumerate(positions):
        existants.insert(p,i)
    existants.balance()
    nouveaux = []
    details = variations = 0
    for m in massifs:
        taille = m.attributes['taille'].data
        haie = m.attributes['haie'].data
        for i,v in enumerate(m.vertices):
            p = v.co.copy()
            a,b,h = taille[i].vector
            if not libre(p, max(a,b), h):
                continue
            # Grouper certaines couronnes, ouvrir d'autres en bordure des dalles.
            u = rng.uniform(.95,1.39)
            w = rng.uniform(.86,1.18)
            t = rng.uniform(.78,1.23)
            if libre(p, max(a*u,b*w),h*t):
                taille[i].vector = a*u,b*w,h*t
                variations += 1
            if not haie[i].value:
                haie[i].value = True
                details += 1
            # Petits rejets le long des courbes de niveau, ancrés par lancer vertical.
            if a<.55 or rng.random()>.87 or p.z>44:
                continue
            _,n,_,_ = terrain.ray_cast((p.x,p.y,90.),(0,0,-1))
            if n is None:
                continue
            angle = math.atan2(n.x,-n.y) + rng.choice((0.,math.pi))
            for k in range(rng.randint(2,5)):
                ang = angle + rng.uniform(-.77,.77) + (math.pi if k%2 else 0.)
                dist = a*rng.uniform(.64,1.18) + k*.58
                q,n,face,_ = terrain.ray_cast((p.x+dist*math.cos(ang), p.y+dist*math.sin(ang),90.),(0,0,-1))
                if q is None or n.z<.48 or abs(q.z-p.z)>1.45 or sol.data.polygons[face].material_index not in verts:
                    continue
                r = min(1.44,a*rng.uniform(.52,.95))
                sy,sz = r*rng.uniform(.53,.92), r*rng.uniform(.55,.95)
                q.z -= .08*sz
                if not libre(q,r,sz) or existants.find(q)[2] < max(.61,.85*r):
                    continue
                if any((q-prev).length<.68*(rr+r) for prev,rr in nouveaux):
                    continue
                nouveaux.append((q,r))
                ajout[rng.randrange(4)].append((q,(r,sy,sz),ang))
    for m, groupe in zip(massifs,ajout):
        depart = len(m.vertices)
        if groupe:
            m.vertices.add(len(groupe))
            for j,(p,taille,angle) in enumerate(groupe,depart):
                m.vertices[j].co = p
                m.attributes['taille'].data[j].vector = taille
                m.attributes['inclinaison'].data[j].vector = (0.,0.,angle)
                m.attributes['haie'].data[j].value = True
                if 'Hors séjour' in m.attributes:
                    m.attributes['Hors séjour'].data[j].value = True
        m.update()
    bilan = dict(haies=details, variations=variations, rejets=len(nouveaux))
    s['lisiere_saint_aubert_v20'] = bilan
    return bilan
