// node shot.mjs URL OUT [W H] [timeoutSec] — waits for document.title READY, reports console errors
import puppeteer from 'puppeteer-core'
const [url,out,W='1280',H='720',to='240']=process.argv.slice(2)
const browser=await puppeteer.launch({executablePath:'/usr/bin/google-chrome',headless:'new',
  args:['--no-sandbox','--use-angle=swiftshader','--enable-unsafe-swiftshader','--ignore-gpu-blocklist','--enable-webgl','--disable-dev-shm-usage']})
const page=await browser.newPage()
await page.setViewport({width:+W,height:+H})
page.on('console',m=>{const t=m.text();if(m.type()==='error'||m.type()==='warning'||t.startsWith('LOG'))console.log(m.type(),t.slice(0,400))})
page.on('pageerror',e=>console.log('pageerror',e.message.slice(0,600)))
const t0=Date.now()
await page.goto(url,{waitUntil:'load',timeout:+to*1000})
try{await page.waitForFunction(()=>document.title==='READY'||document.title.startsWith('ERR'),{timeout:+to*1000,polling:500})}catch(e){console.log('timeout waiting READY')}
console.log('title',await page.title(),'in',((Date.now()-t0)/1000).toFixed(1),'s')
await page.screenshot({path:out})
await browser.close()
