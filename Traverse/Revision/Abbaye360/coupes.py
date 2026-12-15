"""Contrôle indépendant sur les éléments réouverts de la dernière scène."""
from pathlib import Path
import sys,json
import bpy,bmesh
from mathutils.bvhtree import BVHTree
from mathutils import Vector,Quaternion
import numpy as np
ICI=Path(__file__).resolve().parent
sys.path[:0]=[str(ICI),str(ICI.parent),str(ICI.parents[1]/'Construction')]
import pinacles,arcs_boutants,baies,oculus,passage,controle,facade_ouest
from rives import _table, composantes
from collections import Counter

def verifier(scene,sortie):
    releves=['Abbatiale','Merveille']
    constructions=[arcs_boutants.NOM,pinacles.NOUVEAU]
    portail='Portail sud de l’abbatiale • trumeau et archivoltes'
    with bpy.data.libraries.load(str(scene)) as (src,donnees):
        donnees.objects=[n for n in src.objects if n in [*releves,*constructions,passage.NOM,portail,facade_ouest.NOM]
                   or n.startswith(baies.BAIES) or n.startswith(('Arcs-boutants •','Élévation ','Travée ','Escalier de dentelle')) or n.startswith('Photo • ')]
    for o in donnees.objects:
        while o:
            if o.name not in bpy.context.scene.objects:bpy.context.scene.collection.objects.link(o)
            o=o.parent
    bpy.context.view_layer.update()
    objets=bpy.context.scene.objects
    resultat={}
    bvh={}
    arcs=[o.name for o in donnees.objects if o.name.startswith(('Arcs-boutants •','Escalier de dentelle'))]
    for n in [*constructions,*arcs,*releves,portail]:
        o=objets[n]
        m=o.data
        m.calc_loop_triangles()
        points=baies.coords(o)
        triangles=_table(m.loop_triangles,'vertices',3)
        if n in constructions:
            bm=bmesh.new()
            bm.from_mesh(m)
            invalides=sum(not e.is_manifold or not e.is_contiguous for e in bm.edges)
            plats=int(controle.uv_plats(m,True).sum())
            nulles=sum(f.calc_area()<1.e-9 for f in bm.faces)
            resultat[n]={'aretes_non_manifold_ou_incoherentes':invalides,'uv_plats':plats,'faces_nulles':nulles}
            assert not (invalides or plats or nulles) and bm.calc_volume(signed=True)>0.
            bm.free()
            if n==pinacles.NOUVEAU:
                par_ensemble=len(triangles)//len(pinacles.AXES)
                assert par_ensemble*len(pinacles.AXES)==len(triangles)
        if n in releves:
            masque=_table(m.attributes['Chœur'].data,'value',1,np.bool_)
            triangles=triangles[~masque[_table(m.loop_triangles,'polygon_index')]]
            groupes,sommets=composantes(m,points,~masque)
            v=_table(m.loops,'vertex_index')[_table(m.polygons,'loop_start')]
            x,y,z=points[v].T
            restes=[]
            for k in np.unique(groupes[(~masque)&(x>10.)&(x<28.)&(abs(y)<15.5)&(z>10.5)&(z<16.8)]):
                u=points[sommets==k]
                if u[:,2].min()>10.3:
                    il=BVHTree.FromPolygons(points,triangles[sommets[triangles[:,0]]==k],all_triangles=True)
                    inter={n:len(il.overlap(bvh[n])) for n in constructions+arcs if il.overlap(bvh[n])}
                    restes.append({'contacts':inter,'faces':int(((groupes==k)&~masque).sum()),'min':u.min(0).tolist(),'max':u.max(0).tolist()})
            resultat[n]={'ilots_sans_prolongement_sous_90_38_m':restes}
        bvh[n]=BVHTree.FromPolygons(points,triangles,all_triangles=True)
    def contacts(n):
        return np.bincount([a//par_ensemble for a,b in bvh[pinacles.NOUVEAU].overlap(bvh[n])],minlength=len(pinacles.AXES))
    socles=contacts(arcs_boutants.NOM)
    murs=contacts(releves[0])+contacts(releves[1])
    resultat['pinacles']={'contacts_terrasse':socles.tolist(),'contacts_releve':murs.tolist()}
    assert (socles>0).all() and (murs>0).all()
    bm=bmesh.new()
    bm.from_mesh(objets[oculus.NOM].data)
    nb,bloques=oculus._masques(bm)
    bm.free()
    resultat['oculus']={'rayons':nb,'masques':bloques}
    assert not bloques
    total=bloc=0
    rapport=Counter()
    contacts_portail=[]
    for nom,v,axe,sens,xyz in baies.ouvertures(.04):
        d=np.zeros(3)
        d[axe]=sens
        for p in xyz-1.22*d:
            total+=1
            if bvh[portail].ray_cast(Vector(p),Vector(d),1.223)[0] is not None:
                hit,_,tri,dist=bvh[portail].ray_cast(Vector(p),Vector(d),1.223)
                face=objets[portail].data.loop_triangles[tri].polygon_index
                mat=objets[portail].data.polygons[face].material_index
                contacts_portail.append([nom,[round(v,4) for v in hit],face,objets[portail].material_slots[mat].name,round(1.22-dist,4)])
                rapport[nom]+=1
                bloc+=1
    resultat['portail_sud']={'points':total,'contacts':bloc,'details':contacts_portail}
    assert total==105192 and not bloc
    print('Coupes',total,bloc,rapport)
    resultat['vitrages_facade_occidentale']=facade_ouest.mesurer(objets[facade_ouest.NOM])
    assert sum(k['points'] for k in resultat['vitrages_facade_occidentale'])==8353
    assert not any(k['contacts'] for k in resultat['vitrages_facade_occidentale'])
    cibles={'ArcadeSud':[(347,368),(534,364),(345,377),(546,372)],'ArcadeNord':[(339,322)],
            'Oculus':[(272,130)],'ReversArcade':[(247,272)],'BoutantsSud':[(317,264),(313,282),(314,227),(435,266)]}
    # Rayons issus de chaque caméra dans le sous-ensemble ci-dessus.
    resultat['rayons_cibles']={}
    for vue,pixels in cibles.items():
        cam=objets['Photo • '+vue]
        w,h=(544,363) if vue=='Oculus' else (640,427)
        ori=cam.matrix_world.translation
        for x,y in pixels:
            direction=cam.matrix_world.to_quaternion()@Vector((x+.5-w/2,h/2-y-.5,-w*cam.data.lens/36)).normalized()
            hits=[]
            for o in donnees.objects:
                if o.type!='MESH':continue
                inv=o.matrix_world.inverted()
                ok,p,_,i=o.ray_cast(inv@ori,inv.to_3x3()@direction)
                if ok:
                    mat=o.material_slots[o.data.polygons[i].material_index].name if i>=0 and i<len(o.data.polygons) else None
                    hits.append(((o.matrix_world@p-ori).length,o.name,mat))
            resultat['rayons_cibles'][f'{vue} {x} {y}']=min(hits) if hits else None
    sortie.write_text(json.dumps(resultat,indent=2,ensure_ascii=False)+'\n')
    print('Contrôle des coupes',resultat['pinacles'],resultat['oculus'],resultat['portail_sud'])

if __name__=='__main__':verifier(*(Path(s).resolve() for s in sys.argv[sys.argv.index('--')+1:]))
