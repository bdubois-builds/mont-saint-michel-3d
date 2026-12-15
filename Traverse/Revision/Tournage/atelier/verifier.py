"""Contrôles de la scène effectivement enregistrée."""
import hashlib,sys,json
from pathlib import Path
import bpy
import controle,gabarit,epreuves,assembler

M=epreuves.M
def verifier(fichier):
    ops=epreuves.lire('operations')
    assert ops['sha256']==assembler.sha(fichier)
    bpy.ops.wm.open_mainfile(filepath=str(fichier),use_scripts=False,load_ui=False)
    s=bpy.context.scene
    assert s.get('msm_tournage') and s.render.image_settings.color_depth=='16'
    assert assembler.film()==ops['apres']
    assert s.unit_settings.scale_length==1
    assert all(s.objects[o].hide_render and s.objects[o].hide_viewport for o in ops['bancs']['instances_masquees'])
    assert all(not s.objects[o].hide_render for o in ops['bancs']['objets'])
    original=epreuves.lire('inventaire-avant')
    relu=controle.inventaire()
    epreuves.sauver(M/'inventaire-apres.json',relu)
    assert relu['empreintes_images_incorporees']==original['empreintes_images_incorporees']
    assert not (relu['alertes'] or relu['uv_a_verifier'] or relu['bibliotheques'])
    print('MATIÈRES OK',flush=True)
    assert epreuves.traversee(s)==epreuves.lire('traversee')
    assert epreuves.lire('poses-films-tournage')==json.loads(bpy.data.texts['Tournage • poses.json'].as_string())
    script=bpy.data.texts['Tournage • choisir un plan.py'].as_string()
    assert hashlib.sha256(script.encode()).hexdigest()==epreuves.lire('test-plans')['script']
    r=gabarit.controle(s,'-tournage')
    epreuves.sauver(M/'gabarit-apres.json',r)
    print('DÉGAGEMENTS',r['minima'],len(r['intersections']),r['intersections'][:7],flush=True)
    environnement={'__name__':'controle'}
    exec(compile(script,'prise','exec'),environnement)
    prises=environnement['preparer'](s,'VM03')
    verif=[]
    for i in (1,100,109,140,215,216):
        s.frame_set(i)
        p=prises[i-1]
        assert max(abs(v-w)for v,w in zip(p['eye'],s.camera.matrix_world.translation))<1.e-5
        assert abs(s.view_settings.exposure-p['expo'])<1.e-5
        verif.append([i,s.camera.data.lens,s.view_settings.exposure])
    epreuves.sauver(M/'reouverture.json',dict(fichier=fichier.name,empreinte=ops['sha256'],
        photos=len(relu['empreintes_images_incorporees']),parametres_conserves=True,
        traversee=1721,poses_film=3456,controle_VM03=verif))
    print('RÉOUVERTURE OK',flush=True)

if __name__=='__main__':verifier(Path(sys.argv[-1]).resolve())
