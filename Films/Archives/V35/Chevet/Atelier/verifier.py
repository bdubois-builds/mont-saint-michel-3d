"""Contrôles de la scène de tournage avant et après écriture."""
from commun import *
import hashlib,gc
from ameliorer import CLE,EAU
def verifier(nom):
    s=ouvrir(nom)
    def sha(b):return hashlib.sha256(b).hexdigest()
    def h(o):
        a=np.empty((len(o.data.vertices),3),'f')
        o.data.vertices.foreach_get('co',a.ravel())
        return sha(a.tobytes())
    def empreinte_cam():
        c=s.camera
        return [c.name,[round(u,6) for r in c.matrix_world for u in r],round(c.data.lens,5)]
    def camvol():
        keys=[]
        for frame in (1,115,398,701,993,1271,1660,2077,2304):
            s.frame_set(frame)
            keys.append(empreinte_cam())
        return sha(json.dumps(keys).encode())
    j={'debut':s.frame_start,'fin':s.frame_end,'image':s.frame_current,'camera':s.camera.name,
       'reperes':[[m.frame,m.camera.name if m.camera else ''] for m in s.timeline_markers],
       'bibliotheques':[(l.filepath,l.is_missing) for l in bpy.data.libraries],
       'images':len(bpy.data.images),'plans':camvol()}
    s.frame_set(398)
    j['monde']=s.world.name
    j['exposition']=s.view_settings.exposure
    j['absentes']=[i.name for i in bpy.data.images if i.source=='FILE' and not i.packed_file and not Path(bpy.path.abspath(i.filepath,library=i.library)).is_file()]
    assert not j['absentes'] and not any(x[1] for x in j['bibliotheques'])
    j['soleils']={o.name:[list(o.rotation_euler),o.data.energy] for o in s.objects if o.type=='LIGHT' and o.data.type=='SUN'}
    j['pinacles']={o.name:[float(coins(o)[:,2].max()),list(o['Axe (m)'])] for o in s.objects if o.name.startswith('Pinacle • ')}
    j['hors_zone']={o.name:h(o) for o in s.objects if o.type=='MESH' and (o.name in ('Abbatiale','Logis abbatiaux • front méridional') or o.name.startswith(('Élévation ','Travée ')))}
    print(nom,len(s.objects),j['bibliotheques'],len(j['pinacles']),j['plans'],flush=True)
    if CLE in s:
        assert len(bpy.data.collections[CLE].objects)==8
        assert json.loads(s[CLE])==json.loads((D/'Mesures/tailles.json').read_text())
        for o in bpy.data.collections[CLE].objects:
            assert o.visible_get() and not o.hide_render
            assert o.data.uv_layers.active
            assert not o.data.validate()
        assert all(l.is_valid for l in bpy.data.materials[EAU].node_tree.links)
    return j
a=verifier(sys.argv[1])
gc.collect()
b=verifier(sys.argv[2])
assert a==b, [k for k in a if a[k]!=b[k]]
ecrire(D/'Mesures/invariants.json',a)
print('Mêmes paramètres et mêmes ancrages sur les deux scènes',flush=True)
