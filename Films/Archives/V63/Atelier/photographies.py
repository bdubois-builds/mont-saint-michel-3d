"""Tirages de référence dans la scène Blender complète, sur les images des films."""
from commun import *
import prises
from math import tan
# Numéro de plan, vignette de repérage parmi six, lumière.
choix=[(1,3,'matin'),(2,4,'matin'),(11,5,'ouest'),(13,4,'matin'),
       (17,4,'levant'),(20,3,'matin'),(23,2,'ouest'),(25,6,'matin'),
       (32,1,'ouest'),(38,5,'matin'),(39,5,'levant'),(45,6,'matin')]
def cadres():
    m=lire('Controle/cameras.json')
    trajets=lire('Controle/chemins.json')['plans']
    vues=[]
    for i,(n,i6,lum) in enumerate(choix,1):
        p=m['plans'][n-1]
        indice=int((i6-.5)/6*p['images'])
        x,y,z,a,b=p['poses'][indice]
        a=radians(a)
        b=radians(b)
        vues.append(dict(id=f'F{i:02}',lieu='Marche',titre=trajets[n-1]['titre'],
             eye=[x,y,z],look=[x+4*cos(a)*cos(b),y+4*sin(a)*cos(b),z+4*sin(b)],
             mm=18/tan(radians(m['champ_horizontal']/2)),light=lum,ev=.42,
             plan=p['id'],image=indice+1,t=indice/m['fps']))
    for n,frame,lum in [(6,202,"matin"),(27,79,"ouest"),(35,39,"matin"),(42,137,"ouest")]:
        p=m["plans"][n-1]
        x,y,z,a,b=p["poses"][frame-1]
        a,b=radians(a),radians(b)
        vues.append(dict(id=f"F{len(vues)+1:02}",lieu="Marche",titre=trajets[n-1]["titre"],
             eye=[x,y,z],look=[x+4*cos(a)*cos(b),y+4*sin(a)*cos(b),z+4*sin(b)],
             mm=18/tan(radians(m["champ_horizontal"]/2)),light=lum,ev=.42,
             plan=p["id"],image=frame,t=(frame-1)/m["fps"]))
    return vues
if __name__=='__main__':
    bpy.ops.wm.open_mainfile(filepath=str(P('Village/Scenes/Voirie.blend').resolve()),load_ui=False,use_scripts=False)
    s=bpy.context.scene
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
    vues=cadres()
    prises.reglage(s,vues)
    P('Photos').mkdir(exist_ok=True)
    for q in vues:
        if len(sys.argv)>1 and q['id'] not in sys.argv[1:]:continue
        prises.photo(s,q,1920,40,P('Photos'))
    print('FIN',flush=True)
