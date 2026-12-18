const fs=require("fs"),assert=require("assert");
const e={},document={getElementById(i){return e[i]??(e[i]={style:{setProperty(k,v){this[k]=v}},value:0,options:[],add(a){this.options.push(a)},querySelector(){return this},setAttribute(k,v){this[k]=v},setPointerCapture(){},getBoundingClientRect(){return {width:650,left:50}}})}};
function Option(n,i){return {name:n,value:i}}
let html=fs.readFileSync('Comparer.html','utf-8')
eval(html.split('<script>')[1].split('</script>')[0])
assert.equal(e.choix.options.length,6)
for(let i=0;i<6;i++) {
 e.choix.value=i;e.choix.onchange()
 for(let n of ['pre','post'])assert(fs.existsSync(e[n].src))
 e.g.onclick();assert.equal(e.coupe.style['--c'],'100%')
 e.d.onclick();assert.equal(e.coupe.style['--c'],'0%')
 e.coupe.onpointerdown({clientX:375,pointerId:1});assert.equal(e.coupe.style['--c'],'50%')
 console.log(e.pre.src,e.note.textContent.slice(0,22))
}
