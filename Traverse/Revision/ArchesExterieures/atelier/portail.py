"""Portail du Grand Degré, dans le repère local de Construction/degre.py."""
from math import sin, cos, pi, sqrt, asin
from random import Random
import bpy
import bmesh
from mathutils import Vector

SOURCE = 'Portail sud de l’abbatiale • trumeau et archivoltes'
NOM = 'Voussures • portail du Grand Degré'
AXE = 36.182427861 - 32.4375
TAILLE, GRENU, CHAUX, PATINE = range(4)


def matiere(source, granit):
    m = source.copy()
    m.name = 'Portail • ' + ('granite piqué du tympan' if granit else 'joints de chaux claire')
    a = m.node_tree
    bs = next(n for n in a.nodes if n.type=='BSDF_PRINCIPLED')
    c = bs.inputs['Base Color']
    mel = a.nodes.new('ShaderNodeMixRGB')
    mel.location = bs.location.x-264,bs.location.y+305
    a.links.new(c.links[0].from_socket,mel.inputs[1])
    if granit:
        # Éclats sombres du tympan sur le granite d'origine, en espace objet.
        n = a.nodes.new('ShaderNodeTexVoronoi')
        n.location = mel.location.x-560,mel.location.y
        n.inputs['Scale'].default_value = 14.
        pos = next(node for node in a.nodes if node.type=='TEX_COORD')
        a.links.new(pos.outputs['Object'],n.inputs['Vector'])
        q = a.nodes.new('ShaderNodeMapRange')
        q.location = mel.location.x-288,mel.location.y
        q.inputs[1].default_value = .134
        q.inputs[2].default_value = .269
        q.inputs[3].default_value = .84
        q.inputs[4].default_value = 0.
        a.links.new(n.outputs['Distance'],q.inputs[0])
        a.links.new(q.outputs[0],mel.inputs[0])
        mel.inputs[2].default_value = (.041,.037,.032,1.)
    else:
        mel.inputs[0].default_value = .57
        mel.inputs[2].default_value = (.52,.473,.408,1.)
    a.links.new(mel.outputs[0],c)
    return m


class Taille:
    def __init__(self):
        self.p, self.faces, self.mat, self.tons = [], [], [], []
        self.r = Random(187712)
        self.blocs = 0

    def pierre(self, sections, k=TAILLE):
        n = len(sections[0])
        a = len(self.p)
        self.blocs += 1
        t = self.r.uniform(.09,.86) if k != CHAUX else .84
        for section in sections:
            self.p.extend((AXE+x,-9.123-d,z) for x,d,z in section)
            self.tons.extend([t]*n)
        self.faces.append(tuple(range(a+n-1,a-1,-1)))
        for i in range(len(sections)-1):
            for j in range(n):
                u,v = a+j,a+(j+1)%n
                self.faces.append((u,v,v+n,u+n))
            a += n
        self.faces.append(tuple(range(a,a+n)))
        self.mat.extend([k]*((len(sections)-1)*n+2))

    def dalle(self, contour, fond, saillie, k=TAILLE):
        self.pierre([[(x,d,z) for x,z in contour] for d in (fond,saillie)],k)

    def bloc(self, x, X, z, Z, d, D, k=TAILLE):
        self.dalle([(x,z),(X,z),(X,Z),(x,Z)],d,D,k)

    def arc(self, rayon, haut, profil, a, b, signe, k, n=4):
        # Chaque voussure est formée de deux branches, avec coupe à la clef.
        coupes = []
        for i in range(n+1):
            t = a+(b-a)*i/n
            facteur = sin(t)*(1-.20*cos(t))
            coupes.append([(signe*(rayon+u)*cos(t),d,84.41+(haut+u)*facteur)
                           for u,d in profil])
        self.pierre(coupes,k)

    def voussures(self):
        # Tore, filet et gorge sur chaque ressaut. Le cordon externe suit le gâble.
        for s in (-1,1):
            for j,n in enumerate((14,16,18,20,22)):
                rayon,h,d = 1.422+j*.226,1.91+j*.226,.273+j*.164
                if j<4:
                    profil = [(-.006,-.035),(-.006,.012),(.011,.029),(.021,.029),
                        (.031,.022),(.036,.046),(.034,.077),(.039,.099),(.054,.119),
                        (.077,.132),(.102,.134),(.126,.125),(.148,.107),(.158,.082),
                        (.164,.060),(.182,.039),(.196,.038),(.202,.051),(.216,.052),
                        (.227,.041),(.227,-.034)]
                    lit = [(-.003,.001),(.069,.100),(.131,.098),(.223,.018),(.223,-.021),(-.003,-.021)]
                else:
                    rayon,h,d = 2.302,2.793,.786
                    profil = [(-.005,-.049),(-.005,.058),(.007,.086),(.031,.097),
                              (.053,.092),(.067,.068),(.071,.017),(.086,.002),(.086,-.058)]
                    lit = [(0,-.046),(0,.063),(.059,.063),(.059,-.046)]
                self.arc(rayon,h,[(u,d+v) for u,v in lit],0,pi/2,s,CHAUX,4*n)
                pas = pi/(2*n)
                for i in range(n):
                    dy = d+self.r.uniform(-.002,.002)
                    a,b = i*pas+.0037/rayon,(i+1)*pas-.0037/rayon
                    self.arc(rayon,h,[(u,dy+v) for u,v in profil],a,b,s,
                             PATINE if j==4 else TAILLE)

    def linteau(self):
        # Arc de décharge en segment de cercle, devant la pierre pleine préexistante.
        self.bloc(-1.424,1.424,83.732,84.413,.381,.425,CHAUX)
        for s in (-1,1):
            a,b = sorted((s*.004,s*1.414))
            self.bloc(a,b,83.733,83.921,.403,.451)
        rayon = 3.13
        angle = asin(1.313/rayon)
        centre = 83.921-rayon*cos(angle)
        for i in range(15):
            a = -angle+2*angle*i/15+.0031
            b = -angle+2*angle*(i+1)/15-.0031
            self.dalle([(r*sin(t),centre+r*cos(t)) for t,r in
                        ((a,rayon),(b,rayon),(b,rayon+.189),(a,rayon+.189))],
                       .413,.455+self.r.uniform(-.002,.002),GRENU if i%4==0 else TAILLE)
        for i in range(6):
            a,b = -1.212+i*.404+.006,-1.212+(i+1)*.404-.006
            h = lambda x: centre+sqrt((rayon-.016)**2-x*x)
            self.dalle([(a,83.936),(b,83.936),(b,h(b)),(a,h(a))],.416,.448)
        for s in (-1,1):
            for i in range(3):
                a,b = .36+i*.352+.005,.36+(i+1)*.352-.005
                h = lambda x: centre+sqrt((rayon+.204)**2-x*x)
                self.dalle([(s*a,h(a)),(s*b,h(b)),(s*b,84.404),(s*a,84.404)],.41,.446)
        for i in range(6):
            a = -1.414+i*2.828/6
            self.bloc(a+.003,a+.468,84.409,84.463,.014,.463)

    def tympan(self):
        # Appareil alterné et joints gras de la pierre bouchardée de Gaultier.jpg.
        def bord(z):
            a,b = 0.,pi/2
            for _ in range(23):
                m = .5*(a+b)
                if 84.41+1.91*sin(m)*(1-.20*cos(m)) < z:
                    a=m
                else:
                    b=m
            return 1.422*cos(a)+.037
        self.arc(1.42,1.909,[(-.009,.005),(-.009,.277),(.07,.277),(.07,.005)],0,pi/2,1,TAILLE,48)
        self.arc(1.42,1.909,[(-.009,.005),(-.009,.277),(.07,.277),(.07,.005)],0,pi/2,-1,TAILLE,48)
        self.dalle([(-1.443,84.44),(1.443,84.44)]+[(s*bord(84.46+i*.092),84.46+i*.092)
                   for s,intervalle in ((1,range(21)),(-1,range(20,-1,-1))) for i in intervalle],-.012,.056,CHAUX)
        for i in range(8):
            z = 84.46+.232*i+.009
            Z = z+.213
            L,H = bord(z),bord(Z)
            n = max(1,round(2*H/.386))
            pas = H*2/n
            joints = [-H]+[-H+(j+self.r.uniform(-.23,.23))*pas for j in range(1,n)]+[H]
            for j,(a,b) in enumerate(zip(joints,joints[1:])):
                l,r = a+.009,b-.009
                self.dalle([(-L if not j else l,z),(L if j==n-1 else r,z),
                            (r,Z),(l,Z)],.034,.077+self.r.uniform(-.004,.004),GRENU)

    def chapiteaux(self):
        for s in (-1,1):
            for j in range(4):
                x,d = s*(1.54+j*.226),.267+j*.165
                def tour(profil,k=TAILLE,n=24):
                    self.pierre([[(x+r*cos(t*2*pi/n),d+r*sin(t*2*pi/n),z)
                                  for t in range(n)] for z,r in profil],k)
                tour([(84.128,.087),(84.134,.098),(84.147,.109),(84.165,.108),
                      (84.176,.093),(84.225,.099),(84.319,.141),(84.36,.143)])
                tour([(84.362,.141),(84.369,.155),(84.394,.165),(84.413,.161),
                      (84.428,.151)],PATINE if j==3 else TAILLE)
                # Crochets tournés vers le spectateur et les deux côtés de la corbeille.
                for i in range(5):
                    theta = .096+i*(pi-.192)/4
                    feuille = []
                    trajet = ((.092,84.173,.009,.008),(.119,84.243,.027,.013),
                         (.153,84.308,.037,.018),(.184,84.332,.039,.018),
                         (.202,84.329,.029,.016),(.208,84.308,.023,.011),
                         (.198,84.297,.014,.006))
                    for k,(r,z,w,e) in enumerate(trajet):
                        a,b = trajet[max(k-1,0)],trajet[min(k+1,len(trajet)-1)]
                        dr,dz = b[0]-a[0],b[1]-a[1]
                        taille = sqrt(dr*dr+dz*dz)
                        dr,dz = dr/taille,dz/taille
                        feuille.append([(x+(r+v*dz)*cos(theta)-u*sin(theta),
                                         d+(r+v*dz)*sin(theta)+u*cos(theta),z-v*dr+l)
                             for u,v,l in ((-w,0,0),(-.52*w,e*.5,0),(0,e,0),(.52*w,e*.5,0),
                                 (w,0,0),(0,-.48*e,0))])
                    self.pierre(feuille)

    def ecoincons(self):
        # Entre l'extrados et les rampants. Couper chaque assise sur leur intersection.
        def limits(z):
            a,b = 0.,pi/2
            for _ in range(24):
                m = (a+b)/2
                if 84.41+2.79*sin(m)*(1-.20*cos(m))<z:
                    a=m
                else:
                    b=m
            return 2.316*cos(a),min(2.367,(88.275-z)/1.007)
        for s in (-1,1):
            for i in range(14):
                z,Z = 84.412+i*.270,84.678+i*.270
                l,h = limits(z)
                L,H = limits(Z)
                # Interpoler le bord intérieur pour les assises proches de la clef.
                trajet = [(z+(Z-z)*j/8) for j in range(9)]
                n = max(1,round((H-L)/.538))
                p = [j/n for j in range(n+1)]
                for j in range(1,n):
                    p[j] += self.r.uniform(-.22,.22)/n
                for j in range(n):
                    a,b = p[j],p[j+1]
                    def point(t,c,e):
                        u,v = limits(t)
                        return (s*(u+(v-u)*c+e),t)
                    face = .756+self.r.uniform(-.002,.002)
                    coupes = []
                    for t in trajet:
                        x,X = point(t,a,.003)[0],point(t,b,-.003)[0]
                        coupes.append([(x,.696,t),(X,.696,t),(X,face,t),(x,face,t)])
                    self.pierre(coupes)

    def socles(self):
        # Petites arcatures aveugles du bahut, en dehors des deux passages.
        for s in (-1,1):
            def pt(u,d,z):
                return s*(1.389+.977*u-.59*d),.331+.62*u+.81*d,z
            def bloc(a,b,d,D,z,Z,k):
                self.pierre([[pt(u,v,h) for u,v in ((a,d),(b,d),(b,D),(a,D))] for h in (z,Z)],k)
            bloc(0,1,-.104,.027,80.095,80.755,PATINE)
            bloc(-.012,1.014,-.106,.099,80.064,80.176,TAILLE)
            bloc(-.014,1.024,-.108,.118,80.743,80.809,TAILLE)
            bloc(-.009,1.015,-.104,.077,80.808,80.852,TAILLE)
            for i in range(7):
                x = .02+i*.16
                bloc(x-.019,x+.019,.011,.091,80.171,80.641,TAILLE)
                if i==6:
                    break
                for a in (-1,1):
                    lignes = []
                    for j in range(7):
                        t = j*pi/12
                        y = x+.08+a*.061*cos(t)
                        z = 80.625+.084*sin(t)*(1-.34*cos(t))
                        lignes.append([pt(y+a*u*cos(t),d,h) for u,d,h in (
                            (0,.013,z),(0,.085,z),(.012,.094,z+.014),(.019,.094,80.749),(.019,.013,80.749))])
                    self.pierre(lignes)
            for j in range(4):
                x,d = s*(1.54+j*.226),.267+j*.165
                self.pierre([[(x+r*cos(t*pi/12),d+r*sin(t*pi/12),z)
                             for t in range(24)] for z,r in
                            ((80.846,.103),(80.86,.117),(80.886,.112),(80.896,.091))])

    def gable(self):
        # Reprises de la rive et petite croix pattée au faîte.
        for s in (-1,1):
            for i in range(11):
                a,b = i*.224+.002,(i+1)*.224-.002
                self.pierre([[(s*u,d,88.34-1.007*u+z) for z,d in
                          ((-.142,.724),(-.144,.818),(-.115,.852),(-.075,.886),
                           (-.018,.894),(.015,.865),(.029,.82),(.029,.73))]
                         for u in (a,b)],PATINE if i%4==2 else TAILLE)
        profil = [(-.07,-.25),(-.041,-.052),(-.19,-.082),(-.19,.071),(-.043,.04),
                  (-.075,.193),(.075,.193),(.043,.04),(.19,.071),(.19,-.082),
                  (.041,-.052),(.07,-.25)]
        self.dalle([(x,88.586+z) for x,z in profil],.555,.905,PATINE)
        self.bloc(-.084,.084,88.261,88.352,.523,.802,TAILLE)

    def construire(self,o):
        m = bpy.data.meshes.new(NOM)
        m.from_pydata(self.p,[],self.faces)
        for i in (0,1,4,3):
            source = o.data.materials[i]
            m.materials.append(matiere(source,i==1) if i in (1,4) else source)
        m.polygons.foreach_set('material_index',self.mat)
        m.attributes.new('Carrière','FLOAT','POINT').data.foreach_set('value',self.tons)
        if m.validate():
            raise ValueError('Topologie des voussures')
        bm = bmesh.new()
        bm.from_mesh(m)
        bmesh.ops.recalc_face_normals(bm,faces=list(bm.faces))
        if any(not e.is_manifold or not e.is_contiguous for e in bm.edges):
            raise ValueError('Volume ouvert')
        bm.to_mesh(m)
        bm.free()
        m.update()
        uv = m.uv_layers.new(name='Grand Degré')
        for f in m.polygons:
            u = f.normal.orthogonal().normalized()
            v = f.normal.cross(u)
            origin = m.vertices[f.vertices[0]].co
            for i in f.loop_indices:
                p = m.vertices[m.loops[i].vertex_index].co-origin
                uv.data[i].uv = (p.dot(u),p.dot(v))
        m.shade_smooth()
        m.set_sharp_from_angle(angle=.51)
        m.update()
        ob = bpy.data.objects.new(NOM,m)
        o.users_collection[0].objects.link(ob)
        ob.matrix_world = o.matrix_world.copy()
        return dict(objet=NOM,volumes=self.blocs,faces=len(m.polygons),voussoirs=136,
                    larmier=44,arc_de_decharge=15,chapiteaux=8)


def appliquer():
    objets = bpy.context.scene.objects
    if objets.get(NOM):
        return {}
    portail = Taille()
    portail.voussures()
    portail.linteau()
    portail.tympan()
    portail.chapiteaux()
    portail.gable()
    portail.ecoincons()
    portail.socles()
    return portail.construire(objets[SOURCE])
