"""Films de contrôle. Exécuter après maillage.py, avec un ou plusieurs identifiants facultatifs."""
import hashlib,json,sys,subprocess,time
from pathlib import Path as P
from PIL import Image
import imageio_ffmpeg
import moteur

W,H=1280,720
def sha(p):
    with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def produire(plan,fps):
    ident=plan['id']
    mp4=P('Films',ident+'.mp4')
    note=mp4.with_suffix('.json')
    if note.is_file() and mp4.is_file():
        assert sha(mp4)==moteur.lire(note)['sha256']
        return
    delai=time.time()
    print('PRISE',ident,plan['images'],flush=True)
    args=[imageio_ffmpeg.get_ffmpeg_exe(),'-hide_banner','-loglevel','error','-y',
          '-f','rawvideo','-pixel_format','rgb24','-s:v',f'{W}x{H}','-r',str(fps),'-i','pipe:0',
          '-an','-vf','scale=1024:576:flags=lanczos:out_color_matrix=bt709,format=yuv420p',
          '-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709',
          '-c:v','libx264','-preset','veryfast','-threads','6','-crf','17',
          '-maxrate','1430k','-bufsize','2340k','-g',str(fps*2),'-movflags','+faststart',str(mp4)]
    poster=Image.new("RGB",(320*3,180*3))
    indices={int((i+.5)/9*plan['images']):i for i in range(9)}
    with subprocess.Popen(args,stdin=subprocess.PIPE) as ff:
        for k,pose in enumerate(plan['poses']):
            image=moteur.photo(pose,W,H)
            ff.stdin.write(memoryview(image))
            if k in indices:
                i=indices[k]
                poster.paste(Image.fromarray(image).resize((320,180)),(i%3*320,i//3*180))
        ff.stdin.close()
        if ff.wait():raise ValueError('Échec encodage '+ident)
    poster.save('Essais/'+ident+'.jpg',quality=85)
    d=dict(id=ident,images=plan['images'],fps=fps,duree_s=plan['images']/fps,
           octets=mp4.stat().st_size,sha256=sha(mp4),format='H.264, 1024 × 576, BT.709',
           rendu=[W,H],cameras=sha(P('Controle/cameras.json')),moteur=sha(P(__file__).with_name('moteur.py')))
    note.write_text(json.dumps(d,ensure_ascii=False,indent=1)+'\n')
    print('FIN',ident,d['octets'],round(time.time()-delai,2),flush=True)
if __name__=='__main__':
    P('Films').mkdir(exist_ok=True)
    P('Essais').mkdir(exist_ok=True)
    liste=moteur.lire('Controle/cameras.json')
    moteur.monter()
    for q in liste['plans']:
        if len(sys.argv)==1 or q['id'] in sys.argv[1:]:
            produire(q,liste['fps'])
    print('TERMINÉ',flush=True)
