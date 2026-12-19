const assert=require('assert'),fs=require('fs');
const window={devicePixelRatio:2,addEventListener(){}},e={};
let points=0;
const ctx={scale(){},beginPath(){},moveTo(){},lineTo(){},stroke(){},fill(){},fillText(){},arc(x,y,r){assert(isFinite(x)&&isFinite(y)&&r>0);points++}}
const document={getElementById(i){return e[i]??(e[i]={value:({rot:-16,inc:24,zoom:112,band:0})[i],clientWidth:840,clientHeight:480,getContext(){return ctx},setPointerCapture(){},hasPointerCapture(){return true}})}}
const html=fs.readFileSync('Releve.html','utf8')
eval(html.split('<script>')[1].split('</script>')[0])
for(const key of ['plan','face','vue']){
 e[key].onclick()
 for(const [k,w,z]of [[0,73,83],[21,48,45],[22,25,38]]){
    e.band.value=k;e.band.oninput()
    assert.equal(e.nb.textContent,w+' à l’ouest · '+z+' à l’est')
 }
}
e.nuage.onpointerdown({clientX:0,clientY:30,pointerId:1})
e.nuage.onpointermove({clientX:700,clientY:530,pointerId:1})
assert.equal(e.inc.value,90);assert(points>2000)
console.log('3 angles et 3 sélections de bandes, rotation et projections vérifiés')
