"""Trois pans de l'axe du chevet, d'après Guibert, POP APTCF18109A/B.
Le tracé est une interprétation des jours, sans relevé de la profondeur.
Le tailleur V39 fournit axes, profils, joints, main courante et tous les autres pans.
"""
import bpy
from mathutils import Vector
import balustrade_v39 as ancien

class Tailleur(ancien.Tailleur):
    def __init__(self):
        super().__init__()
        self.segments=ancien.reperes()[0][15:19]
        self.modifies=[]
    def ajour(self,A,B,n):
        # Repérer uniquement les trois intervalles entre les quatre dés R05 à R08.
        centre=(A+B)*.5
        for i,(P,Q) in enumerate(zip(self.segments,self.segments[1:])):
            if abs((P-centre).length+(Q-centre).length-(Q-P).length)<.0001:
                self.modifies.append(15+i)
                break
        else:
            return super().ajour(A,B,n)
        def p(x,z):
            return A+(B-A)*x+ancien.Z*(90.86+.77*z)
        # Quatre jours par motif, un arbre central et deux branches en accolade.
        def branche(ctrl,largeur,prof):
            pts=[]
            for j in range(13):
                t=j/12
                u=1-t
                b=(u**3,3*u*u*t,3*u*t*t,t**3)
                x,z=(sum(b[i]*ctrl[i][a] for i in range(4)) for a in (0,1))
                pts.append((p(.5+s*x,z),sum(h*w for h,w in zip(b,largeur))))
            self.brin(pts,n,prof)
        self.brin([(p(.5,z),r) for z,r in
                   ((-.016,.063),(.17,.065),(.32,.057),(.5,.055),(.676,.054))],n,.080)
        for s in (-1,1):
            # Les deux courbes de tête laissent une petite écoinçure sous la lisse.
            branche([(0,.565),(.005,.95),(.235,1.014),(.48,1.022)],
                     (.058,.057,.046,.04),.078)
            branche([(0,.25),(.085,.50),(.47,.478),(.488,.79)],
                     (.056,.046,.041,.055),.075)
            branche([(0,-.013),(.35,-.010),(.481,.06),(.493,.404)],
                     (.042,.042,.045,.054),.073)
            def pointe(vals):
                self.brin([(p(.5+s*x,z),w) for x,z,w in vals],n,.069)
            pointe(((.006,.854,.075),(.009,.921,.052),(.019,1.017,.039)))
            pointe(((.331,.762,.003),(.317,.81,.035),(.287,.862,.054),(.284,.931,.076)))
            pointe(((.27,.163,.003),(.29,.107,.032),(.32,.064,.054),(.358,.036,.061)))
            pointe(((.148,.199,.004),(.121,.214,.026),(.075,.26,.054),(.021,.269,.085)))
            for z in (.30,.653):
                self.ajours.append((p(.5+s*.247,z),n))

def appliquer(s,col):
    nom=ancien.NOM
    ref=s.objects[nom]
    assert not ref.hide_render and not ref.hide_viewport
    assert ref.matrix_world.is_identity and len(ref.data.vertices)==34228
    g=Tailleur()
    compte=g.construire()
    assert g.modifies==[15,15,16,16,17,17],g.modifies
    m=bpy.data.meshes.new('Garde-corps du chevet • essai')
    m.from_pydata(g.v,[],g.f)
    assert not m.validate()
    m.update()
    mat=ref.material_slots[0].material
    m.materials.append(mat)
    bilan=ancien.controler(m)
    uv=m.uv_layers.new(name='Granite des balustrades')
    a,b=mat.get('msm_motif_metres',(1.,1.))
    for f in m.polygons:
        n=f.normal
        t=n.cross(ancien.Z)
        if t.length<.0001:
            t=n.cross(Vector((0,1,0)))
        t.normalize()
        w=t.cross(n)
        for j in f.loop_indices:
            pt=g.v[m.loops[j].vertex_index]
            uv.data[j].uv=(t.dot(pt)/a,w.dot(pt)/b)
    m.update()
    bilan.update(ancien.eprouver(m,g,s.objects[ancien.SOURCE].data))
    obj=bpy.data.objects.new('Essai • Arbres et redents des trois pans axiaux',m)
    col.objects.link(obj)
    obj['inspiration']='Guibert • APTCF18109A/B. Restitution de la silhouette, profondeur hypothétique.'
    col['sources']=list(col['sources'])+[nom]
    return dict(motifs_repris=len(g.modifies),motifs_total=sum(compte),pans_repris=3,
                garde_corps=round(max(v.z for v in g.v),3),controle=bilan)
