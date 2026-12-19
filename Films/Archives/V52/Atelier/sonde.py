from atlas import *
from repere import local
def exporter(sc,nom):
    sc.frame_set(398);bpy.context.view_layer.update()
    dg=bpy.context.evaluated_depsgraph_get()
    hist=json.load(open(D/'v46.json'))
    a={};detail={}
    for i in [2,3,28,29,30,31,32,41,50]:
        o=sc.objects[hist[i][0]]
        m=o.data
        detail[str(i)]=[o.name,[str(x.name) if x else '' for x in m.materials],[(f.name,f.type) for f in o.modifiers],str(o.library),str(o.data.library),[o.hide_render,o.visible_camera],list(o.keys())[:10]]
        for l,q in [(str(i),o),(str(i)+'e',o.evaluated_get(dg))]:
            M=np.array(q.matrix_world)
            m=q.data
            v=local(array(m.vertices,'co',3,'f')@M[:3,:3].T+M[:3,3])
            a[l+'v']=v;a[l+'t']=array(m.loop_triangles,'vertices',3)
            a[l+'a']=array(m.loop_triangles,'polygon_index');a[l+'m']=array(m.polygons,'material_index')
            print(l, len(m.polygons),v.min(0).round(4),v.max(0).round(4))
    np.savez_compressed(nom+'-objets.npz',**a)
    Path(nom+'-objets.json').write_text(json.dumps(detail,ensure_ascii=False,default=str))
if __name__=='__main__':
    s=charger(sys.argv[1])
    exporter(s,sys.argv[2]);calcul(s,sys.argv[2])
