"""Reconstruire le point de départ commun des retouches, d'après les branches du dépôt."""
from pathlib import Path
import sys, json, runpy, random
import bpy
import numpy as np

ROOT = Path(__file__).resolve().parents[1]
CONSTRUCTION = ROOT / 'Construction'
RUE = CONSTRUCTION / 'Rue'
ZONES = ('entree','haut','remparts','venelles','ouest','silhouette','maisons',
         'avancee','fanils','abbaye','poulain','interieurs-a','interieurs-b','interieurs-existants')

def assembler(fichier, sortie):
    if sortie.exists() or fichier == sortie:
        raise FileExistsError(sortie)
    sortie.parent.mkdir(exist_ok=True,parents=True)
    bpy.ops.wm.open_mainfile(filepath=str(fichier),use_scripts=False,load_ui=True)
    scene=bpy.context.scene
    scene.frame_set(398)
    random.seed(42)
    np.random.seed(42)
    sys.path.insert(0,str(RUE))
    import rue
    journaux={}
    for zone in ('rue',*ZONES):
        cfg=RUE/'rue.json' if zone=='rue' else RUE/'zones'/zone/f'rue-{zone}.json'
        journaux[zone]=rue.appliquer(scene,str(cfg))
        bpy.context.view_layer.update()
        print('ZONE',zone,len(journaux[zone]),len(bpy.data.objects),flush=True)
    sortie.with_suffix('.zones.json').write_text(json.dumps(journaux,indent=2,ensure_ascii=False)+'\n')
    # Les deux premiers scripts construisent sous __fix__, le troisième dès son chargement.
    for nom in ('tour_croisee','bras_transept','tourelle_escalier'):
        runpy.run_path(str(CONSTRUCTION/(nom+'.py')),run_name='__fix__')
        bpy.context.view_layer.update()
    for nom in ('Tour de la croisée • registre inférieur','Bras du transept • couvertures, balustrades et pignons',
                'Tourelle d’escalier • fût, corniche et cône'):
        assert nom in scene.objects,nom
    bpy.ops.file.pack_all()
    bpy.ops.wm.save_as_mainfile(filepath=str(sortie),compress=True,copy=True)
    print('INTÉGRATION',len(bpy.data.objects),len(bpy.data.meshes),len(bpy.data.materials),len(bpy.data.images))

if __name__=='__main__':
    assembler(*(Path(n).resolve() for n in sys.argv[sys.argv.index('--')+1:]))
