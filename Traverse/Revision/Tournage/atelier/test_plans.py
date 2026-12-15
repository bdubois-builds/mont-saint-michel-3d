"""Rejouer chaque prise intégrée sur une scène légère et contrôler toutes les poses à 24 i/s."""
import sys,json,math,hashlib
from pathlib import Path
import bpy
from mathutils import Vector,Quaternion
from integrer import installer
from epreuves import lire,sauver,M
def verifier():
    verif={}
    maxima=[0.]*4
    for i,(k,poses) in enumerate(lire('poses-films-tournage').items()):
        bpy.ops.wm.read_factory_settings(use_empty=True)
        s=bpy.context.scene
        s['msm_tournage']=1
        for nom in ['Soleil du sud-ouest','Réverbération • nord','Soleil • lumière rasante']:
            s.collection.objects.link(bpy.data.objects.new(nom,bpy.data.lights.new(nom,'SUN')))
        cam=bpy.data.objects.new('Essai',bpy.data.cameras.new('35'))
        s.collection.objects.link(cam)
        s.camera=cam
        installer()
        contexte={'__name__':'essai'}
        script=bpy.data.texts['Tournage • choisir un plan.py'].as_string()
        assert 'from raccord import' not in script
        exec(compile(script,'choisir','exec'),contexte)
        contexte['preparer'](s,k)
        assert s.render.fps==24 and s.frame_end==len(poses)
        assert s.render.use_motion_blur and s.render.image_settings.color_depth=='16'
        for f,p in enumerate(poses,1):
            s.frame_set(f)
            q=cam.matrix_world.to_quaternion()
            erreur=[(Vector(p['eye'])-cam.matrix_world.translation).length,1.-abs(q.dot(Quaternion(p['rotation']))),
                     abs(p['lens']-cam.data.lens),abs(p['expo']-s.view_settings.exposure)]
            maxima=[max(x,y) for x,y in zip(maxima,erreur)]
            assert max(erreur)<.0001,(f,erreur)
        verif[k]=[len(poses),s.objects['Soleil du sud-ouest'].data.energy,s.render.motion_blur_shutter]
    sauver(M/'test-plans.json',dict(plans=verif,positions=sum(v[0] for v in verif.values()),
        script=hashlib.sha256(script.encode()).hexdigest(),maxima_position_rotation_focale_exposition=maxima))
    print('OK',maxima)
if __name__=='__main__':verifier()
