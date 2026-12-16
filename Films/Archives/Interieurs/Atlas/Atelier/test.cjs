// Test sans réseau. Vérifie les calculs à l'écran sur le fichier autonome publié.
const fs=require('node:fs'), assert=require('node:assert/strict'), vm=require('node:vm')
const html=fs.readFileSync(require('node:path').join(__dirname,'../Comparer.html'),'utf8')
const script=html.split('<script>')[1].split('</script>')[0]
assert(!html.match(/%%(?:DATA|RAW|GH)%%/))
const zone=new Proxy({},{get:(obj,k)=>obj[k]||(()=>{})})
const cases=Object.fromEntries([...html.matchAll(/ id="([^"]+)"/g)].map(a=>[a[1],{style:{},checked:a[1]==='points'}]))
Object.assign(cases.plan,{clientWidth:920,clientHeight:570,getContext:()=>zone,setPointerCapture(){},getBoundingClientRect:()=>({left:0,top:0})})
cases.choix.add=()=>{}
cases.dosage.value=54
const niveaux=[0,2,5,8].map(n=>({dataset:{n},setAttribute(){}}))
const document={getElementById:id=>cases[id],querySelectorAll:()=>niveaux}
const location={hash:'#C17'},history={replaceState(a,b,c){location.hash=c}}
class Image {set src(s){assert(s.startsWith('data:image/jpeg;base64,/9j'));this.naturalWidth=1}}
const test=`
assert.equal(f.id,'C17')
assert.equal(fiches.length,12)
let total=0
fiches.forEach((g,j)=>{
 choix.value=j;choix.onchange();archive.onload()
 assert.equal(location.hash,'#'+g.id)
 assert.equal(trace.length,g.points.length)
 assert(g.coins.flat().every(Number.isFinite))
 assert(trace.flat().every(Number.isFinite))
 assert(dessins[g.geo].Architecture.length>0)
 assert(dessins[g.focal].Architecture.length>0)
 assert(pm>0 && Number.isFinite(pm))
 total+=trace.length
 el('tout').onclick()
 el('plus').onclick();el('moins').onclick()
 el('cote').checked=true;el('cote').onchange()
 el('points').checked=false;el('points').onchange();assert.equal(trace.length,0)
 el('points').checked=true;el('points').onchange()
})
assert.equal(total,150)
voir(0)
const [x,y]=ecran(f.points.find(pt=>pt[5]==='PO1'))
let ev={clientX:x,clientY:y,pointerId:1}
pl.onpointerdown(ev);pl.onpointerup(ev)
assert(el('note').textContent.includes('PO1'))
for(const v of [0,100,54]){el('dosage').value=v;el('dosage').oninput()}
el('degre').onclick();assert.equal(location.hash,'#Descente');assert.equal(f.trajet.length,2)
el('nord').onclick()
assert.equal(location.hash,'#Trente-Cierges')
assert.equal(f.id,'C16');assert.equal(f.sondes.length,243)
assert.equal(f.sondes.filter(a=>a[2]).length,87)
for(const [a,b] of f.sondes){const [x,y]=ecran([a,b]);assert(x>=0&&y>=0&&x<=w&&y<=h)}
pl.clientWidth=330;pl.clientHeight=380;window.onresize()
location.hash='#G134O';window.onhashchange()
assert.equal(f.id,'G134O');assert.equal(el('profondeur').style.display,'none')
`
vm.runInNewContext(script+test,{window:{devicePixelRatio:1},Image,document,location,history,assert,Option:class{}})
console.log('Lecteur autonome · 12 planches, 150 repères, sélection du portail, calques, 243 sondes et liens directs contrôlés dans un DOM simulé.')
