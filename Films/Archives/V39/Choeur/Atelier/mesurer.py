"""Mesurer le parement en EXR linéaire sans filtre d’affichage ni JPEG.
Rendre deux états sans toucher aux sources de la V38. OpenEXR 3.3 ou ultérieur.
"""
from plateau import *
from accord import appliquer,SOLEIL
import numpy as np
import OpenEXR
d=Path('photos');d.mkdir(exist_ok=True)
angles=json.loads((R/'angles.json').read_text())
opt=bpy.data.cameras.new('Lecture des matériaux')
opt.clip_start=.04;opt.clip_end=50000.;opt.sensor_fit='VERTICAL'
cam=bpy.data.objects.new(opt.name,opt)
s.collection.objects.link(cam);s.camera=cam
a,v,deg=angles['E03']
cam.location=a;cam.rotation_mode='QUATERNION';cam.rotation_quaternion=(Vector(v)-cam.location).to_track_quat('-Z','Y')
opt.angle_y=math.radians(deg)
r.resolution_x=1080;r.resolution_y=1920
r.image_settings.file_format='OPEN_EXR_MULTILAYER';r.image_settings.color_depth='32'
c.samples=6;c.use_adaptive_sampling=False;c.use_denoising=False
layer=s.view_layers[0]
layer.use_pass_material_index=True
layer.use_pass_diffuse_color=True
layer.use_pass_normal=True
layer.use_pass_diffuse_direct=True
layer.use_pass_diffuse_indirect=True
def render(n):
    for m in bpy.data.materials:
        if m.name in ('Baie • Chevet • granite appareillé des baies','V39 • granite appareillé des baies'):m.pass_index=391
        elif m.name.startswith('Dentelle V37 • granite'):m.pass_index=392
        elif m.name.startswith('Verre en losange • chœur'):m.pass_index=393
    bpy.context.view_layer.update()
    p=d/(n+'.exr')
    r.filepath=str(p.resolve())
    assert 'FINISHED'in bpy.ops.render.render(write_still=True)
    x=OpenEXR.File(str(p),separate_channels=True).channels()
    def channel(k):return x[layer.name+'.'+k].pixels
    def triplet(k,codes='RGB'):return np.stack([channel(k+'.'+ch) for ch in codes],axis=2)
    return channel('IndexMA.X'),triplet('DiffCol'),triplet('Normal','XYZ'),triplet('Combined'),triplet('DiffDir'),triplet('DiffInd')
avant=render('av')
appliquer(s)
apres=render('ap')
def ecran(a):
    t=np.clip(a,0,1)
    return (255*np.where(t<=.0031308,t*12.92,1.055*t**(1/2.4)-.055))
def med(a):return np.round(np.median(a,axis=0).astype(float),5).tolist()
def bilan(ret,sel):
    idx,albedo,n,lum,di,ind=ret
    Y=np.array([.2126,.7152,.0722])
    return dict(diffus_lineaire=med(albedo[sel]),diffus_sRGB=med(ecran(albedo[sel])),
        luminance=med(lum[sel]@Y),direct=med(di[sel]@Y),indirect=med(ind[sel]@Y))
res={}
for nom,k in [('Parement',391),('Dentelle',392),('Vitraux',393)]:
    sel=(avant[0]==k)&(apres[0]==k)
    # Éroder les bords pour éviter les pixels d'anticrénelage partagés.
    sel=sel&np.roll(sel,1,0)&np.roll(sel,-1,0)&np.roll(sel,1,1)&np.roll(sel,-1,1)
    if not sel.any():continue
    res[nom]=dict(pixels=int(sel.sum()),avant=bilan(avant,sel),apres=bilan(apres,sel))
    print(nom,res[nom])
assert 'Parement' in res and 'Dentelle'in res
save(d/'diffus.json',res)
print('FIN')

