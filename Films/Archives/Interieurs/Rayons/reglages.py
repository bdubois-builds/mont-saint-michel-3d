import bpy
from mathutils import Vector
from math import radians
def fixer(s):
    for m in s.timeline_markers:
        if m.camera:m.camera=None
    s.animation_data_clear()
    s.camera.data.animation_data_clear()
    for o in s.objects:
        if o.animation_data:o.animation_data_clear()
    for k in bpy.data.shape_keys:
        if k.animation_data:k.animation_data_clear()
    for m in bpy.data.materials:
        if m.node_tree and m.node_tree.animation_data:m.node_tree.animation_data_clear()
    for t in bpy.data.node_groups:
        if t.bl_idname!='GeometryNodeTree' or not t.name.startswith('Plantations •'):continue
        for n in list(t.nodes):
            if n.type!='INPUT_SCENE_TIME':continue
            for a in n.outputs:
                if not a.is_linked:continue
                v=t.nodes.new('ShaderNodeValue')
                v.outputs[0].default_value=398*(s.render.fps_base/s.render.fps if a.name=='Seconds' else 1)
                for l in list(a.links):t.links.new(v.outputs[0],l.to_socket)
            t.nodes.remove(n)
    s.render.engine='CYCLES'
    s.render.threads_mode='FIXED';s.render.threads=4
    s.render.use_persistent_data=True
    s.render.use_motion_blur=False
    s.render.use_simplify=True;s.render.simplify_subdivision_render=6
    s.render.resolution_percentage=100
    s.render.image_settings.file_format='PNG'
    s.render.image_settings.color_mode='RGB';s.render.image_settings.color_depth='8'
    s.render.film_transparent=False
    c=s.cycles;c.device='CPU';c.texture_limit_render='2048'
    c.use_adaptive_sampling=False;c.denoiser='OPENIMAGEDENOISE';c.denoising_use_gpu=False;c.use_denoising=True
    c.use_animated_seed=False;c.seed=0
    c.max_bounces=6;c.diffuse_bounces=3;c.glossy_bounces=3
    c.transparent_max_bounces=10;c.transmission_bounces=6;c.sample_clamp_indirect=7
    bpy.context.view_layer.update()

def regler(o,p):
    o.location=p['eye']
    o.rotation_mode='QUATERNION'
    o.rotation_quaternion=p['rotation']
    d=o.data;d.type='PERSP';d.sensor_fit='HORIZONTAL';d.sensor_width=p.get('capteur',36)
    d.lens=p['lens'];d.shift_x=p.get('shift_x',0);d.shift_y=p.get('shift_y',0)
    d.clip_start=p.get('near',.035);d.clip_end=p.get('far',80000);d.dof.use_dof=False

def soleil(s,film):
    sun=s.objects['Soleil du sud-ouest']
    fill=s.objects['Réverbération • nord']
    rasant=s.objects['Soleil • lumière rasante']
    fill.data.color=(.855,.91,1.)
    rasant.data.color=(1.,.677,.384)
    if film=='TR':
        sun.data.color=(1.,.862,.719)
        fill.data.energy=.64
        rasant.data.energy=29.5
    elif film=='VM':
        sun.rotation_euler=Vector((.88,.34,-.35)).to_track_quat('-Z','Y').to_euler()
        sun.data.energy=4.3
        sun.data.angle=.016
        sun.data.color=(1.,.83,.631)
        fill.data.energy=.53
        rasant.data.energy=28.2
    elif film=='SC':
        sun.rotation_euler=Vector((.924,.337,-.334)).to_track_quat('-Z','Y').to_euler()
        sun.data.energy=4.05
        sun.data.angle=radians(.68)
        sun.data.color=(1.,.793,.565)
        fill.data.energy=.49
        rasant.data.energy=27.8
    else:raise ValueError(film)
