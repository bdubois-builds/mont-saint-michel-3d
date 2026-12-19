"""Construction non destructive. Toutes les cotes sont en mètres dans le repère du village."""
import importlib
import os
import math
from commun import *
from tailler import tailler, boite, prisme
import prises

ZONE={'doublons':'Parements et soutènements', 'chaperons':'Couronnements et angles',
      'mobilier':'Petit mobilier', 'elagage':'Houppiers', 'retours':'Toiture et tour', 'rives':'Joues et rives','lisiere':'Jardin du Tripot','portillon':'Terrasse haute','voirie':'Raccords des voies','itineraires':'Tracés de visite'}
FICHES=lire(D/'vues62.json')
CHOIX=[q['id']for q in FICHES]

def ouvrir():
    p=P('Village/Scenes/Venelles.blend').resolve()
    assert sha(p)=='342da4ede8d2879d9a0d85ea5ca3713b7492d1763749845c8ad7665c981fed0e'
    bpy.ops.wm.read_factory_settings(use_empty=True)
    a=bpy.context.scene
    with bpy.data.libraries.load(str(p),link=True) as (src,dst):
        dst.scenes=[next(x for x in src.scenes if x.startswith('01'))]
    old=dst.scenes[0]
    s=old.copy()
    s.name='01 • Rues et remparts du Mont'
    actif(s)
    s.animation_data_clear();s.timeline_markers.clear();s.frame_set(1)
    bpy.data.scenes.remove(a);bpy.data.scenes.remove(old)
    s.use_fake_user=True
    actif(s)
    assert len(s.objects)==7755,len(s.objects)
    return s

class Atelier:
    def __init__(self,s):
        self.s=s
        self.anciens={o.name:o for o in s.objects}
        self.modif={};self.parcours=[];self.vues=[];self.rapport={}
        self.taille=[]
        self.appliques=set()
    def reprendre(self):
        # Les caméras animées changent de trajectoire. Les maisons et les rues restent liées.
        self.parcours=json.loads(self.s['Trajets'])
        self.vues=json.loads(self.s['Vues'])
        codes={q['id'] for q in self.vues}
        self.s.camera=None
        for o in self.s.objects:
            if o.type=='CAMERA' and (o.get('code') in codes or o.name.startswith('Marche • ')):
                self.retirer(o.name)
        self.appliquer()
    def obj(self,nom):
        o=self.anciens.get(nom)
        return self.modif.get(o,o)
    def local(self,nom):
        o=self.anciens[nom]
        if o not in self.modif:
            nouveau=o.copy()
            if o.data:nouveau.data=o.data.copy()
            assert nouveau.library is None
            self.modif[o]=nouveau
        return self.modif[o]
    def murs(self,nom):
        # Figer les seules surfaces concernées, après les masques des versions antérieures.
        original=self.anciens[nom]
        if original not in self.modif:
            if not original.modifiers:return self.local(nom)
            dg=bpy.context.evaluated_depsgraph_get()
            ev=original.evaluated_get(dg)
            m=bpy.data.meshes.new_from_object(ev,preserve_all_data_layers=True,depsgraph=dg)
            n=original.copy()
            n.modifiers.clear()
            n.data=m
            assert not n.library and not n.data.library
            self.modif[original]=n
        return self.modif[original]
    def retirer(self,nom):
        self.modif[self.anciens[nom]]=None
    def couper(self,nom,centre,axe_x,axe_y,dimensions):
        return self.decoupes(nom,[(centre,axe_x,axe_y,dimensions)])
    def decoupes(self,nom,coupes):
        return self._tailler(nom,[boite(*b) for b in coupes])
    def prisme(self,nom,polygone_xy,z_min,z_max):
        return self._tailler(nom,[prisme(polygone_xy,z_min,z_max)])
    def _tailler(self,nom,vol):
        nb=tailler(self.local(nom),vol)
        self.taille.append(dict(objet=nom,volumes=len(vol),faces=nb))
        return nb
    def vue(self,id,titre,eye,look,mm=32,ev=0,shift=0,light='matin',**kw):
        assert not any(q['id']==id for q in self.vues)
        assert (Vector(eye)-Vector(look)).length>.03
        self.vues.append(dict(id=id,titre=titre,eye=list(eye),look=list(look),mm=mm,ev=ev,shift=shift,
                              light='matin' if light=='jour' else light,lieu=ZONE[self.zone],**kw))
    def trajet(self,id,points,largeur=.6,hauteur=1.90):
        assert not any(q['id']==id for q in self.parcours)
        self.parcours.append(dict(id=id,points=[list(p) for p in points],largeur=largeur,hauteur=hauteur))
    def appliquer(self):
        # Seuls les ancêtres d'objets remplacés doivent devenir locaux.
        s=self.s
        en_attente=set(self.modif)-self.appliques
        if not en_attente:return
        avant=set(s.objects)
        cache={}
        def visiter(c):
            if c in cache:return cache[c]
            obs=[o for o in c.objects if o in en_attente]
            fils=[(f,visiter(f))for f in c.children]
            fils=[(f,g) for f,g in fils if f!=g]
            t=c
            if obs or fils:
                if c.library:t=c.copy()
                for o in obs:
                    t.objects.unlink(o)
                    n=self.modif[o]
                    if n:t.objects.link(n)
                for f,g in fils:
                    t.children.unlink(f);t.children.link(g)
            cache[c]=t
            return t
        visiter(s.collection)
        actif(s)
        apres=set(s.objects)
        assert avant-apres==en_attente, [o.name for o in (avant-apres)^en_attente]
        assert apres-avant=={self.modif[o] for o in en_attente if self.modif[o]}
        self.appliques.update(en_attente)
    def construire(self,nom):
        t=time.time()
        self.zone=nom
        self.coll=bpy.data.collections.new('V62 • '+ZONE[nom])
        self.s.collection.children.link(self.coll)
        debut=len(self.taille)
        result=importlib.import_module(nom).construire(self)
        self.appliquer();actif(self.s)
        self.rapport[nom]=dict(objets=len(self.coll.all_objects),decoupes=self.taille[debut:],details=result)
        print('Test',nom,len(self.s.objects),round(time.time()-t,2),flush=True)
        ecrire('Controle/etude.json',self.rapport)
    def terminer(self):
        s=self.s
        self.appliquer()
        self.rapport['bilan']=dict(objets=len(s.objects),remplacements=[[k.name,n.name if n else None] for k,n in self.modif.items()],
                                    bibliotheques=[l.name for l in bpy.data.libraries],vues=len(self.vues))
        ecrire('Controle/etude.json',self.rapport)
        ecrire('Controle/trajets.json',self.parcours)
        self.vues=FICHES+self.vues
        assert len(set(q['id'] for q in self.vues))==len(self.vues)
        self.rapport['bilan']['vues']=len(self.vues)
        ecrire('Controle/vues.json',self.vues)
        ecrire('Controle/tirages.json',[q for q in self.vues if q['id'] in CHOIX])
        if not self.vues:return
        s['Trajets']=json.dumps(self.parcours,ensure_ascii=False)
        prises.reglage(s,self.vues)
        s.render.use_motion_blur=False;s.render.use_compositing=False;s.render.use_sequencer=False
        s.render.fps=25
        s.cycles.samples=96;s.cycles.use_denoising=True
        from marche import chronologie
        ecrire('Controle/plans.json',chronologie(s,self.vues,self.parcours))
        self.rapport['bilan']['objets']=len(s.objects)
        ecrire('Controle/etude.json',self.rapport)
        s.use_fake_user=True
        actif(s)

if __name__=='__main__':
    a=Atelier(ouvrir())
    a.reprendre()
    print('Test village',len(a.anciens),flush=True)
    for nom in sys.argv[2:]or ZONE:a.construire(nom)
    a.terminer()
    sauver(sys.argv[1])
    print('FIN')

