"""Vérifications après réouverture. Les contrôles n'enregistrent pas la scène."""
import json,sys,gc
from pathlib import Path
from collections import Counter
import bpy
from mathutils.bvhtree import BVHTree
from mathutils import Vector
import numpy as np
import assembler,controle,transparence,fenetres,lancette,sondes,ogival,ferrures,lateral
ICI=Path(__file__).resolve().parent


def echantillons(groupe,pas=.025):
    # Les ferrures et les remplages font partie du décor de la baie.
    # Rayons normaux au plan du verre sur toute la surface du polygone.
    scene=bpy.context.scene
    o=scene.objects[groupe]
    dg=bpy.context.evaluated_depsgraph_get()
    ensemble=[o]
    ensemble.extend(j for j in o.children if j.name.startswith(ferrures.PREFIXE))
    if groupe==ferrures.NORD:ensemble.append(scene.objects[lateral.NOM])
    if groupe==ferrures.SUD:
        ensemble.extend(j for j in scene.objects if j.name.startswith('Reprise • oculus et fenêtres du transept sud'))
    verts=[];faces=[];codes=[];decalage=0
    for objet in ensemble:
        ev=objet.evaluated_get(dg);m=ev.data
        points,_=lancette._points(ev,o)
        verts.append(points)
        tri=lancette._triangles(m)
        faces.append(tri+decalage);decalage+=len(points)
        types=[]
        for ma in m.materials:
            if ma.name.startswith('Verre soufflé • grisaille romane'):typ='verre'
            elif objet.name.startswith(ferrures.PREFIXE) or ma.name=='Fers et plombs':typ='fer ou plomb'
            else:typ='pierre'
            types.append(typ)
        mi=lancette._lire(m.loop_triangles,'material_index',1,'i4').ravel()
        codes.extend(types[k] for k in mi)
    bvh=BVHTree.FromPolygons(np.concatenate(verts),np.concatenate(faces),all_triangles=True)
    result=[]
    for f in o.data.polygons:
        if not o.data.materials[f.material_index].name.startswith('Verre soufflé • grisaille romane'):continue
        contour=np.array([o.data.vertices[j].co for j in f.vertices])
        grille=sondes.stores(contour,1,pas)
        bilan=dict(bras=groupe,face=f.index,pas=pas,points=len(grille),dimensions=np.ptp(contour,axis=0).round(5).tolist())
        for sens,nom in ((1,'nef'),(-1,'dehors')):
            n=Vector((0,sens,0))
            count=Counter()
            for p in grille:
                k=bvh.ray_cast(Vector(p)-.93*n,n,.932)[2]
                count[codes[k]if k is not None else 'sans_surface']+=1
            bilan[nom]=dict(count)
        result.append(bilan)
    return result

def bras():
    r=[q for k in ferrures.NOMS for q in echantillons(k)]
    for k in ('nef','dehors'):
        print(k,sum((Counter(b[k])for b in r),Counter()))
    return r

def avant(f):
    # Chargement partiel du témoin.
    with bpy.data.libraries.load(str(f))as (a,b):
        b.objects=[n for n in a.objects if n in list(ferrures.NOMS)+[lateral.NOM] or n.startswith('Reprise • oculus et fenêtres du transept sud')]
    s=bpy.context.scene
    for o in b.objects:
        while o:
            if o.name not in s.objects:s.collection.objects.link(o)
            o=o.parent
    s.frame_set(398);bpy.context.view_layer.update()
    assembler.rendre_compte(ICI.parent/'mesures/transept-avant.json',bras())

def confirmer(f):
    base=f.parent/'mesures'
    journal=json.loads((base/'operations.json').read_text())
    def noter(n,v):
        assembler.rendre_compte(base/(n+'.json'),v)
        print(n,str(v)[:167],flush=True)
    assert assembler.sha(f)==journal['sha256']
    bpy.ops.wm.open_mainfile(filepath=str(f),use_scripts=False,load_ui=False)
    sc=bpy.context.scene
    assert journal['film']==assembler.film()
    assert all(sc.objects.get('Étude • '+n) for n in journal['cameras'])
    dep=json.loads((base/'inventaire-avant.json').read_text())
    inventaire=controle.inventaire()
    noter('inventaire-apres',inventaire)
    sc.frame_set(398)
    bpy.context.view_layer.update()
    raccords=ogival.sonder()
    noter('naissances',raccords)
    surf=transparence.audit()
    noter('surfaces',surf)
    gc.collect()
    tr=bras()
    noter('transept-apres',tr)
    roman=sondes.examiner(.04)
    noter('verre-roman',roman)
    blocs={n:fenetres.donnees(sc,n)for n in fenetres.OBJETS}
    vitres=fenetres.mesure(sc,blocs,ICI/'temoins')
    noter('refectoire',vitres)
    orig=dep['empreintes_images_incorporees']
    actuel=inventaire['empreintes_images_incorporees']
    assert all(actuel.get(n)==h for n,h in orig.items())
    assert len(actuel)==len(orig)+1
    assert inventaire['cameras']==dep['cameras']+len(journal['cameras'])
    assert not inventaire['alertes']and not inventaire['bibliotheques']
    assert inventaire['uv_a_verifier']==dep['uv_a_verifier']
    assert not surf['alertes']and not surf['film_transparent']
    assert raccords==journal['apres'] and not raccords['traversants']
    assert len(vitres['fenetres'])==64
    for v in vitres['fenetres']:
        assert v['interieur'].get('verre',0)==v['probes_hors_cadre']
        if v['mur']=='Nord':assert v['exterieur']==v['interieur']
    assert not roman['traversees']and roman['ouvertures']==30
    assert len(tr)==12 and all(a[c].get('verre',0)>0 for a in tr for c in ('nef','dehors'))
    print('CONTRÔLES VALIDÉS')

if __name__=='__main__':
    (avant if '--avant' in sys.argv else confirmer)(Path(sys.argv[-1]).resolve())
