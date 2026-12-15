"""Contrôle de chaque photogramme après compression."""
import json,subprocess as sp
from pathlib import Path
import numpy as np
def verifier(f):
    m=json.loads(sp.check_output(['ffprobe','-loglevel','error','-select_streams','v:0','-show_entries','stream=width,height,duration,r_frame_rate,nb_frames,codec_name,pix_fmt,color_space','-of','json',str(f)]))['streams'][0]
    assert float(m['duration'])==15 and m['nb_frames']=='360' and m['r_frame_rate']=='24/1'
    assert (m['width'],m['height'])==((2560,1072) if m['codec_name']=='hevc' else (1920,804))
    print(f.name, m['width'],'×',m['height'],m['codec_name'],m['pix_fmt'],m['color_space'],'• 360 images • 15 s à 24 i/s')
    b=sp.check_output(['ffmpeg','-v','error','-xerror','-threads','3','-i',str(f),'-vf','scale=480:201:flags=area,format=gray','-f','rawvideo','pipe:1'])
    x=np.frombuffer(b,np.uint8).reshape(-1,201,480).astype(np.int16)
    assert len(x)==360
    moy=x.mean((1,2))
    diff=np.abs(np.diff(x,axis=0)).mean((1,2))
    assert np.all(diff>.01)
    assert sorted(np.argsort(-diff)[:2]+2)==[145,265]
    print('Les deux plus grandes variations correspondent aux coupes à 6 s et 11 s.')
    for a,b in [(0,144),(144,264),(264,360)]:
        y=x[a:b]
        print('  Images %3d – %3d  •  Luma moyenne %.1f/255  •  Moyenne des écarts %.2f  •  Saut maximal de luma %.2f  •  Pixels ≥ 250  %.3f %%'%(a+1,b,y.mean(),diff[a:b-1].mean(),np.max(abs(np.diff(moy[a:b]))),(y>=250).mean()*100))
    return x
if __name__=='__main__':
    a=verifier(Path('Chevaliers-Master-10bits.mp4'))
    b=verifier(Path('Chevaliers-15s.mp4'))
    print('Écart moyen de luminosité entre les deux versions réduites à 480 × 201  %.2f / 255'%abs(a-b).mean())
