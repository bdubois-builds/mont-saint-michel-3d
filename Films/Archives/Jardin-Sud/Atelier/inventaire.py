import bpy,sys,numpy as np
bpy.ops.wm.open_mainfile(filepath=str(__import__("pathlib").Path(sys.argv[1]).resolve()),load_ui=False,use_scripts=False)
s=bpy.context.scene
s.frame_set(398)
print('scene',s.name,len(s.objects),s.world.name)
with open('objets.tsv','w') as f:
 for o in s.objects:
    if o.type not in ('MESH','CURVE','LIGHT','EMPTY'):continue
    if o.type=='LIGHT' and o.data.type=='SUN':print(o.name,o.hide_render,o.data.energy)
    a=np.asarray(o.bound_box)
    m=np.asarray(o.matrix_world)
    w=a@m[:3,:3].T+m[:3,3]
    lo,hi=w.min(0),w.max(0)
    if (lo>np.array([40,-25,73])).any() or (hi<np.array([-51,-109,4])).any():continue
    print(o.name,o.type,int(o.hide_render),len(o.data.polygons) if o.type=='MESH' else '-',*np.round(lo,2),*np.round(hi,2),o.users_collection[0].name if o.users_collection else '',','.join(t.name for t in o.modifiers),sep='\t',file=f)
print('END')
