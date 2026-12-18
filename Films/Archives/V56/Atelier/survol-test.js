// Lecture hors ligne des trois chapitres et des images des versions successives.
const assert=require('node:assert/strict'),fs=require('node:fs')
const html=fs.readFileSync('Survol.html','utf8')
const elem=()=>({value:'50',style:{setProperty(k,v){this[k]=v}},setAttribute(k,v){this[k]=v},
 playbackRate:1,pause(){this.paused=true},play(){this.paused=false;return Promise.resolve()}})
const elements=Object.fromEntries([...html.matchAll(/ id="([a-z]+)"/g)].map(m=>[m[1],elem()]))
const document={getElementById:k=>elements[k]}
eval(html.split('<script>')[1].split('</script>')[0])
const {film,avant,apres,moitie,revoir,ancien,recent,part,ralenti,agrandir}=elements
const etapes=['ouest','sud','est']
etapes.forEach((k,i)=>{
 elements[k].onclick()
 assert.equal(film.currentTime,6*i)
 assert.match(ancien.src,new RegExp('V'+(i+53)+'-'))
 assert.match(recent.src,new RegExp('V'+(i+54)+'-'))
 for (const p of [ancien.src,recent.src])assert(fs.statSync(p).size>10000,p)
 avant.onclick();assert.equal(agrandir.href,ancien.src);assert(elements.trait.hidden)
 apres.onclick();assert.equal(agrandir.href,recent.src);assert.equal(part.value,0)
 revoir.onclick();assert(!film.paused);assert.equal(film.currentTime,i*6)
 part.oninput({target:{value:'72'}});assert(film.paused);assert.equal(elements.vue.style['--part'],'72%')
 moitie.onclick();assert.equal(part.value,50);assert(!elements.trait.hidden)
})
for (const [t,i] of [[0,0],[5.99,0],[6,1],[11.99,1],[12,2],[18,2],[2,0]]){
 film.currentTime=t;film.ontimeupdate()
 assert.deepEqual(etapes.filter(x=>elements[x]['aria-pressed']==='true'),[etapes[i]])
}
ralenti.onclick();film.onratechange();assert.equal(ralenti['aria-pressed'],'true')
ralenti.onclick();film.onratechange();assert.equal(film.playbackRate,1)
if(!process.argv.includes('--attente')){
 for (const [,f] of html.matchAll(/(?:href|src)="([^"]+)"/g)){
  const [name,fragment]=f.split('#')
  assert(fs.statSync(name).isFile(),name)
  if(fragment)assert(fs.readFileSync(name,'utf8').includes('id="'+fragment+'"'),f)
 }
}
console.log('Trois chapitres, points de coupe, ralenti et trois comparaisons vérifiés')

