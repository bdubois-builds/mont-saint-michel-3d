"""Inventaire des surfaces évaluées à l’est des logis et état initial des supports modifiables."""
from atlas import *
from repere import local
import itertools
def zone(s,nom):
 hist=json.loads((D/'v46.json').read_text())
 ref={n[0]:i for i,n in enumerate(hist)}
 dg=bpy.context.evaluated_depsgraph_get()
 secteurs={};extra=5000;data={}
 for o in s.objects:
    if o.type!='MESH' or o.hide_render or not o.visible_camera:continue
    a=o.evaluated_get(dg)
    M=np.asarray(a.matrix_world)
    v=local(np.array(a.bound_box)@M[:3,:3].T+M[:3,3])
    b=v.min(0);h=v.max(0)
    if (b>np.array([69.,19.,99.])).any() or (h<np.array([22.,-32.,42.])).any():continue
    j=ref.get(o.name)
    if j is None: j=extra;extra+=1
    m=a.data
    if not len(m.vertices):continue
    v=local(array(m.vertices,'co',3,'f')@M[:3,:3].T+M[:3,3])
    t=array(m.loop_triangles,'vertices',3)
    if not len(t):continue
    if j not in (6,17,1262,4504,4506) and not ((v>[22,-32,42])&(v<[69,19,99])).all(1).any():continue
    z=str(j)
    secteurs[z]=[o.name,len(t),v.min(0).round(3).tolist(),v.max(0).round(3).tolist(),[q.name if q else '-' for q in m.materials],[[q.name,q.type]for q in o.modifiers],str(o.library),str(o.data.library),int(o.data.users)]
    if len(v)>600000:continue
    data[z+'v']=v.astype('f');data[z+'t']=t;data[z+'a']=array(m.loop_triangles,'polygon_index');data[z+'m']=array(m.polygons,'material_index')
    if j in (6,17,1262,4504,4506):
        m=o.data
        data[z+'r']=local(array(m.vertices,'co',3,'f')@M[:3,:3].T+M[:3,3]).astype('f')
        data[z+'f']=array(m.loop_triangles,'vertices',3);data[z+'i']=array(m.loop_triangles,'polygon_index')
        data[z+'b']=array(m.polygons,'material_index')
 np.savez_compressed('secteur-'+nom+'.npz',**data)
 Path('secteur-'+nom+'.json').write_text(json.dumps(secteurs,ensure_ascii=False))
 print('Secteur',len(secteurs),len(data))
def proches():
 from repere import T,O,monde
 def cam(az,el,q,E=46):
    c=vise(az,el,q,1640,1160,E)
    c[:,:3]=c[:,:3]@T.T
    c[:,3]-=c[:,:3]@O
    return c
 return 1640,1160,[cam(110,90,[45.,-6.,72.],39),cam(148,20,[48.,-7.,70.],37),cam(85,17,[48.,-7.,71.],36),cam(111.26,0,[49.,-8.,71.],34),cam(113,49,[44.,-5.,76.],35)]
def lire(s,nom):
 import atlas
 zone(s,nom)
 g=atlas.general
 atlas.general=proches
 calcul(s,nom+'-levant',False)
 atlas.general=g
 if nom!="avant" or not (D/"avant-pts.npz").is_file():calcul(s,nom)
if __name__=='__main__':lire(charger(sys.argv[1]),sys.argv[2])
