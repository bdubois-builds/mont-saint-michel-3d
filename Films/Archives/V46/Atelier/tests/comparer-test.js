const assert=require('assert'),fs=require('fs'),e={};
const page=fs.readFileSync('Comparer.html','utf8');
const boutonsTest=[...page.matchAll(/data-shot="(\w+)"/g)].map(m=>({dataset:{shot:m[1]},setAttribute(k,v){this[k]=v}}))
const document={getElementById(id){return e[id]??(e[id]={style:{}})},querySelectorAll(){return boutonsTest}};
eval(page.split('<script>')[1].split('</script>')[0]);
assert(boutonsTest.length===5);
for(let i=0;i<5;i++){
 boutonsTest[i].onclick();assert(boutonsTest.filter(b=>b['aria-pressed']==='true').length===1);
 assert(e.slider.hidden===(i>1)&&e.full.href===e.new.src);
 if(!process.argv.includes('--pre'))assert(fs.existsSync(e.new.src));
 if(i<2){assert(fs.existsSync(e.old.src));for(const v of [0,15,85,100]){e.slider.value=v;e.slider.oninput();assert(e.split.style.left===v+'%'&&e.old.style.clipPath==='inset(0 '+(100-v)+'% 0 0)')}}
}
console.log('5 vues et 2 comparaisons validées');
