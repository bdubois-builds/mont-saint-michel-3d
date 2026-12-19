"""Silhouettes schématiques des volumes hauts pour le fond de l'atlas."""
import sys
from pathlib import Path
import json
import numpy as np
from scipy.ndimage import binary_closing, binary_opening, gaussian_filter
from PIL import Image, ImageDraw
sys.path.insert(0, str(Path(__file__).parent.resolve()))
from relief import contours

def haut(nom):
    n=nom.lower()
    if nom.startswith(('V59','Couverture · ','V60','V61','V62')):return False
    if any(k in n for k in ('jardin','frondais','arbre','couvertine','traverse','masque','feuil','massif','végét','pelouse')):return False
    if nom in ('Merveille','Abbatiale','Tribunes et bâtiments monastiques','Flèche et clocher'):return True
    return any(k in n for k in ('toit','ardois','couverture','pureau','comble','réfectoire • versant','cloître • galerie'))

def toitures(s):
    ppu=5
    w,h=1001,901
    src=[]
    tranches=[(z,Image.new('L',(w,h))) for z in (49,82,90,104)]
    for ob in s.objects:
        if ob.type!='MESH' or ob.hide_render or not haut(ob.name):continue
        me=ob.data
        if not len(me.polygons):continue
        v=np.empty(len(me.vertices)*3,np.float32)
        me.vertices.foreach_get('co',v)
        m=np.array(ob.matrix_world)
        xyz=v.reshape(-1,3)@m[:3,:3].T+m[:3,3]
        if xyz[:,2].max()<49:continue
        src.append(ob.name)
        t=np.empty(len(me.loop_triangles)*3,np.int32)
        me.loop_triangles.foreach_get('vertices',t)
        t=t.reshape(-1,3)
        # Projection orthographique des triangles. Les faces verticales n'occupent pas de surface.
        u=xyz[t[:,1],:2]-xyz[t[:,0],:2]
        v=xyz[t[:,2],:2]-xyz[t[:,0],:2]
        aire=np.abs(u[:,0]*v[:,1]-u[:,1]*v[:,0])
        t=t[aire>.001]
        pixels=np.rint((xyz[:,:2]+[110,85])*ppu).astype(np.int32)
        alt=xyz[t,2].mean(1)
        for z,im in tranches:
            dessiner=ImageDraw.Draw(im)
            for face in pixels[t[alt>=z]].reshape(-1,6).tolist():
                dessiner.polygon(face,fill=1)
    r={}
    a=np.arange(w*h).reshape((h,w))[:-1,:-1].ravel()[:,None]
    tri=np.vstack((a+[0,1,w+1],a+[0,w,w+1]))
    j,i=np.indices((h,w))
    xyz=np.c_[i.ravel()/ppu-110,j.ravel()/ppu-85,np.zeros(w*h)]
    for z,im in tranches:
        d=binary_closing(np.asarray(im),iterations=2)
        d=binary_opening(d)
        xyz[:,2]=gaussian_filter(d.astype(float),.76).ravel()
        r[z]=[v for v in contours(xyz,tri,.50) if v[0]==v[-1] and len(v)>=5]
    info={'source':src,'hauteurs':r,'lecture':'Projection des principaux volumes hauts, indicative, à 20 cm par pixel. Seuils sur le centre de chaque triangle.'}
    f=Path('Controle/toitures.json')
    f.parent.mkdir(exist_ok=True)
    f.write_text(json.dumps(info,ensure_ascii=False,separators=(',',':')),encoding='utf-8')
    print('Toitures',len(src),[(k,len(v))for k,v in r.items()],f.stat().st_size,flush=True)
    return info

if __name__=='__main__':
    import bpy
    bpy.ops.wm.open_mainfile(filepath=str(Path(sys.argv[1]).resolve()),use_scripts=False,load_ui=False)
    toitures(bpy.context.scene)
