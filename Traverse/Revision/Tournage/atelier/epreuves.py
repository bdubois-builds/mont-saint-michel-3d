"""Calcul des témoins de cadre sur une scène neuve par processus. Aucun enregistrement Blender."""
import sys,os,time,json,math
from pathlib import Path
import bpy
from mathutils import Euler, Quaternion,Vector
from Production import lent,drone
R=Path(__file__).resolve().parents[1]
M=R/'mesures'

def lire(f):
    return json.loads((M/(f+'.json')).read_text())

def sauver(p,data):
    p.write_text(json.dumps(data,ensure_ascii=False,indent=1)+'\n')

def courbes(o):
    a=o.animation_data
    return {(q.data_path,q.array_index):q for q in a.action.layers[0].strips[0].channelbag(a.action_slot).fcurves}

def traversee(s):
    o=s.camera
    assert o.parent is None and not o.constraints and o.rotation_mode=='XYZ'
    c=courbes(o);e=courbes(s);d=courbes(o.data)
    print('CAMERA',list(d),flush=True)
    pts=[]
    for i in range(1,s.frame_end+1):
        def v(k):return [c[k,j].evaluate(i)for j in range(3)]
        pts.append(dict(image=i,eye=v('location'),rotation=list(Euler(v('rotation_euler')).to_quaternion()),
             expo=e['view_settings.exposure',0].evaluate(i),lens=d['lens',0].evaluate(i),
             near=o.data.clip_start,far=o.data.clip_end,aspect=16/9,shift_y=o.data.shift_y,shift_x=o.data.shift_x,
             capteur=o.data.sensor_width,photo=o.name))
    assert len(pts)==1721
    for i in [1,112,397,398,710,956,1181,1465,1721]:
        s.frame_set(i)
        a=pts[i-1]
        assert (Vector(a['eye'])-o.matrix_world.translation).length<.0001
        assert abs(Quaternion(a['rotation']).dot(o.matrix_world.to_quaternion()))>.999999
        assert abs(a['expo']-s.view_settings.exposure)<1e-5 and abs(a['lens']-o.data.lens)<1e-5
    s.frame_set(398)
    return pts

def poses(s):
    p=traversee(s)
    q=M/'traversee.json'
    if not q.exists():q.write_text(json.dumps(p,ensure_ascii=False,separators=(',',':'))+'\n')
    else:assert json.loads(q.read_text())==p
    tout={f'TR-{i:04d}':p[i-1] for i in [1,111,255,398,490,605,727,840,923,1000,1130,1270,1410,1550,1721]}
    for k,v in lire('points-passage').items():
        if v.get('frame'):tout['V18-'+k[:2]]=v
    tout.update({k:v for k,v in lire('prises').items() if k.startswith('VM')})
    tout.update({k:v for k,v in lire('prises').items() if k.startswith('SC')})
    tout.update(lire('bancs'))
    films=lire('poses-films')
    for nom,id in [('VM04',769),('VM05',949),('VM03',580),('VM05',1030)]:
        tout[nom+'-'+str(id)]=next(p for p in films[nom] if p['image']==id)
    return tout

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

def calcul(src,dest,choix=()):
    bpy.ops.wm.open_mainfile(filepath=str(src.resolve()),use_scripts=False,load_ui=False)
    s=bpy.context.scene
    tout=poses(s)
    fixer(s)
    if s.get('msm_tournage'):
        import raccord
        raccord.appliquer_poses(tout)
    dest=dest.resolve()
    dest.mkdir(exist_ok=True,parents=True)
    ordre=sorted(tout,key=lambda k:2 if k.startswith('SC') else 1 if k.startswith('VM') else 0)
    precedent=None
    detail={'Palier','Appui','VM03-580','VM04-769','VM05-949','VM05-1030','TR-0840'}
    lot=bool(os.getenv('LOT'))
    racine=dest
    travaux=[(k,False) for k in ordre if not lot or k not in detail-{'TR-0840'}]
    if lot:
        travaux.extend((k,True) for k in ordre if k in detail)
        travaux.sort(key=lambda pair: (2 if pair[0].startswith('SC') else 1 if pair[0].startswith('VM') else 0,pair[1]))
    for k,grand in travaux:
        dest=racine.with_name('details-'+racine.name) if grand else racine
        dest.mkdir(exist_ok=True,parents=True)
        p=tout[k]
        if choix and k not in choix:continue
        if os.getenv('REPRISE') and (dest/(k+'.json')).exists() and (dest/(k+'.png')).exists():continue
        a=time.monotonic()
        if k[:2] in ('VM','SC') and precedent!=k[:2]:
            (lent if k.startswith('SC') else drone).prepare(s,int(k[2:4]))
            if s.get('msm_tournage'):raccord.soleil(s,k[:2])
        precedent=k[:2]
        regler(s.camera,p)
        s.view_settings.exposure=p['expo']
        s.render.resolution_x=624 if grand else int(os.getenv('LARGEUR','400'))
        s.render.resolution_y=round(s.render.resolution_x/p['aspect'])
        s.cycles.samples=6 if grand else int(os.getenv('PASSES','3'))
        bpy.context.view_layer.update()
        s.render.filepath=str(dest/(k+'.png'))
        bpy.ops.render.render(write_still=True)
        meta=dict(p,taille=[s.render.resolution_x,s.render.resolution_y],echantillons=s.cycles.samples,
            soleil=s.objects['Soleil du sud-ouest'].data.energy)
        sauver(dest/(k+'.json'),meta)
        print('VUE',k,round(time.monotonic()-a,2),flush=True)
if __name__=='__main__':calcul(Path(sys.argv[1]),Path(sys.argv[2]),sys.argv[3:])
