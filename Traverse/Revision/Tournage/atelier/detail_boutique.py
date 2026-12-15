"""Témoin de matière. Blender 4.5 et Cycles, cadre isolé dans une scène neutre.
    python detail_boutique.py Traverse-Passages.blend Traverse-Tournage.blend dossier
"""
import bpy
from mathutils import Vector
import sys
from pathlib import Path
NOM='Affiche • 0'

def cadrer():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    s=bpy.context.scene
    s.render.engine='CYCLES'
    s.cycles.device='CPU'
    s.cycles.samples=8
    s.cycles.max_bounces=4
    s.cycles.use_adaptive_sampling=False
    s.cycles.use_denoising=True
    s.cycles.denoiser='OPENIMAGEDENOISE'
    s.cycles.denoising_use_gpu=False
    s.render.threads_mode='FIXED'
    s.render.threads=1
    s.render.resolution_percentage=100
    s.render.resolution_x=640
    s.render.resolution_y=430
    s.render.image_settings.file_format='PNG'
    s.render.image_settings.color_mode='RGB'
    s.world=bpy.data.worlds.new('Jour')
    s.world.color=(.156,.185,.211)
    s.view_settings.view_transform='AgX'
    def poser(data,position,cible):
        o=bpy.data.objects.new(data.name,data)
        s.collection.objects.link(o)
        o.location=Vector(position)
        o.rotation_euler=(Vector(cible)-o.location).to_track_quat('-Z','Y').to_euler()
        return o
    cible=(.202,-.02,.372)
    lampe=bpy.data.lights.new('Jour de gauche','AREA')
    lampe.shape='DISK'
    lampe.size=1.1
    lampe.energy=48
    poser(lampe,(-.53,-.82,1.1),cible)
    optique=bpy.data.cameras.new('Encadrement')
    optique.type='ORTHO'
    optique.ortho_scale=.329
    s.camera=poser(optique,(.612,-1.105,.945),cible)
    return s

def prendre(source,cible,correction=False):
    s=cadrer()
    with bpy.data.libraries.load(str(source))as (a,b):
        b.meshes=[NOM]
    m=b.meshes[0]
    if correction:
        import boutique
        boutique.cadres(m)
    s.collection.objects.link(bpy.data.objects.new(NOM,m))
    s.render.filepath=str(cible)
    bpy.ops.render.render(write_still=True)

if __name__=='__main__':
    source,copie,dossier=map(lambda p:Path(p).resolve(),sys.argv[1:])
    dossier.mkdir(parents=True,exist_ok=True)
    prendre(source,dossier/'cadre-avant.png')
    prendre(copie,dossier/'cadre-apres.png',source==copie)
