"""Deux plans de l'ascension de la flèche, rendus sur l'extrait V52, sans interpolation d'images."""
from repere import D,xyz
from pathlib import Path
import csv,math,hashlib,sys,time
import numpy as np
import bpy
from mathutils import Vector
from mathutils.bvhtree import BVHTree
from mesures import combiner,recueillir
src=D/'Cime-V52.blend'
with src.open('rb') as f:
    assert hashlib.file_digest(f,'sha256').hexdigest()==(D/'Mesures/extrait.sha256').read_text().split()[0]
bpy.ops.wm.open_mainfile(filepath=str(src),load_ui=False,use_scripts=False)
sc=bpy.context.scene
N=192
def cadre(j):
    assert 0<=j<N
    a=(j%96)/95.
    u=.57*a+.43*a*a*(3-2*a)
    if j<96:
        # La couverture vient du sud de la croisée. La caméra remonte à hauteur d’appui.
        e=-2.399+.937*u;r=27.-9.95*u
        z=117.82+7.71*u;h=121.81+8.47*u;l=38.5+1.5*u
    else:
        # Deuxième plan au droit du garde-corps et des têtes de gargouilles.
        e=-1.158+1.26*u;r=10.40+.45*u
        z=129.41+5.62*u;h=130.47+5.37*u;l=36.6
    return xyz(.132+r*math.cos(e),-.067+r*math.sin(e),z),xyz(.132,-.067,h),l
def verifier():
    g=combiner(recueillir(sc).values())
    with (D/'Mesures/vol.csv').open('w')as f:
        w=csv.writer(f);w.writerow(['image','temps_s','plan','x','y','z','cible_x','cible_y','cible_z','focale','distance_m'])
        for j in range(N):
            a,b,l=cadre(j)
            d=g.find_nearest(a)[3];assert d>3
            u=Vector(b)-Vector(a)
            assert g.ray_cast(a,u.normalized(),u.length+3.91)[0] is not None,j
            w.writerow([j+1,round(j/24.,5),j//96+1,*np.round(a,5),*np.round(b,5),round(l,4),round(d,4)])
verifier()
r=sc.render;r.engine='CYCLES';r.threads_mode='FIXED';r.threads=4
r.resolution_x=768;r.resolution_y=432;r.resolution_percentage=100
r.use_persistent_data=True;r.use_simplify=True
r.image_settings.file_format='JPEG';r.image_settings.quality=97
c=sc.cycles;c.samples=2;c.debug_use_spatial_splits=False;c.texture_limit_render='2048'
c.use_adaptive_sampling=False;c.use_denoising=True;c.use_light_tree=False
c.denoising_prefilter='FAST';c.denoising_quality='FAST'
c.max_bounces=2;c.diffuse_bounces=1;c.glossy_bounces=2
sc.world.cycles.sampling_method='AUTOMATIC';sc.world.cycles.sample_map_resolution=256
for m in bpy.data.materials:m.cycles.emission_sampling='NONE'
cam=bpy.data.cameras.new('Survol du clocher')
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
