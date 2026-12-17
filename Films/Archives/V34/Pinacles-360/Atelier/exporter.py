"""Créer les deux séries d'inspection depuis les sorties de Cycles. Aucun réglage individuel d'exposition."""
import hashlib,json,time,sys,os,math
import numpy as np
from pathlib import Path
from PIL import Image,ImageCms
import OpenEXR
src=Path('out')
dst=Path('export')
for nom in ['Photos','Diffus','Mesures','Atelier']:(dst/nom).mkdir(exist_ok=True,parents=True)
def sha(p):
    with p.open('rb')as f:return hashlib.file_digest(f,'sha256').hexdigest()
def proj(p,w,h):
    propretes={'UsePanoramaViewer':'True','ProjectionType':'equirectangular','CroppedAreaLeftPixels':0,'CroppedAreaTopPixels':0,'CroppedAreaImageWidthPixels':w,'CroppedAreaImageHeightPixels':h,'FullPanoWidthPixels':w,'FullPanoHeightPixels':h,'PosePitchDegrees':0,'PoseRollDegrees':0,'InitialViewPitchDegrees':p['pitch'],'InitialViewRollDegrees':0,'InitialHorizontalFOVDegrees':p['fov'],'StitchingSoftware':'Blender 4.5 Cycles'}
    attr=' '.join(f'GPano:{k}="{v}"' for k,v in propretes.items())
    return ('<x:xmpmeta xmlns:x="adobe:ns:meta/"><rdf:RDF xmlns:rdf="http://www.w3.org/1999/02/22-rdf-syntax-ns#"><rdf:Description rdf:about="" xmlns:GPano="http://ns.google.com/photos/1.0/panorama/" '+attr+'/></rdf:RDF></x:xmpmeta>').encode()
def jpeg(im,q,path,p):
    im.save(dst/path,quality=q,subsampling=0,optimize=True,progressive=True,xmp=proj(p,*im.size),icc_profile=ImageCms.ImageCmsProfile(ImageCms.createProfile("sRGB")).tobytes())
def faire(p):
    nom=p['id']
    d=src/'photos'
    meta=json.loads((d/(nom+'.json')).read_text())
    png=d/(nom+'.png')
    al=d/(nom+'-0398.exr')
    assert sha(png)==meta['png'] and sha(al)==meta['exr']
    with Image.open(png) as im:
        assert im.width==im.height*2
        jpeg(im.convert('RGB'),96,'Photos/'+nom+'.jpg',p)
    rgb=OpenEXR.File(str(al)).channels()['RGB'].pixels
    assert rgb.shape==(meta['hauteur'],meta['largeur'],3)
    h,w,_=rgb.shape
    res=np.zeros((h//2,w//2,3),'uint8')
    for i in range(0,h,128):
        a=rgb[i:i+128].astype('float32')
        assert np.isfinite(a).all()
        a=np.clip(a.reshape(-1,2,w//2,2,3).mean(axis=(1,3)),0.,1.)
        res[i//2:i//2+len(a)]=np.rint(255*np.where(a<=0.0031308,a*12.92,1.055*a**(1/2.4)-.055)).astype('uint8')
    jpeg(Image.fromarray(res),93,'Diffus/'+nom+'.jpg',p)
    meta['vue']=p
    m=dst/'Mesures'/(nom+'.json')
    m.write_text(json.dumps(meta,ensure_ascii=False,indent=2)+'\n')
    marque(nom,[Path('Photos')/(nom+'.jpg'),Path('Diffus')/(nom+'.jpg'),m.relative_to(dst)])
def marque(nom,fichiers):
    with (dst/(nom+'.liste')).open('w') as f:
        for path in fichiers:print(sha(dst/path),(dst/path).stat().st_size,path,file=f,flush=True)
    print(nom,'prêt',flush=True)
params=json.loads((src/'reglages.json').read_text())
(dst/'Mesures/reglages.json').write_bytes((src/'reglages.json').read_bytes())
(dst/'Atelier/Cameras.blend').write_bytes((src/'Cameras.blend').read_bytes())
marque('00',['Atelier/Cameras.blend','Mesures/reglages.json'])
def traiter():
    for p in params['postes']:
        if (dst/(p['id']+'.liste')).exists():continue
        if (src/'photos'/(p['id']+'.json')).is_file():faire(p)
for essai in range(1200 if '--attendre' in sys.argv else 1):
    traiter()
    if len(list(dst.glob('*.liste')))==len(params['postes'])+1 or '--attendre' not in sys.argv:break
    time.sleep(3)
