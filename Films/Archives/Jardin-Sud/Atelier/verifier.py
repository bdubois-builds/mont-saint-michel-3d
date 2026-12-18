"""Rouvrir le secteur seul, tester ses caméras, l'emprise modifiée et les deux états."""
from vues import *
from terrasse_sud import COL, ARBRES, MOD, afficher, appliquer, BANCS, niveau, monde
from mathutils import Vector
from mathutils.bvhtree import BVHTree

def controler(path):
    bpy.ops.wm.open_mainfile(filepath=str(path.resolve()),load_ui=False,use_scripts=False)
    s=bpy.context.scene
    assert not bpy.data.libraries
    assert not bpy.utils.blend_paths(absolute=True,packed=False,local=False)
    assert all(i.packed_file for i in bpy.data.images if i.source=='FILE')
    c=s.collection.children[COL]
    assert len(c.objects)==14
    mesures=dict(blender=bpy.app.version_string,images_embarquees=sum(1 for i in bpy.data.images if i.packed_file),
        fichiers_externes=0,maillages_ajoutes=len(c.objects),poses={},bancs=[],masques={})
    for k,nom in enumerate(['Jardin','Allee','Banc','Bosquet'],1):
        s.frame_set(k);cam=s.camera
        eye,target,lens,ev=cameras[nom]
        assert cam.name=='Contrôle • '+nom and (Vector(cam.location)-g(*eye)).length<.001
        assert abs(cam.data.lens-lens)<1.e-5 and abs(s.view_settings.exposure-ev)<1.e-5
        mesures['poses'][nom]=k
    s.frame_set(1)
    sol=c.objects['Sud • Pré, quatre dégagements et deux allées']
    sol_bvh=BVHTree.FromObject(sol,bpy.context.evaluated_depsgraph_get())
    for i,(u,v) in enumerate(BANCS,1):
        o=c.objects['Sud • Banc %d • dalle et deux sommiers'%i]
        z=[f.co.z for f in o.data.vertices]
        hauteur=[]
        for x in (u-.522,u+.522):
            hit=sol_bvh.ray_cast(monde(x,v,40),(0,0,-1))[0]
            assert hit is not None and min(z)<hit.z<max(z)
            hauteur.append(round(max(z)-hit.z,4))
        assert all(.43<e<.48 for e in hauteur)
        mesures['bancs'].append(dict(numero=i,hauteurs_sur_sol_m=hauteur))
    assert appliquer(s)=={'existant':True}
    for act in (False,True):
        afficher(s,act);bpy.context.view_layer.update()
        for ob in s.objects:
            m=ob.modifiers.get(MOD)
            if not m:continue
            assert m.show_render==m.show_viewport==act
            mesures['masques'][ob.name]=m.type
        assert all(s.objects[n].hide_render==s.objects[n].hide_viewport==act for n in ARBRES)
        assert c.hide_render==c.hide_viewport!=act
    return mesures

if __name__=='__main__':
    m=controler(D/'Modele'/'Jardin-Sud.blend')
    print('Contrôles',m)
    (D/'Mesures'/'secteur.json').write_text(json.dumps(m,indent=2,ensure_ascii=False)+'\n')
    if '--rendu' in sys.argv:
        s=bpy.context.scene
        s.render.filepath=str((D/'Mesures'/'Reouverture.jpg').resolve())
        bpy.ops.render.render(write_still=True)
