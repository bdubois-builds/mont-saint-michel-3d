"""La salle des Chevaliers — prise de vues à 24 i/s, repère local de la Merveille."""
from pathlib import Path
import sys, math, os, json
from math import pi,exp,sin,cos,radians as rad
import bpy
from mathutils import Vector as V
DOSSIER=Path(__file__).resolve().parent
SOLEIL=(1.,-.214,-.382)
W,H=2560,1072
PLANS=[(1,144,'I • La traversée'),(145,264,'II • Les ogives'),(265,360,'III • La galerie')]
def lerp(a,b,t):return a+(b-a)*t
def pose(i):
    j=next(k for k,(a,b,_) in enumerate(PLANS) if a<=i<=b)
    a,b,nom=PLANS[j]
    t=(i-a)/(b-a)
    # Entrée et sortie amorties, en conservant une vitesse résiduelle aux coupes.
    u=t-[.31,.53,.52][j]*sin(t*2*pi)/(2*pi)
    def marier(A,B,alpha=u):return tuple(lerp(v,w,alpha) for v,w in zip(A,B))
    if j==0:
        x,y,z=marier((-4.88,-9.13,1.31),(-11.74,-8.42,1.54))
        p=V((x,y+.11*sin(u*pi),z))
        az,el=marier((171.5,6.85),(177.4,6.12))
        lens=21.8
    elif j==1:
        p=V(marier((-11.204,-9.338,1.99),(-10.006,-8.741,3.51)))
        az,el=marier((105.,16.3),(122.,34.35))
        lens=18.95
    else:
        p=V(marier((-18.815,-19.836,3.659),(-18.063,-19.597,3.841)))
        az,el=marier((53.53,-2.65),(75.2,-4.95))
        lens=16.70
    d=V((cos(rad(az))*cos(rad(el)),sin(rad(az))*cos(rad(el)),sin(rad(el))))
    return j,p,d.to_track_quat('-Z','Y'),lens

def materiaux():
    for m in bpy.data.materials:
        if 'Verre soufflé' not in m.name:continue
        tree=m.node_tree
        n=tree.nodes
        add=tree.links.new
        def creer(typ,label,x,y):
            ob=n.new('ShaderNode'+typ);ob.location=(x,y);ob.label=label;return ob
        b=n.get('Principled BSDF')
        # Verre clair légèrement verdâtre. Deux interfaces réelles par vitre.
        b.inputs['Emission Strength'].default_value=0.
        b.inputs['Roughness'].default_value=.093
        b.inputs['Transmission Weight'].default_value=.984
        b.inputs['IOR'].default_value=1.508
        b.inputs['Specular IOR Level'].default_value=.48
        base=b.inputs['Base Color'].links[0].from_socket
        c=creer('MixRGB','Teinte de la grisaille',334,632)
        c.inputs[0].default_value=.837;c.inputs[2].default_value=(.93,.97,.955,1.)
        add(base,c.inputs[1]);add(c.outputs[0],b.inputs['Base Color'])
        bump=creer('Bump','Ondulation du verre ancien',314,-259)
        bump.inputs['Strength'].default_value=.22;bump.inputs['Distance'].default_value=.0105
        bruit=next(a for a in n if a.type=='TEX_NOISE' and a.inputs['Scale'].default_value==17)
        add(bruit.outputs[0],bump.inputs['Height']);add(bump.outputs[0],b.inputs['Normal'])
        # L'ombre transmise est évaluée directement, sans bruit de caustiques.
        trans=creer('BsdfTransparent','Rayon traversant',898,-164)
        trans.inputs['Color'].default_value=(.836,.895,.87,1)
        chem=creer('LightPath','Type de rayon',576,-650)
        mix=creer('MixShader','Filtrage du soleil',1173,0)
        add(chem.outputs['Is Shadow Ray'],mix.inputs[0])
        add(b.outputs[0],mix.inputs[1]);add(trans.outputs[0],mix.inputs[2])
        out=n.get('Material Output');out.location=(1421,0);add(mix.outputs[0],out.inputs[0])
        m.diffuse_color=(.581,.718,.84,.26)
        m['Technique']='Transmission et réfraction de la lumière du ciel sur deux interfaces, ombres filtrées.'
    for m in bpy.data.materials:
        if m.name.startswith(('Chevaliers • Pavage','Chevaliers • Dalle')):
            m.node_tree.nodes.get('Principled BSDF').inputs['Roughness'].default_value=.426

def ciel(s):
    w=bpy.data.worlds.new('Baie • ciel et horizon maritime')
    s.world=w;w.use_nodes=True;N=w.node_tree.nodes;add=w.node_tree.links.new;N.clear()
    def creer(typ,x,y):
        a=N.new('ShaderNode'+typ);a.location=x,y;return a
    co=creer('TexCoord',-1080,200)
    ori=creer('SeparateXYZ',-877,199)
    add(co.outputs['Generated'],ori.inputs[0])
    # Direction de visée dans le ciel, le zénith est en haut.
    alt=creer('Math',-662,199);alt.operation='MULTIPLY_ADD'
    add(ori.outputs['Z'],alt.inputs[0]);alt.inputs[1].default_value= .83;alt.inputs[2].default_value=.276
    def rampe(x,y,source,paire):
        a=creer('ValToRGB',x,y);add(source,a.inputs[0])
        r=a.color_ramp;r.interpolation='EASE'
        r.elements.remove(r.elements[1])
        for i,(z,c) in enumerate(paire):
            e=r.elements.new(z) if i else r.elements[0];e.position=z;e.color=(*c,1.)
        return a
    fond=rampe(-385,270,alt.outputs[0],[
        (.0,(.175,.242,.30)),(.242,(.427,.514,.573)),(.27,(.68,.744,.767)),(.277,(.98,.945,.822)),
        (.311,(1.,.934,.802)),(.40,(.784,.841,.956)),(.63,(.349,.625,.882)),(.90,(.194,.389,.724))])
    scale=creer('VectorMath',-848,-169);scale.operation='MULTIPLY'
    scale.inputs[1].default_value=(1,1,3.21);add(co.outputs['Generated'],scale.inputs[0])
    tex=creer('TexNoise',-633,-153)
    add(scale.outputs[0],tex.inputs['Vector'])
    tex.inputs['Scale'].default_value=4;tex.inputs['Detail'].default_value=5
    tex.inputs['Roughness'].default_value=.58
    nuages=rampe(-380,-158,tex.outputs[0],[(.28,(.275,.303,.345)),(.53,(.821,.834,.836)),(.662,(1,.965,.92))])
    a=creer('MixRGB',-26,240);a.blend_type='MULTIPLY';a.inputs[0].default_value=.76
    add(fond.outputs[0],a.inputs[1]);add(nuages.outputs[0],a.inputs[2])
    gain=creer('Math',-21,-138);gain.operation='MULTIPLY_ADD';gain.inputs[1].default_value=3.72;gain.inputs[2].default_value=10.14
    add(ori.outputs['X'],gain.inputs[0])
    b=creer('Background',199,205);add(a.outputs[0],b.inputs[0]);add(gain.outputs[0],b.inputs[1])
    add(b.outputs[0],creer('OutputWorld',424,205).inputs[0])
    w.cycles.sampling_method='MANUAL';w.cycles.sample_map_resolution=512

def eclairage(s,repere):
    for ob in s.objects:
        if ob.type!='LIGHT':continue
        name=ob.name
        if ob.data.type=='AREA':
            ob.visible_glossy=False;ob.visible_transmission=False
        if 'soleil de fin de journée' in name:
            ob.hide_render=True;ob.hide_viewport=True
        elif name.startswith('Ouest • Grand jour'):ob.data.energy*=.42
        elif name.startswith('Nord • Merveille'):ob.data.energy*=.55
        elif name.startswith('Accent • chapiteau'):
            ob.data.energy*=.90;ob.data.color=(1,.496,.261)
        elif name.startswith('Lumière réfléchie'):ob.data.energy*=.7
        elif name.startswith('Lumière diffuse'):ob.data.energy*=.67
    col=bpy.data.collections['07 • Jour des verrières']
    a=bpy.data.lights.new('Soleil ouest • traversée du verre','SUN')
    a.angle=rad(.65);a.energy=36.5;a.color=(1.,.711,.435)
    ob=bpy.data.objects.new(a.name,a);col.objects.link(ob)
    ob.location=(-29.,-8.52,4.45);ob.parent=repere
    ob.rotation_euler=V(SOLEIL).to_track_quat('-Z','Y').to_euler()
    # En direction du mur du fond, lumière réfléchie par la galerie.
    for i,x in enumerate((-19.50,-15.64,-11.78,-7.94)):
        a=bpy.data.lights.new('Reprise • chapiteaux du sud','AREA')
        a.shape='DISK';a.size=1.31;a.energy=31.;a.color=(1.,.605,.336)
        ob=bpy.data.objects.new(a.name,a);col.objects.link(ob);ob.parent=repere
        ob.location=(x-.808,-18.610,3.21);ob.visible_glossy=False;ob.visible_transmission=False
        ob.rotation_euler=(V((x,-17.06,4.14))-ob.location).to_track_quat('-Z','Y').to_euler()
    ciel(s)
    s.view_settings.exposure=-1.41
    s.view_settings.look='AgX - Medium High Contrast'

def filmer(s,racine):
    serie=bpy.data.collections.new('10 • Film de 15 secondes')
    s.collection.children.link(serie)
    r=s.render;r.resolution_x=W;r.resolution_y=H;r.resolution_percentage=100
    r.fps=24;r.fps_base=1.;s.frame_start=1;s.frame_end=360
    s.timeline_markers.clear()
    for j,(a,b,nom) in enumerate(PLANS):
        d=bpy.data.cameras.new(nom)
        d.sensor_width=36.;d.clip_start=.035;d.lens=pose(a)[3];d.display_size=.25
        o=bpy.data.objects.new(nom,d);o.rotation_mode='QUATERNION';serie.objects.link(o)
        o.parent=racine
        if not j:s.camera=o
        marque=s.timeline_markers.new(nom,frame=a);marque.camera=o
        prev=None
        for i in range(a,b+1):
            _,p,q,_=pose(i)
            if prev:q.make_compatible(prev)
            prev=q.copy();o.location=p;o.rotation_quaternion=q
            o.keyframe_insert(data_path='location',frame=i)
            o.keyframe_insert(data_path='rotation_quaternion',frame=i)
        act=o.animation_data
        for fc in act.action.layers[0].strips[0].channelbag(act.action_slot).fcurves:
            for pt in fc.keyframe_points:pt.interpolation='LINEAR'
            fc.update()
    s.frame_set(1);bpy.context.view_layer.update()
    for e in bpy.data.screens:
        for a in e.areas:
            if a.type=='VIEW_3D':
                v=a.spaces.active
                v.camera=s.camera;v.overlay.show_overlays=False;v.region_3d.view_perspective='CAMERA'
    r.use_motion_blur=True;r.motion_blur_shutter=.418
    r.motion_blur_position='CENTER'
    for o in s.objects:
        if o.type=='MESH':o.cycles.use_deform_motion=False;o.cycles.use_motion_blur=False
    r.use_persistent_data=True
    r.image_settings.file_format='PNG';r.image_settings.color_mode='RGB';r.image_settings.color_depth='16';r.image_settings.compression=7
    r.filepath='//Photogrammes/Chevaliers-'
    c=s.cycles;c.samples=64;c.use_adaptive_sampling=True;c.adaptive_min_samples=12;c.adaptive_threshold=.016
    c.max_bounces=10;c.transmission_bounces=8;c.diffuse_bounces=3;c.glossy_bounces=4;c.transparent_max_bounces=14
    c.use_animated_seed=False;c.caustics_refractive=False;c.caustics_reflective=False
    c.use_denoising=True;c.sample_clamp_indirect=5.0
    s.name='Les Chevaliers • 15 s'

def portes(s,repere):
    # Fermer l'arrière des joints entre les vantaux jusqu'à la pointe du cintre.
    col=bpy.data.collections['02 • Murs et verrières']
    points=[];faces=[]
    for x,y,r,v in [(-12.722,-1.71,.482,'N'),(-20.423,-1.71,.482,'N'),
                    (-27.641,-4.01,.764,'O'),(-27.641,-15.96,.56,'O'),
                    (-.052,-4.04,.72,'E'),(-7.57,-18.62,.57,'G')]:
        if v=='N':
            i=len(points);points.extend([(x-r,y,0),(x+r,y,0),(x+r,y,2.18),(x-r,y,2.18)])
            faces.append(tuple(range(i,i+4)))
            continue
        a=1.86 if v=='G' else 0
        b=a+(2.513 if v=='G' else 3.11)
        i=len(points);points.extend([(x,y-r,a),(x,y+r,a),(x,y+r,b),(x,y-r,b)])
        faces.append(tuple(range(i,i+4)))
    me=bpy.data.meshes.new('Joints des vantaux');me.from_pydata(points,[],faces)
    me.materials.append(bpy.data.materials['Chevaliers • Chêne ciré'])
    ob=bpy.data.objects.new(me.name,me);col.objects.link(ob);ob.parent=repere
def creer(source):
    bpy.context.preferences.filepaths.save_version=0
    bpy.ops.wm.open_mainfile(filepath=str(Path(source).resolve()),load_ui=True,use_scripts=False)
    s=bpy.context.scene
    racine=s.objects['Chevaliers • repère de la Merveille']
    materiaux();eclairage(s,racine);portes(s,racine);filmer(s,racine)
    return s

if __name__=='__main__':
    args=sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else sys.argv[1:]
    s=creer(args[0] if args else DOSSIER.parent/'Chevaliers'/'Salle-des-Chevaliers.blend')
    if len(args)>1 and args[1]=='test':
        s.render.resolution_percentage=25;s.cycles.samples=4;s.cycles.use_adaptive_sampling=False
        s.render.image_settings.color_depth='8';s.render.image_settings.file_format='JPEG';s.render.image_settings.quality=94
        for i in map(int,args[2:]):
            s.frame_set(i);print(i,s.camera.name,flush=True)
            s.render.filepath='/tmp/chfilm/revue%03d.jpg'%i
            bpy.ops.render.render(write_still=True)
    else:
        bpy.ops.wm.save_as_mainfile(filepath=str(DOSSIER/'Chevaliers-15s.blend'),compress=True)
