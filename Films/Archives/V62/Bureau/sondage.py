import sys,bpy,gzip,json,re,os
from pathlib import Path as P
from mathutils import Vector
import numpy as np
sys.path.insert(0,str(P('Atelier').resolve()))
from commun import ecrire
if __name__=='__main__':bpy.ops.wm.open_mainfile(filepath=str(P('Village/Scenes/Venelles.blend').resolve()),load_ui=False,use_scripts=False)

def murs(s):
    dg=bpy.context.evaluated_depsgraph_get()
    inventaire=[];out={}
    for ob in s.objects:
        if ob.type!='MESH' or ob.hide_render or not ob.visible_get():continue
        n=ob.name
        b=np.array([ob.matrix_world@Vector(p) for p in ob.bound_box])
        inventaire.append(dict(nom=n,min=b.min(0).round(4),max=b.max(0).round(4),faces=len(ob.data.polygons)))
        if not re.search('parapet|muret|garde-corps|courtine|chaperon|couvertine|soutèn|^Murs •|mur de clôture|mur de terrasse|mur bas|arase',n,re.I):continue
        if n.startswith(('Pavés','Moellons','Chevet','Mur nord','Mur sud'))or re.search('arêtes|lierre|rampants|toitur|escalier en bois',n,re.I):continue
        o=ob.evaluated_get(dg);me=o.data
        if not len(me.polygons):continue
        pts=np.zeros(len(me.vertices)*3,np.float32)
        me.vertices.foreach_get('co',pts)
        M=np.array(o.matrix_world)
        pts=pts.reshape(-1,3)@M[:3,:3].T+M[:3,3]
        out[n]=dict(v=pts.round(6).tolist(),f=[list(pl.vertices)for pl in me.polygons],m=[pl.material_index for pl in me.polygons],mats=[m.name if m else ''for m in me.materials],brut=len(ob.data.polygons),mods=[m.type for m in ob.modifiers])
    ecrire('Controle/scene61.json',inventaire)
    with gzip.open("Controle/murs.json.gz","wt",encoding='utf8',compresslevel=3)as g:json.dump(out,g,ensure_ascii=False,separators=(',',':'))
    print(len(out),sum(len(x["f"])for x in out.values()),'FIN')

if __name__=='__main__':murs(bpy.context.scene)
