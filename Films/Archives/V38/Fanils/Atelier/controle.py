"""Contrôle des photos du logis et des prises de vue identiques. Python 3.11 et FFmpeg."""
from pathlib import Path
import json,hashlib,subprocess,sys
D=Path(__file__).resolve().parents[1]
def sha(p):
    with p.open('rb')as f:return hashlib.file_digest(f,'sha256').hexdigest()
def lire(n):
    return json.loads((D/'Mesures'/n).read_text())
def vues():
    liste=[]
    meta=lire('master.json')
    for nom in ('Arrivee','Arc','Aile','Retour','Couchant','Ardoise'):
        for etat in (['Logis','Avant37']if nom not in ('Couchant','Ardoise')else ['Logis']):
            base=etat+'-'+nom
            f=D/'Images'/(base+'.jpg')
            j=lire(base+'.json')
            assert j['modele']==meta['origine'] and j['vue']==nom and j['gpu'][0]=='OPTIX'
            t=json.loads(subprocess.check_output(['ffprobe','-v','error','-select_streams','v:0','-show_entries','stream=width,height','-of','json',str(f)]))['streams'][0]
            assert [t['width'],t['height']]==j['taille']==([3840,2560]if etat=='Logis' else [3000,2000])
            subprocess.check_call(['ffmpeg','-nostdin','-v','error','-xerror','-i',str(f),'-f','null','-'])
            if etat=='Logis':
                assert j['revision']=='V38' and j['echantillons']==48
                ref=j
            else:
                for k in ('position','euler','focale','profil','reglages','mer_abaissee','monde'):
                    assert j[k]==ref[k],(nom,k)
            liste.append([f.name,sha(f),f.stat().st_size])
    assert len({a[1]for a in liste})==10
    assert {p.name for p in (D/'Images').glob('*.jpg')}=={a[0] for a in liste}
    print('10 photographies décodées et 4 paires de caméras conformes')
    return liste
def verifier():
    for ligne in (D/'SHA256SUMS').read_text().splitlines():
        h,n=ligne.split('  ',1)
        f=(D/n).resolve()
        if not f.is_relative_to(D) or sha(f)!=h:raise ValueError(n)
    print('Empreintes conformes')
if __name__=='__main__':
    if '--images' in sys.argv:vues()
    if (D/'SHA256SUMS').is_file():verifier()
    elif '--images' not in sys.argv:sys.exit('SHA256SUMS absent. Pour tester uniquement les vues, ajouter --images.')
