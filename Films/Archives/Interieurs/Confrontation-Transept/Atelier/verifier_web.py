"""Exercer le lecteur sans serveur sur deux largeurs."""
import shutil
from pathlib import Path
from playwright.sync_api import sync_playwright
D=Path(__file__).resolve().parents[1];out=D/'calculs';out.mkdir(exist_ok=True)
with sync_playwright() as p:
    b=p.chromium.launch(executable_path=shutil.which('chromium') or shutil.which('google-chrome'),headless=True,args=['--disable-dev-shm-usage'])
    page=b.new_page();errors=[]
    page.on('pageerror',lambda e:errors.append(str(e)))
    page.on('requestfailed',lambda f:errors.append(f.url))
    page.set_content((D/'Comparer.html').read_text())
    for w,h in [(1360,900),(390,844)]:
        page.set_viewport_size(dict(width=w,height=h))
        for plan in ('T478','G341'):
            page.select_option('select#sheet',plan)
            for z in ('TC','SM','all'):
                page.click('button[data-view="'+z+'"]')
                for sec in ('0.002','2.0','-2.0'):
                    page.select_option('#profil',sec)
                    assert page.evaluate('document.documentElement.scrollWidth<=innerWidth')
                    assert page.locator('#info tr').count()==(3 if z=='all' else 2)
                    assert page.evaluate('document.querySelector("#arc").getBBox().width>30')
                    assert page.evaluate('document.querySelector("#photo").getAttribute("data-id")')==plan
                if plan=='G341':
                    page.screenshot(path=str(out/('test%d-%s.png'%(w,z))),full_page=True)
        for name,id in [('showM','mesures'),('show3d','projection')]:
            page.locator('#'+name).uncheck()
            assert not page.locator('#'+id).is_visible()
            page.locator('#'+name).check()
        page.locator('#opacity').focus()
        for touche,val in [('Home','0'),('End','1')]:
            page.keyboard.press(touche)
            assert page.evaluate('document.querySelector("#projection").style.opacity')==val
    assert not errors,errors
    print('36 combinaisons document, cadrage, section et format. Masques et opacité conformes.')
    b.close()
