"""Vue juste avant et juste après chaque raccord, avec flou de caméra à 24 i/s."""
import sys,json
from pathlib import Path
import bpy
from mathutils import Quaternion,Vector
from epreuves import fixer,lire,regler,sauver,R
from raccord import soleil

def essai(f):
    bpy.ops.wm.open_mainfile(filepath=str(f.resolve()),use_scripts=False,load_ui=False)
    s=bpy.context.scene
    s.frame_set(398)
    fixer(s)
    soleil(s,'VM')
    s.render.use_motion_blur=True
    s.render.motion_blur_shutter=.34
    s.render.motion_blur_position='CENTER'
    s.render.fps=24
    s.render.fps_base=1
    s.render.resolution_x=448
    s.render.resolution_y=252
    s.cycles.samples=4
    for o in s.objects:
        if o.type=='MESH':
            o.cycles.use_deform_motion=False
            o.cycles.use_motion_blur=False
    dest=R/'mouvement'
    dest.mkdir(exist_ok=True)
    sc=json.loads(bpy.data.texts['Tournage • poses.json'].as_string())
    poses={p['image']:p for k,a in sc.items() if k.startswith('VM') for p in a}
    cam=s.camera
    for i in [336,337,696,697,1272,1273]:
        cam.animation_data_clear()
        cam.data.animation_data_clear()
        precedent=None
        for df in [-1,0,1]:
            p=poses[i+df]
            regler(cam,p)
            q=Quaternion(p['rotation'])
            if precedent is not None:q.make_compatible(precedent)
            cam.rotation_quaternion=q
            precedent=q
            for prop in ('location','rotation_quaternion'):
                cam.keyframe_insert(data_path=prop,frame=398+df)
            for prop in ('lens','shift_x','shift_y'):
                cam.data.keyframe_insert(data_path=prop,frame=398+df)
        for o in (cam,cam.data):
            a=o.animation_data
            for fc in a.action.layers[0].strips[0].channelbag(a.action_slot).fcurves:
                for key in fc.keyframe_points:key.interpolation='LINEAR'
                fc.update()
        s.frame_set(398)
        p=poses[i]
        s.view_settings.exposure=p['expo']
        assert (Vector(p['eye'])-cam.matrix_world.translation).length<.0001
        assert abs(Quaternion(p['rotation']).dot(cam.matrix_world.to_quaternion()))>.999999
        k=f'VM-{i:04}'
        s.render.filepath=str(dest/(k+'.png'))
        bpy.ops.render.render(write_still=True)
        sauver(dest/(k+'.json'),dict(p,obturateur=.34,taille=[448,252],echantillons=4))
        print('VUE',k,flush=True)
    # Épreuves à l'échelle de sortie, caméra fixe, extraites directement au rendu.
    gros_plans(s,sc)

def gros_plans(s,sc):
    from Production.lent import inlay
    cam=s.camera
    cam.animation_data_clear()
    cam.data.animation_data_clear()
    dest=R/'extraits-1080'
    dest.mkdir(exist_ok=True)
    s.render.use_motion_blur=False
    s.render.resolution_x=1920
    s.render.resolution_y=1080
    s.render.use_border=True
    s.render.use_crop_to_border=True
    s.render.image_settings.color_depth='16'
    s.cycles.samples=8
    a,b=368,240
    for k,n,x,y in [('VM03',589,602,249),('VM07',1357,779,128),
                    ('SC03',553,1057,465),('SC06',1789,276,389)]:
        if k=='SC03':
            soleil(s,'SC')
            inlay(s)
        p=next(v for v in sc[k] if v['image']==n)
        regler(cam,p)
        s.view_settings.exposure=p['expo']
        s.render.border_min_x=x/1920
        s.render.border_max_x=(x+a)/1920
        s.render.border_min_y=1-(y+b)/1080
        s.render.border_max_y=1-y/1080
        bpy.context.view_layer.update()
        nom=f'{k}-{n}'
        s.render.filepath=str(dest/(nom+'.png'))
        bpy.ops.render.render(write_still=True)
        sauver(dest/(nom+'.json'),dict(p,cadre=[1920,1080],zone=[x,y,a,b],bits=16,echantillons=8))
        print('EXTRAIT',nom,flush=True)

if __name__=='__main__':essai(Path(sys.argv[1]))
