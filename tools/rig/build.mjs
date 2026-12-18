import * as esbuild from 'esbuild'
import path from 'node:path'
const shim=path.resolve('rig/flight-shim.js')
await esbuild.build({
  entryPoints:['rig/entry.js'],bundle:true,format:'esm',minify:true,outfile:'../site/js/rig.js',
  nodePaths:[path.resolve('node_modules')],
  banner:{js:'/* Eagle rig from CDMX Eagle by nim442, MIT License, https://github.com/nim442/cdmx-eagle */'},
  plugins:[{name:'shim',setup(b){b.onResolve({filter:/flight\.js$/},a=>a.path.endsWith('../flight.js')?{path:shim}:undefined)}}],
  metafile:true
}).then(r=>{for(const [k,v] of Object.entries(r.metafile.inputs))console.log(v.bytes,k)})
