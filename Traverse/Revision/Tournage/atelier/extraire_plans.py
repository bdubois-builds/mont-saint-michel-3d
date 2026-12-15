"""Extraire les caméras et l’exposition de la bibliothèque des deux films.
Lancer sous Python avec bpy 4.5.17, chemin du .blend des caméras puis dossier de sortie.
"""
import sys,hashlib,json
from pathlib import Path
import bpy

def extraire(f,d):
    d.mkdir(parents=True,exist_ok=True)
    if f.stat().st_size>5000000:
        raise ValueError('Fournir la bibliothèque des caméras seules')
    bpy.ops.wm.open_mainfile(filepath=str(f.resolve()),use_scripts=False,load_ui=False)
    plans={}; prises={}; info={'source':f.name,'sha256':hashlib.sha256(f.read_bytes()).hexdigest(),'films':{}}
    for nom in ('Sous le chœur','Vol sacré'):
        s=bpy.data.scenes[nom]
        bpy.context.window.scene=s
        dg=bpy.context.evaluated_depsgraph_get()
        assert all(ob.type=='CAMERA' for ob in s.objects)
        res=s.render
        assert res.fps==24 and res.fps_base==1 and res.resolution_x==1920 and res.resolution_y==1080
        meta={'fps':res.fps,'images':s.frame_end,'plans':len(s.timeline_markers),'obturateur':res.motion_blur_shutter,
              'source_script':s['Source caméra (SHA-256)'],'maquette_originale':s['Maquette de référence (SHA-256)']}
        info['films'][nom]=meta
        for i in range(1,s.frame_end+1):
            s.frame_set(i)
            ob=s.camera.evaluated_get(dg); k=ob.name[:4]; data=ob.data
            assert data.type=='PERSP' and data.sensor_width==36 and data.sensor_fit=='HORIZONTAL'
            expo=s.evaluated_get(dg).view_settings.exposure
            assert abs(expo-ob['Exposition du plan (IL)'])<.0001
            plans.setdefault(k,[]).append(dict(image=i,eye=list(ob.matrix_world.translation),
                rotation=list(ob.matrix_world.to_quaternion()),lens=data.lens,shift_x=data.shift_x,shift_y=data.shift_y,
                expo=expo,aspect=16/9,near=data.clip_start,far=data.clip_end,photo=ob.name,format='g'))
    for k,p in plans.items():
        for l,i in zip('ABC',[0,len(p)//2,len(p)-1]):prises[k+'-'+l]=p[i]
        print(k,p[0]['photo'],p[0]['image'],p[-1]['image'],round(p[0]['expo'],3),round(p[-1]['expo'],3))
    assert len(plans)==13 and sum(map(len,plans.values()))==3456
    for nom,obj in [('prises',prises),('poses-films',plans),('sources-films',info)]:
        (d/(nom+'.json')).write_text(json.dumps(obj,ensure_ascii=False,indent=2 if nom!='poses-films' else None)+'\n')
if __name__=='__main__':extraire(*map(Path,sys.argv[-2:]))
