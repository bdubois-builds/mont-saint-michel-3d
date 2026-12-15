"""Décoder les 2160 images de diffusion et noter les ruptures de photométrie."""
from pathlib import Path
import numpy as np,subprocess as sp,json,hashlib,sys,csv

def verifier(p,dest):
    p=Path(p)
    infos=json.loads(sp.check_output(['ffprobe','-v','error','-show_streams','-show_format','-of','json',str(p)]))
    assert len(infos['streams'])==1
    v=infos['streams'][0]
    assert v['codec_type']=='video' and int(v['nb_frames'])==2160
    assert v['avg_frame_rate']==v['r_frame_rate']=='24/1' and abs(float(v['duration'])-90.)<.0001
    assert v['start_time']=='0.000000'
    vid=sp.Popen(['ffmpeg','-v','error','-xerror','-i',str(p),'-vf','scale=384:160:flags=area,format=rgb24','-vsync','0','-f','rawvideo','-'],stdout=sp.PIPE)
    keys=('image','moyenne','contraste','delta','delta_moyenne','sombre','clair')
    frames=[]
    ancien=None
    for i in range(2160):
        buf=vid.stdout.read(384*160*3)
        im=np.frombuffer(buf,'u1').astype('f').reshape(160,384,3)
        gris=im[:,:,0]*.2126+im[:,:,1]*.7152+im[:,:,2]*.0722
        if ancien is None:ancien=gris
        frames.append((i,float(gris.mean()),float(gris.std()),float(np.mean(np.abs(gris-ancien))),float(gris.mean()-ancien.mean()),float((gris<=5).mean()),float((gris>=250).mean())))
        ancien=gris
    assert vid.stdout.read(1)==b'' and vid.wait()==0
    x=np.array(frames)
    hors_coupe=(x[:,0]>=30)&(x[:,0]<2073)&~np.isin(x[:,0],[877,1944,2016])
    a=x[hors_coupe]
    def valeurs(lignes):return [[int(i),round(float(y),3)]for i,y in lignes]
    indicateurs=dict(fichier=p.name,sha256=hashlib.sha256(p.read_bytes()).hexdigest(),octets=p.stat().st_size,
        flux={k:v.get(k)for k in ['codec_name','codec_tag_string','width','height','pix_fmt','duration','nb_frames','color_space','r_frame_rate','start_time']},
        audio=False,images_decodees=len(x),controle="Décodage intégral, mesure de luma sur 384 × 160. Image 0 à 2159. Mesures de continuité hors fondus, carton et coupes.",
        repetitions_identiques=a[a[:,3]==0,0].astype(int).tolist(),noirs=a[a[:,5]>.985,0].astype(int).tolist(),blancs=a[a[:,6]>.985,0].astype(int).tolist(),
        plus_grands_ecarts=valeurs(a[np.argsort(np.abs(a[:,4]))[::-1][:10]][:,[0,4]]),
        plus_grands_mouvements=valeurs(a[np.argsort(a[:,3])[::-1][:10]][:,[0,3]]),
        coupes=valeurs(x[[877,1944,2016]][:,[0,4]]),
        taux_clair_max=float(a[:,6].max()))
    dest=Path(dest)
    with dest.with_suffix('.csv').open('w') as f:
        wr=csv.writer(f,lineterminator='\n');wr.writerow(keys)
        wr.writerows([r[0]]+[round(v,6) for v in r[1:]] for r in frames)
    dest.with_suffix('.json').write_text(json.dumps(indicateurs,ensure_ascii=False,indent=2)+'\n')
    print(json.dumps(indicateurs,ensure_ascii=False))
if __name__=='__main__':verifier(*sys.argv[1:])
