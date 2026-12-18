"""Produire un secteur autonome et installer les caméras de contrôle."""
from vues import *
from terrasse_sud import appliquer, COL

VUES=['Jardin','Muret','Palier','Clos','Retour']

def charger(src):
    bpy.ops.wm.open_mainfile(filepath=str(Path(src).resolve()),load_ui=False,use_scripts=False)
    s=bpy.context.scene
    bpy.ops.object.make_local(type='ALL')
    bpy.data.orphans_purge(do_recursive=True)
    if any(i.library for i in bpy.data.images):raise ValueError('Images toujours liées')
    if any(i.source=='FILE' and not i.packed_file for i in bpy.data.images):
        raise ValueError('Image externe')
    return s

def plateau_sud(s):
    plateau(s,1440,12)
    s.name='Le jardin sud'
    s.render.filepath='//Jardin-'
    s.render.use_persistent_data=False
    s.frame_start=1;s.frame_end=len(VUES)
    for k,nom in enumerate(VUES,1):
        cam=camera(s,nom)
        s.timeline_markers.new(nom,frame=k).camera=cam
        s.view_settings.exposure=cam['EV']
        s.view_settings.keyframe_insert('exposure',frame=k)
    s.frame_set(1);s.camera=s.timeline_markers.get(VUES[0]).camera
    bpy.context.view_layer.update()
    s.unit_settings.system='METRIC'
    for screen in bpy.data.screens:
        for area in screen.areas:
            if area.type!='VIEW_3D':continue
            space=area.spaces.active
            space.overlay.show_overlays=False
            space.clip_start=.04;space.clip_end=5000
            space.shading.type='SOLID'
            space.shading.color_type='MATERIAL';space.shading.show_cavity=True
            space.region_3d.view_distance=42
            space.region_3d.view_location=g(9,5,35.6)
            space.region_3d.view_perspective='CAMERA'
            space.region_3d.view_camera_zoom=10
    notice=bpy.data.texts.new('Lire • Jardin sud')
    notice.write('Jardin sud du Mont-Saint-Michel   /   Étude de restitution\n\n'
                 'Images 1 à 5   •   Ensemble, muret, escalier, jardin clos, façade\n'
                 'F12   •   Calculer la vue active. Le mode Solide ne rend ni les feuilles ni les textures.\n'
                 'Le secteur se limite au jardin et à ses abords. Le lointain est coupé.\n'
                 'Sources, hypothèses et commandes de comparaison dans le carnet et le fichier README.\n')
    return s

def optimiser():
    # Même plafond de résolution pour les cartes de couleur du contexte que dans Cycles.
    import tempfile
    with tempfile.TemporaryDirectory() as t:
        exp=bpy.data.scenes.new('Export des matériaux')
        exp.render.image_settings.file_format='JPEG'
        exp.render.image_settings.color_mode='RGB'
        exp.render.image_settings.quality=88
        exp.view_settings.view_transform='Standard'
        for img in list(bpy.data.images):
            if img.colorspace_settings.name!='sRGB' or not img.name.endswith('_couleur.jpg'):continue
            w,h=img.size
            if max(w,h)<=2048:continue
            assert img.packed_file and not img.library
            nom=img.name
            fic=Path(t)/nom
            img.scale(round(w*2048/max(w,h)),round(h*2048/max(w,h)))
            img.save_render(str(fic),scene=exp)
            repl=bpy.data.images.load(str(fic),check_existing=False)
            repl.pack()
            repl.filepath='//Cartes/'+nom
            img.user_remap(repl)
            bpy.data.images.remove(img)
            repl.name=nom
            print('CARTE',nom,repl.packed_file.size)
        bpy.data.scenes.remove(exp)

def produire(src,out):
    s=charger(src)
    # Les détails fins de l'hôtel au-dessous de la terrasse, hors des cinq cadrages,
    # restent dans le master. Exclusion limitée à l'extrait autonome.
    from calage import vertices
    for ob in list(s.objects):
        if ob.type!='MESH' or len(ob.data.vertices)<10000:continue
        u,v,z=vertices(ob)
        if v.max()<-25 and z.max()<30:
            print("HORS CADRE",ob.name)
            bpy.data.objects.remove(ob,do_unlink=True)
    bpy.data.orphans_purge(do_recursive=True)
    donnees=appliquer(s)
    plateau_sud(s)
    optimiser()
    print('NOUVEAU',donnees)
    print('LIB',len(bpy.data.libraries),'IMG',len(bpy.data.images),'OBJ',len(s.objects))
    bpy.context.preferences.filepaths.save_version=0
    bpy.ops.wm.save_as_mainfile(filepath=str(out.resolve()),compress=True)
    print('TAILLE',out.stat().st_size)

if __name__=='__main__':
    produire(sys.argv[1],D/'Modele'/'Jardin-Sud.blend')
