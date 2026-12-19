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
            pairs={'FA1':'R08', 'FA3':'R18'}
            assert page.evaluate('Object.fromEntries(photos.filter(q=>q.avant).map(q=>[q.id,q.avant.id]))')==pairs
            for ident,route in {'CO1':'CO1','CO2':'CO1','CO3':'CO3','CO4':'CO4'}.items():
                page.evaluate('(id)=>select(photos.find(q=>q.id===id))',ident)
                assert page.evaluate('current.id')==route
                assert page.locator('#paths button[aria-pressed="true"]').count()==1
            for ident,ref in pairs.items():
                page.evaluate('(id)=>select(photos.find(q=>q.id===id))',ident)
                page.locator('.framebox .before').click()
                assert page.evaluate("async()=>{await $('photo').decode();return $('photo').src===photos[active].avant.jpg && $('photo').naturalWidth===1152}")
                assert page.locator('.local').first.get_attribute('href')==f'Comparaisons/{ref}.jpg'
                page.locator('#frame').click()
                page.locator('#more').click()
                transform=page.locator('#big').evaluate('e=>e.style.transform')
                page.locator('#zoom .after').click()
                assert page.evaluate("async()=>{await $('big').decode();return $('big').src===photos[active].jpg}")
                assert transform==page.locator('#big').evaluate('e=>e.style.transform')
                page.locator('#zoom .before').click()
                assert page.evaluate("async()=>{await $('big').decode();return $('big').src===photos[active].avant.jpg}")
                assert transform==page.locator('#big').evaluate('e=>e.style.transform')
                page.keyboard.press('Escape')
                page.locator('.framebox .after').click()
                assert page.locator('.local').first.get_attribute('href')==f'Photos/{ident}.jpg'
            assert page.evaluate("""()=>{
                const walked=new Set();
                for(const q of photos){
                    select(q);
                    if(!current)continue;
                    walked.add(current.id);
                    for(let i=0;i<legs.length;i++){
                        if(legs.length>1)$('paths').children[i].click();
                        slider.value=current.len*.55;
                        mark();
                        if(!$('traveler')||$('traveler').getAttribute('transform').includes('NaN')) return false;
                        walked.add(current.id);
                    }
                }
                return walked.size===routes.length;
            }""")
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
                    if page.locator('#paths button').count()>1:
                        page.locator('#paths button').last.click()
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
