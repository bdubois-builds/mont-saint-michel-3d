"""Tirages de la visite en lumière naturelle. Conserver les mêmes paramètres entre les deux passages."""
from commun import *
import prises

def photographier(phase,selection,largeur=3840,ech=80):
    source,sortie={'avant':('Retouches','Avant65'),'apres':('Passages','Photos65')}[phase]
    p=P('Village/Scenes')/(source+'.blend')
    bpy.ops.wm.open_mainfile(filepath=str(p.resolve()),load_ui=False,use_scripts=False)
    s=bpy.context.scene
    actif(s)
    s.timeline_markers.clear()
    s.animation_data_clear()
    s.frame_set(1)
    assert not any(b.is_missing for b in bpy.data.libraries)
    pref=bpy.context.preferences.addons['cycles'].preferences
    pref.compute_device_type='OPTIX'
    pref.refresh_devices()
    for a in pref.devices:a.use=a.type=='OPTIX'
    assert any(a.use for a in pref.devices)
    vues=lire(D/'cadrages.json')
    pts=[q for q in vues if not selection or q['id'] in selection]
    if selection:assert set(selection)=={q['id'] for q in pts}
    prises.reglage(s,pts)
    P(sortie).mkdir(exist_ok=True,parents=True)
    for q in pts:
        prises.photo(s,q,largeur,ech,P(sortie))
        doc=P(sortie)/(q['id']+'.json')
        ecrire(doc,dict(lire(doc),scene=sha(p)))
    print('FIN',flush=True)

if __name__=='__main__':photographier(sys.argv[1],sys.argv[2:])
