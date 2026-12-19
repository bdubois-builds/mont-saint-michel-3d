"""Inventaire en lecture seule du master : scènes, collections, objets, maillages, matériaux, images."""
import bpy, sys, json, time, os
from mathutils import Vector
src, dst = sys.argv[-2], sys.argv[-1]
t=time.time()
bpy.ops.wm.open_mainfile(filepath=src, use_scripts=False, load_ui=False)
print("ouvert en", round(time.time()-t,1), "s ; version fichier", bpy.data.version)
out={"version":list(bpy.data.version),"libs":[(l.filepath, l.is_missing if hasattr(l,'is_missing') else None) for l in bpy.data.libraries]}
out["scenes"]=[{"nom":s.name,"objets":len(s.objects),"camera":s.camera.name if s.camera else None,"frame":s.frame_current,"moteur":s.render.engine} for s in bpy.data.scenes]
# maillages
mesh={}
for m in bpy.data.meshes:
    tris=sum(max(len(p.vertices)-2,0) for p in m.polygons) if len(m.polygons)<2_000_000 else len(m.polygons)*2
    mesh[m.name]={"v":len(m.vertices),"f":len(m.polygons),"t":tris,"uv":len(m.uv_layers),"mats":[x.name if x else None for x in m.materials],"users":m.users,"lib":m.library.filepath if m.library else None,
                  "attrs":[a.name for a in m.color_attributes]}
out["meshes"]=mesh
objs={}
for o in bpy.data.objects:
    d={"type":o.type,"data":o.data.name if o.data else None,"loc":[round(x,3) for x in o.matrix_world.translation],"scale":[round(x,4) for x in o.scale],
       "cols":[c.name for c in o.users_collection],"hide_render":o.hide_render,"hide_viewport":o.hide_viewport,"lib":o.library.filepath if o.library else None,
       "mods":[(m.type,m.name,m.show_render) for m in o.modifiers],"inst":o.instance_collection.name if o.instance_type=='COLLECTION' and o.instance_collection else None,
       "parent":o.parent.name if o.parent else None}
    if o.type=='MESH' and o.data:
        bb=[o.matrix_world @ Vector(c) for c in o.bound_box]
        d["bbmin"]=[round(min(v[i] for v in bb),2) for i in range(3)]; d["bbmax"]=[round(max(v[i] for v in bb),2) for i in range(3)]
    objs[o.name]=d
out["objets"]=objs
def arbre(c):
    return {"nom":c.name,"objets":[o.name for o in c.objects],"enfants":[arbre(x) for x in c.children],"hide_render":c.hide_render,"lib":c.library.filepath if c.library else None}
out["arbres"]={s.name:arbre(s.collection) for s in bpy.data.scenes}
# exclusions par view layer
def lc(l,acc,pre=""):
    acc[pre+l.name]={"exclude":l.exclude,"hide":l.hide_viewport}
    for c in l.children: lc(c,acc,pre+l.name+"/")
out["layers"]={}
for s in bpy.data.scenes:
    for vl in s.view_layers:
        acc={}; lc(vl.layer_collection,acc); out["layers"][s.name+"|"+vl.name]=acc
mats={}
for m in bpy.data.materials:
    n=[]; imgs=[]
    if m.use_nodes and m.node_tree:
        for x in m.node_tree.nodes:
            n.append(x.bl_idname)
            if x.bl_idname=='ShaderNodeTexImage' and x.image: imgs.append(x.image.name)
    mats[m.name]={"users":m.users,"n":len(n),"types":sorted(set(n)),"imgs":imgs,"lib":m.library.filepath if m.library else None,"disp":getattr(m,'displacement_method',None)}
out["mats"]=mats
imgs={}
for i in bpy.data.images:
    imgs[i.name]={"size":list(i.size),"src":i.source,"path":i.filepath,"packed":bool(i.packed_file),"psize":i.packed_file.size if i.packed_file else 0,"users":i.users,"cs":i.colorspace_settings.name,"has":i.has_data,"lib":i.library.filepath if i.library else None}
out["imgs"]=imgs
out["ngroups"]={g.name:{"type":g.bl_idname,"n":len(g.nodes),"users":g.users} for g in bpy.data.node_groups}
out["cams"]=[o.name for o in bpy.data.objects if o.type=='CAMERA']
out["lights"]=[(o.name,o.data.type,round(o.data.energy,2)) for o in bpy.data.objects if o.type=='LIGHT']
out["worlds"]=[w.name for w in bpy.data.worlds]
json.dump(out,open(dst,"w"),ensure_ascii=False)
print("écrit",dst, round(time.time()-t,1),"s")
