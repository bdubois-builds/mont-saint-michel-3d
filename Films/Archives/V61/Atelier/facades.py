"""Dégager les vitrages noyés dans le parement et reprendre la ruelle des Cocus.

Le décor de pierre rapporté a son propre relief, jusqu'à 15 mm. Les baies
mises à l'échelle dans les rues étroites ont parfois moins de 4 mm de jeu.
Contrôle dans le plan de chaque fond de baie, sans rayon depuis l'autre rive.
Les cotes de feuillure, les agrafes et les rideaux sont interprétés.
"""
from collections import Counter
from math import pi, tau, cos, sin
import json
import bpy
import numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree

Z=Vector((0,0,1))
# Baies basses des deux élévations qui se font face. Ces références de la V59
# excluent les châssis de devanture et les ouvertures déjà habillées de lin.
BASSES={44:{5705,6209,6713,7349,8057},61:{41,655,1935,2665,3327}}
STORES={8057,1935,2665,5705}
VITRES={'Voilages et chambres • génériques','Comptoirs et étalages • génériques'}
NX,NZ=13,19


def arbre(ob):
    me=ob.data
    xyz=np.empty(len(me.vertices)*3,np.float32)
    me.vertices.foreach_get('co',xyz)
    mat=np.asarray(ob.matrix_world)
    monde=xyz.reshape(-1,3)@mat[:3,:3].T+mat[:3,3]
    faces=np.empty(3*len(me.loop_triangles),np.int32)
    me.loop_triangles.foreach_get('vertices',faces)
    return BVHTree.FromPolygons(monde.tolist(),faces.reshape(-1,3).tolist(),all_triangles=True)


class Baie:
    def __init__(self,ob,f):
        a,b,c,d=[ob.matrix_world@ob.data.vertices[i].co for i in f.vertices]
        self.o=(a+b)*.5
        self.x=(b-a).normalized()
        self.n=self.x.cross(Z).normalized()
        self.w=(b-a).length
        self.h=(d-a).length
        self.num=f.index
        self.par=int(ob.parent.name[:3])
        self.basse=self.num in BASSES.get(self.par,())
        self.prof=.114 if self.par==44 else .099
        assert abs(self.x.z)<.0001 and abs(self.h-(d-a).z)<.0002 and abs((c-d).length-self.w)<.001

    def pt(self,x,y,z):
        return self.o+self.x*x+self.n*y+Z*z

    def sondage(self,bv,retrait=.0003):
        # Mesure du seul parement, de 32 mm en avant du vitrage à 0,3 mm
        # derrière le fond. Les rideaux et les petits bois ne faussent pas le test.
        total=0
        for i in range(NX):
            x=self.w*((i+.5)/NX-.5)
            for j in range(NZ):
                p=self.pt(x,.032,(j+.5)*self.h/NZ)
                total+=bv.ray_cast(p,-self.n,.032+retrait)[0] is not None
        return total

    def coupe(self):
        # Les rives de la coupe sont cachées sous les pierres du cadre.
        return (self.pt(0,-.002,self.h*.5),self.x,self.n,(self.w+.079,.072,self.h+.071))


def decalage(ob,baies,verre=False):
    """Reculer le châssis et le vitrage existants. Le fer reste côté rue."""
    me=ob.data
    pts=np.empty(3*len(me.vertices),np.float32)
    me.vertices.foreach_get('co',pts)
    pts=pts.reshape(-1,3)
    mat=np.asarray(ob.matrix_world)
    monde=pts@mat[:3,:3].T+mat[:3,3]
    # Chaque sommet n'appartient qu'à une feuillure. Rejeter les solides
    # traversant la boîte d'une autre baie, même sur un retour de mur.
    ids=np.empty(len(me.loops),np.int32)
    me.loops.foreach_get('vertex_index',ids)
    debut=np.empty(len(me.polygons),np.int32)
    me.polygons.foreach_get('loop_start',debut)
    mat_id=np.empty(len(me.polygons),np.int32)
    me.polygons.foreach_get('material_index',mat_id)
    noms=[s.name for s in ob.material_slots]
    # Fond et ombre reculent de 64 mm supplémentaires pour laisser de la
    # profondeur au tissu. Conserver les jeux entre verre et petits bois.
    fond=np.array([n in VITRES or n.endswith('Ombre') for n in noms])[mat_id]
    fer=np.array([n.endswith('·   Fer') for n in noms])[mat_id]
    utile=np.array([('Verre soufflé' in n if verre else n in VITRES or
                    n.endswith(('Ombre','Carmin','Brou de noix'))) for n in noms])[mat_id]
    deja=np.zeros(len(pts),bool)
    for b in baies:
        M=np.array([b.x,b.n,Z])
        xyz=(monde-np.array(b.o))@M.T
        p=xyz[ids]
        lo=np.minimum.reduceat(p,debut,axis=0)
        hi=np.maximum.reduceat(p,debut,axis=0)
        dedans=((lo>=(-b.w*.5-.067,-.016,-.055))&(hi<=(b.w*.5+.067,.037,b.h+.055))).all(1)
        if verre:
            assert (dedans&utile).sum()==1,(b.par,b.num,ob.name,'verre')
        else:
            assert dedans[b.num] and fond[b.num] and (dedans&utile&~fond).sum()>1,(b.par,b.num,'châssis')
            # Centres des deux traverses horizontales, pour sertir les
            # extrémités dans le granite même si l'entraxe est variable.
            tr=fer&(lo[:,1]>.018)&(hi[:,1]<.078)&(hi[:,0]-lo[:,0]>b.w+.052)&(
                lo[:,2]>-.02)&(hi[:,2]<b.h+.02)&(hi[:,2]-lo[:,2]>.012)&(
                abs(lo[:,0]+hi[:,0])<.012)
            axes={}
            for i in np.flatnonzero(tr):
                h=round(float((hi[i,2]+lo[i,2])*.5),3)
                axes[h]=max(float(hi[i,1]),axes.get(h,0.))
            b.fer=axes
        for sel,dist in ((~fond,b.prof),(fond,b.prof+.064)):
            index=np.flatnonzero(dedans&utile&sel)
            if not len(index):continue
            vi=np.unique(np.concatenate([np.asarray(me.polygons[int(i)].vertices) for i in index]))
            assert not deja[vi].any(),(b.par,b.num,ob.name,'sommets partagés')
            deja[vi]=True
            pts[vi]-=np.linalg.solve(mat[:3,:3],np.array(b.n)*dist)
    me.vertices.foreach_set('co',pts.ravel())
    me.update()


def lin():
    m=bpy.data.materials.new('V60 • Lin lavé des ruelles')
    m.use_nodes=True
    m.diffuse_color=(.56,.515,.401,1)
    t=m.node_tree
    p=next(x for x in t.nodes if x.type=='BSDF_PRINCIPLED')
    p.inputs['Base Color'].default_value=m.diffuse_color
    p.inputs['Roughness'].default_value=.91
    p.inputs['Sheen Weight'].default_value=.25
    a=t.nodes.new('ShaderNodeTexNoise')
    a.location=(-570,-60)
    a.inputs['Scale'].default_value=220
    a.inputs['Detail'].default_value=3
    uv=t.nodes.new('ShaderNodeTexCoord')
    uv.location=(-810,-60)
    t.links.new(uv.outputs['UV'],a.inputs['Vector'])
    r=t.nodes.new('ShaderNodeBump')
    r.location=(-260,-60)
    r.inputs['Distance'].default_value=.00044
    r.inputs['Strength'].default_value=.54
    t.links.new(a.outputs[0],r.inputs['Height'])
    t.links.new(r.outputs[0],p.inputs['Normal'])
    return m


class Tableaux:
    def __init__(self,ob,tissu):
        self.sommets=[]
        self.faces=[]
        self.uv=[]
        self.teintes=[]
        def mat(fin):return next(s.material for s in ob.material_slots if s.name.endswith(fin))
        self.mats=[mat('Pierre taillée'),mat('·   Fer'),mat('Carmin' if ob.parent.name.startswith('044') else 'Brou de noix'),tissu]
        self.boulons=0

    def face(self,q,k):
        ii=len(self.sommets)
        self.faces.append(tuple(range(ii,ii+len(q))))
        self.sommets.extend(self.b.pt(*p) for p in q)
        self.teintes.append(k)
        q=np.asarray(q)
        if k==3:
            self.uv.extend(q[:,[0,2]])
        else:
            axes=np.sort(np.argsort(np.ptp(q,axis=0))[-2:])
            self.uv.extend(q[:,axes])

    def traversee(self,k,q,r):
        for i in range(len(q)):self.face((q[i-1],q[i],r[i],r[i-1]),k)

    def agrafe(self,x,h,d):
        # Collerette évasée et tête martelée. Ne pas prolonger la grille.
        def bord(z,r):
            return [(x+r*cos(i*tau/8),z,h+r*sin(i*tau/8)) for i in range(8)]
        s=bord(.009,.022)
        for z,r in ((d-.003,.020),(d+.002,.016),(d+.003,.011),(d+.01,.009),(d+.012,.005)):
            t=bord(z,r)
            self.traversee(1,s,t)
            s=t
        self.face(s,1)
        self.boulons+=1

    def rideau(self):
        b=self.b
        plis=round(b.w*16)
        sommet=b.h*(.42+.13*(b.num%5)/4)
        # Tringle emboîtée dans les joues. Les pinces remontent chacun des
        # plis jusqu'à la tringle, le champ du verre reste entièrement libre.
        def jonc(x,z,r):
            return [(x,-b.prof-.033+r*cos(a*tau/8),z+r*sin(a*tau/8)) for a in range(8)]
        self.traversee(1,jonc(-b.w*.5-.007,sommet+.009,.004),jonc(b.w*.5+.007,sommet+.009,.004))
        def p(t,h):
            u=plis*t*tau
            haut=sommet-.012*(1-cos(u))
            return (b.w*(t-.5)*.972,-b.prof-.033+(.011+.004*(1-h))*sin(u+.05*h),.004+h*haut)
        for j in range(plis+1):
            x,y,z=p(j/plis,1)
            self.face(((x-.004,y,z-.004),(x+.004,y,z-.004),(x+.004,y,sommet+.01),(x-.004,y,sommet+.01)),3)
        for i in range(8*plis):
            s=i/(8*plis)
            t=(i+1)/(8*plis)
            for j in range(3):
                self.face([p(s,j/3),p(t,j/3),p(t,(j+1)/3),p(s,(j+1)/3)],3)

    def ajoute(self,b):
        self.b=b
        def bord(d,w,z):
            a=b.w*.5+w
            return [(-a,d,-z),(a,d,-z),(a,d,b.h+z),(-a,d,b.h+z)]
        # Les joues cachent les chants du mur et s'emboîtent dans le dormant.
        # Le retour derrière le verre referme entièrement la petite chambre.
        h=b.prof
        self.traversee(0,bord(-.001,.027,.026),bord(-h+.016,.013,.010))
        self.traversee(2,bord(-h+.016,.013,.010),bord(-h+.009,.004,.003))
        self.traversee(2,bord(-h+.009,.004,.003),bord(-h-.065,-.003,-.003))
        # Larmier d'appui qui revient sous la pièce d'eau en bois.
        self.traversee(0,bord(-.001,.027,.026),bord(-.001,.048,.043))
        for z,d in b.fer.items():
            for sign in (-1,1):self.agrafe(sign*(b.w*.5+.049),z,d)
        if b.num in STORES:self.rideau()

    def publier(self,coll,par):
        nom='V60 • %03d • Embrasures et ferrures'%par
        me=bpy.data.meshes.new(nom)
        me.from_pydata(self.sommets,[],self.faces)
        for m in self.mats:me.materials.append(m)
        me.polygons.foreach_set('material_index',np.asarray(self.teintes,'i'))
        me.uv_layers.new(name='Échelle métrique').data.foreach_set('uv',np.asarray(self.uv,'f').ravel())
        me.update()
        ob=bpy.data.objects.new(nom,me)
        coll.objects.link(ob)
        ob['Limites']='Feuillures, draperies et fixations restituées. Ces baies restent fermées.'
        return len(me.polygons)


def mesurer(ob):
    indices=[s.name in VITRES for s in ob.material_slots]
    if not any(indices):return []
    return [Baie(ob,f) for f in ob.data.polygons if f.loop_total==4 and indices[f.material_index]]


def construire(a):
    mesures=Counter()
    detail={}
    tissu=lin()
    # Collecter les identifiants avant toute substitution de maillage lié.
    h=[(o.name,o.parent.name) for o in a.s.objects if o.type=='MESH' and
       o.name.startswith('Baies   ·   ') and o.parent and not o.hide_render and
       o.parent.name[:3].isdigit() and int(o.parent.name[:3])!=3]
    for nom,maison in sorted(h):
        pierres='Moellons • '+maison
        parement=a.obj(pierres)
        if parement is None or parement.hide_render:continue
        ob=a.obj(nom)
        baies=mesurer(ob)
        if not baies:continue
        # Indépendant du facteur d'échelle du parent et de la largeur de rue.
        avant=arbre(parement)
        atteintes={b.num:b.sondage(avant) for b in baies}
        mesures['maisons_examinees']+=1
        mesures['baies_examinees']+=len(baies)
        mesures['sondes_par_passe']+=len(baies)*NX*NZ
        mesures['masques_avant']+=sum(atteintes.values())
        mesures['baies_obstruees']+=sum(n>0 for n in atteintes.values())
        basses=[b for b in baies if b.basse]
        cible=[b for b in baies if atteintes[b.num] or b.basse]
        if basses:
            volet=a.local(nom)
            vitre=a.local('Vitrage et détails · '+nom)
            decalage(volet,basses)
            decalage(vitre,basses,True)
            lot=Tableaux(ob,tissu)
            for b in basses:lot.ajoute(b)
            mesures['faces_neuves']+=lot.publier(a.coll,basses[0].par)
            mesures['agrafes']+=lot.boulons
            mesures['tableaux']+=len(basses)
            mesures['rideaux']+=sum(b.num in STORES for b in basses)
            brut=arbre(a.obj(maison))
            mesures['sondes_tableaux']+=NX*NZ*len(basses)
            mesures['mur_avant']+=sum(b.sondage(brut,b.prof) for b in basses)
            a.decoupes(maison,[b.coupe() for b in basses])
            mur=arbre(a.obj(maison))
            mesures['mur_apres']+=sum(b.sondage(mur,b.prof) for b in basses)
            assert not mesures['mur_apres'],(maison,'gros œuvre')
        if cible:
            a.decoupes(pierres,[b.coupe() for b in cible])
            apres=arbre(a.obj(pierres))
            mesures['baies_degagees']+=len(cible)
            mesures['maisons_reprises']+=1
            detail[maison]=[dict(face=b.num,rayons_masques=atteintes[b.num],
                origine=[round(k,4) for k in b.o],retrait_m=b.prof if b.basse else 0)
                for b in cible]
        else:apres=avant
        restants=sum(b.sondage(apres) for b in baies)
        mesures['masques_apres']+=restants
        assert not restants,(maison,restants,'parement encore devant le fond')
    assert mesures['tableaux']==sum(map(len,BASSES.values())),mesures
    # FA1 reprend les réglages de la planche R08, sans correction d'exposition.
    a.vue('FA1','La ruelle des Cocus',(98.4,-59.51,14.42),(93.46,-56.78,15.44),
          mm=15.5,ev=1.54,shift=.015,light='nacre')
    a.vue('FA2','Le lin derrière les grilles',(97.91,-59.086,14.285),(97.1,-59.21,14.35),
          mm=23,ev=1.61,light='nacre')
    a.vue('FA3','Les croisées de la ruelle de l’Église',(101.86,-19.01,25.39),(102.08,-12.11,24.88),
          mm=17,ev=1.24,shift=.015,light='nacre')
    audit=dict(total=dict(mesures),details=detail,note=(
        'Essai du seul parement de moellons rapporté, hors maison 003 étudiée à part. '
        'Treize colonnes et dix-neuf rangs de rayons par baie dans les 32 derniers millimètres. '
        'Les dix tableaux de la ruelle sont aussi contrôlés dans le gros œuvre sur toute leur profondeur. '
        'Le sondage ne vaut ni contrôle de tout obstacle ni relevé des intérieurs.'))
    a.s['Baies V60']=json.dumps(audit,ensure_ascii=False)
    print('Façades V60',dict(mesures),flush=True)
    return audit

