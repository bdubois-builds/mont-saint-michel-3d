"""Deux plans des infirmeries calculés directement dans Blender Cycles sur l’extrait V55."""
from repere import D,xyz
from pathlib import Path
import csv,math,hashlib,sys,time
import numpy as np
import bpy
from mathutils import Vector
from mathutils.bvhtree import BVHTree
from atlas import array
src=D/'Poulain-V55.blend'
with src.open('rb') as f:
    assert hashlib.file_digest(f,'sha256').hexdigest()==(D/'Mesures/extrait.sha256').read_text().split()[0]
bpy.ops.wm.open_mainfile(filepath=str(src),load_ui=False,use_scripts=False)
sc=bpy.context.scene
sc.frame_set(1)
bpy.context.view_layer.update()
N=144
def cadre(j):
    assert 0<=j<N
    a=(j%72)/71.
    u=.48*a+.52*a*a*(3-2*a)
    if j<72:
        return xyz(-43.11+9.31*u,-36.88+2.65*u,76.07-6.31*u),xyz(-37.06+.46*u,-20.67,70.74-4.11*u),38.2-.47*u
    return xyz(-36.13-5.2*u,-26.67-.54*math.sin(math.pi*u),73.92-.67*u),xyz(-37.34-3.6*u,-19.37,73.24-.42*u),38.2
def verifier():
    dg=bpy.context.evaluated_depsgraph_get()
    v=[];t=[];i=0
    for ob in sc.objects:
        if ob.type!='MESH' or ob.hide_render or not ob.visible_camera:continue
        o=ob.evaluated_get(dg);M=np.array(o.matrix_world)
        x=array(o.data.vertices,'co',3,'f')@M[:3,:3].T+M[:3,3]
        v.append(x);t.append(array(o.data.loop_triangles,'vertices',3)+i);i+=len(x)
    g=BVHTree.FromPolygons(np.vstack(v),np.vstack(t),all_triangles=True)
    with (D/'Mesures/vol.csv').open('w')as f:
        w=csv.writer(f);w.writerow(['image','temps_s','plan','x','y','z','cible_x','cible_y','cible_z','focale','distance_m'])
        for j in range(N):
            a,b,l=cadre(j)
            d=g.find_nearest(a)[3];assert d>1.2
            u=Vector(b)-Vector(a)
            assert g.ray_cast(a,u.normalized(),u.length+3.91)[0] is not None,j
            w.writerow([j+1,round(j/24.,5),j//72+1,*np.round(a,5),*np.round(b,5),round(l,4),round(d,4)])
verifier()
r=sc.render;r.engine='CYCLES';r.threads_mode='FIXED';r.threads=4
r.resolution_x=896;r.resolution_y=504;r.resolution_percentage=100
r.use_persistent_data=True;r.use_simplify=True
r.image_settings.file_format='JPEG';r.image_settings.quality=97
c=sc.cycles;c.samples=2;c.debug_use_spatial_splits=False;c.texture_limit_render='2048'
c.use_adaptive_sampling=False;c.use_denoising=True;c.use_light_tree=False
c.denoising_prefilter='FAST';c.denoising_quality='FAST'
c.max_bounces=2;c.diffuse_bounces=1;c.glossy_bounces=2
sc.world.cycles.sampling_method='AUTOMATIC';sc.world.cycles.sample_map_resolution=256
for m in bpy.data.materials:
    if not m.library:m.cycles.emission_sampling='NONE'
cam=bpy.data.cameras.new('Survol des infirmeries')
sc.camera=bpy.data.objects.new(cam.name,cam);sc.collection.objects.link(sc.camera)
cam.clip_start=.04;cam.clip_end=2500
d=D/'vol';d.mkdir(exist_ok=True)
for j in ([int(x)for x in sys.argv[1:]] if len(sys.argv)>1 else range(N)):
    out=d/('%04d.jpg'%j)
    if out.exists() and out.stat().st_size>3000:continue
    pos,cible,l=cadre(j);cam.lens=l
    sc.camera.location=pos
    sc.camera.rotation_euler=(Vector(cible)-Vector(pos)).to_track_quat('-Z','Y').to_euler()
    r.filepath=str(out)
    t=time.monotonic();bpy.ops.render.render(write_still=True)
    print('CADRE',j,round(time.monotonic()-t,2),flush=True)
