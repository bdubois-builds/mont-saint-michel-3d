"""Support à géométrie continue. Une seule joue à toute rupture de hauteur."""
from shapely import LineString,union_all,polygonize,get_parts,orient_polygons,constrained_delaunay_triangles
from mailles import *
def support(zones):
    lit=Lot()
    traits=[p.exterior for p,h in zones.values()]
    traits.extend(LineString([(i,-15),(i,20)])for i in range(0,36))
    traits.extend(LineString([(-2,i),(37,i)])for i in range(-10,19))
    graphe=union_all(traits,grid_size=.0001)
    cellules=polygonize(get_parts(graphe))
    rives=defaultdict(list);cotes=defaultdict(set);surfaces=Counter()
    def dessus(a,k):
        return round(zones[k][1](*a)-.0105,7)
    # Triangulation de toutes les régions sur le même graphe, y compris les nez de marche.
    for p in cellules.geoms:
        q=p.representative_point()
        k=next((k for k,(g,h) in zones.items() if g.covers(q)),None)
        if not k:continue
        surfaces[k]+=p.area
        for t in constrained_delaunay_triangles(p).geoms:
            xy=list(orient_polygons(t).exterior.coords)[:-1]
            lit.face([lit.commun(a,dessus(a,k))for a in xy],'mortier')
            lit.face([lit.commun(a,76.)for a in reversed(xy)],'mortier')
            for i,a in enumerate(xy):
                b=xy[i-1];rives[min(a,b),max(a,b)].append(k)
                cotes[a].add(dessus(a,k))
    for k,(g,h) in zones.items():
        assert abs(g.area-surfaces[k])<.001
    for (a,b),ks in rives.items():
        if len(ks)==2 and ks[0]==ks[1]:continue
        assert len(ks)<=2
        def tranche(p):
            z=[dessus(p,k)for k in ks]
            if len(ks)==1:z.append(76.)
            return [lit.commun(p,j)for j in sorted(set(z)|{i for i in cotes[p]if min(z)<i<max(z)})]
        face=tranche(a)+tranche(b)[::-1]
        if len(face)>2:lit.face(face,'mortier')
    lit.nb=1;lit.controle()
    return lit

