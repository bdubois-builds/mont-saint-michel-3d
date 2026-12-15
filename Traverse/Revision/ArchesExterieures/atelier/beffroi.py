"""Triplets de la tour de croisée de Traverse-Arches. Profils en mètres."""
from math import acos, cos, pi, sin
from random import Random

import bpy
from mathutils import Vector

NOM = "Beffroi • voussures et chapiteaux des triplets"
TOUR = "Tour de la croisée • "
GRANIT = "Croisée • granite et lichen gris"
C = Vector((.29,.46,0.))
U = Vector((cos(.256), sin(.256),0.))
Z = Vector((0.,0.,1.))
V = Z.cross(U)
# Implantation de Eclaircie/scripts/croisee.py. Le second parement,
# le plancher et les lames sont portés par le modèle de la passe Drone.
COTES = (("Sud",-V,5.235,3.06),("Nord",V,5.235,3.06),
         ("Ouest",-U,6.14,2.66),("Est",U,6.14,2.66))
H = 111.06


def pierre(nom, gain, mur=False):
    """Garder les images du maître et varier les assises sous la patine."""
    m = bpy.data.materials[GRANIT].copy()
    m.name = "Beffroi • "+nom
    nt = m.node_tree
    labels = {n.label:n for n in nt.nodes}
    lith = labels["Lichen clair"].inputs
    lith["From Min"].default_value = .547
    lith["From Max"].default_value = .606
    lith["To Max"].default_value = .63
    labels["Lichen ocre"].inputs["To Max"].default_value = .33
    labels["Humidité du parement"].inputs[0].default_value = .56
    bs = next(n for n in nt.nodes if n.type=="BSDF_PRINCIPLED")
    x,y = bs.location
    def node(kind,label,u,v):
        n = nt.nodes.new("ShaderNode"+kind)
        n.label,n.location = label,(x+u,y+v)
        return n
    link = nt.links.new
    base = bs.inputs["Base Color"]
    couleur = node("MixRGB","Nuance de la taille",-260,90)
    couleur.blend_type = "MULTIPLY"
    couleur.inputs[0].default_value = 1.
    couleur.inputs[2].default_value = (gain,gain*.988,gain*.966,1.)
    link(base.links[0].from_socket,couleur.inputs[1])
    link(couleur.outputs[0],base)
    if mur:
        # Les faces en place reçoivent des UV alignés sur le nu du parement.
        uv = node("TexCoord","Parement en mètres",-938,-590)
        joints = node("TexBrick","Assises de la tour",-700,-585)
        joints.offset = .5
        joints.offset_frequency = 2
        link(uv.outputs["UV"],joints.inputs["Vector"])
        for cle,v in {"Color1":(.78,.76,.73,1.),"Color2":(1.59,1.60,1.55,1.),
                      "Mortar":(.33,.313,.287,1.),"Scale":1.,"Mortar Size":.008,
                      "Mortar Smooth":.72,"Brick Width":.678,"Row Height":.325}.items():
            joints.inputs[cle].default_value = v
        link(joints.outputs["Color"],couleur.inputs[2])
        relief = node("Bump","Joints au nu des reins",-282,-713)
        relief.invert = True
        relief.inputs["Strength"].default_value = .57
        relief.inputs["Distance"].default_value = .008
        normal = bs.inputs["Normal"]
        link(normal.links[0].from_socket,relief.inputs["Normal"])
        link(joints.outputs["Fac"],relief.inputs["Height"])
        link(relief.outputs[0],normal)
    return m


def muraille(ob,axe,plan,mat):
    """Limiter le nouvel appareil aux deux panneaux et aux trois écoinçons."""
    m = ob.data
    idx = len(m.materials)
    selection = [f for f in m.polygons if f.material_index==0 and
                 f.normal.dot(axe)>.9999 and f.area>3. and 106.2<f.center.z<114.47 and
                 abs((f.center-C).dot(axe)-plan)<.006]
    if len(selection)!=5:
        raise ValueError(f"Vérifier les cinq parements extérieurs de {ob.name}")
    m.materials.append(mat)
    u = Z.cross(axe)
    layer = m.uv_layers.active.data
    for f in selection:
        f.material_index = idx
        for i,v in zip(f.loop_indices,f.vertices):
            p = m.vertices[v].co
            layer[i].uv = ((p-C).dot(u),p.z-H)
    m.update()
    return len(selection)


class Taille:
    def __init__(self):
        self.v,self.f,self.m = [],[],[]
        self.sommes = {}
        self.sections = []
        self.rng = Random(648)

    def pierre(self,rangs,nom):
        # Orientation de la première section, y compris les profils concaves.
        n = len(rangs[0])
        p = rangs[0][0]
        normale = sum(((a-p).cross(b-p)for a,b in zip(rangs[0],rangs[0][1:])),Vector((0,0,0)))
        rev = normale.dot(rangs[1][0]-p)<0
        mat = self.rng.choices((0,1,2),weights=(5,2,2))[0]
        def face(indices):
            self.f.append(indices[::-1] if rev else indices)
            self.m.append(mat)
        k = len(self.v)
        self.sections.append((k,len(self.f)+1,n,len(rangs),nom))
        face(list(range(k,k+n))[::-1])
        self.v.extend(rangs[0])
        for rang in rangs[1:]:
            k = len(self.v)
            self.v.extend(rang)
            for i in range(n):
                j = (i+1)%n
                face([k-n+i,k-n+j,k+j,k+i])
        face(list(range(k,k+n)))
        self.sommes[nom] = self.sommes.get(nom,0)+1

    def cintre(self,x,r,prof,n,a=0.,nom="claveaux"):
        """Chaque clé est centrée. Joint radial d'environ 7 mm."""
        def section(t):
            return [self.P(x+(r+dr)*cos(t),d,H+(r+dr)*sin(t))for dr,d in prof]
        pas = (pi-2*a)/n
        for i in range(n):
            debut = a+pas*i+.0035/r
            fin = a+pas*(i+1)-.0035/r
            self.pierre([section(debut+(fin-debut)*k/4)for k in range(5)],nom)

    def colonne(self,x,d,demi):
        # Les fûts en place de rayon 83 mm forment les fonds des joints.
        def tambour(coupes,nom):
            directions = [(cos(t*pi/8),sin(t*pi/8)) for t in range(16)]
            self.pierre([[self.P(x+min(r,demi-.004)*u,d-.047+r*v,z)for u,v in directions]
                         for z,r in coupes],nom)
        pas = (H-.345-106.355)/12
        for i in range(12):
            z = 106.355+pas*i
            tambour([(z+.004,.089),(z+pas-.004,.089)],"tambours")
        tambour([(H-.37,.085),(H-.347,.091),(H-.333,.098),(H-.309,.098),
                 (H-.292,.088),(H-.264,.088),(H-.215,.102),(H-.184,.112)],"corbeilles")
        # Tailloir et congé, partie au nu de la colonnette sous le sommier.
        def linteau(profil,nom):
            self.pierre([[self.P(x+a,d+p,z)for z,p in profil]for a in (-demi+.002,demi-.002)],nom)
        linteau([(H-.248,.015),(H-.232,.078),(H-.201,.100),(H-.169,.106),
                 (H-.146,.128),(H-.117,.128),(H-.096,.108),(H-.073,.137),
                 (H-.016,.137),(H-.004,.124),(H-.004,.008)],"tailloirs")
        linteau([(106.174,.022),(106.174,.104),(106.246,.104),(106.277,.08),
                 (106.314,.084),(106.341,.069),(106.352,.022)],"bases")

    def facade(self,w,plan,pas):
        O = C+plan*w
        u = Z.cross(w)
        self.P = lambda x,d,z: O+x*u+d*w+z*Z
        # Quatre ressauts déjà mesurés, chacun exactement au-dessus de ses fûts.
        R = .5*pas
        ep = .14*R
        for x in (-pas,0,pas):
            for j,n in enumerate((19,17,15,13)):
                r = R-j*ep
                d = .12-.238*j
                # Dégager la gorge du boudin extérieur de chaque rouleau et
                # garder l'intrados libre au dernier ressaut.
                prof = [(-ep+.010,d-.023),(-ep+.010,d+.021),(-ep+.019,d+.041),
                        (-ep+.036,d+.052),(-ep+.052,d+.047),(-ep+.071,d+.024),
                        (-.079,d+.022),(-.065,d+.034),(-.045,d+.034),
                        (-.041,d+.018),(-.041,d-.023)]
                self.cintre(x,r,prof,n)
                for sens in (-1,1):
                    self.colonne(x+sens*(r-.5*ep),d,.5*ep)
            # Bande extérieure en saillie. Les profils s'arrêtent à la
            # bissectrice des arcs voisins, sans traverser le rouleau suivant.
            profil = [(.028,-.020),(.028,.131),(.050,.155),(.091,.155),
                      (.103,.144),(.105,.088),(.123,.065),(.123,-.020)]
            angle = acos((R-.005)/(R+.123))+.047
            self.cintre(x,R,profil,23,angle,"archivoltes")
            # Aux deux extrémités le bandeau rejoint la ligne de naissance.
            # Au milieu, deux sommiers en coupe d'onglet se font face sur
            # le même plan vertical, de part et d'autre d'un joint de 6 mm.
            for sens in (-1,1):
                commun = x*sens < pas-.01
                def section(k):
                    pts = []
                    for dr,d in profil:
                        r = R+dr
                        t0 = acos((R-.003)/r) if commun else .003/r
                        a = t0*(1-k)+(angle-.003/R)*k
                        pts.append(self.P(x+sens*r*cos(a),d,H+r*sin(a)))
                    return pts
                if commun:
                    self.pierre([section(j/6)for j in range(7)],"archivoltes")
                else:
                    for i in range(4):
                        self.pierre([section((i+.018+j*.241)/4)for j in range(5)],"archivoltes")

    def creer(self,col,mats):
        m = bpy.data.meshes.new(NOM)
        m.from_pydata(self.v,[],self.f)
        for mat in mats:
            m.materials.append(mat)
        m.polygons.foreach_set("material_index",self.m)
        if m.validate():
            raise ValueError("Profils du beffroi invalides")
        m.update()
        uv = m.uv_layers.new(name="Granite en mètres")
        # Les faces terminales sont planes. Déplier les côtés en bande
        # continue pour que le fil du granite suive le fût ou la voussure.
        for debut,premier,n,niveaux,nom in self.sections:
            for k in (premier-1,premier+(niveaux-1)*n):
                f = m.polygons[k]
                u = f.normal.cross(Z)
                u = u.normalized() if u.length>.001 else U
                v = u.cross(f.normal)
                for i,j in zip(f.loop_indices,f.vertices):
                    p = self.v[j]
                    uv.data[i].uv = (p.dot(u),p.dot(v))
            y = self.rng.random()*8
            x0 = self.rng.random()*8
            for t in range(niveaux-1):
                start = debut+t*n
                dy = sum((self.v[i+n]-self.v[i]).length for i in range(start,start+n))/n
                x = x0
                for i in range(n):
                    j = (i+1)%n
                    dx = (self.v[start+j]-self.v[start+i]).length
                    f = m.polygons[premier+t*n+i]
                    for l,k in zip(f.loop_indices,f.vertices):
                        b = k-start
                        p = (x+(dx if b%n==j else 0),y+(dy if b>=n else 0))
                        uv.data[l].uv = p[::-1] if nom in ("claveaux","archivoltes") else p
                    x += dx
                y += dy
        m.update()
        col.objects.link(bpy.data.objects.new(NOM,m))


def appliquer():
    if NOM in bpy.data.objects:
        return {"objet":NOM,"deja_applique":True}
    mur = pierre("parements et joints",1.,True)
    mats = [pierre("granite "+n,g) for n,g in (("gris",1.17),("clair",1.40),("patiné",.92))]
    g = Taille()
    murs = {}
    for cote,w,plan,pas in COTES:
        o = bpy.data.objects[TOUR+cote]
        murs[cote] = muraille(o,w,plan,mur)
        g.facade(w,plan,pas)
    g.creer(o.users_collection[0],mats)
    return dict(objet=NOM,sommets=len(g.v),faces=len(g.f),pierres=g.sommes,parements=murs)
