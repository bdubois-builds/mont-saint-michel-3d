"""Vérifier la visite générée dans Chromium hors réseau.

    python3 Bureau/verifier_visite.py Livre

Ce contrôle utilise Playwright pour Python et Chromium.
"""
import argparse
import json
from pathlib import Path
import shutil

from playwright.sync_api import sync_playwright


def verifier(root, chromium):
    data = (root/'Visite.html').read_text(encoding='utf-8')
    routes = json.loads((root/'Controle/trajets.json').read_text(encoding='utf-8'))
    photos = {p.stem for p in (root/'Photos').glob('*.jpg')}
    assert photos, 'Dossier de rendus vide'
    with sync_playwright() as web:
        browser = web.chromium.launch(executable_path=chromium, headless=True,
                                      args=['--disable-dev-shm-usage','--disable-gpu','--disk-cache-size=360000'])
        for w,h in [(1350,850),(390,844)]:
            page = browser.new_page(viewport={'width':w,'height':h}, offline=True)
            errors=[]
            page.on('pageerror', lambda e: errors.append(str(e)))
            page.set_default_timeout(20000)
            # Injection du document local, sans serveur ni ressource distante.
            page.route('**/*', lambda r: r.fulfill(body=data,content_type='text/html')
                       if r.request.resource_type=='document' else r.abort())
            page.goto('https://mont.test/Visite.html', wait_until='load')
            assert not errors, errors
            ids = page.evaluate('photos.map(q=>q.id)')
            assert set(ids)==photos and len(ids)==len(photos)
            assert page.evaluate('routes.map(t=>t.id)')==[r['id'] for r in routes]
            assert page.evaluate('document.documentElement.scrollWidth')<=w
            pairs={i:i for i in 'CO1 CO2 CO3 CO4 SP1 FA3 TI1 TI2'.split() if i in photos}
            assert page.evaluate('Object.fromEntries(photos.filter(q=>q.avant).map(q=>[q.id,q.avant.id]))')==pairs
            etapes = {'CO1':'CO1', 'CO2':'CO1', 'CO3':'CO3', 'CO4':'CO4', 'CO5':'CO5',
                      'SP1':'SP1','TI1':'TI','TI2':'TI',
                      **{f'MH{i}':'CO1' for i in range(1,4)},
                      **{f'OF{i}':'CO3' for i in range(1,4)}}
            for ident,route in etapes.items():
                if ident not in photos:
                    continue
                page.evaluate('(id)=>select(photos.find(q=>q.id===id))',ident)
                assert page.evaluate('current.id')==route
                assert page.locator('#paths').input_value()==route
                if route in ['CO1','CO3','CO5']:
                    assert page.locator('#map .piece').count()>=1
                    assert page.locator('#map .seuil').count()>=1
                    n = 4 if route=='CO5' and page.evaluate('Boolean(current.portillon)') else 3
                    assert page.locator('#waypoints button').count()==n, route
                    for k in range(n):
                        page.locator('#waypoints button').nth(k).click()
                        assert page.locator('#waypoints button.selected').count()==1
                        assert page.locator('#waypoints button').nth(k).get_attribute('aria-pressed')=='true'
            for ident,ref in pairs.items():
                page.evaluate('(id)=>select(photos.find(q=>q.id===id))',ident)
                page.locator('.framebox .before').click()
                assert page.evaluate("async()=>{await $('photo').decode();return $('photo').src===photos[active].avant.jpg && $('photo').naturalWidth===Math.min(1152,photos[active].avant.w)}")
                assert page.locator('.local').first.get_attribute('href')==f'Comparaisons/{ref}.jpg'
                page.locator('.framebox .split').click()
                assert page.evaluate("""async()=>{
                    await Promise.all([$('old').decode(), $('photo').decode()]);
                    return !$('old').parentElement.hidden && $('old').src===photos[active].avant.jpg &&
                        $('photo').src===photos[active].jpg;
                }""")
                bar=page.locator('.framebox .wipe')
                assert bar.is_visible()
                bar.focus()
                page.keyboard.press('ArrowRight')
                assert bar.get_attribute('aria-valuenow')=='52'
                assert page.url.endswith('#'+ident)
                box=bar.bounding_box()
                x,y=box['x']+box['width']/2,box['y']+box['height']/2
                page.mouse.move(x,y)
                page.mouse.down()
                page.mouse.move(x-72,y,steps=4)
                page.mouse.up()
                pct=int(bar.get_attribute('aria-valuenow'))
                assert 3<pct<52
                page.locator('#frame').click(position={'x':12,'y':12})
                assert page.locator('#zoom .wipe').get_attribute('aria-valuenow')==str(pct)
                page.locator('#more').click()
                transform=page.locator('#big').evaluate('e=>e.style.transform')
                assert transform==page.locator('#bigOld').evaluate('e=>e.style.transform')
                assert page.evaluate("async()=>{await $('bigOld').decode();return $('bigOld').src===photos[active].avant.jpg}")
                page.locator('#zoom .after').click()
                assert page.locator('#zoom .wipe').is_hidden()
                assert page.evaluate("async()=>{await $('big').decode();return $('big').src===photos[active].jpg}")
                assert transform==page.locator('#big').evaluate('e=>e.style.transform')
                page.locator('#zoom .before').click()
                assert page.evaluate("async()=>{await $('big').decode();return $('big').src===photos[active].avant.jpg}")
                assert transform==page.locator('#big').evaluate('e=>e.style.transform')
                page.keyboard.press('Escape')
                page.locator('.framebox .after').click()
                assert page.locator('.local').first.get_attribute('href')==f'Photos/{ident}.jpg'
            page.locator('#scope').click()
            assert page.evaluate("""()=>{
                if(!village||$('paths').length!==routes.length)return false;
                for(const r of routes){
                    $('paths').value=r.id;
                    $('paths').onchange();
                    if(current!==r)return false;
                    slider.value=current.len*.55;
                    mark();
                    if(!$('traveler')||$('traveler').getAttribute('transform').includes('NaN'))return false;
                }
                return true;
            }""")
            page.locator('#scope').click()
            assert page.evaluate('''async()=>{for(const q of photos){
                const img=new Image();img.src=q.jpg;await img.decode();
                if(img.naturalWidth!==Math.min(q.w,1152))return false;
                select(q);
                if(location.hash.slice(1)!==q.id||document.documentElement.scrollWidth>innerWidth)return false;
                if(!document.querySelector(".local").href.endsWith("/Photos/"+q.id+".jpg"))return false;
            } return true}''')
            page.locator('.forward').first.click()
            assert page.url.endswith('#'+ids[0])
            page.keyboard.press('ArrowRight')
            assert page.url.endswith('#'+ids[1%len(ids)])
            page.locator('#scope').click()
            assert page.locator('#scope').get_attribute('aria-pressed')=='true'
            page.locator('#map [role=button]').first.click(force=True)
            for k in range(page.locator('#chapters button').count()):
                page.locator('#chapters button').nth(k).click()
                if page.locator('#walk').is_visible():
                    if page.locator('#paths option').count()>1:
                        page.locator('#paths').select_option(index=1)
                    page.locator('#distance').focus()
                    page.keyboard.press('End')
                    assert page.evaluate('Math.abs(+slider.value-current.len)<.011')
                    assert page.locator('#traveler').is_visible()
            page.locator('#frame').click()
            page.locator('#more').click()
            assert page.locator('#fit').inner_text()=='150 %'
            page.keyboard.press('Escape')
            page.locator('#all').click()
            page.locator('#grid button').last.click()
            assert page.url.endswith('#'+ids[-1])
            assert not errors, errors
            print(f'Visite vérifiée · {w} × {h} · {len(photos)} vues · {len(routes)} tracés · {len(pairs)} comparaisons')
            page.close()
        browser.close()


if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('dossier', type=Path)
    p.add_argument('--chromium', default=shutil.which('chromium'))
    args=p.parse_args()
    verifier(args.dossier,args.chromium)
