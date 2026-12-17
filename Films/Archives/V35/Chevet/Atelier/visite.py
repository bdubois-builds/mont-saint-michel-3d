"""Restituer trois postes photographiques à l'identique et les comparer hors ligne."""
from projection import *
from base64 import b64encode
avant=Path(os.environ.get('V34',root.parent/'Pinacles-360'))
choix={
 10:('La corniche des logis',(0,26,98),'Sous la toiture, suis la frise d’arcades jusqu’à la tourelle et au retour crénelé.'),
 3:('Le fleuron de la tourelle',(0,0,41),'Au sommet E03, regarde les retombées des cinq feuilles sur le ciel.'),
 6:('Les verrières du sud',(-12.5,1,58),'Dans l’ombre des arcs-boutants, compare les reflets et le dessin des losanges.')}
def paire(i):
    p=dict(poses[i-1])
    p['title'],p['view'],p['note']=choix[i]
    return p
def source(i,apres,diffus=False):
    return (root if apres else avant)/('Diffus' if diffus else 'Photos')/(poses[i-1]['id']+'.jpg')
def projection(i,apres,w=1360,h=None,vue=None,diffus=False):
    p=paire(i)
    with Image.open(source(i,apres,diffus)) as img:
        assert img.size==((3072,1536) if diffus else (6144,3072))
        assert b'GPano:ProjectionType="equirectangular"' in img.info['xmp']
        return viser(np.asarray(img.convert('RGB')),p,w,h or round(w*9/16),*(vue or p['view']))
def site(out,plein=False):
    data=[]
    sources=[]
    for i in choix:
        p=paire(i)
        p['thumb']=b64encode(jpeg(projection(i,1,360,187),86)).decode()
        for k,l in enumerate('AB'):
            f=source(i,k)
            if plein:buf=f.read_bytes()
            else:
                with Image.open(f)as im:
                    stream=io.BytesIO()
                    im.resize((3072,1536),Image.Resampling.LANCZOS).save(stream,format='JPEG',quality=88,progressive=True,subsampling=0)
                    buf=stream.getvalue()
            sources.append('<script type="application/octet-stream" id="'+l+str(len(data))+'">'+b64encode(buf).decode()+'</script>')
        data.append(p)
    t=(root/'Atelier/visite.modele.html').read_text()
    if not plein:t=t.replace('le JPEG de la version affichée.', 'une copie 3K de la version affichée. Les originaux V35 sont dans Photos.')
    out.write_text(t.replace('__STATIONS__',json.dumps(data,ensure_ascii=False)).replace('__ASSETS__',''.join(sources)))
    print(out,len(data),out.stat().st_size,flush=True)
def bilan():
    b=json.loads((avant/'Mesures/reglages.json').read_text())
    for k in ('frame','profil','look','exposition','monde','soleils','blender','postes','source'):
        assert cfg[k]==b[k],k
    q={}
    for i in choix:
        for k,v in enumerate(['Avant','Apres']):
            proj=projection(i,k,1664)
            (root/'Images'/(poses[i-1]['id']+'-'+v+'.jpg')).write_bytes(jpeg(proj,95))
        a=json.loads((root/'Mesures'/(poses[i-1]['id']+'.json')).read_text())
        assert [a[k]for k in ['largeur','hauteur','echantillons_max']]==[6144,3072,48]
        assert a['vue']==b['postes'][i-1]
    def zone(i,rect,vue,diffus=False):
        x,y,X,Y=rect
        lignes={}
        for k,v in enumerate(['avant','apres']):
            img=projection(i,k,1360,765,vue,diffus)[y:Y,x:X]
            lum=img@np.array([.2126,.7152,.0722])
            lignes[v]=dict(mediane_RVB=np.median(img,axis=(0,1)).round(1).tolist(),
                        luminance_affichee=float(np.median(lum).round(1)),
                        contraste_90_10=round(float(np.ptp(np.percentile(lum,[10,90]))),1))
        return dict(poste=i,projection=[1360,765],vue=vue,rectangle=rect,diffus=diffus,**lignes)
    q['mur']=zone(10,(1087,533,1151,660),(0,26,98))
    q['mur_diffus']=zone(10,(1087,533,1151,660),(0,26,98),True)
    q['corniche']=zone(10,(413,479,786,520),(0,26,98))
    q['baie']=zone(6,(334,315,402,532),(0,0,66))
    a,b=[json.loads((root/'Mesures'/(n+'.json')).read_text()) for n in ['11-Avant','12-Apres']]
    assert all(a[k]==b[k] for k in ['position','cible','champ','spp'])
    a,b=[np.asarray(Image.open(root/'Photos'/(n+'.jpg')).convert('RGB')).astype('i') for n in ['11-Avant','12-Apres']]
    assert a.shape==b.shape==(1080,1920,3)
    q['interieur']=dict(ecart_absolu_moyen_sur_255=round(float(np.abs(a-b).mean()),3),ecart_p95=float(np.percentile(np.abs(a-b),95)))
    (root/'Mesures/lecture.json').write_text(json.dumps(q,indent=1,ensure_ascii=False)+'\n')
    print('Contrôles terminés',flush=True)
if __name__=='__main__':
    if '--6k' in sys.argv:site(sortie()/'Chevet-Avant-Apres-6K.html',True)
    else:
        bilan()
        site(root/'Comparer.html')

