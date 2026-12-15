"""Appliquer la deuxième revue au fichier complet de la première livraison."""
import sys, json, importlib
from pathlib import Path
import bpy
ICI=Path(__file__).resolve().parent
sys.path[:0]=[str(ICI),str(ICI.parent),str(ICI.parents[1]/'Construction')]
import vues
ORDRE=['arcades','triforium','cloitre','mer','baies','passage','arcs_boutants','rives','bras_nord','dalles','verrieres','pinacles','oculus','parements','facade_ouest']
def creer(entree,sortie):
    if sortie.exists():raise FileExistsError(sortie)
    sortie.parent.mkdir(parents=True,exist_ok=True)
    bpy.ops.wm.open_mainfile(filepath=str(entree),use_scripts=False,load_ui=True)
    s=bpy.context.scene
    if not s.get('msm_revision_photo') or s.get('msm_revision_360'):raise ValueError("Fichier de départ incorrect")
    initial=(s.camera,s.frame_current,s.frame_start,s.frame_end)
    bilan={}
    for fichier in ORDRE:
        module=importlib.import_module(fichier)
        assert Path(module.__file__).resolve().parent==ICI
        val=module.appliquer()
        assert val,fichier
        bpy.context.view_layer.update()
        bilan[fichier]=val
        print('MODULE',fichier,str(val)[:275],flush=True)
    vues.configurer(s)
    assert initial==(s.camera,s.frame_current,s.frame_start,s.frame_end)
    bilan['nouvelles_cameras']=len(s.collection.children['Abbaye • revue 360'].objects)
    assert bilan['nouvelles_cameras']==len(vues.CADRES)
    s['msm_revision_360']='Arcatures, parements, vitrages, dallage et chevet • voir Revision/Abbaye360'
    if bpy.data.texts.get('Lisez-moi'):
        bpy.data.texts['Lisez-moi'].write('\nRevue suivante • Abbaye • revue 360. Pour les sphères, régler le format de sortie à 2:1 dans Cycles.\n')
    sortie.with_suffix('.modifications.json').write_text(json.dumps(bilan,indent=2,ensure_ascii=False)+'\n',encoding='utf-8')
    bpy.ops.file.pack_all()
    bpy.ops.wm.save_as_mainfile(filepath=str(sortie),compress=True,copy=True)
    print('SAUVEGARDE',sortie,flush=True)
if __name__=='__main__':
    creer(*(Path(x).resolve() for x in sys.argv[sys.argv.index('--')+1:]))
