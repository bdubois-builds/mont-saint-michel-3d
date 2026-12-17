"""Intégration sur le maître V30 et scène de contrôle autonome."""
from passage import *
from production import appliquer
from angles import stations
import csv,subprocess,hashlib
mont='mont'in sys.argv
titre='Mont-V31' if mont else 'Descente'
s=ouvrir(V30/'Scenes/Mont-V30.blend' if mont else E/'Rue.blend')
ancien=s.camera;avant=[ancien.name,s.frame_end,s.render.fps,s.render.resolution_x,s.render.resolution_y]
g=appliquer(s);assert len(g.all_objects)==94
t,b=trace()
def dico(n,data):
    (J/n).write_text(json.dumps(data,indent=2,ensure_ascii=False))
def courbes(ob):
    act=ob.animation_data.action
    return act.layers[0].strips[0].channelbag(ob.animation_data.action_slot).fcurves
if mont:
    assert ancien.name.startswith('V27') and s.frame_end==2304
    dico('Origine.json',avant)
    for n in ['V29 • Le vol']:
        o=next(o for o in s.objects if o.type=='CAMERA'and o.name.startswith(n)and o.animation_data)
        print('ANCIENNE',o.name)
else:
    reg(s)
    for o in s.objects:
        if o.type!='CAMERA' and o.animation_data:o.animation_data_clear()
    for m in bpy.data.materials:
        if m.node_tree and m.node_tree.animation_data:m.node_tree.animation_data_clear()
    s.world.node_tree.animation_data_clear()
    s.frame_start=1;s.frame_end=len(t);s.render.fps=24;s.render.fps_base=1.
    s.render.resolution_x=1920;s.render.resolution_y=1080
    s.render.image_settings.file_format='PNG';s.cycles.samples=80;s.cycles.max_bounces=8
    s.render.filepath='//Images/Descente-';s.view_settings.exposure=.98
    for l in list(bpy.data.libraries):
        if not list(l.users_id):bpy.data.batch_remove([l])
    assert len(bpy.data.libraries)==0
    liste=[]
    if not os.getenv('PLEINE_RESOLUTION'):
        for im in bpy.data.images:
            if not (im.packed_file and im.source=='FILE'and im.packed_file.size>=1300000):continue
            buf=im.packed_file.data
            if not buf.startswith(bytes.fromhex('ffd8')):continue
            q=subprocess.check_output([os.getenv('OUTILS','python3'),str(D/'Atelier/transport.py')],input=buf)
            if len(q)>=len(buf)*.91:continue
            before=im.colorspace_settings.name
            im.unpack(method='REMOVE');im.pack(data=q,data_len=len(q))
            im.colorspace_settings.name=before
            assert im.packed_file and im.packed_file.size==len(q)
            liste.append([im.name,len(buf),len(q)])
        print('TRANSPORT',len(liste),sum(e-r for _,e,r in liste)/1e6)
    dico('Transport.json',liste)
    if ancien:ancien.hide_viewport=True
s.name='V31 • '+('Le Mont • Grande Rue'if mont else 'La descente vers la porte du Roy')
c=cam(s,'V31 • Descente de la Grande Rue');c.data.lens=b[0][2];c.data.display_size=.19
c['Durée du mouvement']='40 s à 24 images/s • 1–960';c['Exposition de contrôle']=.98
for i,(loc,q,lens,ex,dy) in enumerate(b,1):
    c.location=loc;c.rotation_quaternion=q
    for prop in ['location','rotation_quaternion']:c.keyframe_insert(data_path=prop,frame=i)
for fc in courbes(c):
    for p in fc.keyframe_points:p.interpolation='LINEAR'
    fc.update()
d=bpy.data.collections.new('31   Douze vues fixes • contrôle V30 / V31');s.collection.children.link(d)
with open(J/'Vues.csv','w')as f:
    out=csv.writer(f);out.writerow(['vue','nom','photo','x','y','z','qw','qx','qy','qz','focale','exposition','decentrement_y'])
    for i,titre0,ref,texte in stations:
        loc,q,lens,ex,dy=angles(s)[i-1]
        o=cam(s,'V31 / %02d • '%i+titre0);s.collection.objects.unlink(o);d.objects.link(o)
        o.location=loc;o.rotation_quaternion=q;o.data.lens=lens;o.data.shift_y=dy;o.data.display_size=.17
        o['EV pour vue fixe']=ex;o['Repère']=ref
        out.writerow([i,titre0,ref,*loc,*q,lens,ex,dy])
d.hide_viewport=True
s['V31 / État']='Restitution visuelle au 17.12.2026 • R006 à R217 • voir carnet et crédits'
s['V31 / Parcours']='V31 • Descente de la Grande Rue • 1 à 960, 24 i/s, 16:9, EV +0,98'
s['V31 / Réversibilité']='La V30 est intacte. Masques V31 dans les baies et anciennes instances cachées dans cette copie.'
if not mont:
    s.camera=c
    for a,n in [(168,'La montée'),(137,'Vieille Auberge'),(107,'Le Mouton Blanc'),(72,'L’auberge'),(61,'La Sirène'),(54,'Les Lutins'),(40,'Artichaut'),(26,'Poste'),(9,'Châtelet'),(0,'Porte du Roy')]:
        s.timeline_markers.new(n,frame=int(np.argmin(abs(t-a)))+1)
    s.frame_set(int(np.argmin(abs(t-65)))+1)
    # Présenter directement la rue au chargement, y compris sur une machine sans moteur de rendu.
    for screen in bpy.data.screens:
        for area in screen.areas:
            if area.type=='VIEW_3D':
                q=area.spaces.active;q.camera=c;q.overlay.show_overlays=False
                q.region_3d.view_perspective='CAMERA';q.region_3d.view_camera_zoom=3
                q.shading.type='SOLID';q.shading.color_type='MATERIAL';q.shading.show_cavity=True
else:
    s.frame_set(1)
    assert [s.camera.name,s.frame_end,s.render.fps,s.render.resolution_x,s.render.resolution_y]==avant
dst=Path(os.getenv('SORTIE',str(D/'Scenes')))/(titre+'.blend')
print('PRÊT',len(s.objects),len(bpy.data.images),[i.filepath for i in bpy.data.libraries],dst,flush=True)
bpy.ops.wm.save_as_mainfile(filepath=str(dst),compress=True,relative_remap=True)
print('ENREGISTRÉ',dst.stat().st_size)
