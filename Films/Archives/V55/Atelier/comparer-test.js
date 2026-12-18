// Vérification hors ligne des commandes du comparateur et de chaque image.
const assert=require('node:assert/strict'),fs=require('node:fs');
const h=fs.readFileSync('Comparer.html','utf-8');
const el=()=>({addEventListener(n,f){this[n]=f},setAttribute(n,v){this[n]=v},style:{setProperty(n,v){this[n]=v}},children:[],appendChild(b){this.children.push(b)}})
const a=Object.fromEntries([...h.matchAll(/ id="([^"]+)"/g)].map(m=>[m[1],el()]))
const actions=[...h.matchAll(/data-percent="(\d+)"/g)].map(m=>({...el(),dataset:{percent:m[1]}}))
const document={getElementById(id){return a[id]},createElement(){return el()},querySelectorAll(){return actions}}
eval(h.split('<script>')[1].split('</script>')[0])
assert.equal(a.list.children.length,18)
const ok=new Set
for (const [i,b] of a.list.children.entries()){
 b.onclick()
 assert.equal(b['aria-pressed'],'true')
 assert.equal(a.list.children.filter(e=>e['aria-pressed']==='true').length,1)
 const p=a.new.src.replace('V55-','V54-')
 assert.equal(a.old.src,p)
 if(!process.argv.includes('--sans-images'))[a.new.src,p,a.open.href].forEach(f=>assert(fs.statSync(f).size>10000,f))
 assert(a.text.textContent.length>30)
 ok.add(p)
}
assert.equal(ok.size,18);a.next.onclick();assert.equal(a.list.children[0]['aria-pressed'],'true');a.prev.onclick();assert.equal(a.list.children[17]['aria-pressed'],'true')
actions.forEach(b=>{b.onclick();assert.equal(a.scene.style['--p'],b.dataset.percent+'%')})
a.ratio.oninput({target:{value:'53'}});assert.equal(a.scene.style['--p'],'53%')
console.log(ok.size,'angles, navigation, légendes et balayage vérifiés')


a.scene.keydown({key:"PageDown",preventDefault(){}})
assert.equal(a.list.children[0]['aria-pressed'],'true')
a.scene.keydown({key:"PageUp",preventDefault(){}})
assert.equal(a.list.children[17]['aria-pressed'],'true')
assert.notEqual(a.scene.style['--aspect'],undefined)
for(const [,f] of h.matchAll(/(?:src|href|poster)="([^"]+)"/g)){
  if(f[0]!=='#')assert(fs.existsSync(f),f)
}
