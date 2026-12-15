"""Reprise locale des six arcatures du front sud de Traverse-Arches."""
from math import acos,cos,sin,hypot
import bmesh
import bpy
from mathutils import Vector

SOURCE='Logis abbatiaux • front méridional'
MARQUE='msm_logis_arcatures_sud_v1'
TAG='MSM • logis sud'
CENTRE=((4.55,-33.92),(22.28,-25.03))
EST=((23.98,-29.06),(36.75,-20.76))
FER,GRANIT,MOELLON,TAILLE,VERRE=1,2,3,4,5


def ogive(x,r,s,h,n=12):
    """Deux arcs de cercle tangents aux piédroits, de gauche à droite."""
    rayon=(r*r+h*h)/(2*r)
    angle=acos(1-r/rayon)
    arc=[(r+rayon*(cos(angle*i/n)-1.),s+rayon*sin(angle*i/n)) for i in range(n+1)]
    return [(x-u,z) for u,z in arc]+[(x+u,z) for u,z in arc[-2::-1]]


class Front:
    def __init__(self,o):
        self.mesh=o.data
        self.inv=o.matrix_world.inverted()
        self.b=bmesh.new()
        self.b.from_mesh(o.data)
        self.uv=self.b.loops.layers.uv.active
        self.tag=self.b.faces.layers.int.new(TAG)
        self.b.faces.ensure_lookup_table()
        self.originaux=list(self.b.faces)
        self.fs=[]
        self.scale=[m.get('msm_motif_metres',(1.,1.))[:2] for m in self.mesh.materials]
        self.supprimer=[]
        self.lots=0

    def axe(self,repere):
        a,b=repere
        self.a=Vector(a)
        self.t=(Vector(b)-self.a).normalized()
        self.d=Vector((self.t.y,-self.t.x))
        self.origine_uv=self.a.dot(self.t)

    def point(self,u,d,z):
        p=self.a+self.t*u+self.d*d
        return self.b.verts.new(self.inv@Vector((p.x,p.y,z)))

    def face(self,vs,uv,i):
        f=self.b.faces.new(vs)
        self.fs.append(f)
        f[self.tag]=self.lots
        f.material_index=i
        k,l=self.scale[i]
        for v,(x,y) in zip(f.loops,uv):
            v[self.uv].uv=((x+self.origine_uv)/k,y/l)

    def volume(self,contour,d0,d1,i,verre=False):
        """Extrusion fermée en profondeur, dépliage métrique des tableaux."""
        self.lots+=1
        a=[self.point(x,d0,z) for x,z in contour]
        b=[self.point(x,d1,z) for x,z in contour]
        self.face(a,contour,i)
        self.face(b,contour,VERRE if verre else i)
        for j,p in enumerate(contour):
            q=contour[j-1]
            l=hypot(p[0]-q[0],p[1]-q[1])
            self.face([a[j-1],a[j],b[j],b[j-1]],[(0,d0),(l,d0),(l,d1),(0,d1)],i)

    def bloc(self,a,b,d0,d1,z,h,i):
        self.volume([(a,z),(b,z),(b,h),(a,h)],d0,d1,i)

    def niche(self,a,b,z0,r,s,h,profondeur):
        """L'intrados est réellement creusé dans la maçonnerie.
        Les appuis sont légèrement talutés. Les claveaux sont indépendants.
        """
        c=(a+b)*.5
        p=ogive(c,r,s,h)
        # Écoinçons et jambages. Une pointe commune au-dessus de la clé
        # reste entièrement dans la zone de mur remplacée.
        self.volume([(a,z0),(c-r,z0)]+p+[(c+r,z0),(b,z0),(b,79.882),(a,79.882)],
                    -profondeur-.018,.004,GRANIT)
        # Ressauts étroits du front des claveaux et des deux retours.
        def chemin(k):
            return ogive(c,r+k,s,h+1.11*k)
        for t,w,d in ((.003,.045,.019),(.052,.169,.032)):
            u,v=chemin(t),chemin(w)
            for j in range(0,24,2):
                pts=[u[j],u[j+1],u[j+2],v[j+2],v[j+1],v[j]]
                # Légère séparation des joints au nu extérieur.
                centre=(sum(x for x,z in pts)/6,sum(z for x,z in pts)/6)
                self.volume([(x+.014*(centre[0]-x),z+.014*(centre[1]-z))for x,z in pts],
                            -.023,d+.002*((j//2)%3),TAILLE)
            for signe in (-1,1):
                x,y=sorted((c+signe*(r+t),c+signe*(r+w)))
                for k in range(6):
                    self.bloc(x,y,-.037,d,z0+(s-z0)*k/6+.004,z0+(s-z0)*(k+1)/6-.004,TAILLE)
        # Appui couvrant le retrait, sans fente à la jonction du mur bas.
        self.bloc(a+.002,b-.002,-profondeur-.020,.073,z0-.101,z0+.013,TAILLE)

    def baie(self,x,z,w,h,d,cintre):
        """Baie en retrait. Les tableaux et la grille sont géométriques."""
        r=w/2
        rise=.346 if cintre else 0.
        s=z+h-rise
        p=ogive(x,r,s,rise,8) if cintre else [(x-r,s),(x+r,s)]
        # Fond de verre non émissif et feuillure en fer.
        self.volume([(x-r,z)]+p+[(x+r,z)],d-.013,d+.022,FER,verre=True)
        t=.103 if cintre else .137
        for sign in (-1,1):
            a,b=sorted((x+r*sign,x+(r+t)*sign))
            self.bloc(a,b,d-.016,d+.153,z-.011,s+.004,TAILLE)
            a,b=sorted((x+r*sign,x+(r-.022)*sign))
            self.bloc(a,b,d+.017,d+.049,z,s,FER)
        if cintre:
            q=ogive(x,r+t,s,rise+t*1.145,8)
            for j in range(0,16,2):
                self.volume(p[j:j+3]+q[j:j+3][::-1],d-.012,d+.156+(j%4)*.003,TAILLE)
        else:
            self.bloc(x-r-t-.025,x+r+t+.025,d-.011,d+.174,s,s+.142,TAILLE)
        self.bloc(x-r-t-.027,x+r+t+.027,d-.014,d+.212,z-.108,z,TAILLE)
        niveau=z+(s-z)*(.687 if cintre else .711)
        self.bloc(x-r-.014,x+r+.014,d+.019,d+.145,niveau-.048,niveau+.048,TAILLE)
        # Fers fins, sans plan brillant derrière les tableaux.
        for y in (.25,.494,.85):
            v=z+y*(s-z)
            self.bloc(x-r,x+r,d+.024,d+.044,v-.012,v+.012,FER)
        for q in (-.36,.36):
            u=x+r*q
            self.bloc(u-.008,u+.008,d+.024,d+.042,z,s,FER)

    def remplacer_mur(self,index,a,b,bas,prof):
        # Reprendre les coordonnées réelles de chaque face. Garder toutes
        # les autres faces du modèle initial, y compris les retours.
        f=self.originaux[index]
        if f.material_index!=GRANIT or len(f.verts)!=4:
            raise ValueError('Le mur de référence a changé')
        us=[(self.inv.inverted()@v.co).xy-self.a for v in f.verts]
        us=[p.dot(self.t) for p in us]
        l,r=min(us),max(us)
        if abs(l+.16)>.001 or not (l<a<b<r):
            raise ValueError('Repère de façade non reconnu')
        self.supprimer.append(f)
        # Le fond du renfoncement est repris sur les mêmes coordonnées
        # UV que le nu du mur. Chaque portion pleine reste continue.
        def plan(x,y,z,h,d):
            self.lots+=1
            pts=[(x,z),(y,z),(y,h),(x,h)]
            self.face([self.point(u,d,v)for u,v in pts],pts,GRANIT)
        plan(l,r,22.,bas,0.)
        plan(l,r,79.881,84.37,0.)
        plan(l,a,bas,79.881,0.)
        plan(b,r,bas,79.881,0.)
        plan(a,b,bas,79.881,-prof)

    def retour(self):
        # Un angle interne de la maçonnerie d'origine affleurait dans la
        # première arcature aveugle. Seule cette arête noyée dans le gros
        # œuvre est reculée. Les trois faces gardent leur topologie.
        coins={v for i in (4610,4612,4613) for v in self.originaux[i].verts}
        for v in coins:
            p=self.inv.inverted()@v.co
            if abs(p.x-25.05)<.001 and abs(p.y+28.23)<.001:
                p.xy-=self.d*.844
                v.co=self.inv@p

    def recouper(self):
        # Supprimer les fenêtres en applique uniquement dans les six travées.
        # Les trois contreforts du corps est s'arrêtent au sommier bas.
        for i,j in [(1165,1416),(2209,2506),(3596,4025),(4164,4593),
                    (2706,2721),(2748,2762),(2788,2803)]:
            self.supprimer.extend(self.b.faces[k] for k in range(i,j+1))

    def finir(self):
        bmesh.ops.delete(self.b,geom=self.supprimer,context='FACES')
        # Conserver la normale des grands plans verticaux. Les volumes
        # indépendants sont orientés ensemble après leur construction.
        bmesh.ops.recalc_face_normals(self.b,faces=[f for f in self.fs if all(len(e.link_faces)==2 for e in f.edges)])
        self.b.normal_update()
        if any(f.calc_area()<1e-7 for f in self.fs):
            raise ValueError('Face sans surface dans une arcature')
        self.b.to_mesh(self.mesh)
        self.b.free()
        self.mesh.update()
        return dict(faces_creees=len(self.fs),faces_remplacees=len(self.supprimer),pieces_et_plans=self.lots)


def appliquer():
    o=bpy.context.scene.objects[SOURCE]
    if o.get(MARQUE):
        return {}
    if len(o.data.polygons)!=4615 or o.data.users!=1:
        raise ValueError('Utiliser le front méridional de Traverse-Arches')
    g=Front(o)
    g.recouper()
    g.axe(CENTRE)
    g.remplacer_mur(491,.738,5.987,75.23,.54)
    for a,b in ((.738,3.365),(3.365,5.987)):
        g.niche(a,b,75.23,1.087,77.91,1.379,.54)
        g.baie((a+b)*.5,76.71,.531,1.942,-.54,False)
    g.baie(4.67,72.19,.61,1.843,0.,False)
    g.axe(EST)
    g.retour()
    g.remplacer_mur(2658,.575,14.593,74.79,.475)
    for c,w in ((.98,1.12),(7.45,.62),(14.52,.90)):
        a,b=c-w/2,c+w/2
        g.bloc(a,b,-.32,1.051,69.243,74.394,MOELLON)
        g.bloc(a-.047,b+.047,-.304,1.129,74.357,74.498,TAILLE)
        g.bloc(a,b,-.287,.783,74.481,74.696,TAILLE)
        g.bloc(a,b,-.287,.421,74.673,74.803,TAILLE)
    separations=(.575,4.038,7.45,10.971,14.593)
    for i,(a,b) in enumerate(zip(separations,separations[1:])):
        g.niche(a,b,74.79,(b-a)*.5-.237,77.726,1.751,.475)
        if i in (1,2):
            x=(a+b)*.5
            for c in (x-.332,x+.332):
                g.baie(c,76.709,.449,2.164,-.475,True)
            g.baie(x,72.2,.795,1.90,0.,False)
    bilan=g.finir()
    bilan.update(grands_arcs_brises=6,aveugles=2,baies_geminees=2,baies_simples=2,
                 fenetres_basses=3,profondeurs_m=[.54,.475])
    o[MARQUE]=True
    bpy.context.view_layer.update()
    return bilan
