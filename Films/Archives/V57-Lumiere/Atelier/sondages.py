"""Retrouver les objets sous des pixels sélectionnés dans les vues V57. Calcul CPU seul."""
import csv
import json
from pathlib import Path
import argparse

ICI=Path(__file__).resolve().parent

def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--plans',type=Path,default=ICI/'tirages.json')
    args=p.parse_args()
    table={a['id']:a for a in json.loads(args.plans.read_text())}
    pts=json.loads((ICI/'reperes.json').read_text())
    cible=Path('Controle/Reperage.csv')
    if cible.exists() or cible.is_symlink():raise FileExistsError(cible)
    import bpy
    from mathutils import Vector
    bpy.ops.wm.open_mainfile(filepath=str(Path('Atlas/Scenes/Mont-V57.blend').resolve()),load_ui=False,use_scripts=False)
    s=bpy.context.scene
    s.frame_set(398)
    assert len(s.objects)==7015
    deps=bpy.context.evaluated_depsgraph_get()
    from mathutils.bvhtree import BVHTree
    bvh={}
    rows=[]
    for k,liste in pts.items():
        q=table[k]
        eye=Vector(q['eye'])
        qt=(Vector(q['look'])-eye).to_track_quat('-Z','Y')
        for x,y,lib in liste:
            # Pixel d'origine en haut à gauche, capteur horizontal de 36 mm.
            u=(x+.5-1920)/3840
            v=(1080-y-.5)/3840+q.get('shift',0.)
            ray=(qt@Vector((36*u,36*v,-q['mm']))).normalized()
            ok,hit,n,i,o,mat=s.ray_cast(deps,eye,ray,distance=50000)
            if not ok:continue
            material=''
            if o.type=='MESH':
                # Chercher la face au point touché, sur le maillage après les modificateurs.
                ev=o.evaluated_get(deps)
                if o.name not in bvh:
                    bvh[o.name]=BVHTree.FromObject(o,deps,deform=True,cage=False)
                point=mat.inverted_safe()@hit
                _,_,idx,distance=bvh[o.name].find_nearest(point,.002)
                if idx is not None and idx<len(ev.data.polygons):
                    slot=ev.data.polygons[idx].material_index
                    if slot<len(ev.material_slots) and ev.material_slots[slot].material:
                        material=ev.material_slots[slot].material.name
            row=dict(id=k,pixel_x=x,pixel_y=y,repere=lib,objet=o.name,materiau=material,face_rayon=i,x_m=round(hit.x,3),y_m=round(hit.y,3),z_local_m=round(hit.z,3),visible_camera=int(o.visible_camera),masque_rendu=int(o.hide_render),modificateurs=len(o.modifiers))
            rows.append(row)
            print(k,x,y,o.name,material,flush=True)
    cible.parent.mkdir(exist_ok=True)
    with cible.open('x',encoding='utf-8-sig',newline='')as f:
        w=csv.DictWriter(f,fieldnames=list(rows[0]),lineterminator='\n')
        w.writeheader()
        w.writerows(rows)
if __name__=='__main__':main()
