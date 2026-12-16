from playwright.sync_api import sync_playwright
from pathlib import Path
import shutil
D=Path(__file__).resolve().parents[1]
with sync_playwright() as p:
    b=p.chromium.launch(executable_path=shutil.which('chromium') or shutil.which('google-chrome'),headless=True,args=['--disable-dev-shm-usage'])
    page=b.new_page();errors=[]
    page.on('pageerror',lambda e:errors.append(str(e)))
    page.on('requestfailed',lambda f:errors.append(f.url))
    page.set_content((D/'Comparer.html').read_text())
    for w,h in [(1330,860),(390,844)]:
        page.set_viewport_size(dict(width=w,height=h))
        assert page.evaluate('document.documentElement.scrollWidth<=innerWidth')
        for i,t in enumerate([0,750,0]):
            page.locator('button').nth([1,2,0][i]).click()
            assert page.locator('svg').get_attribute('viewBox').split()[0]==str(t)
            page.locator('#fond').check()
            assert page.locator('#avant').get_attribute('clip-path')=='none'
            page.locator('#fond').uncheck()
            page.locator('#limite').focus()
            page.keyboard.press("Home")
            assert float(page.locator('#masque').get_attribute('x'))==t
            page.keyboard.press("End")
            page.keyboard.press("Home")
            page.locator('#fond').uncheck()
        page.screenshot(path=str(D/'calculs'/('coupe%d.png'%w)),full_page=True)
    assert not errors,errors
    print('Cadrages et comparaison vérifiés sur deux largeurs.')
    b.close()
