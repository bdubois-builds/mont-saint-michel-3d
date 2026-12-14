"""Sonder les profondeurs et l'affectation des matières après réouverture."""
from mathutils import Vector
import bpy, bmesh
import mer,transparence

def verifier(bilan):
    sc=bpy.context.scene
    bpy.context.view_layer.update()
    d=bpy.context.evaluated_depsgraph_get()
    resultat=[]
    for e,nom in enumerate([mer.OUEST,mer.EST]):
        normale=(Vector(mer.monde(e,0,0,0))-Vector(mer.monde(e,0,0,1))).normalized()
        for ouvrage in bilan[nom]['ouvrages']:
            for cible,x,z,recul,mat in ouvrage['sondes']:
                attendu=Vector(mer.monde(e,x,z,recul))
                ok,p,n,k,o,_=sc.ray_cast(d,attendu-normale*4,normale,distance=6)
                assert ok
                m=o.material_slots[o.data.polygons[k].material_index].material
                ecart=(attendu-p).length
                conforme=ecart<.001 and m.name==mat and n.dot(normale)<-.98 and not transparence.transmission(m)
                r=dict(travee=ouvrage['nom'],cible=cible,point=list(attendu),attendu=mat,
                    recu=m.name,objet=o.name,ecart_m=round(ecart,6),conforme=conforme)
                if not conforme:print('ÉCART',r,flush=True)
                resultat.append(r)
    return resultat

def volumes(noms):
    resultat={}
    for nom in noms:
        m=bpy.data.objects[nom].data
        bm=bmesh.new()
        bm.from_mesh(m)
        assert all(e.is_contiguous and e.is_manifold for e in bm.edges)
        # Chaque pièce constitue une coque distincte.
        libres=set(bm.faces)
        pieces=0
        while libres:
            front=[libres.pop()]
            volume=0.
            origine=front[0].verts[0].co
            while front:
                f=front.pop()
                volume+=(f.verts[0].co-origine).dot(f.normal)*f.calc_area()/3
                for l in f.loops:
                    v=l.link_loop_radial_next.face
                    if v in libres:
                        libres.remove(v)
                        front.append(v)
            assert volume>1e-9,(nom,volume)
            pieces+=1
        bm.free()
        import controle, numpy as np
        assert not controle.uv_plats(m,np.ones(len(m.polygons),bool)).any(),nom
        resultat[nom]=dict(blocs_fermes=pieces,faces=len(m.polygons),aire_min=min(p.area for p in m.polygons))
    return resultat
