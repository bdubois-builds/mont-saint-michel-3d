"""Granite des volées sans la compensation réservée au soleil lié de l'église."""
from pathlib import Path
import bpy,numpy as np,json
from mathutils import Quaternion
from boutants import NOM
NOMS=('Chevet • moulures blondes','Chevet • appuis patinés','Chevet • granite appareillé des baies')
def appliquer():
    s=bpy.context.scene
    obj=s.objects[NOM]
    cible=s.objects['Chevet • cadres des verrières et des chapelles']
    lie=s.objects['Soleil • lumière rasante']
    groupe=lie.light_linking.receiver_collection
    assert cible.name in groupe.all_objects and obj.name not in groupe.all_objects
    if obj.get('profils_exterieurs'):return dict(deja_fait=True)
    noms={}
    for i,nom in enumerate(NOMS,1):
        m=obj.data.materials[i]
        assert m.name==nom
        m=m.copy()
        m.name='Volées • '+nom.split(' • ')[1]
        t=m.node_tree
        def etape(label):return next(n for n in t.nodes if n.label==label)
        sortie=next(n for n in t.nodes if n.type=='OUTPUT_MATERIAL'and n.is_active_output)
        source=sortie.inputs['Surface'].links[0].from_node
        assert source==etape('Traitement extérieur')
        branche=source.inputs[1].links[0].from_node
        assert branche.type=='BSDF_PRINCIPLED'
        # Le trajet indirect utilise déjà ce BSDF. Seule sa vision directe
        # depuis l'extérieur change. Conserver toutes ses cartes et son relief.
        t.links.new(branche.outputs[0],sortie.inputs['Surface'])
        sortie.location=branche.location.x+360,branche.location.y
        a_garder={sortie}
        def suivre(n):
            for entree in n.inputs:
                for arc in entree.links:
                    if arc.from_node not in a_garder:
                        a_garder.add(arc.from_node);suivre(arc.from_node)
        suivre(sortie)
        for n in list(t.nodes):
            if n not in a_garder:t.nodes.remove(n)
        assert not any(n.label=='Traitement extérieur'for n in t.nodes)
        assert all(l.is_valid for l in t.links)
        obj.data.materials[i]=m
        noms[nom]=m.name
    obj['profils_exterieurs']=True
    return dict(soleil_lie=lie.name,energie=lie.data.energy,collection=groupe.name,
                sur_cadres=True,sur_volees=False,materiaux=noms)
def frustums(d):
    # Test conservateur des cinq plans du champ. Inclure deux pixels de marge.
    ob=bpy.context.scene.objects[NOM]
    m=ob.data
    v=np.empty((len(m.vertices),3),np.float32)
    m.vertices.foreach_get('co',v.ravel())
    mat=np.asarray(ob.matrix_world)
    v=v@mat[:3,:3].T+mat[:3,3]
    t=np.empty((len(m.loop_triangles),3),np.int32)
    m.loop_triangles.foreach_get('vertices',t.ravel())
    ii=np.empty(len(t),np.int32);m.loop_triangles.foreach_get('material_index',ii)
    t=t[ii>0]
    resultat={}
    for f in sorted(d.glob('*.json')):
        a=json.loads(f.read_text())
        assert a['decalage']==[0.,0.]and a['projection']=='PERSP'
        u=(v-a['position'])@np.asarray(Quaternion(a['rotation']).to_matrix())
        x,y,z=u[:,0],u[:,1],-u[:,2]
        w,h=a['taille']
        l=(w+5)*18/(w*a['focale']);r=(h+5)*18/(w*a['focale'])
        possible=np.ones(len(t),bool)
        for plan in (z-.035,z*l-x,z*l+x,z*r-y,z*r+y):
            possible&=(plan[t]>=0).any(axis=1)
        resultat[f.stem]=int(possible.sum())
    return resultat
if __name__=='__main__':
    import sys
    f=Path(sys.argv[1]).resolve()
    with bpy.data.libraries.load(str(f))as (a,b):b.objects=[NOM]
    bpy.context.scene.collection.objects.link(b.objects[0])
    bpy.context.view_layer.update()
    print(frustums(f.parent/'avant'))
