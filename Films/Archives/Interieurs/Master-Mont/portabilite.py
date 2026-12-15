"""Contrôle de lecture mobile du master. Aucun fichier source n'est déplacé."""
from pathlib import Path
import sys,bpy,collections,os,tempfile,runpy
D=Path(__file__).resolve().parent
master=D/'Mont-Saint-Michel-Master.blend'
with tempfile.TemporaryDirectory(dir=D) as tmp:
    # Nouveau nom, autre profondeur de dossier, exactement les mêmes données sur disque.
    d=Path(tmp)/'verification'/'copie';d.mkdir(parents=True)
    autre=d/'Seul.blend'
    os.link(master,autre)
    assert len(list(d.iterdir()))==1
    bpy.ops.wm.open_mainfile(filepath=str(autre),use_scripts=False,load_ui=True)
    print('Ouverture sous un nouveau nom •',len(bpy.data.scenes),'scènes •',len(bpy.context.scene.objects),'objets')
    assert not bpy.data.libraries and len(bpy.data.scenes)==12
    chemins=collections.Counter(bpy.utils.blend_paths(packed=True))
    print('Chemins enregistrés, provenance comprise',len(chemins))
    faibles=collections.Counter()
    autres=[]
    fich=bpy.data.file_path_map()
    for ob,paths in fich.items():
        f=getattr(ob,'library_weak_reference',None)
        for name in paths:
            if f and bpy.path.abspath(f.filepath)==bpy.path.abspath(name):
                faibles[name]+=1
            elif name.endswith('.blend'):
                autres.append((ob.name,type(ob).__name__,name))
    print('Autres références .blend',len(autres),autres[:4])
    assert not autres
    assert all(not i.is_missing and not i.library for i in bpy.data.objects)
    assert all(i.packed_file or i.source not in ('FILE','TILED','SEQUENCE') for i in bpy.data.images)
    print('Images incorporées',sum(bool(i.packed_file) for i in bpy.data.images))
    bpy.ops.file.report_missing_files()
    print('Bibliothèques Blender liées',len(bpy.data.libraries))
    for nom in ('10 • Saint-Martin • Vues','11 • Roue • Vues','12 • Promenoir • Vues','13 • Chevaliers • Vues'):
        s=bpy.data.scenes[nom];bpy.context.window.scene=s
        bpy.context.view_layer.update()
        assert all(not o.is_missing and not o.library for o in s.objects)
        if '--rendus' in sys.argv:
            s.render.resolution_x=544;s.render.resolution_y=340;s.render.resolution_percentage=100
            s.render.image_settings.file_format='JPEG';s.render.image_settings.color_depth='8';s.render.image_settings.quality=96
            s.cycles.samples=5;s.cycles.adaptive_min_samples=4;s.cycles.use_denoising=True;s.cycles.denoiser='OPENIMAGEDENOISE'
            s.render.use_motion_blur=False;s.render.use_persistent_data=False
            s.render.filepath=str(D/('Controle-'+nom[:2]+'.jpg'))
            bpy.ops.render.render(write_still=True,scene=s.name)
        print('Scène vérifiée',nom,s.camera.name,flush=True)
    print('Réouverture terminée.')
    if '--raccords' in sys.argv:
        bpy.context.window.scene=bpy.data.scenes['00 • Le Mont • master']
        runpy.run_path(str(D/'raccord.py'),init_globals={'master_ouvert':True})

