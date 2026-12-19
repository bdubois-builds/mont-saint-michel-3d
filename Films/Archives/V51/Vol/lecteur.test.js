// Vérifier le lecteur local, les bascules, le retour au vol et tous les arrêts.
const assert=require('node:assert/strict'),fs=require('node:fs'),vm=require('node:vm');
const s=fs.readFileSync('Revoir.html','utf8')
const element=()=>({children:[],setAttribute(k,v){this[k]=v},style:{setProperty(k,v){this[k]=v}},appendChild(b){this.children.push(b)}})
const el=Object.fromEntries([...s.matchAll(/ id="([^"]+)"/g)].map(m=>[m[1],element()]))
const btn=[...s.matchAll(/data-cut="(\d+)"/g)].map(m=>({...element(),dataset:{cut:m[1]}}))
const document={getElementById(id){return el[id]},createElement(){return element()},querySelectorAll(){return btn}}
const v=el.film
Object.assign(v,{currentTime:0,paused:true,play(){this.paused=false;this.onplay()},pause(){this.paused=true;this.onpause()}})
vm.runInNewContext(s.split('<script>')[1].split('</script>')[0],{document})
assert.equal(el.stops.children.length,7)
for(const m of s.matchAll(/(?:src|href|poster)="([^"]+)"/g))if(!m[1].includes("'"))assert(fs.existsSync(m[1]),m[1])
for(const button of el.stops.children){
 button.onclick()
 assert.equal(v.hidden,true);assert.equal(el.pair.hidden,false);assert(v.paused)
 assert.equal(el.New.src.replace('/051-', '/050-'),el.old.src)
 assert.notDeepEqual(fs.readFileSync(el.old.src),fs.readFileSync(el.New.src))
 btn.forEach(b=>{b.onclick();assert.equal(el.pair.style['--x'],b.dataset.cut+'%')})
 el.ratio.oninput({target:{value:'22'}})
 assert.equal(el.pair.style['--x'],'22%')
 let i=Number(el.old.src.slice(-8,-4))
 el.again.onclick();assert(!v.hidden&&!v.paused&&el.pair.hidden)
 assert.equal(v.currentTime,i/24)
}
for (let i=0;i<288;i++) {
 v.currentTime=i/24;el.nearest.onclick()
 let f=Number(el.old.src.slice(-8,-4));assert((i<168)===(f<168))
 el.again.onclick()
}
console.log('Lecteur, 7 paires et reprise aux 288 positions validés')

