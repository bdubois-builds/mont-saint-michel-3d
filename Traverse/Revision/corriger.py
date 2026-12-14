"""Appliquer les retouches après assembler.py, ou à un composant si précisé."""
import importlib.util
import json
from pathlib import Path
import sys
import bpy

ICI=Path(__file__).resolve().parent
sys.path.insert(0,str(ICI))
PAR_FICHIER={
    'Traverse.blend':('raccords','fanils','gabriel','degre','toitures','nef','collateraux','abbatiale','fondations','matieres','chevet'),
    'Profondeurs.blend':('fondations',),
    'Abbatiale.blend':('abbatiale',),
    'Mont-Saint-Michel-Merveille.blend':('abbatiale','gabriel','matieres'),
}

def corriger(fichier, sortie):
    from rendre import cadrer, VUES
    if sortie.exists() or fichier==sortie:
        raise FileExistsError(sortie)
    sortie.parent.mkdir(parents=True,exist_ok=True)
    bpy.ops.wm.open_mainfile(filepath=str(fichier),use_scripts=False,load_ui=True)
    d=bpy.data
    s=bpy.context.scene
    if s.get('msm_revision_photo'):
        raise ValueError('Cette copie est déjà révisée.')
    maitre=fichier.name=='Traverse.blend'
    if maitre:
        for objet in ('Tourelle d’escalier • fût, corniche et cône',
                      'Bras du transept • couvertures, balustrades et pignons',
                      'Tour de la croisée • registre inférieur'):
            assert objet in s.objects,objet
        assert any(o.name.startswith('Pan de bois   ·   089') for o in s.objects)
    initial=(s.camera,s.frame_current,s.frame_start,s.frame_end)
    bilan={}
    for nom in PAR_FICHIER[fichier.name]:
        # Les modules historiques et les modules de révision ont parfois le même nom.
        spec=importlib.util.spec_from_file_location('revision_'+nom,ICI/(nom+'.py'))
        module=importlib.util.module_from_spec(spec)
        spec.loader.exec_module(module)
        bilan[nom]=module.appliquer()
        bpy.context.view_layer.update()
        print('APPLIQUÉ',nom,str(bilan[nom])[:240],flush=True)
    if maitre:
        cadrer(s)
        bilan['cameras_photo']=len(VUES)
        assert len(s.collection.children['Révision • photographies'].objects)==len(VUES)
        assert bilan['matieres'].get('faces_granit_bas',0)>0
        assert len(bilan['raccords'])>=4 and bilan['nef'] and bilan['toitures']
        assert bilan['fanils']['baies_ajoutees']==4 and bilan['gabriel']
        assert bilan['abbatiale']['sommets du revers du logis']==6
        assert bilan['collateraux']['travees']==8
        assert bilan['chevet']['copies']>0
        assert bilan['degre'] and bilan['abbatiale'] and bilan['fondations']
    assert initial==(s.camera,s.frame_current,s.frame_start,s.frame_end)
    s['msm_revision_photo']='Rapprochements photographiques et LiDAR • voir Revision/'
    s['attribution']='Mont-Saint-Michel — La Traversée, Drones-Center, IGN, OSM et contributeurs. Voir LICENCES.md.'
    if maitre:
        texte=d.texts.get('Lisez-moi')
        if texte:
            texte.write('\nRévision photo • Voir les caméras de la collection « Révision • photographies ».\n')
            texte.write('Formats et expositions dans les propriétés des caméras. Détails dans Revision/.\n')
    bpy.ops.file.pack_all()
    sortie.with_suffix('.modifications.json').write_text(json.dumps(bilan,ensure_ascii=False,indent=2)+'\n')
    bpy.ops.wm.save_as_mainfile(filepath=str(sortie),compress=True,copy=True)
    print('ENREGISTRÉ',sortie,len(d.objects),len(d.meshes),len(d.materials),len(d.images),flush=True)

if __name__=='__main__':
    corriger(*(Path(p).resolve() for p in sys.argv[sys.argv.index('--')+1:]))
