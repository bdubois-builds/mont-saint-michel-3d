from playwright.sync_api import sync_playwright
from pathlib import Path
import shutil
r=Path(__file__).resolve().parents[1]
with sync_playwright() as pw:
    b=pw.chromium.launch(executable_path=shutil.which('chromium'),headless=True,args=['--no-sandbox','--disable-dev-shm-usage','--disable-gpu'])
    for W,f in [(1340,'Parcours.html'),(380,'calculs/niveaux-nord.html')]:
        p=b.new_page(viewport={'width':W,'height':1000})
        errors=[]
        p.on('pageerror',lambda e:errors.append(str(e)))
        p.set_default_timeout(4000)
        p.set_content((r/f).read_text())
        assert not errors,errors
        def click(q):p.locator('#'+q).click()
        for k,minimum in zip(['27','22','28','04'],['2,04','2,04','2,22','2,61']):
            click('go'+k);click('minimum')
            assert minimum in p.inner_text('#libre'),p.inner_text('#libre')
            p.select_option('#step','0');pos=p.input_value('#pos')
            click('next');assert int(p.input_value('#pos'))==int(pos)+1
            click('prev');assert p.input_value('#pos')==pos
            p.locator('#profil').click(position={'x':117,'y':90})
            click('play');p.wait_for_timeout(390);click('play')
            assert p.evaluate('document.body.scrollWidth<=innerWidth'),W
        for k in ['T','O','E','V','P','D','A']:p.select_option('#axes',k)
        click('go27');p.select_option('#step','16')
        p.locator('#zoom').uncheck()
        p.evaluate('window.scrollTo(0,0)')
        p.screenshot(path=str(r/'calculs'/f'lecteur{W}.png'),full_page=True)
        assert not errors,errors
        print('OK',W,p.inner_text('#info'))
    b.close()
