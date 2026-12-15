"""Contrôle de la copie de tournage après ouverture sans ressources du poste auteur."""
import bpy,sys,math,csv
from pathlib import Path
from mathutils import Vector as V
import numpy as np
d=Path(__file__).resolve().parent;sys.path.insert(0,str(d))
from sources import sources
bpy.ops.wm.open_mainfile(filepath=str(d/'Roue-15s.blend'),use_scripts=False,load_ui=True)
s=bpy.context.scene; assert s.name=='Roue • Parcours 15 s'
assert not bpy.data.libraries and not any(bpy.utils.blend_paths(absolute=True,packed=False))
assert (s.frame_start,s.frame_end,s.render.fps)==(1,360,24)
assert (s.render.resolution_x,s.render.resolution_y,s.render.resolution_percentage)==(2560,1072,100)
print(s.name,'• Blender',bpy.app.version_string,'• données intégrées')
assert all(not o.visible_camera and not o.visible_glossy and not o.visible_transmission for o in s.objects if o.type=='LIGHT')
print('Trois plans à 24 images par seconde. Contrôle des sources en espace 3D.')
s.frame_set(1)
sources(s)
res=[]
for a,b,j in [(1,144,1),(145,240,2),(241,360,3)]:
    ds=[];ecarts=[];profs=[]
    for f in range(a,b+1):
        s.frame_set(f)
        dg=bpy.context.evaluated_depsgraph_get()
        c=s.camera
        assert c.name[:2]==f'{j:02d}'
        assert abs(s.render.motion_blur_shutter-(.247 if j==2 else .418))<.00001
        M=c.matrix_world.copy()
        if f>a:ds.append((M.translation-p).length)
        p=M.translation.copy()
        if j==2:
            local=M.inverted()
            objets=[]
            for u in (-.12,-.06,0,.06,.12):
                for v in (-.031,0.,.031):
                    ok,hit,norm,_,obj,_=s.ray_cast(dg,p,M.to_3x3()@V((u,v,-1)))
                    if ok and obj.name.startswith('Chanvre'):objets.append(-(local@hit).z)
            assert len(objets)>=6
            mediane=np.median(objets);nominal=c.data.dof.focus_distance
            dif=mediane-nominal
            ecarts.append(abs(dif));profs.append(nominal)
            res.append((f,len(objets),round(nominal,5),round(mediane,5),round(dif*1000,2)))
    assert min(ds)>0 and max(ds)<.027
    print(f'Images {a:03d}–{b:03d} • {c.name} • déplacement de {sum(ds):.3f} m • {min(ds)*24:.3f} à {max(ds)*24:.3f} m/s')
    if j==2:
        print(f'Mise au point au centre du cadre de {profs[0]:.3f} à {profs[-1]:.3f} m • 15 rayons par image')
        print(f'Écart absolu à la distance médiane des impacts sur le chanvre, moyenne de {np.mean(ecarts)*1000:.1f} mm et maximum de {max(ecarts)*1000:.1f} mm.')
        assert max(ecarts)<.035
with (d/'Point.csv').open('w') as file:
    w=csv.writer(file);w.writerow(['image','impacts_chanvre','distance_reglee_m','distance_mediane_mesuree_m','ecart_mm']);w.writerows(res)
