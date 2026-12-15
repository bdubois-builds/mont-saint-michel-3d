"""Master du Mont. Python avec bpy 4.5.17. Travaille dans une copie ouverte en mémoire.
Les scènes de prise de vues utilisent le même décor que la scène principale.
Aucun fichier source n'est écrasé.
"""
import bpy,importlib.util,sys,os,math,hashlib,collections,argparse
from pathlib import Path
from mathutils import Matrix,Vector
D=Path(__file__).resolve().parent
P=D.parent
REF='56f5fe6c65264c4000b9693725eda16e9725f662e18ddef27b4bb1b3d4112bf5'
CTX='00 • Le Mont • master'
def module(path,alias):
    sp=importlib.util.spec_from_file_location(alias,P/path)
    m=importlib.util.module_from_spec(sp)
    sp.loader.exec_module(m);return m
def note(s):
    print('•',s,flush=True)
def empreinte(f):
    with f.open('rb') as g:return hashlib.file_digest(g,'sha256').hexdigest()
def importer(path):
    with bpy.data.libraries.load(str(path),link=False) as (a,b):b.scenes=list(a.scenes)
    for sc in b.scenes:
        sc.use_fake_user=True
        sc.render.filepath='//Rendus/'+sc.name.replace(' ','-')+'-'
        sc.render.engine='CYCLES';sc.cycles.device='CPU'
        sc.cycles.denoiser='OPENIMAGEDENOISE';sc.cycles.denoising_use_gpu=False
        sc.render.use_persistent_data=False
    note(path.name+' • '+str([s.name for s in b.scenes]))
    return b.scenes
def remplacer(ancien,nouveau):
    for c in list(ancien.users_collection):
        c.objects.link(nouveau)
        c.objects.unlink(ancien)
    assert not ancien.users_collection
    bpy.data.objects.remove(ancien,do_unlink=True)
def raccords(s):
    ch=module('Chevaliers/Atelier/raccorder.py','lier_chevaliers')
    pm=module('Promenoir/Atelier/implantation.py','lier_promenoir')
    ro=module('Roue/Atelier/implantation.py','lier_roue')
    ancien=s.objects[ch.mur];ancien.data=ch.alleger(ancien)
    ancien['Raccord']='Feuillures et embrasures du scriptorium dégagées'
    m=s.objects['Promenoir • repère de la Merveille'].matrix_world.copy()
    ancien=s.objects[pm.nom];nouveau=pm.ajuster(ancien,m)
    remplacer(ancien,nouveau)
    ro.prolonger(s)
    ancien=s.objects[ro.cible]
    nouveau=ro.degager(ancien,s.objects[ro.ancre].matrix_world.inverted())
    assert nouveau!=ancien
    remplacer(ancien,nouveau)
    bpy.context.view_layer.update()
    obs=s.objects[ro.corrige].evaluated_get(bpy.context.evaluated_depsgraph_get())
    assert not ro.selection(obs,s.objects[ro.ancre].matrix_world.inverted())
    note('Soubassement, Chevaliers, poutres et seuil du poulain contrôlés')
def variantes(s):
    # Reprendre les corrections de matière des films sans effacer les animations de la maquette.
    sys.path.insert(0,str(P/'Nuances'))
    v=module('Nuances/versant.py','versant20')
    v.appliquer(s)
    portes=module('Nuances/portes.py','portes20')
    note('Portes '+str(portes.corriger(s)))
    module('Nuances/cameras/final.py','fin19').ogives(s)
    module('Nuances/salle_detail.py','hotes_detail').regler(s)
    assert bpy.data.materials.get('Hôtes • chaux mate entre les dalles')
    # Le soleil du réfectoire est spécifique au plan V21. En faire une copie séparée.
    soleil=s.objects['Soleil du sud-ouest']
    source=(soleil.rotation_euler.copy(),soleil.data.energy,soleil.data.color[:],soleil.data.angle)
    module('Rayons/jour.py','jour21').regler(s)
    ete=soleil.copy();ete.data=soleil.data.copy();ete.name='Réfectoire • soleil oblique V21'
    ete.animation_data_clear();ete.data.animation_data_clear()
    soleil.rotation_euler,soleil.data.energy,soleil.data.color,soleil.data.angle=source
    assert s['prise_rayons'] and s['nuances_ouest']
    return ete
def nouvelle_scene_cam(s,cam,nom,soleil=None):
    cam.name=nom
    cam.world=s.world
    cam.use_nodes=False;cam.render.use_compositing=False;cam.render.use_sequencer=False
    cam.cycles.samples=128;cam.cycles.use_denoising=True;cam.cycles.use_adaptive_sampling=True
    cam.cycles.adaptive_threshold=.016;cam.cycles.texture_limit_render='OFF';cam.cycles.max_bounces=9
    cam.cycles.transparent_max_bounces=16;cam.cycles.transmission_bounces=8
    cam.render.resolution_percentage=100;cam.render.image_settings.file_format='PNG';cam.render.image_settings.color_depth='16'
    cam.render.filepath='//Rendus/'+nom[:2]+'-'
    cam.render.threads_mode='AUTO';cam.render.use_simplify=False
    for c in s.collection.children:
        if soleil and c.name=='Baie et lumières':
            lot=bpy.data.collections.new('Baie et lumières • V21')
            cam.collection.children.link(lot)
            for o in c.objects:lot.objects.link(soleil if o.name=='Soleil du sud-ouest' else o)
            for child in c.children:lot.children.link(child)
        else:cam.collection.children.link(c)
    for o in s.collection.objects:cam.collection.objects.link(o)
    assert not soleil or (soleil.name in cam.objects and 'Soleil du sud-ouest' not in cam.objects)
    cam.frame_set(1)
def monter(crypte,dest):
    master=P/'Tournage/Traverse-Tournage.blend'
    assert empreinte(master)==REF,'Vérifier la version des raccords'
    bpy.ops.wm.open_mainfile(filepath=str(master),load_ui=True,use_scripts=False)
    bpy.context.preferences.filepaths.save_version=0
    s=bpy.context.scene;s.frame_set(398);s.name=CTX
    n0=len(s.objects)
    note('Maquette • '+str(n0)+' objets, '+str(len(bpy.data.images))+' images')
    ete=variantes(s)
    decors=bpy.data.collections.new('Intérieurs • quatre salles intégrées')
    s.collection.children.link(decors)
    fichiers=[
        ('Chevaliers-Film/Chevaliers-15s.blend','Salle des Chevaliers','13 • Chevaliers'),
        ('Promenoir/Promenoir-des-moines.blend','Promenoir des moines','12 • Promenoir'),
        ('Roue-Film/Roue-15s.blend','Salle de la Roue','11 • Roue'),
        (crypte,'Crypte Saint-Martin','10 • Saint-Martin')]
    for f,cle,nom in fichiers:
        scenes=importer(P/f)
        for a in scenes:
            a.name=nom+(' • 15 s' if len(a.timeline_markers)==3 else ' • Vues')
            a.render.filepath='//Rendus/'+a.name.replace(' ','-')+'-'
        root=next(c for c in scenes[0].collection.children if c.name==cle)
        # La scène maître et les plans isolés partagent les maillages, les collections et les matériaux.
        # Séparer les soleils de studio pour éviter la superposition de plusieurs heures du jour.
        soleils=[o for o in root.all_objects if o.type=='LIGHT' and o.data.type=='SUN']
        if soleils:
            ext=bpy.data.collections.new(nom+' • soleil de prise de vues')
            for a in scenes:a.collection.children.link(ext)
            for o in soleils:
                ext.objects.link(o)
                for lot in list(o.users_collection):
                    if lot!=ext and (lot==root or lot in list(root.children_recursive)):lot.objects.unlink(o)
        if cle=='Salle des Chevaliers':
            fixe=scenes[0].copy();fixe.use_fake_user=True
            for mark in list(fixe.timeline_markers):fixe.timeline_markers.remove(mark)
            fixe.name=nom+' • Vues';fixe.render.filepath='//Rendus/Chevaliers-'
            fixe.camera=next(o for o in root.all_objects if o.name.startswith('Ch. 01 '))
            fixe.render.use_motion_blur=False;fixe.render.resolution_x=2400;fixe.render.resolution_y=1500
            fixe.frame_set(1)
        decors.children.link(root)
        for ob in root.all_objects:
            if ob.type=='LIGHT' and ob.data.type=='AREA':ob.visible_transmission=False;ob.visible_glossy=False
        note(cle+' • '+str(len(root.all_objects))+' objets intégrés')
    bpy.context.view_layer.update()
    raccords(s)
    module('Master-Mont/jours.py','retours_saint_martin').amenager(s)
    note('Maquette complète • '+str(len(s.objects))+' objets')
    s['Salle 09']='Crypte Saint-Martin • étage médian'
    s['Ensemble']='V19, corrections V20 et V21, Chevaliers, Promenoir, Roue et Saint-Martin'
    s['Parcours']='Les quatre salles sont implantées dans le même repère métrique. Certaines circulations intermédiaires restent à restituer.'
    s['Maquette source SHA256']=REF
    s.render.filepath='//Rendus/Mont-';s.cycles.device='CPU'
    s.render.threads_mode='AUTO';s.render.use_persistent_data=False
    s.cycles.texture_limit_render='OFF';s.cycles.use_denoising=True;s.cycles.samples=128;s.cycles.denoiser='OPENIMAGEDENOISE'
    s.cycles.denoising_use_gpu=False;s.cycles.max_bounces=10;s.cycles.transparent_max_bounces=16;s.cycles.transmission_bounces=8
    for f,nom in [('Vol/Camera-V19.blend','01 • Vol • 2088 poses'),('Nuances/Camera-Salle.blend','02 • Hôtes • 15 s'),('Rayons/Cameras-Rayons.blend','03 • Réfectoire et Gros Piliers • 25 s')]:
        a,=importer(P/f)
        nouvelle_scene_cam(s,a,nom,ete if f.startswith('Rayons') else None)
    s.frame_set(398)
    # Conserver les références et la notice dans le fichier, y compris après déplacement.
    for chemin in ('Tournage/Credits-modele.md','Tournage/Licences-modele.md','Tournage/GPL-3.0.txt','Saint-Martin/References.csv'):
        f=P/chemin
        if f.exists():
            b=bpy.data.texts.new('Crédits • '+f.name);b.write(f.read_text())
    for lib in list(bpy.data.libraries):
        assert not list(lib.users_id),lib.name
        bpy.data.libraries.remove(lib)
    assert all(i.packed_file or i.source not in ('FILE','TILED','SEQUENCE') for i in bpy.data.images)
    for a in bpy.data.scenes:
        assert a.camera and a.camera.name in a.objects,a.name
        note(f'{a.name} • {len(a.objects)} objets • {a.camera.name}')
    for e in bpy.data.screens:
        for area in e.areas:
            if area.type=='VIEW_3D':
                v=area.spaces.active;v.overlay.show_overlays=False;v.clip_end=85000;v.clip_start=.025
                v.camera=s.camera;v.region_3d.view_perspective='CAMERA';v.shading.type='SOLID';v.shading.color_type='MATERIAL'
    txt=bpy.data.texts.new('00 • Lire le master.txt')
    txt.write("""Le Mont-Saint-Michel • Master d’architecture
Dans la liste des scènes, 00 réunit le Mont et les quatre salles ajoutées.
Les scènes 01 à 03 partagent ce décor pour les animations du vol, des Hôtes et de la Merveille.
Les scènes 10 à 13 reprennent les salles en isolation avec leurs lumières de tournage.
Les cinq baies de la crypte empruntent un jour réfléchi sur la chaux dans les scènes 00 à 03.
Les versions Vues permettent de changer de caméra. Pour apprécier les textures et le verre, utiliser Cycles.
La Traversée et les différentes visites ne sont pas encore reliées par un cheminement continu.
Les cotes restituées ne sont pas un relevé topographique. Voir également les notices fournies.
""")
    bpy.context.view_layer.update()
    if dest:
        assert not dest.exists() and dest.suffix=='.blend'
        bpy.ops.wm.save_as_mainfile(filepath=str(dest),compress=True,relative_remap=False)
        note('Écrit • '+str(dest)+' • '+str(dest.stat().st_size))
if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--crypte',type=Path,default=P/'Saint-Martin/Crypte-Saint-Martin.blend')
    parser.add_argument('--essai',action='store_true')
    parser.add_argument('--sortie',type=Path,default=D/'Mont-Saint-Michel-Master.blend')
    a=parser.parse_args()
    monter(a.crypte.resolve(),None if a.essai else a.sortie.resolve())

