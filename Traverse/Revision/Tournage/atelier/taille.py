"""Taille du granite. Repère monde de Traverse, longueurs en mètres."""
from math import pi, tau, sin, cos, hypot, radians
from mathutils import Vector as V
from mathutils.geometry import normal
import bpy
import numpy as np

Z = V((0,0,1))

def vect(a):
    return V((cos(a),sin(a),0))

def eventail(a, n=4):
    return [vect(a+tau*j/n) for j in range(n)]

def patine(mat):
    """Conserver les cartes et le masque de pente du chevet."""
    res=[mat]
    for nom,bas,haut,tache,teinte in [
        ('Crochets exposés',.43,.86,.56,(.49,.257,.036,1.)),
        ('Sous les gâbles',.14,.45,.597,(.383,.25,.080,1.)),
        ('Ciel de la tour',.49,.96,.55,(.533,.276,.034,1.))]:
        m=mat.copy()
        m.name='Pinacles • '+nom
        nt=m.node_tree
        q={n.label:n for n in nt.nodes}
        pente=q['Lichen sur les couronnements']
        pente.inputs['To Min'].default_value=bas
        pente.inputs['To Max'].default_value=haut
        q['Lichen clair'].inputs['From Min'].default_value=tache
        q['Lichen ocre'].inputs['From Min'].default_value=.432 if haut>.8 else .411
        q['Ocres'].inputs[2].default_value=teinte
        q['Colonies de lichens'].inputs['Scale'].default_value=7.85 if haut>.8 else 6.4
        assert all(l.is_valid for l in nt.links)
        res.append(m)
    return res

class Taille:
    def __init__(self):
        self.v=[]; self.f=[]; self.mat=[]; self.debuts=[]
        self.crochets=0

    def bloc(self, sections, mat=0):
        """Anneaux alignés, sens de parcours vérifié à la première section."""
        k=len(self.v)
        self.debuts.append(k)
        n=len(sections[0])
        inv=normal(sections[0]).dot(sections[1][0]-sections[0][0]) < 0
        for j,pts in enumerate(sections):
            assert len(pts)==n
            if inv:pts=pts[::-1]
            self.v.extend(pts)
            if j==0:
                self.f.append(tuple(reversed(range(k,k+n))))
            else:
                for i in range(n):
                    a=k+i;b=k+(i+1)%n
                    self.f.append((a-n,b-n,b,a))
            k+=n
        self.f.append(tuple(range(k-n,k)))
        self.mat.extend([mat]*((len(sections)-1)*n+2))

    def fût(self,p,angle,lits,n=4,mat=0,chanfrein=.042):
        u=eventail(angle,n)
        if chanfrein:
            u=[e.lerp(u[(j+d)%n],chanfrein) for j,e in enumerate(u) for d in (-1,1)]
        self.bloc([[p+Z*h+e*r for e in u] for h,r in lits],mat)

    def boudin(self,points,axe,rayons,mat=0,n=7):
        """Moulure ou pétale. Chaque point est dans le plan normal à axe."""
        sections=[]
        for i,p in enumerate(points):
            q=points[min(i+1,len(points)-1)]-points[max(0,i-1)]
            y=q.cross(axe).normalized()
            a,b=rayons[i]
            sections.append([p+axe*(a*cos(tau*j/n))+y*(b*sin(tau*j/n)) for j in range(n)])
        self.bloc(sections,mat)

    def feuille(self,p,d,s,pleine=True,mat=1):
        """Crosse recourbée. La gorge et la retombée des deux lobes restent en volume."""
        t=Z.cross(d)
        def lobe(a,profil,n):
            e=d*cos(a)+t*sin(a)
            self.boudin([p+(e*x+Z*z)*s for x,z,_,_ in profil],Z.cross(e),
                         [(s*r,s*h) for _,_,r,h in profil],mat,n)
        lobe(0,[(-.33,-.38,.28,.26),(.04,-.17,.33,.33),(.36,-.055,.35,.31),
                (.62,.01,.4,.36),(.85,.145,.41,.35),(.98,.355,.32,.22),
                (.97,.52,.14,.108)],8)
        if pleine:
            for a in (-.47,.47):
                lobe(a,[(.21,-.1,.19,.19),(.54,.00,.245,.255),(.83,.015,.205,.245),
                        (1.00,-.06,.144,.159),(1.05,-.165,.072,.072)],6)
        self.crochets+=1

    def fleuron(self,p,a,h,s,n=4,mat=1):
        # Nœud, corolle de feuilles et bouton terminal.
        self.fût(p,a,[(h+s*z,r*s) for z,r in [
            (-1.,.176),(-.87,.238),(-.81,.242),(-.782,.173),(-.62,.187),
            (-.45,.23),(-.32,.193),(-.259,.225),(-.225,.218),(-.19,.17),
            (-.132,.165),(-.032,.086),(0,.027)]],n,mat,.13)
        for d in eventail(a,n):
            self.feuille(p+d*(.122*s)+Z*(h-.51*s),d,.29*s,s>.255,mat)

    def flanc(self,p,d,z,w,hauteur,saillie,riche=False):
        """Gâble en accolade. Retours, bandeaux à double rouleau et colonnettes."""
        t=Z.cross(d)
        # w = demi-largeur de la face au nu, p au bas dans l'axe de l'ouvrage.
        def q(x,y,h):return p+t*(x*w)+d*(saillie+y*w)+Z*(z+h*hauteur)
        for cote in (-1,1):
            pts=[(.845,.012),(.64,.119),(.448,.244),(.273,.407),(.158,.59),(.068,.775),(0.,.962)]
            # Bandeau à deux ressauts et tore, puis doucine en retrait
            prof=[(-.105,-.235),(.097,-.235),(.097,.03),(.14,.072),(.14,.122),
                  (.074,.16),(.05,.134),(-.029,.134),(-.055,.204),(-.124,.204),(-.124,.093),(-.105,.070)]
            sections=[]
            for x,b in pts:
                sections.append([q(cote*(x+dx),y,b) for dx,y in prof])
            self.bloc(sections,0)
            self.boudin([q(cote*(x-.112),.168,b)for x,b in pts],
                        d,[(.059*w,.059*w)]*len(pts),1)
            for x,b in pts[1:5 if riche else 4]:
                self.feuille(q(cote*(x+.07),.105,b),t*cote,w*(.18 if riche else .23),False)
            if riche:
                # Deux lancettes aveugles encadrées par les colonnettes.
                for x in (.06,.765):
                    a=q(x*cote,.035,-1.018)
                    self.fût(a,0,[(a.z-a.z,.075*w),(.073,.086*w),(.145,.064*w),
                                    (hauteur*.998,.061*w),(hauteur*1.045,.086*w)],8,2,0)
                arcade=[(.07,.018),(.088,.075),(.157,.147),(.286,.214),(.412,.252),
                        (.538,.214),(.667,.147),(.736,.075),(.766,.018)]
                self.boudin([q(cote*x,.054,b) for x,b in arcade],d,
                            [(.052*w,.05*w)]*len(arcade),2)
        s=w*.68
        v=q(0,.065,.89)
        self.fût(v,0,[(-.31*s,.274*s),(.16*s,.255*s),(.24*s,.187*s)],6,1,0)
        self.fleuron(v,0,.78*s,s*.721,4,1)

    def enregistrer(self,collection,nom,materiaux):
        """UV par face à échelle métrique et contrôle d'orientation de chaque pierre."""
        me=bpy.data.meshes.new(nom)
        me.from_pydata(self.v,[],self.f)
        if me.validate():raise ValueError(nom)
        me.update()
        for m in materiaux:me.materials.append(m)
        me.polygons.foreach_set('material_index',np.asarray(self.mat,dtype='i'))
        def lire(seq,k,n,dt='f'):
            a=np.empty((len(seq),n),dtype=dt)
            seq.foreach_get(k,a.ravel())
            return a
        pos=lire(me.vertices,'co',3).astype('d')
        normale=lire(me.polygons,'normal',3).astype('d')
        debut=lire(me.polygons,'loop_start',1,'i').ravel()
        index=lire(me.loops,'vertex_index',1,'i').ravel()
        uv=me.uv_layers.new(name='Granit • un mètre')
        u=np.cross((0.,0.,1.),normale)
        u[np.linalg.norm(u,axis=1)<.005]=[1.,0.,0.]
        u/=np.linalg.norm(u,axis=1)[:,None]
        v=np.cross(normale,u)
        m=np.repeat(np.stack((u,v),axis=1),np.diff(np.r_[debut,len(index)]),axis=0)
        coord=np.einsum('ijk,ik->ij',m,pos[index])
        uv.data.foreach_set('uv',coord.astype('f').ravel())
        me['msm_uv_normalises']=True
        me.update()
        ob=bpy.data.objects.new(nom,me)
        collection.objects.link(ob)
        ob['Pierres']=len(self.debuts)
        ob['Crochets et pétales']=self.crochets
        return ob
