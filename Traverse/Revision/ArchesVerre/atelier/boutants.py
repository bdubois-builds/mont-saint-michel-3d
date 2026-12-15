"""Arcs-boutants du chœur de Traverse-Drone, reprise dans le repère de chaque volée."""
from math import cos, sin, pi, hypot, ceil
from mathutils import Vector
import bpy

NOM = "Chevet • claveaux, chaperons et retombées"
SOURCE = "Arcs-boutants • "
Z = Vector((0., 0., 1.))
# Nu extérieur mesuré sur les élévations aux zones que la fusion du scan
# avait entamées. Recul de l'ancrage, limites gauche et droite sur le nu.
APPUIS = {
    1: (.265,-.227,.227),
    2: (.368, .018,.317),
    4: (.130,-.094,.326),
    9: (-.124,-.308,.084),
    10: (.018,-.096,.315),
}


def repere(o):
    """Axe des deux piles mesuré sur les quatre angles de leurs assises."""
    pts = [o.matrix_world @ v.co for v in o.data.vertices]
    def centre(z):
        q = [p.xy for p in pts if abs(p.z-z)<.0001]
        if len(q)!=4:
            raise ValueError(f"Assise {z} absente sur {o.name}")
        return sum(q,Vector((0,0)))/4
    m, b = centre(91.48), centre(93.62)
    u = (b-m).normalized()
    # L'arête supérieure du premier chaperon commence à 6 cm de l'axe.
    d = .06 - min((p.xy-m).dot(u) for p in pts if abs(p.z-105.98)<.0001)
    if not 3.70<d<3.95:
        raise ValueError(f"Longueur inattendue sur {o.name}")
    return (m-u*d).to_3d(),u.to_3d(),d,d+(b-m).length


class Ouvrage:
    def __init__(self):
        self.verts, self.faces, self.mats = [], [], []
        self.pieces = 0

    def axe(self,ob):
        self.o,self.u,self.m,self.b = repere(ob)
        self.v = self.u.cross(Z)

    def pierre(self, profils, mat=0):
        """Profils successifs dans le plan perpendiculaire au lit de pose."""
        n = len(profils[0])
        debut = len(self.verts)
        for i,section in enumerate(profils):
            for x,y,z in section:
                self.verts.append(self.o+self.u*x+self.v*y+Z*z)
        a = self.verts[debut]
        normal = sum(((p-a).cross(q-a) for p,q in zip(
            self.verts[debut:debut+n-1],self.verts[debut+1:debut+n])), Vector((0,0,0)))
        retour = normal.dot(self.verts[debut+n]-a)<0
        def face(f):
            self.faces.append(f[::-1] if retour else f)
            self.mats.append(mat)
        face(list(range(debut,debut+n))[::-1])
        for k in range(debut+n,len(self.verts),n):
            for i in range(n):
                j = (i+1)%n
                face([k+i-n,k+j-n,k+j,k+i])
        face(list(range(k,k+n)))
        self.pieces += 1

    def volee(self,x0,x1,z0,z1,hausse,xmin,revers=0):
        """Intrados repris de Patine/scripts/chevet.py, dans le repère mesuré."""
        dx,dz = x1-x0,z1-z0
        def intrados(t):
            x = x0+dx*sin(t)
            z = z0-2.06*hausse-.42*sin(t)+(dz-.60)*(1.-cos(t))
            a = dx*cos(t)
            b = -.42*cos(t)+(dz-.60)*sin(t)
            return x,z,-b/hypot(a,b),a/hypot(a,b)

        # Le noyau et les deux boudins existants sont conservés. Un rang de
        # claveaux biaisés dessine le ressaut et le cavet sous le rouleau.
        profil = [(0.,.199),(-.046,.208),(-.075,.231),(-.078,.266),
                  (-.059,.292),(-.032,.310),(.015,.322),(.060,.312),
                  (.081,.298),(.108,.293),(.127,.302),(.153,.314),
                  (.185,.316),(.208,.309),(.218,.286),(.240,.272),(.248,.234),(.11,.217)]
        def rang(t,side):
            x,z,ux,uz = intrados(t)
            # Au voisinage des quatre trumeaux dissymétriques, fondre le
            # profil du côté du vitrage dans le parement existant.
            k = min(1.,max(.24,(x-1.58)/.41)) if side == revers else 1.
            return [(x+(r*k+.10*(1-k))*ux,side*(v*k+.146*(1-k)),
                     z+(r*k+.10*(1-k))*uz) for r,v in profil]

        from math import asin
        a = asin((xmin-x0)/dx)
        n = max(7,round((pi/2-a)*hypot(dx,dz-.60)/.61))
        nombre = 0
        for i in range(n):
            t0 = a+(pi/2-a)*i/n+.0010
            t1 = a+(pi/2-a)*(i+1)/n-.0010
            for c in (-1,1):
                if c==revers and intrados(t1)[0]<1.69:
                    continue
                self.pierre([rang(t0+(t1-t0)*j/4,c) for j in range(5)],1 if i%5==1 else 2)
                nombre += 1
        # Chaperon à deux pentes avec nez et larmier sous les deux rives.
        ligne = [(.0,.130),(.320,.100),(.355,.084),(.360,.029),(.349,.010),
                 (.329,.010),(.323,.033),(.308,.037),(.296,.015),(.252,-.011)]
        section = ligne+[(-v,h)for v,h in reversed(ligne[1:])]
        def profil_haut(x):
            z = z0+dz*(x-x0)/dx
            def bord(v,h):
                # Débord réduit du côté de la verrière jusqu'au nu du jour.
                k = min(1.,max(.54,(x-1.43)/.55)) if v*revers>0. else 1.
                return (x,v*k,z+h)
            return [bord(v,h)for v,h in section]
        count = ceil(hypot(dx,dz)*(x1-xmin)/dx/.58)
        for i in range(count):
            l = xmin+(x1-xmin)*i/count
            r = xmin+(x1-xmin)*(i+1)/count
            self.pierre([profil_haut(l+.002),profil_haut(r-.002)],0)
        return nombre,count

    def bague(self,x,z,rayon):
        # Larmier de plan carré tourné comme la culée ou la pile intermédiaire.
        p = [(z-.155,rayon-.06),(z-.103,rayon+.034),
             (z-.072,rayon+.043),(z-.042,rayon+.105),
             (z+.046,rayon+.105),(z+.083,rayon+.057),(z+.135,rayon-.057)]
        self.pierre([[(x+r,0,h),(x,r,h),(x-r,0,h),(x,-r,h)] for h,r in p])

    def sommier(self,i):
        # Les deux têtes ont été coupées lors du dégagement du choeur. Le
        # raccord suit le décalage latéral du trumeau au droit des plombs.
        x,a,b = APPUIS[i]
        for bas,haut,interne,externe in ((100.105,102.20,.015,.25),(103.105,105.91,.06,.254)):
            pente = (3.30 if bas<101 else 3.79)/(self.m-interne-externe)
            def profil(u,g,d):
                sommet = haut-(u-interne)*pente
                pied = bas-.16*u
                return [(u,g,pied),(u,d,pied),(u,d,sommet),(u,g,sommet)]
            c = .01 if i==2 else -.079 if i in (4,10) else -.247
            d = .075 if i==9 else .247
            self.pierre([profil(x,a,b),profil(.73,c,d)],3)

    def ensemble(self,k,ob):
        self.axe(ob)
        m,b = self.m,self.b
        if k in APPUIS:
            self.sommier(k)
        debut = .684 if k in APPUIS else .285
        revers = 1 if k==9 else -1 if k in (2,4,10) else 0
        arcs = [self.volee(.015,m-.250,102.2,98.9,1.,debut,revers),
                self.volee(.060,m-.254,105.91,102.12,1.333,debut)]
        if k in (1,2,9,10):
            arcs.extend((self.volee(m+.11,b-.66,98.16,95.49,.89,m+.31),
                         self.volee(m+.10,b-.60,101.,98.17,.862,m+.31)))
        self.bague(m,100.095,.67)
        self.bague(m,101.804,.547)
        self.bague(b,100.361,.821)
        self.bague(b,101.856,.716)
        return dict(volees=len(arcs),claveaux=sum(x for x,y in arcs),
                    chaperons=sum(y for x,y in arcs),sommiers=2 if k in APPUIS else 0)


def appliquer():
    s = bpy.context.scene.objects
    if NOM in s:
        return dict(objet=NOM,deja_applique=True)
    g = Ouvrage()
    details = {str(i):g.ensemble(i,s[SOURCE+f"{i:02}"])for i in range(1,11) if i!=3}
    ma = bpy.data.meshes.new(NOM)
    ma.from_pydata(g.verts,[],g.faces)
    for nom in ("Chevet • oxydes et lichen doré","Chevet • moulures blondes",
                "Chevet • appuis patinés","Chevet • granite appareillé des baies"):
        ma.materials.append(bpy.data.materials[nom])
    ma.polygons.foreach_set("material_index",g.mats)
    if ma.validate():
        raise ValueError("Revoir les profils des arcs du chevet")
    ma.update()
    # Dépliage dans le repère de la face, au mètre comme les pierres voisines.
    uv = ma.uv_layers.new(name="Granit des volées")
    for f in ma.polygons:
        u = f.normal.cross(Z)
        u = u.normalized() if u.length>.001 else Vector((1,0,0))
        v = f.normal.cross(u)
        for j,i in zip(f.loop_indices,f.vertices):
            p = g.verts[i]
            uv.data[j].uv = (u.dot(p),v.dot(p))
    ma.update()
    obj = bpy.data.objects.new(NOM,ma)
    s[SOURCE+"01"].users_collection[0].objects.link(obj)
    return dict(objet=NOM,pierres=g.pieces,faces=len(ma.polygons),sommets=len(ma.vertices),
                detail=details)
