"""Raccords déterministes, 24 images/seconde. Segments [début, fin[."""
import os,sys,time,subprocess as sp,concurrent.futures as cf,hashlib
from pathlib import Path
from lumiere import *
def monter(debut,fin):
    nom=os.getenv('LOT','plan')+f'{debut:04d}'
    taille='2560x1072'
    tmp=nom+'-provisoire.mp4'
    dst=Path(nom+'.mp4')
    if dst.is_file() and dst.with_suffix('.sha256').is_file():return
    opts=['ffmpeg','-hide_banner','-loglevel','error','-y','-f','rawvideo','-pix_fmt','bgr48le','-s',taille,'-framerate','24','-i','pipe:0','-an',
          '-vf','scale=in_range=full:out_range=tv:out_color_matrix=bt709:flags=lanczos+accurate_rnd+full_chroma_int,format=yuv420p10le',
          '-c:v','libx265','-preset','medium','-crf','13.5','-tag:v','hvc1','-x265-params','log-level=error:pools=12:frame-threads=4:bframes=4:keyint=48:open-gop=0:repeat-headers=1:aq-mode=3:aq-strength=0.76:deblock=-1,-1',
          '-color_range','tv','-colorspace','bt709','-color_trc','bt709','-color_primaries','bt709','-movflags','+faststart',tmp]
    t=time.monotonic()
    p=sp.Popen(opts,stdin=sp.PIPE)
    if not salle:
        # Les deux raccords se font sur les mêmes poses, dans le même espace BT.709.
        base=sp.Popen(['ffmpeg','-v','error','-ss',str(debut/24),'-i','v19.mp4',
            '-frames:v',str(fin-debut),'-vf','scale=in_color_matrix=bt709:in_range=tv:out_range=full,format=bgr48le',
            '-f','rawvideo','pipe:1'],stdout=sp.PIPE)
    def traite(i):
        image=plan(i)
        return image
    def petite(image,i):
        mini=cv.resize(image,(480,201),interpolation=cv.INTER_AREA)
        a=(mini//257).astype(np.uint8)
        if i%12==0 or i in (876,877,1644,1714,1752,1943,1944,2015,2016,2048,2073,2087,2088):
            cv.imwrite(nom+'-ctrl%04d.jpg'%i,a,[cv.IMWRITE_JPEG_QUALITY,93])
        return a
    with cf.ThreadPoolExecutor(6) as pool,open(nom+'.csv','w') as log:
        print('image,moyenne,ecart_type,pixels_hauts,pixels_bas,delta',file=log)
        files={};avant=None
        for i in range(debut,fin):
            for j in range(i,min(i+10,fin)):
                if j not in files:files[j]=pool.submit(traite,j)
            im=files.pop(i).result()
            if not salle:
                ref=np.frombuffer(base.stdout.read(2560*1072*6),np.uint16).reshape(1072,2560,3)
                alpha=lisse(372,404,i)*(1-lisse(591,623,i))
                if alpha<1: im=cv.addWeighted(im,alpha,ref,1.-alpha,0)
            v=petite(im,i)
            delta=0 if avant is None else cv.absdiff(avant,v).mean()
            print('%d,%.3f,%.3f,%.6f,%.6f,%.4f'%(i,v.mean(),v.std(),(v.min(2)>=250).mean(),(v.max(2)<=5).mean(),delta),file=log,flush=True)
            avant=v
            p.stdin.write(memoryview(im).cast('B'))
            if i%24==0:print('IMAGE',i,int(time.monotonic()-t),flush=True)
    if not salle:assert base.wait()==0
    p.stdin.close();assert p.wait()==0
    n=sp.check_output(['ffprobe','-loglevel','error','-select_streams','v:0','-show_entries','stream=nb_frames','-of','csv=p=0',tmp])
    assert int(n)==fin-debut
    Path(tmp).replace(dst)
    a=hashlib.sha256(dst.read_bytes()).hexdigest()
    dst.with_suffix('.sha256').write_text(f'{a}  {dst.name}\n')
    print('PRET',debut,fin,dst.stat().st_size,a,flush=True)
if __name__=='__main__':
    for t in sys.argv[1:]:
        monter(*map(int,t.split(':')))
