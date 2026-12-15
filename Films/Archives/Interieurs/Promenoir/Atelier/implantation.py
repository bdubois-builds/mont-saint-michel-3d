"""Raccord de volume lié aux fichiers du projet. L'original du parvis reste intact."""
from pathlib import Path
import bpy,sys
from mathutils import Matrix,Vector
d=Path(__file__).resolve().parent.parent
pm=d/'Promenoir-des-moines.blend'
modele=d.parent/'Chevaliers'/'Mont-et-Chevaliers.blend'
out=d/'Implantation.blend'
nom='Merveille ouest • Soubassement du parvis'
def charger(path,noms):
    with bpy.data.libraries.load(str(path),relative=True,link=True) as (src,res):
        assert all(k in src.collections for k in noms),(noms,src.collections[:12])
        res.collections=noms
    return res.collections

def ajuster(o,origine):
    obj=o.copy();obj.data=o.data.copy();obj.name='Parvis • retrait derrière le promenoir'
    T=origine.inverted()@o.matrix_world
    Ti=T.inverted()
    M=obj.data
    # Deux volumes superposés du contrefort Ouest. Repérer uniquement
    # leurs faces intérieures, dans le repère métrique de la salle.
    n=0
    for v in M.vertices:
        u=T@v.co
        if -1.30<u.x<1.83 and 1.82<u.y<2.04 and -6.10<u.z<6.83:
            u.y=4.248
            v.co=Ti@u
            n+=1
    M.update()
    print('Nombre de sommets en retrait',n,flush=True)
    assert n>0 and not M.validate()
    for f in M.polygons:
        v=[T@M.vertices[i].co for i in f.vertices]
        if all(max(p[k] for p in v)>mini and min(p[k] for p in v)<maxi
               for k,(mini,maxi) in enumerate([(0,26.80),(-3.19,3.19),(0,5.12)])):
            raise RuntimeError('Intersection avec la salle',v)
    obj['Retrait en mètres']=4.248
    return obj

def monter():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    bpy.context.preferences.filepaths.save_version=0
    s=bpy.context.scene;s.name='Implantation • Promenoir et Chevaliers'
    bpy.ops.wm.save_as_mainfile(filepath=str(out),compress=True)
    salle,=charger(pm,['Promenoir des moines'])
    chevaliers,mont=charger(modele,['Salle des Chevaliers','Le Mont • décor lié au film'])
    for c in (salle,chevaliers,mont):s.collection.children.link(c)
    s.frame_set(398);bpy.context.view_layer.update()
    origine=s.objects['Promenoir • repère de la Merveille'].matrix_world.copy()
    copie=ajuster(s.objects[nom],origine)
    # Ne dupliquer que les branches de l'arbre qui portent le raccord
    # ou contiennent des sources de la salle adjacente.
    def dupliquer(c,voisin=False):
        if not voisin and not c.all_objects.get(nom):return c
        l=bpy.data.collections.new(c.name+' • implantation' if not voisin else c.name+' • voisine')
        for o in c.objects:
            if o.name==nom:l.objects.link(copie)
            elif voisin and o.type=='LIGHT':
                ob=o.copy();ob.visible_transmission=False;ob.visible_glossy=False;l.objects.link(ob)
            else:l.objects.link(o)
        for g in c.children:l.children.link(dupliquer(g,voisin))
        return l
    for g,v in [(mont,False),(chevaliers,True)]:
        nouveau=dupliquer(g,v)
        s.collection.children.unlink(g);s.collection.children.link(nouveau)
    bpy.context.view_layer.update()
    s.camera=next(o for o in salle.all_objects if o.name.startswith('Pm. 09 '))
    s['Lecture']='Implantation des salles dans le décor extérieur. Pour le rendu, ouvrir chaque salle dans son fichier autonome.'
    s.render.engine='CYCLES';s.cycles.samples=128;s.cycles.use_denoising=True
    s.render.resolution_x=1920;s.render.resolution_y=1200
    s.render.filepath='//Images/raccord-'
    s.view_settings.view_transform='AgX';s.view_settings.look='AgX - Medium High Contrast'
    s.view_settings.exposure=-.956
    s.world=bpy.data.worlds.new('Jour du parvis');s.world.color=(.141,.184,.24)
    for e in bpy.data.screens:
        for area in e.areas:
            if area.type!='VIEW_3D':continue
            v=area.spaces.active
            v.camera=s.camera;v.region_3d.view_perspective='CAMERA'
            v.region_3d.view_location=origine@Vector((11.8,.22,2.2));v.overlay.show_overlays=False
            v.shading.color_type='MATERIAL';v.shading.show_cavity=True;v.shading.cavity_type='WORLD'
            v.clip_start=.021;v.clip_end=10000
    assert not s.objects.get(nom)
    print('Implantation',len(s.objects),'objets',flush=True)
    bpy.ops.wm.save_as_mainfile(filepath=str(out),compress=True,relative_remap=True)

def verifier():
    bpy.ops.wm.open_mainfile(filepath=str(out),load_ui=True,use_scripts=False)
    s=bpy.context.scene
    print('Raccord rouvert',s.name,'•',len(s.objects),'objets • caméra',s.camera.name)
    assert len(s.objects)>2000
    assert s.objects.get('Promenoir • repère de la Merveille')
    assert s.objects.get('Chevaliers • repère de la Merveille')
    assert s.objects.get('Parvis • retrait derrière le promenoir') and not s.objects.get(nom)
    for b in bpy.data.libraries:
        print('Référence',b.filepath)
        assert b.filepath.startswith('//') and not b.is_missing
    print('Contrôle des dépendances réussi.')
if __name__=='__main__':
    if '--controle' in sys.argv:verifier()
    else:monter()
