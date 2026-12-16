"""Rejointoiement des deux repos de l’Aquilon. Variante du master, sans écriture dans les bibliothèques."""
from repere import *
from mathutils import Matrix
from mathutils.bvhtree import BVHTree
from hashlib import sha256
import gzip
src=Path(os.environ.get('MASTER_NORD',root.parent/'Trente-Cierges'/'Mont-Saint-Michel-Trente-Cierges.blend')).resolve()
out=root/'Mont-Saint-Michel-Nord.blend'
obj='AQ • Repos, limons et blocage des marches'
titre='AQ • Mortier des deux repos'
def ouvrir(src):
    bpy.ops.wm.open_mainfile(filepath=str(src),load_ui=False,use_scripts=False)
    assert len(bpy.data.libraries)==9 and len(bpy.data.scenes)==32 and not any(o.is_missing for o in bpy.data.objects)
def inventaire():
    return {s.name:[len(s.objects),s.frame_start,s.frame_end,s.camera.name if s.camera else None] for s in bpy.data.scenes}
def joint():
    h=6.36-2.518
    for a,b,l,r,k in [(13.848,14.718,-3.228,-.786,13*h/22),(17.236,17.965,-3.08,-1.064,h)]:
        for i in [1,2]:
            yield a,b,l+(r-l)*i/3,k
def objet():
    vs=[];fs=[]
    for a,b,y,k in joint():
        # Au nu, le joint fait 4 mm. Deux lèvres couvertes par la dalle empêchent une fente au biseau.
        n=len(vs)
        for z in [k-.116,k-.009]:
            for x,w in [(a+.004,y-.009),(b-.004,y-.009),(b-.004,y+.009),(a+.004,y+.009)]:vs.append((x,w,z))
        for t in [(0,3,2,1),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)]:
            fs.append([n+i for i in t])
    me=bpy.data.meshes.new(titre);me.from_pydata(vs,[],fs);me.update()
    att=me.attributes.new('assise','FLOAT','FACE')
    for i,f in enumerate(att.data):f.value=[.52,.49,.54,.47][i//6]
    m=bpy.data.materials['AQ • Mortier clair'].copy();m.name='AQ • Chaux des joints de palier';me.materials.append(m)
    e=bpy.data.objects.new(titre,me)
    e.matrix_world=fixe(bpy.data.objects[obj])
    e['Retrait en m']=.009;e['Nature']='Hypothèse technique • 4 lits de chaux entre les dalles des deux paliers'
    return e
def test(scenes):
    t=bpy.data.objects[titre];o=bpy.data.objects[obj]
    assert np.allclose(fixe(t),fixe(o),atol=.00001)
    def bvh(ob):
        return BVHTree.FromPolygons([v.co[:] for v in ob.data.vertices],[p.vertices[:] for p in ob.data.polygons],all_triangles=False)
    a,b=bvh(o),bvh(t)
    def haut(arbre,x,y,z):
        p=arbre.ray_cast((x,y,z+.03),(0,0,-1),.25)[0]
        return p.z if p else 0.
    sans=[];avec=[];nb=0
    with (root/'Joints.csv').open('w',encoding='utf-8-sig',newline='') as f:
        w=csv.writer(f);w.writerow(['Repos','X_AQ','Y_AQ','Z_dalle_AQ','Z_avant_AQ','Z_apres_AQ'])
        for j,(l,r,y,z) in enumerate(joint(),1):
            for x in np.linspace(l+.03,r-.03,37):
                for Y in np.linspace(y-.008,y+.008,65):
                    u=haut(a,x,Y,z);v=max(u,haut(b,x,Y,z))
                    sans.append(z-u);avec.append(z-v);nb+=int(v-u>.001)
                    w.writerow([j,*np.round([x,Y,z,u,v],6)])
    assert max(avec)<.0091 and min(avec)>-.0001 and max(sans)>.113
    r=json.loads((root/'Reperes.json').read_text())
    M=np.linalg.inv(np.array(r['raccords']['PM-AQ']['M']))
    corr=[]
    with gzip.open(root/'Sondages.csv.gz','rt',encoding='utf-8-sig') as f:
        for row in csv.DictReader(f):
            if row['Scene']!='22':continue
            x,y,z,q=M@np.array([*map(float,[row['X_HT'],row['Y_HT'],row['Z_depart']]),1])
            if 13.7<x<18.1:
                pp=b.ray_cast((x,y,z),(0,0,-1),3.)[0]
                Z=float(row['Z_sol'])
                if pp and pp.z-M[2,3]>Z+.0001:corr.append([int(row['Image_ou_point']),float(row['Decalage_m']),Z,round(float(pp.z-M[2,3]),5)])
    print('Modifications',corr[:10]);assert corr and all(j!=0 for i,j,*z in corr)
    paths=[l.filepath for l in bpy.data.libraries]
    assert all(i.startswith('//') and Path(bpy.path.abspath(i)).is_file() for i in paths),paths
    return dict(master=sha256(out.read_bytes()).hexdigest(),blender=bpy.app.version_string,liens=paths,scenes_modifiees=scenes,
                tests=len(sans),effet=nb,profondeur_avant=max(sans),profondeur_apres=max(avec),sondes_22_corrigees=corr)
def main():
    assert out.resolve()!=src and sha256(src.read_bytes()).hexdigest()=='d8ab44e7cbcfc368df98f6fc3358f6527309a21c17b99a66c3ceed54d9bcab03'
    ouvrir(src);ini=inventaire();bpy.context.preferences.filepaths.save_version=0
    scenes=[s.name for s in bpy.data.scenes if obj in s.objects and not s.library]
    print('Scènes',scenes,flush=True)
    assert any(i.startswith('22 •') for i in scenes) and any(i.startswith('00 •') for i in scenes)
    o=objet()
    col=bpy.data.collections.new('AQ • Joints des deux paliers');col.objects.link(o)
    for sn in scenes:bpy.data.scenes[sn].collection.children.link(col)
    bpy.ops.wm.save_as_mainfile(filepath=str(out),compress=True,relative_remap=True)
    ouvrir(out)
    for sn,data in inventaire().items():
        if sn in scenes:
            assert titre in bpy.data.scenes[sn].objects
            ini[sn][0]+=1
        assert data==ini[sn],(sn,data,ini[sn])
    r=test(scenes);r['scenes']=inventaire()
    (root/'Controle-master.json').write_text(json.dumps(r,indent=1,ensure_ascii=False))
    print('OK',r['master'],r['tests'],r['effet'])
if __name__=='__main__':main()

