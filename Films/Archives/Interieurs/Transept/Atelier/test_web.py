from playwright.sync_api import sync_playwright
from pathlib import Path
import shutil,sys
D=Path(__file__).resolve().parents[1];dest=D/'calculs';errors=[]
with sync_playwright() as p:
 b=p.chromium.launch(executable_path=shutil.which('chromium') or shutil.which('google-chrome'),headless=True,args=['--disable-dev-shm-usage'])
 t=b.new_page(viewport={'width':1380,'height':980})
 t.on('pageerror',lambda v:errors.append(str(v)))
 t.on('requestfailed',lambda v:errors.append(v.url))
 from http.server import SimpleHTTPRequestHandler,ThreadingHTTPServer
 from threading import Thread
 from functools import partial
 class Test(SimpleHTTPRequestHandler):
    def log_message(self,*args):pass
 http=ThreadingHTTPServer(('127.0.0.1',0),partial(Test,directory=str(D)))
 Thread(target=http.serve_forever,daemon=True).start()
 t.goto('http://127.0.0.1:%s/Comparer.html'%http.server_port if len(sys.argv)==1 else sys.argv[1])
 t.set_default_timeout(26000)
 for mode,keys in enumerate([['T478'],['D148','C16','G392'],['D137','C17','B1'],['1','4','2','3']]):
    t.locator('nav button').nth(mode).click()
    for k in keys:
        if mode:t.locator('#doc').select_option(k)
        t.wait_for_function('ready===true')
        assert t.locator('#status').is_hidden() and t.evaluate('im.naturalWidth>700')
        if mode!=3:t.locator('#op').focus();t.keyboard.press('ArrowRight')
        if k in ('D148','G392','D137','C16','C17'):
            t.select_option('#cal','atlas');t.select_option('#cal','local')
        if mode<2:t.locator('#move').check()
        if k in ('T478','D148','B1','4'):t.screenshot(path=dest/(k+'.png'),full_page=True)
        if mode!=3:t.locator('#mesh').uncheck();t.locator('#mesh').check()
        t.click('#tools button:nth-child(2)');t.click('#tools button:last-child')
        print(k,t.locator('#metric').text_content())
 t.set_viewport_size({'width':390,'height':844})
 for j in [1,2,0,3]:
    t.locator('nav button').nth(j).click();t.wait_for_function('ready===true')
    print('largeur',j,t.evaluate('document.documentElement.scrollWidth'))
    assert t.evaluate('document.documentElement.scrollWidth<=390')
    if j==1:t.screenshot(path=dest/'mobile.png',full_page=True)
 b.close();http.shutdown()
assert not errors,errors
