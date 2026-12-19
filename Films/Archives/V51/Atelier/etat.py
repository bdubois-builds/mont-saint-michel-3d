"""Sonder la maquette au midi. Conserver la correspondance des faces dans les objets de départ."""
from atlas import *
import json
def sondage(s,nom):
 hist=json.load((D/'v46.json').open())
 zs={}; detail={}
 for j in [3,5,6,7,8,9,10,11,12,13,19,33,34,35,36,45,46,47,48,49,50,1261,3643,3644,3645,3646,3730]:
    a=s.objects[hist[j][0]];m=a.data
    if a.type!='MESH': continue
    M=np.asarray(a.matrix_world,dtype=float)
    v=np.ascontiguousarray(array(m.vertices,'co',3,'f')@M[:3,:3].T+M[:3,3])
    l=str(j)
    zs[l+'v']=v;zs[l+'p']=array(m.polygons,'loop_start')
    zs[l+'f']=array(m.loops,'vertex_index');zs[l+'m']=array(m.polygons,'material_index')
    zs[l+'t']=array(m.loop_triangles,'vertices',3);zs[l+'a']=array(m.loop_triangles,'polygon_index')
    detail[l]=[a.name,[q.name if q else '-' for q in m.materials],[[q.name,q.type] for q in a.modifiers],len(m.polygons),str(a.library),str(a.data.library),len(a.data.users_material)if hasattr(a.data,'users_material')else int(a.data.users)]
 np.savez_compressed('meshes-'+nom+'.npz',**zs)
 Path('details-'+nom+'.json').write_text(json.dumps(detail,ensure_ascii=False,indent=2))
def cadrages():
 w,h,e=2336,1280,20
 return w,h,[vise(180,90,[-8,-13,78],w,h,e),vise(180,4,[-9,-12,79],w,h,e),vise(153,22,[-9,-12,79],w,h,e),vise(204,34,[-9,-12,79],w,h,e),vise(195.5,13,[-9,-12,79],w,h,e)]
def analyse(s,nom):
 import atlas
 sondage(s,nom)
 g=atlas.general
 atlas.general=cadrages
 calcul(s,nom+'-sud')
 atlas.general=g
 calcul(s,nom)
if __name__=='__main__':
 analyse(charger(sys.argv[1]),sys.argv[2])
