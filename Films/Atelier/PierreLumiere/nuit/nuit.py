"""La Veille • marée haute et lune sur la façade nord."""
import sys, bpy, argparse
from pathlib import Path
from math import radians
from mathutils import Vector
sys.path.insert(0,str(Path(__file__).resolve().parent))
import ile, maree, ciel

def lumieres(s):
    def source(nom,genre,position,cible,couleur,energie,taille):
        l=bpy.data.lights.new(nom,genre)
        l.color=couleur
        l.energy=energie
        if genre=='SUN': l.angle=radians(taille)
        elif genre=='AREA': l.size=taille
        else:
            l.shadow_soft_size=.65
            l.spot_blend=.86
            l.spot_size=radians(taille)
        o=bpy.data.objects.new(nom,l)
        s.collection.objects.link(o)
        o.location=position
        o.rotation_euler=(Vector(cible)-o.location).to_track_quat('-Z','Y').to_euler()
    source('Lune • contre-jour','SUN',ciel.LUNE*300,(0,0,0),(.415,.625,1),1.14,.74)
    source('Baie • renvoi de ciel','AREA',(-115,180,192),(0,20,44),(.42,.66,1),188000,115)
    source('Jardins','AREA',(-30,72,60),(-20,34,72),(1,.493,.231),6800,21)
    source('Grande salle','AREA',(17,61,54),(9,36,76),(1,.566,.294),7400,26)
    source('Clocher','SPOT',(-16,36,94),(2,1,110),(1,.526,.246),5300,44)
    source('Angelus','SPOT',(7,17,137),(0,0,157),(1,.681,.341),6200,30)
    source('Tour','SPOT',(-69,78,28),(-68,24,46),(1,.541,.263),5900,37)
    source('Contreforts • est','SPOT',(62,90,30),(34,55,55),(1,.498,.243),3900,32)

def air(s,rho):
    if rho:
        bpy.ops.mesh.primitive_cube_add(size=2,location=(0,94,33))
        o=bpy.context.object
        o.name='Embruns • sous les terrasses'
        o.scale=(770,620,29)
        o.display_type='WIRE'
        m=bpy.data.materials.new('Brume de mer')
        o.data.materials.append(m)
        m.use_nodes=True
        g=m.node_tree
        g.nodes.clear()
        z=g.nodes.new('ShaderNodeSeparateXYZ')
        z.location=(-560,0)
        geo=g.nodes.new('ShaderNodeNewGeometry')
        geo.location=(-800,0)
        g.links.new(geo.outputs['Position'],z.inputs[0])
        den=g.nodes.new('ShaderNodeMapRange')
        den.location=(-335,0)
        den.interpolation_type='SMOOTHERSTEP'
        for k,v in enumerate((7,52,rho,0),1):den.inputs[k].default_value=v
        g.links.new(z.outputs['Z'],den.inputs['Value'])
        vol=g.nodes.new('ShaderNodeVolumeScatter')
        vol.inputs[0].default_value=(.59,.74,.96,1)
        vol.inputs['Anisotropy'].default_value=.21
        g.links.new(den.outputs[0],vol.inputs['Density'])
        out=g.nodes.new('ShaderNodeOutputMaterial')
        out.location=(270,0)
        g.links.new(vol.outputs[0],out.inputs['Volume'])
    s.use_nodes=True
    g=s.node_tree
    g.nodes.clear()
    src=g.nodes.new('CompositorNodeRLayers')
    src.location=(-330,0)
    gl=g.nodes.new('CompositorNodeGlare')
    gl.glare_type='FOG_GLOW'
    gl.quality='HIGH'
    gl.inputs['Threshold'].default_value=.74
    gl.inputs['Size'].default_value=.54
    gl.inputs['Strength'].default_value=.18
    dst=g.nodes.new('CompositorNodeComposite')
    dst.location=(340,0)
    g.links.new(src.outputs['Image'],gl.inputs[0])
    g.links.new(gl.outputs[0],dst.inputs[0])

def rail(s):
    cam=bpy.data.cameras.new('La Veille • baie nord')
    o=bpy.data.objects.new('Depuis le large',cam)
    s.collection.objects.link(o)
    s.camera=o
    cam.clip_end=20000
    cam.sensor_width=36
    o.rotation_mode='QUATERNION'
    for frame in range(-5,299,4):
        t=(frame-1)/287
        t=.76*t+.24*(3*t*t-2*t*t*t)
        o.location=(-159+88*t,475-116*t,11.5+13*t*t)
        cible=Vector((-20+15*t,6,69+6*t))
        o.rotation_quaternion=(cible-o.location).to_track_quat('-Z','Y')
        cam.lens=31-4*t
        cam.keyframe_insert('lens',frame=frame)
        o.keyframe_insert('location',frame=frame)
        o.keyframe_insert('rotation_quaternion',frame=frame)
    for datablock in (o,cam):
        for fc in datablock.animation_data.action.fcurves:
            for k in fc.keyframe_points:k.interpolation='LINEAR'
    s.frame_set(1)

def monter(opt):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    s=bpy.context.scene
    s.name='La Veille • la Merveille'
    s.render.engine='CYCLES'
    s.frame_start,s.frame_end=1,288
    s.render.fps=24
    s.render.resolution_percentage=100
    s.render.resolution_x=opt.largeur
    s.render.resolution_y=2*round(opt.largeur/4.78)
    s.view_settings.view_transform='AgX'
    s.view_settings.look='AgX - Medium High Contrast'
    s.view_settings.exposure=0
    s.render.use_persistent_data=True
    s.render.use_motion_blur=opt.flou
    s.render.motion_blur_shutter=.46
    s.render.film_transparent=False
    c=s.cycles
    c.samples=opt.samples
    c.preview_samples=12
    c.max_bounces=4
    c.glossy_bounces=2
    c.diffuse_bounces=3
    c.volume_bounces=1
    c.transparent_max_bounces=6
    c.sample_clamp_indirect=4
    c.use_denoising=True
    c.denoiser='OPENIMAGEDENOISE'
    c.denoising_prefilter='ACCURATE'
    c.use_adaptive_sampling=True
    c.adaptive_threshold=.014
    c.adaptive_min_samples=min(18,max(4,opt.samples//3))
    c.use_auto_tile=False
    if opt.gpu:
        p=bpy.context.preferences.addons['cycles'].preferences
        p.compute_device_type='OPTIX'
        p.get_devices()
        cartes=[d for d in p.devices if d.type=='OPTIX']
        if opt.carte is not None:
            cartes=[cartes[opt.carte]]
        for d in p.devices:
            d.use=d in cartes
        devs=[d.name for d in p.devices if d.use]
        if not devs:raise RuntimeError('Aucun périphérique OptiX')
        print('OptiX',devs,flush=True)
        c.device='GPU'
        c.denoising_use_gpu=True
    s.render.image_settings.file_format=opt.format
    s.render.image_settings.quality=98
    s.render.image_settings.color_mode='RGB'
    s.render.image_settings.compression=14

    ile.construire(str(opt.ile))
    maree.construire(s)
    ciel.construire(s)
    lumieres(s)
    air(s,opt.brume)
    rail(s)
    for t,nom in [(1,'Estran'),(92,'Cordes'),(205,'Chœur'),(225,'Bronze')]:
        s.timeline_markers.new(nom,frame=t)
    return s

if __name__=='__main__':
    p=argparse.ArgumentParser()
    p.add_argument('--dossier',type=Path,required=True)
    p.add_argument('--largeur',type=int,default=1912)
    p.add_argument('--samples',type=int,default=64)
    p.add_argument('--format',choices=('JPEG','PNG','OPEN_EXR'),default='PNG')
    p.add_argument('--brume',type=float,default=.00029)
    p.add_argument('--gpu',action='store_true')
    p.add_argument('--carte',type=int)
    p.add_argument('--flou',action='store_true')
    p.add_argument('--blend',action='store_true')
    p.add_argument('--images',type=int,nargs='+',default=[])
    p.add_argument('--plage',type=int,nargs=2)
    p.add_argument('--ile',type=Path,default=Path(__file__).with_name('ile.xz'))
    p.add_argument('--mix',type=Path)
    opt=p.parse_args(sys.argv[sys.argv.index('--')+1:])
    dst=opt.dossier.resolve()
    dst.mkdir(exist_ok=True,parents=True)
    s=monter(opt)
    if opt.blend:
        if opt.mix:
            seq=s.sequence_editor_create()
            son=seq.strips.new_sound('La Veille • ressac, cordes, chœur, bronze',str(opt.mix.resolve()),1,1)
            son.sound.pack()
            son.sound.filepath='//Son/veille.wav'
            s.render.use_sequencer=False
            s.sync_mode='AUDIO_SYNC'
        for e in bpy.data.screens:
            for a in e.areas:
                if a.type=='VIEW_3D':
                    v=a.spaces.active
                    v.region_3d.view_perspective='CAMERA'
                    v.overlay.show_overlays=False
                    v.shading.type='SOLID'
                    v.shading.color_type='MATERIAL'
                    v.shading.show_cavity=True
                    v.shading.cavity_type='WORLD'
        s.render.filepath='//Images/veille-'
        bpy.context.preferences.filepaths.save_version=0
        bpy.ops.wm.save_as_mainfile(filepath=str(dst/'La-Veille.blend'),compress=True)
    for f in (range(opt.plage[0],opt.plage[1]+1) if opt.plage else opt.images):
        s.frame_set(f)
        s.render.filepath=str(dst/f'veille-{f:04d}')
        bpy.ops.render.render(write_still=True)
