"""Contrôle des 360 prises après décodage. Aucune écriture dans les fichiers vidéo."""
from pathlib import Path
import csv,subprocess as sp,sys,json
import numpy as np

def graph(f):
    s=json.loads(sp.check_output(['ffprobe','-v','error','-show_streams','-print_format','json',str(f)]))['streams']
    assert len(s)==1
    a=s[0]
    assert float(a['duration'])==15 and a['nb_frames']=='360' and a['avg_frame_rate']==a['r_frame_rate']=='24/1'
    assert a['color_space']==a['color_transfer']==a['color_primaries']=='bt709' and a['color_range']=='tv'
    assert a.get('sample_aspect_ratio','1:1') in ('1:1','N/A')
    w,h,codec,pix=a['width'],a['height'],a['codec_name'],a['pix_fmt']
    assert (w,h,codec,pix)==((2560,1072,'hevc','yuv420p10le') if 'Master' in f.name else (1920,804,'h264','yuv420p'))
    pts=sp.check_output(['ffprobe','-v','error','-show_entries','packet=pts_time,flags','-select_streams','v:0','-of','csv=p=0',str(f)])
    times=sorted((float(p[0]),p[1]) for p in csv.reader(pts.decode().splitlines()))
    assert len(times)==360 and max(abs(t-i/24) for i,(t,key) in enumerate(times))<1.e-5
    assert all(times[i][1].startswith('K') for i in (0,144,240))
    print(f.name,' • ',w,'×',h,codec,pix,'BT.709 • 360 images en 15 secondes à 24 i/s')
    b=sp.check_output(['ffmpeg','-nostdin','-v','error','-xerror','-threads','3','-i',str(f),'-vf','scale=480:201:flags=area,format=gray','-vsync','0','-f','rawvideo','pipe:1'])
    x=np.frombuffer(b,np.uint8).reshape(-1,201,480).astype(np.int16)
    assert x.shape[0]==360
    moy=x.mean((1,2))
    diff=np.abs(np.diff(x,axis=0)).mean((1,2))
    assert np.all(diff>.01)
    assert sorted(np.argsort(-diff)[:2]+2)==[145,241]
    print('Horodatage continu. Aucune répétition consécutive. Coupes à 6 s et 10 s sur des images clés.')
    for a,b in [(0,144),(144,240),(240,360)]:
        y=x[a:b]
        assert y.std((1,2)).min()>10
        print('  %3d – %3d  •  Luma moyenne %.1f/255  •  Saut maximal de luma moyenne %.3f  •  Pixels ≥ 250  %.4f %%  •  Pixels ≤ 4  %.4f %%'%(a+1,b,y.mean(),np.max(abs(np.diff(moy[a:b]))),(y>=250).mean()*100,(y<=4).mean()*100))
    return x

if __name__=='__main__':
    a=graph(Path('Roue-Master-10bits.mp4'))
    if '--master' not in sys.argv:
        b=graph(Path('Roue-15s.mp4'))
        print('Écart moyen entre les versions à 480 × 201  %.3f / 255'%abs(a-b).mean())
