"""Études Cycles des matériaux du master V48 ou V49. Chargement sélectif, sans modification du fichier."""
from pathlib import Path
import json
from vues import vues
D=Path(__file__).resolve().parents[1]
import bpy,sys,math
from mathutils import Vector
bpy.ops.wm.read_factory_settings(use_empty=True)
sc=bpy.context.scene
a=json.load(open(D/'v46.json'))
def inclusion(j,n,b):
    if j in (1,3,359):return False
    if j<=70 or 3536<=j<=3611:return True
    if j in (558,559,560,4046,4047,4206,4209,4210,4211,4218,4220,3538) or 345<=j<=351 or j in (330,336,337,1261,3735,3736,4301):return True
    if n.startswith(('V27 • Socle','V44 •','V45 •','V46 •','V42 •','V43 •')):return True
    if 1261<=j<=1277:return True
    if b[5]>85 and j<640:return True
    if 3531<=j<=3536 or 4234<=j<=4241 or j in (3633,3648,1278,1279,1280):return True
    return False
liste=[n for j,(n,c,l,m,b,*_)in enumerate(a) if inclusion(j,n,b) and l>0]
with bpy.data.libraries.load(str(Path(sys.argv[1]).resolve()),link=False)as (src,out):
    if sys.argv[4].startswith('Test'):
        out.materials=[m for m in src.materials if m.startswith(('V48 •','Noues','Cloître •','Village  •','Faîtages','Tailloirs','Fond sombre','Croisée •','Arcs-boutants •','Logis V35 •','Toitures du bourg','V46 •','V40 •','Village  •','Châtelet  •','L’atelier •','Estran •','Remparts •'))]
    out.objects=[n for n in src.objects if n in liste or n.startswith(("V47 •","V48 •","V49 •"))]
for ob in out.objects:
    if ob:sc.collection.objects.link(ob)
assert len([o for o in sc.objects if o.name.startswith('V45 •')])==13
assert len([o for o in sc.objects if o.name.startswith('V46 •')])==22
print('Extrait',len(sc.objects),'objets',len(bpy.data.materials),'matières',len(bpy.data.images),'images')
for im in bpy.data.images:
    if im.source=='FILE' and im.packed_file is None and not Path(bpy.path.abspath(im.filepath,library=im.library)).exists(): print('Image absente',im.name)
sc.frame_set(398)
if sys.argv[4].startswith('Test'):
    from ensemble import construire
    construire(sc)
    bpy.context.view_layer.update()
    for o in sc.objects:
        if o.name.startswith('V49 •') and o.data.validate(verbose=True):print('MESH',o.name)
    # Le mode TestRapide permet un examen préliminaire sur la sélection.
    if sys.argv[4]=='TestRapide':sys.exit(0)
if sys.argv[4] in ('V48','V49'):
    from reperage import relever
    relever(sc,sys.argv[4])
    if sys.argv[5:]==["Repere"]:sys.exit(0)
r=sc.render;r.engine='CYCLES';r.threads_mode='FIXED';r.threads=4
r.resolution_x=int(sys.argv[2]);r.resolution_y=round(r.resolution_x*.6);r.resolution_percentage=100
r.image_settings.file_format='JPEG';r.image_settings.quality=97
sc.cycles.samples=int(sys.argv[3]);sc.cycles.max_bounces=4;sc.cycles.use_denoising=True
sc.view_settings.view_transform='AgX';sc.view_settings.look='AgX - Medium High Contrast'
sc.world=bpy.data.worlds.new('Ciel de contrôle');sc.world.use_nodes=True
sky=sc.world.node_tree.nodes['Background'];sky.inputs[0].default_value=(.76,.858,1,1)
sky.inputs[1].default_value=1.16
light=bpy.data.lights.new('Matin','SUN');light.energy=5;light.angle=.078;light.color=(1,.887,.748)
ob=bpy.data.objects.new('Matin',light);sc.collection.objects.link(ob)
ob.rotation_euler=Vector((-.88,-.61,-.84)).to_track_quat('-Z','Y').to_euler()
cam=bpy.data.cameras.new('Détail');sc.camera=bpy.data.objects.new('Détail',cam);sc.collection.objects.link(sc.camera)
cam.clip_start=.05;cam.clip_end=300
for nom in (sys.argv[5:]or list(vues)):
    pos,cible,f=vues[nom];sc.camera.location=pos;cam.lens=f
    sc.view_settings.exposure=.58;sc.camera.rotation_euler=(Vector(cible)-Vector(pos)).to_track_quat('-Z','Y').to_euler()
    ob.rotation_euler=Vector((-.72 if pos[0]>0 else .43,.81 if pos[1]<0 else -.65,-1)).to_track_quat('-Z','Y').to_euler()
    # Élimination par les plans latéraux du cadre, sans enlever les lanceurs d'ombre proches.
    matrice=sc.camera.rotation_euler.to_matrix().transposed()
    for o in sc.objects:
        if o.type!='MESH':continue
        p=[matrice@(o.matrix_world@Vector(p)-sc.camera.location)for p in o.bound_box]
        o.hide_render=(all(q.z>5. for q in p) or any(all(sign*q[j]>m*max(-q.z,0.)+13. for q in p)
           for j,m in enumerate((18./f,10.8/f))for sign in (-1,1)))
    r.filepath=str(D/'Images'/(sys.argv[4]+'-'+nom+'.jpg'));bpy.ops.render.render(write_still=True)
