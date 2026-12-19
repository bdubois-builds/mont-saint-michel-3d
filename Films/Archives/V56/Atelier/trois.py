"""Assembler et relire les trois survols du chantier. Ordre chronologique, chaque segment dure six secondes."""
import hashlib,json,subprocess as sp,sys,urllib.request,os
from pathlib import Path as P
sources=[(54,'8be694955b647f32ed0e8cf576ff8515ec431cfa','739accce60850bac06bfdec98bef43e52cec1c852a41ac2001b6933934852413'),
         (55,'6d0ded07a7cfcff8167b89546a042dc0ade912ee','a12d062a0572c82d9f7a0d66b48ae0a32f8805b22495412d8e6e2d0a02540307')]
def somme(p):
    return hashlib.sha256(p.read_bytes()).hexdigest()
def probe(p):
    s=json.loads(sp.check_output(['ffprobe','-v','error','-select_streams','v:0','-show_streams','-of','json',str(p)]))['streams'][0]
    return {k:s[k] for k in ['width','height','duration','nb_frames','avg_frame_rate','color_space','pix_fmt']}
def recuperer():
    for v,h,c in sources:
        nom=f'Drone-V{v}.mp4'
        p=P(nom)
        if not p.exists():
            url='https://raw.githubusercontent.com/bdubois-builds/mont-saint-michel-3d/'+h+f'/Films/Archives/V{v}/'+nom
            with urllib.request.urlopen(url,timeout=80)as f:
                a=f.read()
            assert hashlib.sha256(a).hexdigest()==c
            with p.open('xb')as f:f.write(a)
        assert somme(p)==c
        print(nom,probe(p))
if __name__=='__main__':
    recuperer()
    if '--preparer' in sys.argv:sys.exit()
    sources=[P('Drone-V%d.mp4'%i)for i in (54,55,56)]
    args=[];tab={}
    for i,p in enumerate(sources):
        x=probe(p)
        assert x['nb_frames']=='144' and x['avg_frame_rate']=='24/1' and x['width']*9==x['height']*16
        tab[p.name]=dict(sha256=somme(p),debut_s=i*6,**x)
        args+=['-i',str(p)]
    cible=P('Trois-survols.mp4')
    filt=''.join(f'[{i}:v]scale=960:540:flags=lanczos,setsar=1,format=yuv420p,setpts=PTS-STARTPTS[v{i}];'for i in range(3))+'[v0][v1][v2]concat=n=3:v=1:a=0,settb=1/24,setpts=N[out]'
    sp.run(['ffmpeg','-hide_banner','-loglevel','error','-nostdin','-n',*args,'-filter_complex_threads','2','-filter_complex',filt,'-map','[out]','-r','24','-fps_mode','cfr','-video_track_timescale','24000','-an','-c:v','libx264','-preset','medium','-threads','4','-crf','15','-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709','-color_range','tv','-force_key_frames','3,6,9,12,15','-movflags','+faststart','-metadata','title=Mont-Saint-Michel • Terrasse occidentale, infirmeries et logis du levant',str(cible)],check=True)
    x=probe(cible);print(x)
    assert x['nb_frames']=='432' and x['avg_frame_rate']=='24/1' and float(x['duration'])==18
    data=sp.check_output(['ffmpeg','-nostdin','-v','error','-xerror','-i',str(cible),'-f','framemd5','-']).decode()
    decoded=[l.rsplit(',',1)[-1].strip() for l in data.splitlines() if l and l[0]!='#']
    assert len(decoded)==len(set(decoded))==432
    tab[cible.name]=dict(sha256=somme(cible),**x)
    P('Mesures/trois-survols.json').write_text(json.dumps(tab,indent=2,ensure_ascii=False))

