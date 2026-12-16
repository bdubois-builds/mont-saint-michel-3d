// Contrôle du lecteur autonome sous Node, sans accès réseau.
const assert=require('node:assert/strict'),fs=require('node:fs'),vm=require('node:vm')
const h=fs.readFileSync(require('node:path').join(__dirname,'../Parcours.html'),'utf8')
const code=h.split('<script>')[1].split('</script>')[0]
const create=tag=>({children:[],tagName:tag.toUpperCase(),setAttribute(k,v){this[k]=v;if(k==='id')id[v]=this},append(c){this.children.push(c)},replaceChildren(){this.children=[]},showModal(){this.open=true},close(){this.open=false}})
const id=Object.fromEntries([...h.matchAll(/<(\w+)[^>]* id="(\w+)"/g)].map(x=>[x[2],create(x[1])]))
const document={getElementById:k=>id[k],createElement:create,createElementNS:(_,tag)=>create(tag)}
const location={hash:'#vue-01'},history={replaceState(a,b,s){location.hash=s}}
const context=vm.createContext({document,location,history,Image:class{}})
id.section.value='Plan';id.fond.value='C16';id.opacity.value='49'
vm.runInContext(code,context)
assert.equal(id.vignettes.children.length,10);assert.equal(id.titre.textContent,'Face au chevet')
const sources=new Set()
for(let i=0;i<10;i++){
 id.vignettes.children[i].onclick()
 assert(id.vue.src.startsWith('data:image/jpeg;base64,/9j/'));sources.add(id.vue.src)
 assert(id.ordre.textContent.includes(String(i+1).padStart(2,'0')))
 id.zoom.onclick();assert(id.plein.open);id.fermer.onclick();assert(!id.plein.open)
}
assert.equal(sources.size,10)
id.next.onclick();assert.equal(location.hash,'#vue-09')
document.onkeydown({key:'ArrowLeft',target:id.vue});assert.equal(location.hash,'#vue-08')
id.map.children.at(-5).onclick();assert.equal(location.hash,'#vue-01')
for(const sel of ['Plan','Sol','Colonne','Passage','Abside','Baie']){
 id.section.value=sel;id.section.onchange()
 for(const fond of ['C16','D148','G392','']){
    id.fond.value=fond;id.fond.onchange()
    assert(id.compare.children.filter(g=>g.tagName==='PATH').every(g=>!String(g.d).match(/undefined|NaN|Infinity/)))
    assert.equal(id.choix.hidden,!['Plan','Sol'].includes(sel))
    assert.equal(!!id.compare.children.find(n=>n.tagName==='IMAGE'),!!fond&&!id.choix.hidden)
    id.opacity.value='34';id.opacity.oninput()
    assert.equal(id.calque.opacity,.34)
 }
}
console.log('10 vues, navigation, agrandissement et 24 combinaisons de plans validés')
