from projection import *
from base64 import b64encode
vues=[
 (0,0.8,68),(0,-47,84),(0,-7.5,75),(0,-12,85),(0,-9,82),(0,5,84),
 (0,3.5,88),(0,4,96),(0,14,99),(0,26,98)]
def cadrage(i):
    p=dict(poses[i])
    p['view']=vues[i]
    return p
def project(i,large=1248,mode=0,ratio=16/9):
    p=cadrage(i)
    return viser(lire(p,mode),p,large,round(large/ratio),*p['view'])
def site(out,compact=False):
    data=[]
    sources=[]
    for i in range(10):
        p=cadrage(i)
        if not dispo(p): continue
        # Légendes et ouvertures de la visite indépendantes des positions de caméra.
        p['thumb']=b64encode(jpeg(project(i,300,ratio=1.65),86)).decode()
        for k,l in enumerate('AB'):
            f=fichier(p,k)
            if not compact:
                buf=f.read_bytes()
            else:
                w=1536 if k else 3072
                with Image.open(f)as im:
                    stream=io.BytesIO()
                    im.resize((w,w//2),Image.Resampling.LANCZOS).save(stream,format='JPEG',quality=85,progressive=True,subsampling=0)
                    buf=stream.getvalue()
            sources.append('<script type="application/octet-stream" id="'+l+str(len(data))+'">'+b64encode(buf).decode()+'</script>')
        data.append(p)
    assert data
    temp=(root/'Atelier/visite.modele.html').read_text()
    if compact:temp=temp.replace('le JPEG de la passe affichée.', 'la version légère de la passe affichée. Les originaux 6K sont dans le dossier Photos.')
    out.write_text(temp.replace('__STATIONS__',json.dumps(data,ensure_ascii=False)).replace('__ASSETS__',''.join(sources)))
    print(out,len(data),out.stat().st_size,flush=True)
if __name__=='__main__':
    site(Path(sys.argv[1]),'--leger'in sys.argv)
