"""Coupe orthographique en fausses couleurs des trois travées droites au nord du chœur."""
from pathlib import Path
import sys,struct,zlib,json
import bpy
from mathutils.bvhtree import BVHTree
import numpy as np
sys.path.insert(0,str(Path(__file__).resolve().parent))
from baies import coords

def png(dest,mat):
    # Écrire directement la grille des rayons en RVB sans interpolation.
    def bloc(tag,data):
        return struct.pack('>I',len(data))+tag+data+struct.pack('>I',zlib.crc32(tag+data))
    h,w,_=mat.shape
    a=struct.pack('>IIBBBBB',w,h,8,2,0,0,0)
    couleur=b''.join(b'\0'+ligne.tobytes() for ligne in mat)
    dest.write_bytes(b'\x89PNG\r\n\x1a\n'+bloc(b'IHDR',a)+bloc(b'IDAT',zlib.compress(couleur,9))+bloc(b'IEND',b''))

def projeter(src,dest):
    selection=('Élévation 00','Élévation 01','Élévation 02','Pile 00 •','Pile 01 •','Pile 02 •','Pile 03 •')
    with bpy.data.libraries.load(str(src)) as (s,d):
        d.objects=[n for n in s.objects if n.startswith(selection)]
    for o in d.objects:
        while o:
            if o.name not in bpy.context.scene.objects:
                bpy.context.scene.collection.objects.link(o)
            o=o.parent
    bpy.context.view_layer.update()
    sommets,faces,indices,verre=[],[],[],[]
    for o in d.objects:
        k=len(sommets)
        sommets.extend(coords(o).tolist())
        faces.extend([[v+k for v in f.vertices] for f in o.data.polygons])
        indices.extend([f.material_index for f in o.data.polygons])
        verre.extend([o.material_slots[f.material_index].name.startswith('Verre') for f in o.data.polygons])
    t=BVHTree.FromPolygons(sommets,faces)
    couleur=np.array([[215,210,199],[210,201,183],[186,167,138],[120,105,79],[195,171,142],
                      [170,111,71],[181,124,92],[100,82,56],[70,68,62],[175,220,250]])
    us=np.arange(-.10,10.05,.011)
    zs=np.arange(15.7,5.,-.011)
    out=np.zeros((len(zs),len(us),3),np.uint8)
    revers=0
    for j,z in enumerate(zs):
        for i,x in enumerate(us):
            p,n,f,dist=t.ray_cast((x,3,z),(0,1,0),4.)
            if p is None:continue
            if verre[f]:
                out[j,i]=(50,150,222)
            elif n.y>0:
                out[j,i]=(221,62,40)
                revers+=1
            else:
                out[j,i]=couleur[indices[f]]*(.33+.64*abs(n.y))*(1.-.26*dist/4)
    png(dest,out)
    bilan=dict(rayons=len(us)*len(zs),revers=revers,objets=[o.name for o in d.objects])
    dest.with_suffix('.json').write_text(json.dumps(bilan,ensure_ascii=False,indent=2)+'\n')
    print(bilan)

if __name__=='__main__':
    projeter(*(Path(v).resolve() for v in sys.argv[sys.argv.index('--')+1:]))
