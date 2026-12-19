from playwright.sync_api import sync_playwright
from pathlib import Path
import sys
with sync_playwright() as w:
 b=w.chromium.launch(headless=True,executable_path='/usr/bin/chromium',args=['--disable-dev-shm-usage','--disable-gpu','--disable-background-networking','--no-sandbox'])
 for ww,hh in [(1450,890),(390,844)]:
    p=b.new_page(viewport=dict(width=ww,height=hh),offline=True)
    p.set_default_timeout(12000)
    err=[]
    p.on('pageerror',lambda e:err.append(e.message))
    def fixture(r):
        name=r.request.url.split('https://mont.test/',1)[-1]
        if name.startswith(('Images/','Reperes/'))or name in ['Comparer.html','Drone-V57.mp4']:
            if '..'not in name and Path(name).is_file():
                r.fulfill(path=name)
                return
        r.abort()
    p.route('**/*',fixture)
    p.goto('https://mont.test/Comparer.html')
    p.wait_for_function("document.querySelector('#new').naturalWidth>0")
    assert p.locator('#choice option').count()==22 and p.locator('#zone option').count()==54
    p.click('#future');assert p.locator('#split').input_value()=='0'
    p.click('#past');assert p.locator('#split').input_value()=='100'
    p.click('#half');p.click('#suiv')
    p.select_option('#choice','11')
    p.wait_for_function("document.querySelector('#new').complete")
    p.screenshot(path=f'cache/duo{ww}.png')
    p.click('#verszone')
    assert p.locator('#zone').input_value()=='10'
    p.select_option('#zone','11')
    p.wait_for_function("document.querySelector('#repere').naturalWidth>0")
    assert p.locator('#profile circle').count() and p.locator('#profile path').count()>=6
    p.screenshot(path=f'cache/carte{ww}.png')
    p.click('#map button:nth-of-type(15)');assert p.locator('#zone').input_value()=='14'
    p.click('#versvue');assert p.locator('#choice').input_value()=='5'
    p.click('[data-tab=film]')
    if Path('Drone-V57.mp4').exists():
        p.locator('#chap button').nth(1).click()
        p.wait_for_function('video.currentTime>1 && video.readyState>1')
        p.click('#lent')
        assert p.evaluate('video.playbackRate')==.5
        p.click('[data-tab=diag]')
        assert p.evaluate('video.paused')
    p.click('[data-tab=murs]')
    assert p.locator('#pointmur option').count()==75
    p.click('#preMur')
    assert p.locator('#pointmur').input_value()=='74'
    p.click('#postMur')
    assert p.locator('#pointmur').input_value()=='0'
    p.select_option('#pointmur','2')
    assert p.locator('#profilmur path').count()>=6 and p.locator('#profilmur rect').count()==1
    p.screenshot(path=f'cache/murs{ww}.png')
    for k in ['murs','film','diag','vues']:
        p.click('[data-tab='+k+']')
        assert p.evaluate('document.documentElement.scrollWidth<=window.innerWidth'), (k,ww)
    assert not err,err
    p.evaluate('''async () => {for (const url of [...data.flatMap(d=>['Avant','Apres'].map(k=>'Images/'+k+'-'+d[0]+'.jpg')),...sites.map(d=>'Reperes/'+d.id+'.jpg'),'Images/Grand-Ile.jpg','Images/Relief.jpg']){const im=new Image(); im.src=url; await im.decode(); if(!im.naturalWidth)throw Error(url)}}''')
    print(ww,'contrôle réussi',p.evaluate('[data.length,sites.length,murs.length,plans.length]'))
    p.close()
 b.close()
