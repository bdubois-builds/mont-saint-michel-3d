"""Contrôle de la visite sous Chromium hors connexion. Les captures sont des contrôles de mise en page."""
from pathlib import Path
from playwright.sync_api import sync_playwright
import sys
p=Path(sys.argv[1]).resolve()
d=Path('Calcul')
with sync_playwright()as w:
    b=w.chromium.launch(executable_path='/usr/bin/chromium',args=['--enable-unsafe-swiftshader','--disable-dev-shm-usage','--no-sandbox'])
    for width,height in [(1380,838),(390,844)]:
        page=b.new_page(viewport=dict(width=width,height=height),device_scale_factor=1,has_touch=width<500)
        js=[]
        page.on('pageerror',lambda err:js.append(str(err)))
        page.context.set_offline(True)
        page.set_content(p.read_text(),timeout=70000)
        page.wait_for_function('loaded && !raf', timeout=30000)
        print('Vue',width,page.evaluate('[ix,!!gl,stations.length,images[0].width,images[1].width,fov,pitch]'))
        page.screenshot(path=str(d/f'test{width}.jpg'),quality=84)
        page.locator('[data-mode="2"]').click()
        page.wait_for_timeout(400)
        page.screenshot(path=str(d/f'split{width}.jpg'),quality=83)
        page.locator('#sample').click()
        page.wait_for_function('document.getElementById("reading").textContent.includes("Après")')
        print('Sonde',page.locator('#reading').inner_text())
        page.locator('#sample').click()
        page.locator('[data-mode="0"]').click()
        page.locator('#next').click()
        page.wait_for_function('!document.getElementById("dl").disabled && !raf')
        page.mouse.move(width*.5,height*.4);page.mouse.down();page.mouse.move(width*.32,height*.5,steps=4);page.mouse.up()
        page.wait_for_timeout(200)
        assert abs(page.evaluate('yaw'))>.01
        page.locator('#home').click()
        page.locator('#guide').click();page.locator('#closer').click()
        anchor=page.locator('.t').first
        anchor.click();page.wait_for_function('ix===0 && !document.getElementById("dl").disabled && !raf')
        if width>500:
            for j in range(page.locator('.t').count()):
                page.locator('.t').nth(j).click()
                page.wait_for_function('!document.getElementById("dl").disabled && !raf')
                assert page.evaluate('ix')==j
        print('hors ligne',width,js)
        assert not js
        page.close()
    b.close()
