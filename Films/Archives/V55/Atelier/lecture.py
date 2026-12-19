"""Mesure directe de la part visible du matériau photographique par direction."""
from pathlib import Path
import numpy as np,json,sys
from PIL import Image,ImageDraw
from collections import Counter
def examine(nom):
 a=np.load(nom+'.npz')
 ids=a['ids']; dep=a['d'];r=a['r'];obs=json.load(open(nom+'.json'))
 scans=[j*4096+k for j,(n,m,t)in enumerate(obs)for k,z in enumerate(m)if z.startswith('Granite, ardoise et jardins')]
 print([(i//4096,obs[i//4096][0],i%4096)for i in scans])
 tab={};palette=[[196,62,38],[253,121,44],[43,142,126],[193,56,134],[55,90,196]]
 points=[]
 W,H=ids.shape[2],ids.shape[1]
 for j,k in enumerate(ids):
    y,x=np.nonzero(np.isin(k,scans))
    co=np.c_[x,y,dep[j,y,x]];P=(co-r[j,:,3])@np.linalg.inv(r[j,:,:3].T)
    C=k[y,x];points.append(np.column_stack([P,C,j+0*x]).astype('f'))
    counts=Counter(C//4096);tab[str(j)]={obs[i][0]:counts[i] for i in set(t//4096 for t in scans)}
    print(j,len(y),list(tab[str(j)].values()))
    z=dep[j];gy,gx=np.gradient(z);g=np.clip(160+.55*z+35*np.tanh(gx*4)+35*np.tanh(gy*4),75,245).astype('B')
    rgb=np.repeat(g[:,:,None],3,axis=2)
    for c,o in enumerate(sorted(set(t//4096 for t in scans))):
        q=(C//4096==o);rgb[y[q],x[q]]=palette[c]
    if j==0:Image.fromarray(rgb).save(nom+'-plan.jpg',quality=96)
    Image.fromarray(rgb).resize((610,round(H*610/W))).save(nom+str(j)+'.jpg',quality=93)
 pts=np.vstack(points);np.savez_compressed(nom+'-pts.npz',p=pts)
 Path('Mesures/'+nom+'.json').write_text(json.dumps(tab,indent=2,ensure_ascii=False))
 for v in sorted(set(t//4096 for t in scans)):
    a=pts[pts[:,3]//4096==v,:3];print(obs[v][0],len(a))
    if len(a):
        print('foyers',Counter(map(tuple,(a[:,:2]//10).astype(int).tolist())).most_common(10))
        print('alt',Counter((a[:,2]//5).astype(int).tolist()).most_common(12))
if __name__=='__main__':examine(sys.argv[1])
