"""Assembler la scène de finition autour des collections natives V58, sans recopier les 597 Mo."""
import bpy,math,random,hashlib,json
from pathlib import Path as P
from mathutils import Vector as V

D=P(__file__).resolve().parent
scenes=P('Accords/Scenes')
base=(scenes/'Mont-V58.blend').resolve()
sortie=(scenes/'Mont-V58-Finition.blend').resolve()
nom='V58 • Saint-Pierre • fermeture de la croupe'
def h(p):
    with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()

def ardoise(i,t):
    m=bpy.data.materials.new('Croupe • ardoise '+str(i))
    m.diffuse_color=(.081*t,.093*t,.119*t,1)
    m.use_nodes=True
    nt=m.node_tree
    def link(out,a):nt.links.new(out,a)
    def node(n,x,y):
        v=nt.nodes.new('ShaderNode'+n);v.location=(x,y);return v
    bs=next(n for n in nt.nodes if n.type=='BSDF_PRINCIPLED')
    bs.inputs['Roughness'].default_value=.76
    bs.inputs['Specular IOR Level'].default_value=.17
    bs.inputs['IOR'].default_value=1.35
    geo=node('NewGeometry',-1190,230)
    q=node('TexNoise',-950,220)
    q.inputs['Scale'].default_value=29
    q.inputs['Detail'].default_value=4
    link(geo.outputs['Position'],q.inputs[0])
    mix=node('MixRGB',-645,270)
    mix.inputs[1].default_value=(.036*t,.04*t,.052*t,1.)
    mix.inputs[2].default_value=(.143*t,.155*t,.185*t,1.)
    link(q.outputs['Fac'],mix.inputs[0])
    link(mix.outputs[0],bs.inputs['Base Color'])
    relief=node('Bump',-592,-36)
    relief.inputs['Strength'].default_value=.32
    relief.inputs['Distance'].default_value=.00085
    link(q.outputs['Fac'],relief.inputs['Height'])
    link(relief.outputs[0],bs.inputs['Normal'])
    return m

def couvrir(s,coll):
    toit=s.objects['Saint-Pierre • Chœur et passage voûté']
    rng=random.Random(58002)
    pts=[];faces=[];inds=[]
    def face(poly,k):
        faces.append(list(range(len(pts),len(pts)+len(poly))))
        pts.extend([tuple(p)for p in poly]);inds.append(k)
    # Respecter les quatre pans originels et leurs arêtiers en zinc.
    # Couper chaque rang sur les arêtes du polygone du versant, puis poser les ardoises.
    for idx in (2906,503,2930,504):
        f=toit.data.polygons[idx]
        v=[toit.matrix_world@toit.data.vertices[j].co for j in f.vertices]
        n=f.normal.copy().normalized()
        assert n.z>.18 and len(v)==4
        lateral=(v[1]-v[0]).normalized()
        haut=n.cross(lateral).normalized()
        assert haut.z>.5
        orig=v[0]
        XY=[((p-orig).dot(lateral),(p-orig).dot(haut))for p in v]
        def clip(poly,axis,limit,side):
            out=[]
            for a,b in zip(poly,poly[1:]+poly[:1]):
                la=(a[axis]-limit)*side;lb=(b[axis]-limit)*side
                if la>=0:out.append(a)
                if la*lb<0:out.append(tuple(t+(u-t)*la/(la-lb) for t,u in zip(a,b)))
            return out
        # La sous-couche sombre et les joints ne doivent jamais coïncider avec le support.
        face([p+n*.002 for p in v],0)
        debut=min(x for x,y in XY);fin=max(x for x,y in XY)
        Y=min(y for x,y in XY);H=max(y for x,y in XY)
        j=0
        while Y<H-1e-4:
            haut_rang=min(H,Y+.145)
            rang=clip(clip(XY,1,Y+.0007,1),1,haut_rang,-1)
            x=debut-(.095 if j%2 else .036)
            while x<fin:
                d=rng.uniform(.183,.206)
                poly=clip(clip(rang,0,x+.0017,1),0,x+d-.0017,-1)
                if len(poly)>2:
                    def point(a,b,h):return orig+a*lateral+b*haut+n*h
                    haut_pts=[point(a,b,.012-(b-Y)*.042)for a,b in poly]
                    sous=[point(a,b,.0018)for a,b in poly]
                    k=rng.choice([1,1,1,2,2,3,4,5])
                    face(haut_pts,k)
                    for i in range(len(poly)):
                        face([sous[i-1],sous[i],haut_pts[i],haut_pts[i-1]],0)
                x+=d
            Y=haut_rang;j+=1
    nb=sum(i!=0 for i in inds)
    # Bavette en sortie de noue. Le larmier s'arrête sur le retour en plomb existant.
    a=V((108.203,5.824,29.332));b=V((107.774,6.024,29.332))
    z=V((0,0,.105));n=V((-.028,-.059,.004))
    face([b,a,a+z,b+z],2);face([b+z,a+z,a+z+n,b+z+n],4)
    face([a,b,b+n,a+n],3)
    me=bpy.data.meshes.new('Croupe • ardoises découpées au droit des arêtiers')
    me.from_pydata(pts,[],faces)
    for i,k in enumerate([.42,1.,.95,.80,1.1,1.21]):me.materials.append(ardoise(i,k))
    me.polygons.foreach_set('material_index',inds);me.update()
    ob=bpy.data.objects.new('Saint-Pierre • ardoises des quatre pans',me)
    coll.objects.link(ob)
    return nb

def construire():
    if sortie.exists():raise FileExistsError(sortie)
    assert h(base)==json.loads(P('Controle/chantier.json').read_text())['sha256']
    bpy.ops.wm.read_factory_settings(use_empty=True)
    ancien=bpy.context.scene
    with bpy.data.libraries.load(str(base),link=True) as (src,dst):
        dst.scenes=[src.scenes[0]]
        print('Scènes',src.scenes,flush=True)
    source=dst.scenes[0]
    s=source.copy()
    assert not s.library and len(s.objects)==7024 and nom in s.objects
    s.name='Mont-Saint-Michel • V58 • Finition'
    bpy.context.window.scene=s
    s.frame_set(398)
    s.use_fake_user=True
    bpy.data.scenes.remove(ancien)
    bpy.context.window.scene=s
    gr=next(x for x in s.collection.children if nom in x.objects)
    locale=gr.copy()
    s.collection.children.unlink(gr)
    s.collection.children.link(locale)
    locale.objects.unlink(locale.objects[nom])
    print('Raccord',len(s.objects),flush=True)
    nb=couvrir(s,locale)
    import terrasson
    raccord=terrasson.reprendre(s,locale)
    bpy.context.view_layer.update()
    assert len(s.objects)==7025 and nom not in s.objects
    assert {o.name for o in source.objects}-{o.name for o in s.objects}=={nom}
    # Écarter la scène liée du sélecteur en gardant ses collections et leurs dépendances.
    bpy.context.window.scene=s
    bpy.data.scenes.remove(source)
    bpy.context.window.scene=s
    assert bpy.context.scene==s and len(s.objects)==7025 and len(bpy.data.scenes)==1
    # Les bibliothèques liées doivent fonctionner une fois le dossier déplacé.
    for lib in bpy.data.libraries:
        if not lib.parent:
            assert P(bpy.path.abspath(lib.filepath)).resolve()==base
            lib.filepath='//Mont-V58.blend'
    bpy.ops.wm.save_as_mainfile(filepath=str(sortie),compress=True,relative_remap=False,check_existing=False)
    data=dict(sha256=h(sortie),octets=sortie.stat().st_size,ardoises=nb,raccord=raccord,objets=len(s.objects),pans=[2906,503,2930,504],source=h(base))
    print('Finition',data,flush=True)
    P('Controle/finition.json').write_text(json.dumps(data,indent=2))
if __name__=='__main__':construire()

