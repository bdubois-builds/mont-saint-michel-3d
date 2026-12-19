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
 const p=a.new.src.replace('V56-','V55-')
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

assert.equal(a.zones.children.length,6)
for (const [key,s] of [['couleur','Analyse-Couleur'],['relief','Analyse-Relief'],['essai','Accord-Logis'],['jour','V56-Logis']]){
 a[key].onclick()
 assert.equal(a.analyse.src,'Images/'+s+'.jpg')
 assert.equal(a[key]['aria-pressed'],'true')
 assert(fs.statSync(a.analyse.src).size>5000)
}
a.zones.hidden=true
a.reperes.onclick()
assert.equal(a.zones.hidden,false)
a.reperes.onclick()
assert.equal(a.zones.hidden,true)
console.log('Trois passes de matière et six zones témoins vérifiées')

let n=0
for(const b of a.list.children){
 b.onclick()
 if(a.accord.hidden)continue
 n++
 a.accord.onclick()
 assert(a.new.src.startsWith('Images/Accord-'))
 assert.equal(a.old.src,a.new.src.replace('Accord-','V56-'))
 assert(fs.statSync(a.new.src).size>50000)
 assert.equal(a.open.href,a.new.src)
 a.accord.onclick()
 assert(a.new.src.startsWith('Images/V56-'))
}
assert.equal(n,4)
console.log('Quatre vues à matériau variable vérifiées')
