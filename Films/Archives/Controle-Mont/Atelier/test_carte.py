"""Test de lecture de la carte embarquée sous Chromium sans accès réseau."""
from pathlib import Path
from playwright.sync_api import sync_playwright
with sync_playwright()as P:
 b=P.chromium.launch(executable_path='/usr/bin/chromium',headless=True)
 for x,y in [(1250,850),(390,844)]:
    p=b.new_page(viewport=dict(width=x,height=y));p.set_default_timeout(3500)
    p.context.set_offline(True);errs=[]
    p.on('pageerror',lambda e:errs.append(str(e)))
    p.set_content(Path('Carte.html').read_text());p.wait_for_timeout(450)
    print(x,p.locator('#count').inner_text(),errs)
    assert p.locator('#list button').count()==182 and not errs
    assert p.evaluate('document.documentElement.scrollWidth')<=x
    p.screenshot(path=f'map{x}.png')
    p.click('#short [data-id="M12"]');p.click('#near');p.wait_for_timeout(200)
    assert 'M12'in p.locator('#info').inner_text()
    p.screenshot(path=f'mur{x}.png')
    p.click('#L');assert p.locator('#list button').count()==53
    p.click('#short [data-id="L01"]')
    assert '4,18'in p.locator('#info').inner_text()
    p.fill('#q','M03');p.wait_for_timeout(200)
    print('recherche',p.locator('#count').inner_text())
    assert p.locator('#list button').count()==1
    assert not errs,errs
    p.close()
 b.close()
