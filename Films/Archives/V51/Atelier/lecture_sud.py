"""Contrôle des cinq directions méridionales. Un même ouvrage peut être vu plusieurs fois."""
import json,sys,numpy as np
from PIL import Image
from repere import *
def lire(n):
 t=np.load(n+'-sud.npz')
 ids=t['ids'];dep=t['d'];r=t['r'];obs=json.load(open(n+'-sud.json'))
 scans=[j*4096+k for j,(nom,m,f)in enumerate(obs)for k,z in enumerate(m)if z.startswith('Granite, ardoise et jardins')]
 data={};pts=[]
 palette={'Abbatiale':[181,70,28],'Tribunes et bâtiments monastiques':[0,117,123],'Châtelet et logis':[238,171,52],'Merveille':[126,87,148],'Flèche et clocher':[96,126,41]}
 for j,k in enumerate(ids):
    y,x=np.where(np.isin(k,scans))
    co=np.c_[x,y,dep[j,y,x]];P=(co-r[j,:,3])@np.linalg.inv(r[j,:,:3].T)
    C=k[y,x];pts.append(np.column_stack([P,C,j+0*x]).astype('f'))
    z=dep[j];gy,gx=np.gradient(z)
    g=np.clip(187+20*np.tanh(gx*10)+31*np.tanh(gy*11)+28*np.tanh((z-np.median(z))/48.),72,248).astype('B')
    rgb=np.repeat(g[:,:,None],3,axis=2);rgb[k==0]=[248,247,240]
    data[j]={}
    for o in sorted(set(t//4096 for t in scans)):
        q=(C//4096==o);couleur=palette[obs[o][0]]
        rgb[y[q],x[q]]=np.minimum(255,np.array(couleur)[None,:]*g[y[q],x[q],None]/198.)
        data[j][obs[o][0]]=int(q.sum())
    print(j,list(data[j].values()))
    Image.fromarray(rgb).save(n+'-sud'+str(j)+'.jpg',quality=94)
 np.savez_compressed(n+'-midi.npz',p=np.vstack(pts))
 Path('Mesures/sud-'+n+'.json').write_text(json.dumps(data,ensure_ascii=False,indent=2))
if __name__=='__main__':lire(sys.argv[1])
