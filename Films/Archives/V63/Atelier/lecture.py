"""Contrôle après compression. Installer FFmpeg et NumPy puis lancer à la racine de la visite."""
from pathlib import Path as P
import concurrent.futures as cf
import hashlib,json,subprocess
import numpy as np

def lire(p):return json.loads(P(p).read_text())
def empreinte(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def verifier(plan):
    ident=plan['id']
    film=P('Films',ident+'.mp4')
    fiche=lire(film.with_suffix('.json'))
    assert empreinte(film)==fiche["sha256"] and fiche['images']==plan['images'] and fiche['id']==ident
    assert fiche['moteur']==empreinte(P('Atelier/moteur.py'))
    source=P('Controle/cameras.json')
    if fiche['cameras']!=empreinte(source):
        source=P('Controle/cameras-premier-montage.json')
        assert fiche['cameras']==empreinte(source)
        original=next(p for p in premiere['plans'] if p['id']==ident)
        assert original==plan
    probe=subprocess.run(['ffprobe','-loglevel','error','-select_streams','v:0','-show_entries',
        'stream=width,height,avg_frame_rate,codec_name:frame=best_effort_timestamp_time',
        '-of','json',str(film)],capture_output=True,check=True)
    info=json.loads(probe.stdout)
    piste=info['streams'][0]
    assert (piste['codec_name'],piste['width'],piste['height'],piste['avg_frame_rate'])==('h264',1024,576,'15/1')
    t=np.array([float(q['best_effort_timestamp_time']) for q in info['frames']])
    assert len(t)==plan['images'] and np.max(abs(t-np.arange(len(t))/15))<1.e-5
    # Variation moyenne de luminance à basse résolution, au sein du plan uniquement.
    brut=subprocess.run(['ffmpeg','-nostdin','-loglevel','error','-xerror','-threads','2',
        '-i',str(film),'-filter_threads','1','-vf','scale=96:54:flags=area,format=gray',
        '-f','rawvideo','pipe:1'],capture_output=True,check=True).stdout
    images=np.frombuffer(brut,dtype=np.uint8).reshape(len(t),96*54)
    dt=np.abs(np.diff(images.astype('i2'),axis=0)).mean(axis=1)
    l=images.mean(axis=1)
    k=int(dt.argmax())
    assert l.min()>1 and l.max()<254
    return dict(id=ident,source=source.name,images=len(t),image_variation_max=k+2,
        variation_max=round(float(dt[k]),2),variation_mediane=round(float(np.median(dt)),2),
        luminance=[round(float(l.min()),2),round(float(l.max()),2)],repetitions_exactes=int((dt==0).sum()))
if __name__=='__main__':
    finale=lire('Controle/cameras.json')
    premiere=lire('Controle/cameras-premier-montage.json')
    assert premiere['fps']==finale['fps']==15
    with cf.ThreadPoolExecutor(3)as pool:
        plans=list(pool.map(verifier,finale['plans']))
    bilan=dict(images=sum(q['images'] for q in plans),octets=sum(q.stat().st_size for q in P('Films').glob('*.mp4')),
        repetitions=sum(q['repetitions_exactes']for q in plans),
        methode="Chaque film est décodé. Ses dates de présentation sont comparées au pas de 1/15 s. Variation mesurée en niveaux de gris sur 255, entre images successives réduites à 96 × 54, hors coupes. Le fichier de poses est vérifié pour chaque film, y compris les plans repris à l’identique du premier montage.",plans=plans)
    print(bilan['images'],bilan['octets'],bilan['repetitions'],[(i['id'],i['image_variation_max'],i['variation_max']) for i in sorted(plans,key=lambda i:-i['variation_max'])[:8]])
    P('Controle/lecture.json').write_text(json.dumps(bilan,ensure_ascii=False,indent=1)+'\n')
