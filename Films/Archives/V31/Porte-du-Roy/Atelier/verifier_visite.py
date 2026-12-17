"""Vérifie les commandes et la lecture hors ligne, en deux largeurs d’écran."""
from pathlib import Path
from playwright.sync_api import sync_playwright
import shutil
D=Path(__file__).resolve().parents[1];E=D/'Calcul'
with sync_playwright()as p:
    b=p.chromium.launch(executable_path=shutil.which('chromium'),args=['--disable-dev-shm-usage'],headless=True)
    for w,h in [(1376,876),(390,854)]:
        err=[];a=b.new_page(viewport=dict(width=w,height=h),offline=True)
        a.on('pageerror',lambda e:err.append(str(e)))
        a.set_content((D/'Visite.html').read_text(),wait_until='load')
        a.wait_for_function("document.getElementById('apres').naturalWidth>0")
        assert a.locator('#galerie button').count()==12
        for i in range(12):
            a.locator('#galerie button').nth(i).click()
            a.wait_for_function("['avant','apres','refimg'].every(id=>document.getElementById(id).complete && document.getElementById(id).naturalWidth>0)")
            assert a.evaluate('document.documentElement.scrollWidth<=innerWidth')
            if i==5:
                a.evaluate('window.scrollTo(0,0)');a.screenshot(path=str(E/f'visite-{w}.png'),full_page=True)
            a.locator('#ref').click();assert a.locator('dialog[open] #image').is_visible()
            assert a.locator('#legende a').count()>=2
            a.keyboard.press('Escape')
        a.locator('#plus').click()
        assert 'Vieille' in a.locator('#titre').inner_text()
        for m in ('v30','v31','vues'):
            a.locator('#'+m).click()
            assert a.locator('#'+m).get_attribute('aria-pressed')=='true'
        a.locator('#niveau').focus();a.keyboard.press('ArrowRight')
        a.locator('#zoom').click();a.keyboard.press('Escape')
        a.locator('#film').click()
        a.wait_for_function("Math.abs(document.querySelector('video').duration - 4.5)<0.01 && document.querySelector('video').currentTime>.03",timeout=10000)
        a.keyboard.press('Escape');assert not err,err
        print('Visite validée',w,h,flush=True);a.close()
    b.close()
