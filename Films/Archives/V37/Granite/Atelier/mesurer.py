"""Dissocier l'éclairage du pigment sur des zones visibles d'E03 avec les passes flottantes de Cycles."""
import os,sys,json,hashlib
from pathlib import Path
import numpy as np,OpenEXR
from PIL import Image
def exr(path):
    return OpenEXR.File(str(path),separate_channels=True).channels()
def col(x,k):return x['ViewLayer.'+k].pixels
def rgb(x,k,channels='RGB'):return np.stack([col(x,k+'.'+c)for c in channels],axis=-1)
def ecran(a):
    a=a.clip(0,1)
    return np.rint(255*np.where(a<.0031308,12.92*a,1.055*a**(1/2.4)-.055)).astype('uint8')
def sig(x):return x@np.float32([.2126,.7152,.0722])
def calc(phase):
    d=Path(phase)
    out=Path('lecture');out.mkdir(exist_ok=True)
    cfg=json.loads((d/'camera.json').read_text())
    k=exr(d/'Mont.exr')
    idx=col(k,'IndexOB.X');z=col(k,'Position.Z')
    x=col(k,'Position.X');y=col(k,'Position.Y')
    p=idx==371
    socle=idx==372
    a=rgb(k,'DiffCol')
    A=ecran(a)
    L=rgb(k,'Combined')
    direct=rgb(k,'DiffDir')
    ind=rgb(k,'DiffInd')
    n=rgb(k,'Normal','XYZ')
    del k
    k2=exr(d/'Ciel.exr')
    commun=(col(k2,'IndexOB.X')==idx)
    print('Pixels stables E03',int(((p|socle)&commun).sum()),int((p|socle).sum()))
    p&=commun;socle&=commun
    C=rgb(k2,'Combined')
    del k2
    h,w=z.shape
    for nom in ['Mont','Ciel']:
        with Image.open(d/(nom+'.png'))as im:im.convert("RGB").save(out/(phase+'-'+nom+'.jpg'),quality=95,subsampling=0)
    Image.fromarray(A).save(out/(phase+'-Pierre.jpg'),quality=95,subsampling=0)
    im=np.array(Image.open(d/'Mont.png').convert('RGB'))
    ciel=np.array(Image.open(d/'Ciel.png').convert('RGB'))
    result={'camera':cfg,'zones':{}}
    # Écarter arêtes, contre-faces et arrière-plan sans trier les couleurs.
    pos=np.asarray(cfg['position'],dtype='f')
    vis=pos-np.stack([x,y,z],axis=-1)
    vis/=np.maximum(np.linalg.norm(vis,axis=-1,keepdims=True),1e-6)
    face=(n*vis).sum(axis=-1)
    centre=abs(np.arange(w)[None,:]/w-.5)
    for nom,mask,lo,hi,cone,lim in [
        ('Fleuron',p,111.94,112.82,.5,.08),
        ('Pointe',p,107.15,111.85,.72,.062),
        ('Couronne',p,102.61,106.95,.66,.12),
        ('Fut',p,102.6,104.35,.78,.044),
        ('Appui',socle,100.43,102.00,.78,.044),
        ('Soubassement',socle,95.,100.4,.72,.091),
        ('Support',socle,91.5,102.15,.64,.135)]:
        sel=mask&(z>lo)&(z<hi)&(face>cone)&(centre<lim)
        print(nom,int(sel.sum()),flush=True)
        if not sel.any():continue
        def med(t):return np.median(t[sel],axis=0).round(4).tolist()
        def ln(t):return round(float(np.median(sig(t[sel]))),6)
        result['zones'][nom]=dict(altitudes=[lo,hi],orientation=cone,largeur=lim,n=int(sel.sum()),centre=np.rint(np.median(np.argwhere(sel),axis=0)[::-1]).astype(int).tolist(),diffus=med(A),mont=med(im),ciel=med(ciel),Y=ln(L),Ysans=ln(C),Ydiff=ln(a),direct=ln(direct),indirect=ln(ind),signal=ln(im),signalCiel=ln(ciel),contraste=round(float(np.percentile(sig(A[sel]),80)-np.percentile(sig(A[sel]),20)),3))
        q=result['zones'][nom]
        print(q['diffus'],q['mont'],q['ciel'],q['Y'],q['Ysans'],q['Ydiff'],flush=True)
    (out/(phase+'.json')).write_text(json.dumps(result,indent=1,ensure_ascii=False))
if __name__=='__main__':calc(sys.argv[1])

