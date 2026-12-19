"""Relever (lecture seule) les réglages de la scène à l'image 398 et la liste des objets réellement rendus."""
import bpy, sys, json
src,dst=sys.argv[-2:]
bpy.ops.wm.open_mainfile(filepath=src, use_scripts=False, load_ui=False)
s=bpy.context.scene; s.frame_set(398)
vs=s.view_settings
out={"view_transform":vs.view_transform,"look":vs.look,"exposure":vs.exposure,"gamma":vs.gamma,"display":s.display_settings.display_device,
     "world":s.world.name if s.world else None,"film_transparent":s.render.film_transparent,"fps":s.render.fps,
     "unit_scale":s.unit_settings.scale_length}
rend=set()
def marche(lc,ok):
    ok=ok and not lc.exclude and not lc.collection.hide_render
    if ok:
        for o in lc.collection.objects:
            if not o.hide_render: rend.add(o.name)
    for c in lc.children: marche(c,ok)
marche(bpy.context.view_layer.layer_collection,True)
out["rendus"]=sorted(rend)
dg=bpy.context.evaluated_depsgraph_get()
out["lumieres"]=[]
for o in s.objects:
    if o.type=='LIGHT' and o.name in rend:
        e=o.evaluated_get(dg); d=e.data
        out["lumieres"].append({"nom":o.name,"type":d.type,"energie":d.energy,"couleur":list(d.color),"matrice":[list(r) for r in e.matrix_world],
                               "angle":getattr(d,'angle',None),"taille":getattr(d,'shadow_soft_size',None),"col":[c.name for c in o.users_collection]})
w=s.world
if w and w.node_tree:
    out["world_nodes"]=[(n.bl_idname,n.name,{i.name:(list(i.default_value) if hasattr(i.default_value,'__len__') else i.default_value) for i in n.inputs if hasattr(i,'default_value') and not i.is_linked}) for n in w.node_tree.nodes]
json.dump(out,open(dst,"w"),ensure_ascii=False)
print("rendus",len(rend),"lumieres",len(out["lumieres"]))
