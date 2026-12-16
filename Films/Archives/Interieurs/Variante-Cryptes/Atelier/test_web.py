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
 t.goto('http://127.0.0.1:%s/Parcours.html'%http.server_port if len(sys.argv)==1 else sys.argv[1])
 t.set_default_timeout(26000)
 for w,h in [(1370,920),(390,844),(820,975)]:
    t.set_viewport_size(dict(width=w,height=h))
    for name,count,lo,hi in [('nord',5,1,768),('sud',7,371,1540)]:
        t.click('#'+name)
        t.wait_for_function('document.querySelector("#photo").naturalWidth===1152')
        assert t.locator('#mini button').count()==count
        assert t.evaluate('document.documentElement.scrollWidth<=innerWidth')
        t.check('#initial')
        assert t.is_visible('#ancien')
        t.screenshot(path=str(dest/(name+str(w)+'.jpg')),full_page=True)
        for i in range(count):t.locator('#mini button').nth(i).click()
        t.click('#large');assert t.locator('dialog').is_visible();t.keyboard.press('Escape')
        t.locator('#range').focus()
        for key,r in [('Home',lo),('End',hi)]:
            t.keyboard.press(key);assert int(t.input_value('#range'))==r
        t.click('#plan');t.click('#profil')
        assert lo<int(t.input_value('#range'))<hi
        t.uncheck('#initial')
        print(w,name,count,'OK')
 assert not errors,errors
 b.close();http.shutdown()
