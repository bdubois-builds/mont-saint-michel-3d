"""Raccord aux images de référence fermées de la V19. Le master reste en HEVC 10 bits."""
import subprocess as sp
import json, hashlib, sys
from pathlib import Path

source='v19.mp4'
ouest='ouest0372.mp4'
salle='hotes0000.mp4'
def identite(f):
    with open(f,'rb') as file:
        return hashlib.file_digest(file,'sha256').hexdigest()
def ff(*args):
    sp.run(['ffmpeg','-hide_banner','-nostdin','-loglevel','error','-xerror','-y',*args],check=True)
def verifier(f,n,hd=False):
    p=json.loads(sp.check_output(['ffprobe','-loglevel','error','-of','json','-show_streams',f]))['streams']
    assert len(p)==1,f
    s=p[0]
    assert [s[k] for k in ('width','height','pix_fmt','codec_name')]==([1920,804,'yuv420p','h264'] if hd else [2560,1072,'yuv420p10le','hevc']),s
    assert s['color_space']=='bt709' and s['avg_frame_rate']=='24/1' and int(s['nb_frames'])==n and abs(float(s['duration'])-n/24)<.00001,(f,s)
    print(f,n,Path(f).stat().st_size,flush=True)
def bloc(f,a,b):
    ff('-ss',str(a/24),'-i',source,'-map','0:v','-frames:v',str(b-a),'-an','-c:v','copy','-tag:v','hvc1',f)
    verifier(f,b-a)
def meta(label):
    return ['-movflags','+faststart','-metadata','title=Mont-Saint-Michel | Entre la pierre et la lumière | '+label,
        '-metadata','artist=Projet Mont-Saint-Michel 3D, bdubois-builds',
        '-metadata','comment=Maquette remaniée. Drones-Center / CMN, CC BY 4.0. IGN, Licence Ouverte. © contributeurs OpenStreetMap, ODbL. Poly Haven. Crédits et sources dans le dossier de montage.',
        '-metadata','copyright=CC BY 4.0 dans la limite des droits détenus.']
def liste(n,fichiers):
    Path(n).write_text(''.join("file '"+p+"'\n" for p in fichiers))
    return ['-f','concat','-safe','1','-i',n,'-map','0:v:0','-an']
def monter():
    assert identite(source)=='65869ccf5578b30faf5439022c89a8c89113fa3a34550050f5dca3ce23ba9f1e'
    assert identite(ouest)==Path(ouest).with_suffix('.sha256').read_text().split()[0]
    verifier(ouest,252)
    bloc('debut.mp4',0,372)
    bloc('corps.mp4',624,2016)
    bloc('fin.mp4',2016,2160)
    parties=['debut.mp4',ouest,'corps.mp4']
    ff(*liste('ordre.txt',parties+['fin.mp4']),'-c:v','copy','-tag:v','hvc1',*meta('V20'),'V20.mp4')
    verifier('V20.mp4',2160)
    if '--court' in sys.argv:return
    assert identite(salle)==Path(salle).with_suffix('.sha256').read_text().split()[0]
    verifier(salle,360)
    ff('-i',salle,'-map','0:v','-an','-c:v','copy','-tag:v','hvc1',*meta('Salle des Hôtes'),'Salle.mp4')
    verifier('Salle.mp4',360)
    choix=liste('long.txt',parties+[salle,'fin.mp4'])
    if '--master-long' in sys.argv:
        ff(*choix,'-c:v','copy','-tag:v','hvc1',*meta('V20 · Contemplation'),'Contemplation-Master.mp4')
        verifier('Contemplation-Master.mp4',2520)
    ff(*choix,'-vf','scale=1920:804:flags=lanczos+accurate_rnd,setsar=1,format=yuv420p','-c:v','libx264',
       '-preset','fast','-crf','16','-maxrate','6600k','-bufsize','9200k','-g','48','-threads','12',
       '-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709','-color_range','tv',
       *meta('V20 · Contemplation'),'Contemplation.mp4')
    verifier('Contemplation.mp4',2520,True)
if __name__=='__main__':monter()
