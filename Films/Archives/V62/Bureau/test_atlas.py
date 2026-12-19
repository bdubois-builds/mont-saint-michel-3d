"""Tester l'atlas autoportant dans Chromium, sans réseau."""
import argparse
import json
import shutil
from pathlib import Path
from playwright.sync_api import sync_playwright


def verifier(root, chromium=None):
    src=(root/'Atlas.html').read_text(encoding='utf-8')
    rows=json.loads((root/'Controle/reseau-apres.json').read_text())['voies']
    photos={p.stem for p in (root/'Photos').glob('*.jpg')}
    couples=photos & {p.stem for p in (root/'Comparaisons').glob('*.jpg')}
    jobs=json.loads((root/'Controle/atlas.json').read_text())['interventions']
    with sync_playwright() as pw:
        br=pw.chromium.launch(executable_path=chromium or shutil.which('chromium'),
                              args=['--no-sandbox','--disable-dev-shm-usage','--disable-gpu'])
        for width,height in ((1350,855),(390,844)):
            p=br.new_page(viewport={'width':width,'height':height}, offline=True,
                          has_touch=width<500)
            p.set_default_timeout(5000)
            errors=[]
            p.on('pageerror',lambda exc: errors.append(str(exc)))
            p.set_content(src)
            assert not errors,errors
            ev=p.evaluate
            assert ev('document.body.scrollWidth <= innerWidth')
            assert ev('document.querySelector("#route").length')==len(rows)
            assert set(ev('rows.map(q=>q.id)'))=={r['id'] for r in rows}
            assert set(ev('photos.map(q=>q.id)'))==photos
            assert set(ev('photos.filter(q=>q.avant).map(q=>q.id)'))==couples
            assert ev('document.querySelectorAll("#axes path").length')==len(rows)
            assert ev('document.querySelector("#map").clientWidth')>=290
            assert ev('document.querySelector("#map").clientHeight')>=275
            assert not ev("document.querySelector('#map').innerHTML.includes('NaN')")
            p.locator('#search').fill('Grande Rue')
            assert ev('list.length')==sum(r['nom']=='Grande Rue' for r in rows)
            pos=ev("list.indexOf(current)")
            p.locator('#next').click()
            assert ev('list.indexOf(current)')==(pos+1)%ev('list.length')
            p.locator('#prev').click()
            assert ev('list.indexOf(current)')==pos
            p.locator('#search').fill('zzzz-no-match')
            assert p.locator('#clear').is_visible()
            p.locator('#clear').click()
            p.locator('#filter').select_option('surface-')
            assert ev('list.length')==sum(not row.get('surface') for row in rows)
            p.locator('#filter').select_option('')
            p.locator('#previous').click()
            assert ev("mode==='avant'")
            assert ev("$('stats').lastElementChild.firstElementChild.textContent===num(data.avant.sondages)")
            p.locator('#filter').select_option('prioritaire')
            assert ev("list.length===data.avant.etat.prioritaire")
            if ev('list.length'):
                p.locator('#alerts .issue').first.click()
                assert ev("idx===current.avant.alertes[0].station && px>fit")
                assert p.locator('#alerts .issue').first.get_attribute('aria-pressed')=='true'
                initial=ev('current.id')
                if p.locator('#alerts button.ghost').count():
                    p.locator('#alerts button.ghost').click()
                    assert ev("mode==='apres' && current.id")==initial
            p.locator('#filter').select_option('')
            p.locator('#present').click()
            p.locator('#reset').click()
            assert ev("mode==='apres' && px===fit")
            assert ev("$('stats').lastElementChild.firstElementChild.textContent===num(data.apres.sondages)")
            p.locator('#plus').click()
            assert ev("px>fit")
            p.locator('#minus').click()
            p.locator('#progress').focus()
            p.keyboard.press('Home')
            assert ev('idx===0')
            p.keyboard.press('End')
            assert ev('idx===current.apres.profil.length-1')
            p.locator('#mur').uncheck()
            assert not p.locator('#walls').is_visible()
            if ev('data.apres.noeuds.length'):
                p.locator('#linksLayer').check()
                assert p.locator('#nodes circle').count()>0
                p.locator('#filter').select_option('branch')
                assert ev("list.every(q=>q.apres.raccords.some(inspect))")
                if ev('list.length'):
                    assert ev("current.apres.raccords.some(n=>inspect(n)&&n.branches.some(([id,i])=>id===current.id&&i===idx))")
                p.locator('#filter').select_option('')
                p.locator('#linksLayer').uncheck()
            if ev('Boolean(data.methode_lat)'):
                p.locator('#filter').select_option('lat')
                assert ev('list.length===data.apres.lat.voies_avec_contact')
                if ev('list.length'):
                    p.locator('#lateral .issue').first.click()
                    assert p.locator('#crossings path').count()>0
                    assert p.locator('#impacts path').count()==2
                    assert ev("getComputedStyle($('impacts')).display!=='none'")
                p.locator('#filter').select_option('latwall')
                assert ev("list.every(q=>q.apres.contacts.some(e=>e.classe==='mur_ou_garde_corps'))")
                assert ev("document.querySelectorAll('#crossings path').length===(data.apres.lat.classes.mur_ou_garde_corps||0)")
                p.locator('#filter').select_option('')
            if ev('rows.some(q=>q.moved)'):
                p.locator('#filter').select_option('moved')
                assert ev('current.moved')
                assert p.locator('#otherTrace').get_attribute('d').startswith('M')
                p.locator('#filter').select_option('')
            p.locator('#notice').click()
            assert p.locator('#help').is_visible()
            assert p.locator('#counts tbody tr').count()>=7
            p.keyboard.press('Escape')
            if jobs:
                p.locator('#tab-jobs').click()
                assert p.locator('#joblist .place').count()==len(jobs)
                assert p.locator('#loc .pin').count()==len(jobs)
                assert ev("""()=>{
                    const pins=Array.from(document.querySelectorAll('#loc .pin'),q=>q.getBoundingClientRect());
                    return pins.every((a,i)=>pins.slice(i+1).every(b=>
                        Math.hypot(a.x+a.width/2-b.x-b.width/2,a.y+a.height/2-b.y-b.height/2)>23));
                }""")
                p.locator('#loc .pin circle').last.click()
                assert ev('work===jobs.length-1')
                p.locator('#joblist .place').last.click()
                assert ev('work===jobs.length-1 && px>fit')
                if p.locator('#joblist .see').count():
                    p.locator('#joblist .see').first.click()
                    assert ev("tab==='photos'")
            if photos:
                p.locator('#tab-photos').click()
                assert p.locator('#thumbnails button').count()==len(photos)
                for i,ident in enumerate(sorted(photos)):
                    p.locator('#thumbnails button').nth(i).click()
                    assert ev('photos[image].id')==ident
                    assert ev("async()=>{await document.querySelector('#view img').decode();return document.querySelector('#view img').naturalWidth>0}")
                    assert p.locator('#links a').first.get_attribute('href')==f'Photos/{ident}.jpg'
                    if ident in couples:
                        bar=p.locator('#view input')
                        bar.focus()
                        p.keyboard.press('ArrowLeft')
                        assert ev('cut===49')
                        assert ev("async()=>{await document.querySelector('#view .oldpic').decode();return document.querySelector('#view .oldpic').naturalWidth>0}")
                        p.locator('#open').click()
                        assert p.locator('#large').is_visible()
                        assert p.locator('#bigview input').input_value()=='49'
                        p.locator('#bigview input').focus()
                        p.keyboard.press('End')
                        p.keyboard.press('Escape')
                        p.wait_for_function("document.querySelector('#view input').value==='100'")
                    assert ev('document.body.scrollWidth<=innerWidth')
            assert not errors,errors
            print(f"Atlas vérifié hors ligne · {width} × {height} · {len(rows)} tronçons · "
                  f"{len(jobs)} interventions · {len(photos)} vues · {len(couples)} paires",flush=True)
            p.close()
        br.close()


if __name__=='__main__':
    arg=argparse.ArgumentParser(description=__doc__)
    arg.add_argument('dossier',type=Path)
    arg.add_argument('--chromium')
    args=arg.parse_args()
    verifier(args.dossier,args.chromium)
