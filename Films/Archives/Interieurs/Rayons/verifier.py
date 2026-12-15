"""Contrôle du remontage à pleine définition. Les empreintes portent sur les pixels décodés."""
import hashlib, subprocess as sp, json, sys
from pathlib import Path
from projection import verif,informations
def identite(p):
    with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def images(p):
    sim=sp.check_output(['ffmpeg','-v','error','-nostdin','-xerror','-threads','4','-i',str(p),'-map','0:v','-an','-threads','1','-f','framemd5','-']).decode()
    lignes=[l.split(',') for l in sim.splitlines() if l and not l.startswith('#')]
    assert all(int(m[2])==i for i,m in enumerate(lignes))
    return [l[-1].strip() for l in lignes]
def controle(rep):
    rep=Path(rep)
    essai=rep/'Mont-Saint-Michel-V20-Contemplation.mp4'
    dst=Path('Controles')
    dst.mkdir(exist_ok=True)
    f=dst/'ancien.json'
    if not f.exists():
        f.write_text(json.dumps({'sha':identite(essai),'images':images(essai)}))
    memo=json.loads(f.read_text())
    assert memo['sha']==identite(essai)
    avant=memo['images']
    if '--base' in sys.argv:return
    bilan={}
    for nom,n in [('Refectoire',360),('Crypte',240),('Decouverte',600),('Contemplation',3120)]:
        p=rep/('Mont-Saint-Michel-V21-'+nom+'.mp4')
        verif(p,n,'hevc' if n<=360 else 'h264')
        s=informations(p)
        index=images(p)
        assert len(index)==n
        if nom=='Decouverte':extrait=index
        if nom=='Contemplation':
            modele=avant[:1944]+extrait[360:]+avant[1944:2376]+extrait[:360]+avant[2376:]
            ecarts=[i for i,(a,b) in enumerate(zip(modele,index)) if a!=b]
            assert len(modele)==len(index) and not ecarts,(len(ecarts),ecarts[:5])
            bilan['controle_montage']={'images_verifiees':len(index),'images_differentes':len(ecarts),'insertion_crypte':1944,'insertion_refectoire':2616,'retour_cloitre':2976}
        else:
            assert not any(a==b for a,b in zip(index,index[1:])),nom
        bilan[p.name]={k:s[k] for k in ('codec_name','width','height','pix_fmt','avg_frame_rate','duration','nb_frames','color_space')}
        bilan[p.name]['sha256']=identite(p)
        bilan[p.name]['octets']=p.stat().st_size
    (dst/'films.json').write_text(json.dumps(bilan,ensure_ascii=False,indent=2)+'\n')
    print(bilan['controle_montage'])
if __name__=='__main__':controle(sys.argv[1])
