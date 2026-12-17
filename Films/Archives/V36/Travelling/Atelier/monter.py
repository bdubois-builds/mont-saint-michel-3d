"""Monter les quatre sorties validées, sans réencoder les plans, puis relire tout le film."""
from pathlib import Path
import tempfile,hashlib,subprocess,json,sys,shutil
from PIL import Image
d=Path(__file__).resolve().parents[1]
prises=Path(sys.argv[1]).resolve()
dest=Path(sys.argv[2]).resolve()
def empreinte(p):
    with p.open('rb')as f:return hashlib.file_digest(f,'sha256').hexdigest()
def controle(p):
    info=json.loads(subprocess.check_output(['ffprobe','-v','error','-count_frames','-show_streams','-show_format','-of','json',p]))
    assert len(info['streams'])==1
    s=info['streams'][0]
    assert s['codec_name']=='h264' and s['width']==1536 and s['height']==864
    assert s['avg_frame_rate']=='24/1' and s['r_frame_rate']=='24/1' and int(s['nb_read_frames'])==240
    assert abs(float(info['format']['duration'])-10.)<.0001
    assert s['pix_fmt']=='yuv420p' and s['color_space']=='bt709'
    subprocess.run(['ffmpeg','-v','error','-xerror','-i',p,'-map','0:v','-f','null','-'],check=True)
    return dict(sha256=empreinte(p),duree=10,images=240,codec=s['codec_name'],couleur=s['color_space'],dimensions=[s['width'],s['height']],fps=24)
flux=[]
for m in sorted((d/'Mesures').glob('*.txt')):
    for l in m.read_text().splitlines():
        h,n,name=l.split()
        f=Path(name)
        assert f.name==name
        if f.suffix=='.mp4':
            p=prises/f
            flux.append(p)
        elif f.suffix=='.jpg':p=d/'Images'/f
        elif f.suffix=='.blend':p=d/'Scenes'/f
        else:p=d/'Mesures'/f
        assert p.stat().st_size==int(n) and empreinte(p)==h,p
        if p.suffix=='.jpg':
            with Image.open(p)as im:
                assert im.size==(1536,864)
                im.verify()
assert [p.name for p in flux]==[f'Plan-{n:02d}.mp4' for n in range(1,5)]
dest.mkdir(exist_ok=True,parents=True)
movie=dest/'Chevet-V36.mp4'
with tempfile.TemporaryDirectory(dir=dest)as tmp:
    seq=Path(tmp)/'montage.txt'
    for p in flux:
        # Noms relatifs et liens locaux pour le démultiplexeur concat.
        try:(Path(tmp)/p.name).hardlink_to(p)
        except OSError:shutil.copy2(p,Path(tmp)/p.name)
    seq.write_text(''.join("file "+p.name+"\n" for p in flux))
    essai=Path(tmp)/movie.name
    subprocess.run(['ffmpeg','-v','error','-xerror','-f','concat','-safe','1','-i',seq,'-map','0:v:0','-c','copy','-movflags','+faststart',essai],check=True)
    bilan=controle(essai)
    if movie.exists():assert empreinte(movie)==bilan['sha256']
    else:essai.replace(movie)
(d/'Mesures'/'film.json').write_text(json.dumps(bilan,indent=1)+'\n')
print(bilan)
