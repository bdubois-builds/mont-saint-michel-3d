"""Contrôle de Visite.html sous Chromium, sans réseau.

python3 Atelier/test_visite.py . --maquette      # MP4 généré temporairement par ffmpeg
python3 Atelier/test_visite.py .                 # vérification des fichiers publiés
"""
import argparse
from fractions import Fraction
import json
from pathlib import Path
import re
import shutil
import subprocess
import tempfile
from urllib.parse import urlsplit

from playwright.sync_api import sync_playwright
from visite import generer, lire


def maquette(root, test, v62):
    for name in ('Controle','Films','Photos'):
        (test/name).mkdir()
    for name in ('reseau-apres','cameras','chemins'):
        src=root/'Controle'/(name+'.json')
        (test/'Controle'/src.name).symlink_to(src.resolve())
    p=lire(root/'Controle/chemins.json')['plans'][0]['id']
    observations=[dict(id=p,t=.25,titre='Passage de contrôle',texte='Essai de lecture vidéo.',photo='F01')]
    (test/'Controle/observations.json').write_text(json.dumps(dict(observations=observations)))
    cmd=['ffmpeg','-loglevel','error','-threads','1']
    clip=test/'Films'/(p+'.mp4')
    subprocess.run(cmd+['-f','lavfi','-i','color=c=0x488678:s=320x180:r=15:d=150',
                       '-vf','drawbox=x=0:y=100:w=iw:h=80:c=0x947354:t=fill,hue=h=t*12',
                       '-pix_fmt','yuv420p','-c:v','libx264','-preset','veryfast','-threads','1','-crf','34',
                       '-movflags','+faststart',str(clip)],check=True)
    subprocess.run(cmd+['-i',str(clip),'-frames:v','1',str(test/'Photos/F01.jpg')],check=True)
    (test/'Photos/F01.json').write_text(json.dumps(dict(plan=p,image=5,t=4/15)))
    generer(test,v62)
    assert sum(f.stat().st_size for f in test.rglob('*') if f.is_file() and not f.is_symlink())<3_000_000
    return clip


def verifier(root, chromium=None, clip=None):
    page=(root/'Visite.html').read_bytes()
    assert len(page)<6_000_000
    inventaire=lire(root/'Controle/reseau-apres.json')['voies']
    parcours=lire(root/'Controle/chemins.json')['plans']
    cameras=lire(root/'Controle/cameras.json')
    observations=lire(root/'Controle/observations.json')['observations']
    compteur=sum(len(p['troncons']) for p in parcours)
    if not clip:
        frames={q['id']:q['images'] for q in cameras['plans']}
        for plan in parcours:
            f=root/'Films'/(plan['id']+'.mp4')
            assert f.is_file(),plan['id']
            if shutil.which('ffprobe'):
                q=json.loads(subprocess.check_output([
                    'ffprobe','-v','error','-of','json','-select_streams','v:0',
                    '-show_entries','stream=nb_frames,avg_frame_rate,width,height',str(f)
                ]))['streams'][0]
                assert Fraction(q['avg_frame_rate'])==cameras['fps'],(f,q)
                assert int(q['nb_frames'])==frames[plan['id']],(f,q)
                assert abs(q['width']*9/16-q['height'])<2,(f,q)
    source='https://visite.invalid/'
    distant='https://raw.githubusercontent.com/'
    with sync_playwright() as pw:
        br=pw.chromium.launch(executable_path=chromium or shutil.which('chromium'),
                              args=['--no-sandbox','--disable-dev-shm-usage','--disable-gpu'])
        for w,h in ((1380,912),(390,844)):
            p=br.new_page(viewport=dict(width=w,height=h),has_touch=w<500)
            p.set_default_timeout(6500)
            erreurs=[]
            p.on('pageerror',lambda e:erreurs.append(str(e)))
            demandes=[]
            etat={'local':True,'web':False}

            def intercepter(route):
                r=route.request
                if r.url==source+'Visite.html':
                    return route.fulfill(status=200,body=page,content_type='text/html;charset=UTF-8')
                nom=Path(urlsplit(r.url).path).name
                if re.fullmatch(r'P\d+\.mp4',nom) and r.url.startswith((source,distant)):
                    voie='local' if r.url.startswith(source) else 'web'
                    demandes.append((voie,nom))
                    if etat[voie]:
                        f=clip or root/'Films'/nom
                        n=f.stat().st_size
                        start,end=0,n-1
                        m=re.fullmatch(r'bytes=(\d+)-(\d*)',r.headers.get('range',''))
                        headers={'Accept-Ranges':'bytes','Cache-Control':'no-store'}
                        if m:
                            start,end=int(m[1]),min(end,int(m[2] or end))
                            if start>=n:
                                return route.fulfill(status=416)
                            headers['Content-Range']=f'bytes {start}-{end}/{n}'
                        with f.open('rb') as stream:
                            stream.seek(start)
                            body=stream.read(end-start+1)
                        return route.fulfill(status=206 if m else 200,body=body,headers=headers,content_type='video/mp4')
                route.fulfill(status=404,body='')
            p.route('**/*',intercepter)
            p.goto(source+'Visite.html')
            ev=p.evaluate
            wait=p.wait_for_function
            click=lambda q:p.locator(q).first.click()
            assert not erreurs,erreurs
            assert ev('document.body.scrollWidth<=innerWidth')
            assert ev("$('hero').clientWidth>280")
            assert set(ev('Object.keys(voies)'))=={v['id'] for v in inventaire}
            assert ev('chunks.length')==compteur
            assert ev('plans.length')==len(parcours)
            assert ev('notes.length')==len(observations)
            assert ev('fps')==cameras['fps']
            assert ev('plans.map(p=>p.frames)')==[q['images'] for q in cameras['plans']]
            assert ev("plans.every(p=>p.axes.every((a,j)=>a[1]<p.frames&&(!j||a[1]>=p.axes[j-1][1])))")
            assert not ev("$('map').innerHTML.includes('NaN')")
            assert p.locator('#chapters button').count()==len(parcours)
            assert p.locator('#journal button').count()==len(observations)
            click('#middle')
            wait('loaded && film.currentTime>.1')
            click('#play')
            wait('film.paused')
            p.locator('#speed').select_option('1.5')
            assert ev('film.playbackRate')==1.5
            click('#labels')
            assert ev("$('material').hidden")
            click('#labels')
            assert not ev("$('material').hidden")
            old=ev("$('bearing').getAttribute('transform')")
            ev('jump(sec(plan)*.65)')
            wait("!film.seeking && now>sec(plan)*.60")
            assert ev("$('bearing').getAttribute('transform')")!=old
            previous=ev('Math.floor(now*fps+.0001)')
            p.locator('#play').focus()
            p.keyboard.press('Shift+ArrowRight')
            wait('!film.seeking')
            assert ev('Math.floor(now*fps+.0001)')==previous+1
            ev('film.currentTime=film.duration-.16;start()')
            wait('index===1 && loaded')
            ev("pause();activate(0,.1,false)")
            wait('index===0&&loaded&&!film.seeking')
            for scope in ('follow','all','route'):
                click('#mapTools [data-scope="'+scope+'"]')
                assert ev('mode')==scope
                assert not ev("$('map').innerHTML.includes('NaN')")
            click('#full')
            wait("!!document.fullscreenElement||player.classList.contains('expanded')")
            click('#full')
            wait("!document.fullscreenElement&&!player.classList.contains('expanded')")
            click('#cross')
            assert p.locator('#partList button').count()==len(parcours[0]['troncons'])
            p.locator('#partList button').last.click()
            wait('!film.seeking&&part===plan.axes.length-1')
            click('#find')
            p.locator('#query').fill('Grande Rue')
            assert p.locator('#matches button').count()>0
            p.locator('#query').fill('zz-no-match')
            assert p.locator('#matches button').count()==0
            p.locator('#query').fill('P037')
            click('#matches button')
            wait("(loaded||Boolean(plan.affiche)) && plan.id==='P037'")
            assert ev('film.paused')
            click('#prevChapter')
            wait("(loaded||Boolean(plan.affiche)) && plan.id==='P036'")
            click('#nextChapter')
            assert ev("plan.id==='P037'")
            click('#manual')
            assert p.locator('#reader').is_visible()
            assert p.locator('#raw').get_attribute('href').endswith('Films/P037.mp4')
            p.keyboard.press('Escape')
            if observations:
                click('[data-tab=journal]')
                click('#journal button')
                assert p.locator('#obs').is_visible()
                click('#toFilm')
                wait('(loaded&&!film.seeking)||(plan.affiche&&now===0)')
                assert ev('plan.id')==observations[0]['id']
                assert abs(ev('now')-observations[0]['t'])<.16
            if ev('photoIDs.length'):
                click('[data-tab=stills]')
                click('#stills button')
                assert p.locator('#photoDialog').is_visible()
                assert ev("async()=>{await $('still').decode();return $('still').naturalWidth>0}")
                assert ev("""async()=>{
                  for (const im of document.querySelectorAll('#stills img,#chapters img')){
                    im.loading='eager';
                    await im.decode();
                    if(im.naturalWidth===0)return false;
                  }
                  return true;
                }""")
                if ev('Boolean(data.cadres[photoIDs[0]])'):
                    click('#compare')
                    wait("!$('slider').hidden")
                    assert ev("Math.floor(match.currentTime*fps)===data.cadres[photoIDs[0]].image-1")
                    p.locator('#split').focus()
                    p.keyboard.press('ArrowRight')
                    assert p.locator('#split').input_value()=='51'
                    click('#photoLink')
                    wait("loaded&&!film.seeking")
                    assert ev("Math.floor(film.currentTime*fps)===data.cadres[photoIDs[0]].image-1")
                else:
                    p.keyboard.press('Escape')
                for i in range(1,ev("photoIDs.length")):
                    p.locator('#stills button').nth(i).click()
                    if p.locator('#compare').is_visible():
                        click('#compare')
                        wait("!$('slider').hidden")
                        assert ev("j=>Math.floor(match.currentTime*fps)===data.cadres[photoIDs[j]].image-1",i)
                    p.keyboard.press('Escape')
            click('[data-tab=chapters]')
            p.locator('#sector').select_option(index=1)
            assert p.locator('#chapters button').count()>=1
            click('#goto')
            assert p.locator('#chapters button[aria-current=true]').count()==1
            if clip:
                etat.update(local=False,web=True)
                ev("activate(10,.25,false)")
                wait("loaded&&source===1")
                assert ('web','P011.mp4') in demandes
                etat.update(web=False)
                ev("activate(13,.25,false)")
                wait('waiting')
                assert p.locator('#missing').is_visible()
                with p.expect_file_chooser() as choix:
                    click('#browse')
                choix.value.set_files(dict(name='P014.mp4',mimeType='video/mp4',buffer=clip.read_bytes()))
                wait("loaded&&film.currentSrc.startsWith('blob:')")
            assert ev('document.body.scrollWidth<=innerWidth')
            assert not erreurs,erreurs
            nphotos=ev('Object.keys(data.cadres).length')
            print(f'Visite • {w} × {h} • {len(parcours)} plans • {len(inventaire)} axes • {compteur} passages • {len(observations)} observations • {nphotos} comparaisons • OK',flush=True)
            p.close()
        br.close()


if __name__=='__main__':
    arg=argparse.ArgumentParser(description=__doc__)
    arg.add_argument('dossier',type=Path,nargs='?',default=Path(__file__).resolve().parents[1])
    arg.add_argument('--chromium')
    arg.add_argument('--maquette',action='store_true')
    arg.add_argument('--v62',type=Path,default=Path('/workspace/Voirie-V62/Livre'))
    a=arg.parse_args()
    if a.maquette:
        with tempfile.TemporaryDirectory() as t:
            essai=Path(t)
            verifier(essai,a.chromium,maquette(a.dossier,essai,a.v62))
    else:
        verifier(a.dossier,a.chromium)
