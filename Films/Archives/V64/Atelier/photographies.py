"""Reprendre à l'identique les cinq prises V63 sur la scène Retouches.blend."""
from commun import *
import prises

def cadrages():
    champs=('id','lieu','titre','eye','look','mm','light','ev','plan','image','t')
    vues=[{k:q[k] for k in champs} for q in lire(D/'points.json')]
    plans={q['id']:q for q in lire('Controle/cameras.json')['plans']}
    for q in vues:
        pose=plans[q['plan']]['poses'][q['image']-1]
        assert np.allclose(q['eye'],pose[:3],atol=.00001)
        a,b=map(radians,pose[3:])
        v=Vector(q['look'])-Vector(q['eye'])
        assert v.normalized().dot(Vector((cos(a)*cos(b),sin(a)*cos(b),sin(b))))>.999999
    return vues

def tirer(s,ids,sortie='Photos',largeur=1920,ech=40):
    actif(s)
    assert not any(b.is_missing for b in bpy.data.libraries)
    pref=bpy.context.preferences.addons['cycles'].preferences
    pref.compute_device_type='OPTIX'
    pref.refresh_devices()
    for a in pref.devices:a.use=a.type=='OPTIX'
    assert any(a.use for a in pref.devices)
    s.timeline_markers.clear()
    s.animation_data_clear()
    s.frame_set(1)
    vues=cadrages()
    prises.reglage(s,vues)
    P(sortie).mkdir(exist_ok=True,parents=True)
    for q in vues:
        if ids and q['id'] not in ids:continue
        prises.photo(s,q,largeur,ech,P(sortie))
    print('FIN',flush=True)

if __name__=='__main__':
    bpy.ops.wm.open_mainfile(filepath=str(P('Village/Scenes/Retouches.blend').resolve()),load_ui=False,use_scripts=False)
    tirer(bpy.context.scene,sys.argv[1:])
