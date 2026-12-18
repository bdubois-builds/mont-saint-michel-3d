// node test-game.mjs URL OUTPREFIX scenarioJSON
import puppeteer from 'puppeteer-core'
const [url,out,scen='[]',W='1280',H='720']=process.argv.slice(2)
const browser=await puppeteer.launch({executablePath:'/usr/bin/google-chrome',headless:'new',protocolTimeout:600000,
  args:['--no-sandbox','--use-angle=swiftshader','--enable-unsafe-swiftshader','--ignore-gpu-blocklist','--disable-dev-shm-usage']})
const page=await browser.newPage(); await page.setViewport({width:+W,height:+H,isMobile:+W<700,hasTouch:+W<700,deviceScaleFactor:1})
page.on('console',m=>{const t=m.text();if(m.type()==='error'||m.type()==='warning'||t.startsWith('LOG'))console.log(m.type(),t.slice(0,500))})
page.on('pageerror',e=>console.log('pageerror',e.message.slice(0,800)))
await page.goto(url,{waitUntil:'load',timeout:300000})
await page.waitForFunction(()=>document.title==='READY'||document.title.startsWith('ERR'),{timeout:300000,polling:500})
let i=0
for(const st of JSON.parse(scen)){
  const r=await page.evaluate(st=>{
    const A=window.__aigle
    if(st.start){A.start()}
    if(st.tide!==undefined)A.atmos.uniforms.tide.value=st.tide
    if(st.light)A.atmos.set(st.light)
    if(st.cam!==undefined)A.chase.setMode(st.cam)
    if(st.orbit)Object.assign(A.chase.orbit,st.orbit)
    if(st.spawn!==undefined){A.flight.reset(st.spawn);A.chase.snap()}
    if(st.pos){A.flight.state.p.set(...st.pos);A.flight.state.yaw=st.yaw||0;A.chase.snap()}
    const input={roll:st.roll||0,pitch:st.pitch||0,flap:st.flap||0,stoop:!!st.stoop,brake:!!st.brake,look:{x:0,y:0}}
    const n=Math.round((st.t||0)*120)
    for(let k=0;k<n;k++){A.flight.step(1/120,input);if(k%4==0){A.flight.pose(1/30);A.chase.update(1/30)}}
    if(st.shot){A.flight.pose(1/60);A.chase.update(1/60);A.frame(1/60)}
    const s=A.flight.state
    return {p:[s.p.x,s.p.y,s.p.z].map(v=>+v.toFixed(1)),yaw:+s.yaw.toFixed(2),speed:+s.speed.toFixed(1),alt:+s.altitude.toFixed(1),glide:+s.glide.toFixed(2),bank:+s.bank.toFixed(2),cam:[A.camera.position.x,A.camera.position.y,A.camera.position.z].map(v=>+v.toFixed(1))}
  },st)
  console.log(JSON.stringify(st),'=>',JSON.stringify(r))
  if(st.shot){await page.screenshot({path:`${out}${i}.png`});i++}
}
await browser.close()
