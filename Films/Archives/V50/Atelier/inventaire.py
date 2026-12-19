import sys,bpy,numpy as np,csv
from collections import Counter
from pathlib import Path

def charger(src):
 bpy.ops.wm.open_mainfile(filepath=str(Path(src).resolve()),load_ui=False,use_scripts=False)
 sc=bpy.context.scene
 sc.frame_set(398)
 return sc
def objets(sc):
 invisibles=set()
 def walk(c,cache):
    if cache or c.hide_render: return
    invisibles.update(o.name for o in c.objects)
    for cc in c.children:walk(cc,False)
 walk(sc.collection,False)
 return [o for o in sc.objects if o.type in ('MESH','CURVE','SURFACE','FONT') and o.name in invisibles and not o.hide_render and o.visible_camera]
if __name__=='__main__':
 sc=charger(sys.argv[1])
 print('objets',len(sc.objects),'types',Counter(o.type for o in sc.objects),'instances',sum(o.instance_type!='NONE' for o in sc.objects))
 obs=objets(sc)
 print(len(obs),Counter(o.users_collection[0].name for o in obs).most_common(30))
 with open('objets.tsv','w')as f:
    for o in obs:
        a=np.asarray(o.bound_box);m=np.asarray(o.matrix_world)
        w=a@m[:3,:3].T+m[:3,3]
        print(o.name,o.type,len(o.data.polygons) if o.type=='MESH' else 0,*np.round(w.min(0),2),*np.round(w.max(0),2),o.users_collection[0].name,','.join(t.name for t in o.modifiers),sep='\t',file=f)
