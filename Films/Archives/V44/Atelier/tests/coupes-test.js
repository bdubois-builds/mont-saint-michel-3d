const fs=require("fs"),assert=require("assert");
const e={},html=fs.readFileSync('Coupes.html','utf-8')
const options=[...html.matchAll(/data-ligne="(\d+)"/g)].map(t=>({dataset:{ligne:t[1]},setAttribute(k,v){this[k]=v}}))
const document={getElementById(i){return e[i]??(e[i]={value:i==='ligne'?'270':'0',setAttribute(k,v){this[k]=v}})},querySelectorAll(){return options}}
eval(html.split('<script>')[1].split('</script>')[0]+';assert(old.length===480000&&now.length===480000);')
for (const el of options) {
 el.onclick()
 console.log(e.ordinate.textContent,e.nombre.textContent)
 const n=parseInt(e.nombre.textContent)
 let j=0
 for(const vol of ['21','22']){e.bande.value=vol;e.bande.onchange();j+=parseInt(e.nombre.textContent)}
 assert(n===j)
 e.bande.value='0'
}
for(let i=0;i<800;i++){
 e.ligne.value=i;e.ligne.oninput()
 assert(e.coupe.innerHTML.includes('<path d="M')&&!e.coupe.innerHTML.match(/NaN|undefined|Infinity/))
}
console.log("800 profils valides")
