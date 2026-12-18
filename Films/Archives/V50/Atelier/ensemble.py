"""Substitution réversible des sept objets anciens, sans modifier la bibliothèque liée."""
import json
from appareil import *
from granit import granit,TONS,bpy
COL="V50 • Parvis et degrés de l’Ouest"
M='V50 • État antérieur du parvis'
SUPPORTS=[9,1036,*range(3982,3987)]
INDEX=json.loads((D/'v46.json').read_text())
NOMS=11
def construire(s):
    assert COL not in bpy.data.collections
    tab={j:s.objects[INDEX[j][0]]for j in SUPPORTS}
    assert all(not o.library and M not in o.modifiers for o in tab.values())
    o=tab[9];assert len(o.data.polygons)==1704
    def face(i):
        return points(np.array([list(o.matrix_world@o.data.vertices[j].co) for j in o.data.polygons[i].vertices]))
    coque=contour(face(0),face(1106))
    g,lots=batir(coque)
    stats={k:dict(surface=round(float(p.area),5),contour=np.array(p.exterior.coords).round(5).tolist()) for k,(p,h)in g.items()}
    stats['ensemble_m2']=round(sum(p.area for p,h in g.values()),4)
    (D/'Mesures/emprise.json').write_text(json.dumps(stats,ensure_ascii=False,indent=2))
    mat={k:granit(k) for k in TONS}
    col=bpy.data.collections.new(COL);s.collection.children.link(col)
    ajouts=[]
    for i,(k,v) in enumerate(lots.items(),1):
        ajouts.append(v.blender(col,f'V50 • {i:02d} · {k}',mat))
    arbre=bpy.data.node_groups.new(M,'GeometryNodeTree')
    for label,cote in [('Ancien','INPUT'),('Réservé','OUTPUT')]:
        arbre.interface.new_socket(name=label,in_out=cote,socket_type='NodeSocketGeometry')
    a=arbre.nodes.new('NodeGroupInput');a.location=(-360,0)
    b=arbre.nodes.new('NodeGroupOutput');b.location=(235,0)
    depose=arbre.nodes.new('GeometryNodeDeleteGeometry');depose.domain='POINT';depose.mode='ALL'
    depose.inputs['Selection'].default_value=True
    arbre.links.new(a.outputs[0],depose.inputs['Geometry'])
    arbre.links.new(depose.outputs[0],b.inputs[0])
    for obj in tab.values():obj.modifiers.new(M,'NODES').node_group=arbre
    assert len(col.objects)==NOMS
    verifier_depose(s)
    v={obj.name:len(obj.data.polygons)for obj in tab.values()}
    return ajouts,v
def verifier_depose(s):
    bpy.context.view_layer.update();dg=bpy.context.evaluated_depsgraph_get()
    for j in SUPPORTS:
        obj=s.objects[INDEX[j][0]];m=obj.modifiers[M]
        assert m.show_viewport and m.show_render
        assert len(obj.evaluated_get(dg).data.vertices)==0,obj.name

