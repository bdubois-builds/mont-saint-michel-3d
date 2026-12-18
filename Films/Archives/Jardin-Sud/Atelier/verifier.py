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
    assert len(c.objects)==25
    mesures=dict(blender=bpy.app.version_string,images_embarquees=sum(1 for i in bpy.data.images if i.packed_file),
        fichiers_externes=0,maillages_ajoutes=len(c.objects),poses={},bancs=[],masques={})
    for k,nom in enumerate(['Jardin','Muret','Palier','Clos','Retour'],1):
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
    # Les 8 sommets de la coupe finale correspondent à ceux de la coupe suivante.
    from raccords import LIGNES
    import numpy as np
    caps=c.objects['Sud • Chaperons à coupe commune']
    b=BVHTree.FromObject(caps,bpy.context.evaluated_depsgraph_get())
    pts=np.array([tuple(v.co) for v in caps.data.vertices]).reshape(-1,2,8,3)
    n=0;controle={}
    for nom,(trace,largeur,_) in LIGNES.items():
        count=sum(max(1,round(np.linalg.norm(np.subtract(p[:2],q[:2]))/.63))for p,q in zip(trace,trace[1:]))
        groupe=pts[n:n+count];n+=count
        ecart=np.linalg.norm(groupe[:-1,1]-groupe[1:,0],axis=2).max()
        assert ecart<.0001
        # Viser l'axe de chaque dalle sur le modèle rouvert, y compris les pans en pente.
        for segment in groupe:
            centre=segment[:,4:6].mean(axis=(0,1))
            hit=b.ray_cast(centre+[0,0,1],(0,0,-1))[0]
            assert hit is not None and hit.z>centre[2]-.012
        controle[nom]=dict(dalles=count,assemblages=count-1,ecart_max_mm=round(float(ecart)*1000,5))
    assert len(pts)==n
    mesures['couronnements']=controle
    mesures['dalles_controlees']=n
    mesures['coupes_communes']=sum(r['assemblages'] for r in controle.values())
    # Le noyau continu sous les joints de la cour évite toute ouverture vers le vide.
    sol=c.objects['Sud • Clos • lit de terre et joints végétalisés']
    dalle=c.objects['Sud • Clos • pavage de granite']
    support=BVHTree.FromObject(sol,bpy.context.evaluated_depsgraph_get())
    centres=np.array([tuple(v.co) for v in dalle.data.vertices]).reshape(-1,12,3)[:,8:12].mean(axis=1)
    hauteurs=[]
    for pt in centres:
        hit=support.ray_cast(pt+[0,0,1],(0,0,-1))[0]
        assert hit is not None and 0<pt[2]-hit.z<.054
        hauteurs.append(pt[2]-hit.z)
    mesures['paves_sur_lit_continu']=len(hauteurs)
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
