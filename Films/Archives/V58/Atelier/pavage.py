"""Compléter la rive de schiste dans une scène liée à la finition du Mont."""
import bpy,hashlib,json
from pathlib import Path as P
from mathutils import Vector
D=P(__file__).resolve().parent
def h(p):
    with p.open('rb')as f:return hashlib.file_digest(f,'sha256').hexdigest()
def lire(p):return json.loads(p.read_text(encoding='utf-8'))
def construire():
    dossier=P('Accords/Scenes').resolve()
    parent=dossier/'Mont-V58-Finition.blend'
    dest=dossier/'Mont-V58-Passage.blend'
    fiche=P('Controle/passage.json')
    assert not dest.exists() and not fiche.exists()
    assert lire(P('Controle/finition.json'))['sha256']==h(parent)
    bpy.ops.wm.read_factory_settings(use_empty=True)
    ancien=bpy.context.scene
    with bpy.data.libraries.load(str(parent),link=True)as (src,dst):
        dst.scenes=[src.scenes[0]]
    source=dst.scenes[0]
    s=source.copy()
    assert not s.library and len(s.objects)==7025
    s.name='Mont-Saint-Michel • V58 • Passage'
    bpy.context.window.scene=s
    s.frame_set(398)
    s.use_fake_user=True
    bpy.data.scenes.remove(ancien)
    bpy.context.window.scene=s
    o=s.objects['V25 • Dalles de schiste • Est • arêtes']
    coupes=lire(D/'decoupes.json')
    pts=[];faces=[];teintes=[];indices=[];matieres=[]
    for j,p in enumerate(coupes):
        mat=o.material_slots[o.data.polygons[p['assise'][0]].material_index].material
        if mat not in matieres:matieres.append(mat)
        n=len(p['coupe'])
        start=len(pts)
        pts+=p['coupe']+[[x,y,z-.065]for x,y,z in p['coupe']]
        a=list(range(start,start+n))
        b=[x+n for x in a]
        faces+=[a,b[::-1]]+[[b[t-1],b[t],a[t],a[t-1]] for t in range(n)]
        indices.extend([matieres.index(mat)]*(n+2))
        teintes.extend([(.93,.81,1.01,.85,.96)[j%5]]*(2*n))
    me=bpy.data.meshes.new('Chants et petites dalles de rive')
    me.from_pydata(pts,[],faces)
    for m in matieres:me.materials.append(m)
    me.polygons.foreach_set('material_index',indices)
    for key,v in [('Mineral',teintes),('Ronde',[1.]*len(pts))]:
        me.attributes.new(key,'FLOAT','POINT').data.foreach_set('value',v)
    me.update()
    assert not me.validate() and len(coupes)==12 and sum(p.normal.z>.9 for p in me.polygons)==12
    g=bpy.data.objects.new('Ronde • douze coupes de schiste contre la rive',me)
    s.collection.objects.link(g)
    bevel=g.modifiers.new('Arêtes adoucies','BEVEL')
    bevel.width=.003;bevel.segments=2
    bpy.context.view_layer.update()
    assert {o.name for o in s.objects}-{o.name for o in source.objects}=={g.name}
    bpy.data.scenes.remove(source)
    bpy.context.window.scene=s
    assert len(s.objects)==7026 and len(bpy.data.scenes)==1
    for lib in bpy.data.libraries:
        if not lib.parent:
            path=P(bpy.path.abspath(lib.filepath)).resolve()
            assert path.parent==dossier or path.name=='Traverse-Tournage.blend',path
            lib.filepath='//'+path.name if path.parent==dossier else '//../../Tournage/'+path.name
    bpy.ops.wm.save_as_mainfile(filepath=str(dest),compress=True,relative_remap=False,check_existing=False)
    data=dict(sha256=h(dest),octets=dest.stat().st_size,objets=len(s.objects),coupes=len(coupes),source=h(parent))
    print('Passage',data,flush=True)
    fiche.write_text(json.dumps(data,indent=2))
if __name__=='__main__':construire()
