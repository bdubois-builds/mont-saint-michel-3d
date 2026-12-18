// The bay of Mont-Saint-Michel: sky, light, IGN terrain, orthophotos, tide water and the scan's shading.
// Frame: x = east, y = altitude NGF-IGN69, z = south (-north). Origin: Lambert-93 (367 760, 6 846 810).
import * as THREE from 'three'
import {fetchBytes} from './packed.js'

const ASSETS = new URL('../assets/', import.meta.url)
const smoothstep = (a, b, x) => { const t = Math.min(1, Math.max(0, (x - a) / (b - a))); return t * t * (3 - 2 * t) }

// ---------------------------------------------------------------- light and atmosphere
export const LIGHTS = {
  soir:  {az: 248, el: 17, sun: [1.0, .78, .55], sunI: 3.1, zenith: [.13, .27, .55], horizon: [.92, .80, .66], fog: 1.15e-4, haze: [.88, .78, .66]},
  jour:  {az: 200, el: 48, sun: [1.0, .95, .88], sunI: 3.4, zenith: [.15, .33, .68], horizon: [.70, .78, .86], fog: 7.5e-5, haze: [.74, .80, .87]},
  matin: {az: 112, el: 13, sun: [1.0, .82, .66], sunI: 2.8, zenith: [.16, .28, .52], horizon: [.86, .82, .80], fog: 6.5e-4, falloff: 1 / 70, haze: [.84, .82, .80], clouds: .25},
  nuit:  {az: 150, el: 38, sun: [.62, .72, 1.0], sunI: .22, zenith: [.004, .007, .018], horizon: [.018, .024, .042], fog: 9e-5, haze: [.022, .027, .045], night: 1, clouds: .3},
}

export function createAtmosphere() {
  const u = {
    sunDir: {value: new THREE.Vector3(0, 1, 0)},
    sunColor: {value: new THREE.Color()},
    zenithColor: {value: new THREE.Color()},
    horizonColor: {value: new THREE.Color()},
    hazeColor: {value: new THREE.Color()},
    fogDensity: {value: 1e-4},
    fogFalloff: {value: 1 / 420},
    time: {value: 0},
    tide: {value: 3.0},
    exposure: {value: 1.0},
    cloudCover: {value: .45},
    night: {value: 0},
    mountShadow: {value: null},
    mountShadowMatrix: {value: new THREE.Matrix4()},
    mountShadowOn: {value: 0},
    mountShadowTexel: {value: 1 / 4096},
  }
  let preset = 'soir'
  function set(name) {
    preset = name
    const L = LIGHTS[name]
    const az = THREE.MathUtils.degToRad(L.az), el = THREE.MathUtils.degToRad(L.el)
    u.sunDir.value.set(Math.cos(el) * Math.sin(az), Math.sin(el), -Math.cos(el) * Math.cos(az)).normalize()
    u.sunColor.value.setRGB(...L.sun).multiplyScalar(L.sunI)
    u.zenithColor.value.setRGB(...L.zenith)
    u.horizonColor.value.setRGB(...L.horizon)
    u.hazeColor.value.setRGB(...L.haze)
    u.fogDensity.value = L.fog
    u.fogFalloff.value = L.falloff || 1 / 420
    u.night.value = L.night || 0
    u.cloudCover.value = L.clouds ?? .45
  }
  set(preset)
  return {uniforms: u, set, get preset() { return preset }}
}

export const ATMOS = /* glsl */`
uniform vec3 sunDir;
uniform vec3 sunColor;
uniform vec3 zenithColor;
uniform vec3 horizonColor;
uniform vec3 hazeColor;
uniform float fogDensity;
uniform float fogFalloff;
uniform float time;
uniform float tide;
uniform float exposure;
uniform float cloudCover;
uniform float night;
uniform sampler2DShadow mountShadow;
uniform mat4 mountShadowMatrix;
uniform float mountShadowOn;
uniform float mountShadowTexel;
float hash12(vec2 p){vec3 p3=fract(vec3(p.xyx)*.1031);p3+=dot(p3,p3.yzx+33.33);return fract((p3.x+p3.y)*p3.z);}
float vnoise(vec2 p){vec2 i=floor(p),f=fract(p);vec2 u=f*f*(3.-2.*f);
  return mix(mix(hash12(i),hash12(i+vec2(1,0)),u.x),mix(hash12(i+vec2(0,1)),hash12(i+vec2(1,1)),u.x),u.y);}
float fbm(vec2 p){float s=0.,a=.5;for(int i=0;i<5;i++){s+=a*vnoise(p);p=mat2(1.6,1.2,-1.2,1.6)*p;a*=.5;}return s;}
// Sky radiance without the sun disk. Shared by the dome, reflections and haze so they agree.
vec3 skyRadiance(vec3 d){
  float y=d.y;
  float h=pow(1.-clamp(y,0.,1.),4.);
  vec3 col=mix(zenithColor,horizonColor,h);
  float mu=max(dot(d,sunDir),0.);
  float low=1.-smoothstep(.0,.5,sunDir.y);
  col+=sunColor*(.045*pow(mu,6.)+.14*pow(mu,48.)+.9*pow(mu,900.))*(.55+.45*h);
  col=mix(col,col*vec3(1.08,.95,.86),low*h*.6);
  if(y<0.)col=mix(horizonColor,hazeColor*.55,smoothstep(0.,-.3,y));
  return col;
}
// One cloud deck 1.8 km up, anchored to the bay: the sky shows it, the ground receives its shadow.
const float CLOUD_H=1800.;
float cloudDensity(vec2 xz){
  vec2 p=xz/2600.+vec2(time*.0038,time*.0013);
  float c=fbm(p)+.35*(vnoise(p*7.3-time*.004)-.5)+.55*(vnoise(p*.21+3.7)-.5);
  return smoothstep(.62-cloudCover*.3,.9-cloudCover*.25,c);
}
float cloudShadow(vec3 wp){
  vec2 q=wp.xz+sunDir.xz/max(sunDir.y,.1)*(CLOUD_H-wp.y);
  return 1.-.72*cloudDensity(q);
}
// The Mont's own shadow, from a light-space depth map rendered once per light.
float mountLight(vec3 wp,vec3 n){
  if(mountShadowOn<.5)return 1.;
  vec4 sc=mountShadowMatrix*vec4(wp+n*.22,1.);
  vec3 c=sc.xyz/sc.w;
  if(c.x<0.||c.y<0.||c.x>1.||c.y>1.||c.z>1.)return 1.;
  float z=c.z-.00006,t=mountShadowTexel*1.2;
  float s=texture(mountShadow,vec3(c.xy+vec2(-t,-t),z))+texture(mountShadow,vec3(c.xy+vec2(t,-t),z))
         +texture(mountShadow,vec3(c.xy+vec2(-t,t),z))+texture(mountShadow,vec3(c.xy+vec2(t,t),z));
  return s*.25;
}
vec3 hazeRadiance(vec3 d){
  float mu=max(dot(normalize(vec3(d.x,0.,d.z)),normalize(vec3(sunDir.x,0.,sunDir.z))),0.);
  return hazeColor*(.9+.1*d.y)+sunColor*.05*pow(mu,5.)*(1.-sunDir.y);
}
vec3 applyAtmosphere(vec3 col,vec3 wp){
  vec3 v=wp-cameraPosition;
  float d=length(v);
  vec3 dir=v/max(d,1e-3);
  float h0=max(cameraPosition.y,0.),h1=max(wp.y,0.);
  float k=fogFalloff,dh=h1-h0;
  float fh=abs(dh)>.5?(exp(-k*h0)-exp(-k*h1))/(k*dh):exp(-k*h0);
  float od=fogDensity*d*fh;
  float ext=exp(-od);
  return col*ext+hazeRadiance(dir)*(1.-ext);
}
`

// ---------------------------------------------------------------- data
function undelta(bytes, n) {
  const d = new Uint16Array(bytes.buffer, bytes.byteOffset, n * n)
  const out = new Float32Array(n * n)
  for (let r = 0; r < n; r++) {
    let acc = 0
    for (let c = 0; c < n; c++) { acc = (acc + d[r * n + c]) & 0xffff; out[r * n + c] = acc / 100 - 30 }
  }
  return out
}
function grid(arr, n, half) {
  const cell = 2 * half / n
  return (x, z) => {
    let c = (x + half) / cell - .5, r = (z + half) / cell - .5
    c = Math.min(n - 1.001, Math.max(0, c)); r = Math.min(n - 1.001, Math.max(0, r))
    const c0 = c | 0, r0 = r | 0, fc = c - c0, fr = r - r0
    const i = r0 * n + c0
    return (arr[i] * (1 - fc) + arr[i + 1] * fc) * (1 - fr) + (arr[i + n] * (1 - fc) + arr[i + n + 1] * fc) * fr
  }
}
function halfTexture(arr, n) {
  const h = new Uint16Array(arr.length)
  for (let i = 0; i < arr.length; i++) h[i] = THREE.DataUtils.toHalfFloat(arr[i])
  const t = new THREE.DataTexture(h, n, n, THREE.RedFormat, THREE.HalfFloatType)
  t.magFilter = t.minFilter = THREE.LinearFilter
  t.wrapS = t.wrapT = THREE.ClampToEdgeWrapping
  t.needsUpdate = true
  return t
}

export async function loadBayData(tier) {
  const tex = (name) => new Promise((ok, ko) => new THREE.TextureLoader().load(new URL(name, ASSETS).href, t => {
    t.flipY = false; t.colorSpace = THREE.SRGBColorSpace; t.anisotropy = 8
    t.wrapS = t.wrapT = THREE.ClampToEdgeWrapping; ok(t)
  }, undefined, ko))
  const q = tier === 'hd' ? 'hd' : 'sd'
  const [far, near, mask, dsm, oFar, oMid, oNear] = await Promise.all([
    fetchBytes(new URL('h_far_dem.png', ASSETS).href), fetchBytes(new URL('h_near_dem.png', ASSETS).href),
    fetchBytes(new URL('island_mask_dat.png', ASSETS).href), fetchBytes(new URL('island_dsm_dat.png', ASSETS).href),
    tex(`ortho_far_${q}.webp`), tex(`ortho_mid_${q}.webp`), tex(`ortho_near_${q}.webp`)])
  const hFar = undelta(far, 1200), hNear = undelta(near, 1000)
  const dsmArr = new Float32Array(320 * 320)
  const dv = new Uint16Array(dsm.buffer, dsm.byteOffset, 320 * 320)
  for (let i = 0; i < dsmArr.length; i++) dsmArr[i] = dv[i] / 100 - 30
  const maskArr = new Float32Array(320 * 320)
  for (let i = 0; i < maskArr.length; i++) maskArr[i] = mask[i] / 8
  const sFar = grid(hFar, 1200, 15000), sNear = grid(hNear, 1000, 2000)
  const sMask = grid(maskArr, 320, 160), sDsm = grid(dsmArr, 320, 160)
  // Ground height seen by the terrain mesh (no island: the scan covers it).
  function terrain(x, z) {
    const m = Math.max(Math.abs(x), Math.abs(z))
    const w = 1 - smoothstep(1700, 1960, m)
    let h = w > 0 ? sFar(x, z) * (1 - w) + sNear(x, z) * w : sFar(x, z)
    if (m < 160) h -= 4 * smoothstep(1.5, 8, sMask(x, z))
    return h
  }
  // Solid surface for flight collisions (terrain or the scan's highest point in the cell).
  function solid(x, z) {
    const m = Math.max(Math.abs(x), Math.abs(z))
    const w = 1 - smoothstep(1700, 1960, m)
    const h = w > 0 ? sFar(x, z) * (1 - w) + sNear(x, z) * w : sFar(x, z)
    if (m < 159 && sMask(x, z) > .5) return Math.max(h - 4, sDsm(x, z))
    return h
  }
  const maskTex = new THREE.DataTexture(mask, 320, 320, THREE.RedFormat, THREE.UnsignedByteType)
  maskTex.magFilter = maskTex.minFilter = THREE.LinearFilter; maskTex.needsUpdate = true
  return {
    terrain, solid, hFarTex: halfTexture(hFar, 1200), hNearTex: halfTexture(hNear, 1000), maskTex,
    ortho: {far: oFar, mid: oMid, near: oNear}
  }
}

// ---------------------------------------------------------------- shared GLSL for the ground
const GROUND = /* glsl */`
uniform sampler2D hFar;
uniform sampler2D hNear;
uniform sampler2D islandMask;
uniform sampler2D orthoFar;
uniform sampler2D orthoMid;
uniform sampler2D orthoNear;
float islandDepth(vec2 xz){ // metres inside the scan footprint, saturates at 32
  vec2 uv=(xz+160.)/320.;
  if(any(lessThan(uv,vec2(0.)))||any(greaterThan(uv,vec2(1.))))return 0.;
  return texture2D(islandMask,uv).r*32.;
}
float groundHeight(vec2 xz){
  float far=texture2D(hFar,(xz+15000.)/30000.).r;
  float m=max(abs(xz.x),abs(xz.y));
  float w=1.-smoothstep(1700.,1960.,m);
  float h=far;
  if(w>0.)h=mix(far,texture2D(hNear,(xz+2000.)/4000.).r,w);
  return h;
}
vec3 orthoColor(vec2 xz){
  float m=max(abs(xz.x),abs(xz.y));
  vec3 c=texture2D(orthoFar,(xz+15000.)/30000.).rgb;
  if(m<4000.){c=mix(c,texture2D(orthoMid,(xz+4000.)/8000.).rgb,1.-smoothstep(3500.,3950.,m));}
  if(m<1000.){c=mix(c,texture2D(orthoNear,(xz+1000.)/2000.).rgb,1.-smoothstep(860.,985.,m));}
  return c;
}
vec3 seabedColor(vec2 xz,float h){
  vec3 c=orthoColor(xz);
  float white=smoothstep(.82,.95,min(c.r,min(c.g,c.b)));
  return mix(c,vec3(.30,.31,.28),white*smoothstep(-1.,-4.,h));
}
`

function lightsMaterial({vertexShader, fragmentShader, uniforms, atmos, extra = {}}) {
  const m = new THREE.ShaderMaterial({
    uniforms: THREE.UniformsUtils.merge([THREE.UniformsLib.lights, uniforms || {}]),
    vertexShader, fragmentShader, lights: true, ...extra
  })
  Object.assign(m.uniforms, atmos.uniforms)
  return m
}

// ---------------------------------------------------------------- sky dome
export function createSky(atmos) {
  const m = new THREE.ShaderMaterial({
    uniforms: {...atmos.uniforms},
    vertexShader: `varying vec3 vDir;
      void main(){vDir=position;vec4 p=projectionMatrix*modelViewMatrix*vec4(position,1.);gl_Position=p.xyww;}`,
    fragmentShader: ATMOS + `varying vec3 vDir;
      void main(){
        vec3 d=normalize(vDir);
        vec3 col=skyRadiance(d);
        float mu=dot(d,sunDir);
        col+=sunColor*mix(14.,40.,night)*smoothstep(mix(.99985,.99993,night),mix(.99995,.99998,night),mu);
        if(night>0.&&d.y>0.){
          vec3 q=d*420.;vec3 cell=floor(q);vec3 f=fract(q)-.5;
          float h=hash12(cell.xy+cell.z*17.31);
          float star=step(.985,h)*smoothstep(.13,.0,length(f))*(.4+3.*fract(h*91.7));
          col+=vec3(.85,.9,1.)*star*night*smoothstep(.0,.25,d.y)*.6;
          col+=vec3(.05,.06,.1)*.05*night*(1.-smoothstep(.0,.6,d.y));
        }
        if(d.y>.004){
          float tt=(CLOUD_H-cameraPosition.y)/d.y;
          vec2 P=cameraPosition.xz+d.xz*tt;
          float dens=cloudDensity(P)*smoothstep(.0,.09,d.y)*(1.-smoothstep(30000.,60000.,tt));
          float self=cloudDensity(P+sunDir.xz*380.);
          float lit=1.-.62*self;
          vec3 shade=mix(horizonColor*.55+zenithColor*.35,horizonColor*.9,.4);
          vec3 cloud=mix(shade,sunColor*.42+zenithColor*.35,lit);
          float rim=pow(max(mu,0.),10.)*(1.-dens);
          cloud+=sunColor*(.55*rim+.08*pow(max(mu,0.),3.));
          col=mix(col,cloud,dens*.92);
        }
        col=mix(col,hazeRadiance(d),smoothstep(.06,-.02,d.y)*.85);
        gl_FragColor=vec4(col*exposure,1.);
        #include <tonemapping_fragment>
        #include <colorspace_fragment>
      }`,
    side: THREE.BackSide, depthWrite: false
  })
  const mesh = new THREE.Mesh(new THREE.SphereGeometry(1, 64, 32), m)
  mesh.scale.setScalar(90000)
  mesh.frustumCulled = false
  mesh.renderOrder = -10
  mesh.onBeforeRender = (r, s, cam) => mesh.position.copy(cam.position)
  return mesh
}

// ---------------------------------------------------------------- terrain
function polarGrid(nTheta, rMax, inner = 6) {
  const radii = [0]
  const rs = nTheta * 4 / (2 * Math.PI)
  for (let r = inner; r < rs; r += inner) radii.push(r)
  for (let r = rs; r < rMax; r *= 1 + 2 * Math.PI / nTheta) radii.push(r)
  radii.push(rMax)
  const nr = radii.length
  const pos = new Float32Array((1 + (nr - 1) * nTheta) * 3)
  let v = 1
  for (let i = 1; i < nr; i++) for (let j = 0; j < nTheta; j++, v++) {
    const a = (j + (i % 2) * .5) / nTheta * Math.PI * 2
    pos[v * 3] = Math.cos(a) * radii[i]; pos[v * 3 + 2] = Math.sin(a) * radii[i]
  }
  const idx = []
  for (let j = 0; j < nTheta; j++) idx.push(0, 1 + (j + 1) % nTheta, 1 + j)
  for (let i = 1; i < nr - 1; i++) {
    const a0 = 1 + (i - 1) * nTheta, b0 = 1 + i * nTheta
    for (let j = 0; j < nTheta; j++) {
      const j1 = (j + 1) % nTheta
      if (i % 2) { idx.push(a0 + j, a0 + j1, b0 + j); idx.push(a0 + j1, b0 + j1, b0 + j) }
      else { idx.push(a0 + j, b0 + j1, b0 + j); idx.push(a0 + j, a0 + j1, b0 + j1) }
    }
  }
  const g = new THREE.BufferGeometry()
  g.setAttribute('position', new THREE.BufferAttribute(pos, 3))
  g.setIndex(idx)
  return g
}

export function createTerrain(data, atmos, tier) {
  const g = polarGrid(tier === 'hd' ? 560 : 360, 30000)
  const p = g.attributes.position.array
  for (let i = 0; i < p.length; i += 3) p[i + 1] = data.terrain(p[i], p[i + 2])
  g.computeVertexNormals()
  g.computeBoundingSphere()
  const m = lightsMaterial({
    atmos,
    uniforms: {
      hFar: {value: data.hFarTex}, hNear: {value: data.hNearTex}, islandMask: {value: data.maskTex},
      orthoFar: {value: data.ortho.far}, orthoMid: {value: data.ortho.mid}, orthoNear: {value: data.ortho.near},
    },
    vertexShader: `#include <common>
      #include <shadowmap_pars_vertex>
      varying vec3 vWorld;varying vec3 vN;
      void main(){
        vec4 worldPosition=modelMatrix*vec4(position,1.);
        vWorld=worldPosition.xyz;vN=normal;
        vec3 transformedNormal=normalMatrix*normal;
        gl_Position=projectionMatrix*viewMatrix*worldPosition;
        #include <shadowmap_vertex>
      }`,
    fragmentShader: `#include <common>
      #include <packing>
      #include <lights_pars_begin>
      #include <shadowmap_pars_fragment>
      #include <shadowmask_pars_fragment>
      ` + ATMOS + GROUND + `
      varying vec3 vWorld;varying vec3 vN;
      void main(){
        vec2 xz=vWorld.xz;
        float h=vWorld.y;
        vec3 n=normalize(vN);
        vec3 V=normalize(cameraPosition-vWorld);
        float dist=length(cameraPosition-vWorld);
        vec3 alb=seabedColor(xz,h);
        // Close up, the 0.5 m photo needs grain and ripples.
        float near=1.-smoothstep(25.,160.,dist);
        float sandy=smoothstep(8.5,7.,h);
        if(near>0.){
          float r=vnoise(xz*vec2(.9,2.3)+vnoise(xz*.21)*3.);
          float g=vnoise(xz*7.);
          alb*=1.+near*(.10*(r-.5)+.08*(g-.5));
          n=normalize(n+near*sandy*vec3(.10*(r-.5),0.,.16*(vnoise(xz*vec2(.9,2.3)+vec2(.37,0.)+vnoise(xz*.21)*3.)-r)));
        }
        // Wet sand below the last high water; a mirror where the sea has just left.
        float above=h-tide;
        float intertidal=smoothstep(7.6,6.2,h);
        float wet=max(intertidal*.42,1.-smoothstep(.02,1.1,above));
        wet*=step(-.3,above);
        alb*=mix(1.,.58,wet);
        float sun=max(dot(n,sunDir),0.);
        float flt=max(sunDir.y,.05);
        vec3 col=alb*(.86+.30*(sun-flt)/max(flt,.25));
        float sh=getShadowMask();
        float ms=mountLight(vWorld,n);
        float cs=cloudShadow(vWorld);
        float light=min(sh,ms)*cs;
        col*=mix(vec3(.50,.55,.66),vec3(1.),light);
        sh=light;
        if(night>0.){
          float dm=length(xz-vec2(2.5,13.5));
          col=col*mix(1.,.045,night)+night*alb*vec3(1.,.6,.3)*(.55*exp(-dm/70.)+.12*exp(-dm/260.));
        }
        // reflections on the wet sand
        vec3 wn=normalize(n+vec3(.03*(vnoise(xz*.6+time*.05)-.5),0.,.03*(vnoise(xz*.6+7.3)-.5)));
        vec3 R=reflect(-V,wn);
        float f=.02+.98*pow(1.-max(dot(wn,V),0.),5.);
        float mirror=wet*wet*smoothstep(.9,.05,above);
        vec3 refl=skyRadiance(R)+sunColor*8.*pow(max(dot(R,sunDir),0.),220.)*sh;
        col=mix(col,refl,clamp(f*mirror*1.2,0.,.85));
        col=applyAtmosphere(col*exposure,vWorld);
        gl_FragColor=vec4(col,1.);
        #include <tonemapping_fragment>
        #include <colorspace_fragment>
      }`
  })
  const mesh = new THREE.Mesh(g, m)
  mesh.receiveShadow = true
  mesh.name = 'terrain'
  return mesh
}

// ---------------------------------------------------------------- scan of the Mont
export function scanMaterialFactory(atmos, data) {
  const shared = {
    islandMask: {value: data.maskTex}, orthoNear: {value: data.ortho.near}, orthoMid: {value: data.ortho.mid},
    orthoFar: {value: data.ortho.far}, hFar: {value: data.hFarTex}, hNear: {value: data.hNearTex}
  }
  return () => {
    const m = lightsMaterial({
      atmos,
      uniforms: {map: {value: null}, uvTransform: {value: new THREE.Matrix3()}},
      vertexShader: `#include <common>
        #include <shadowmap_pars_vertex>
        attribute float npack;
        uniform mat3 uvTransform;
        varying vec2 vUv;varying vec3 vWorld;varying vec3 vN;
        vec3 octDecode(float p){
          float a=floor(p/256.),b=p-a*256.;
          vec2 e=vec2(a,b)/255.*2.-1.;
          vec3 n=vec3(e.x,1.-abs(e.x)-abs(e.y),e.y);
          if(n.y<0.){n.xz=(1.-abs(n.zx))*vec2(n.x>=0.?1.:-1.,n.z>=0.?1.:-1.);}
          return normalize(n);
        }
        void main(){
          vUv=(uvTransform*vec3(uv,1.)).xy;
          vec4 worldPosition=modelMatrix*vec4(position,1.);
          vWorld=worldPosition.xyz;
          vN=octDecode(npack);
          vec3 transformedNormal=mat3(viewMatrix)*vN;
          gl_Position=projectionMatrix*viewMatrix*worldPosition;
          #include <shadowmap_vertex>
        }`,
      fragmentShader: `#include <common>
        #include <packing>
        #include <lights_pars_begin>
        #include <shadowmap_pars_fragment>
        #include <shadowmask_pars_fragment>
        ` + ATMOS + GROUND + `
        uniform sampler2D map;
        varying vec2 vUv;varying vec3 vWorld;varying vec3 vN;
        void main(){
          vec3 tex=texture2D(map,vUv).rgb;
          vec3 n=normalize(vN);
          float sh=min(getShadowMask(),mountLight(vWorld,n))*cloudShadow(vWorld);
          float lit=max(dot(n,sunDir),0.)*sh;
          float sky=.5+.5*n.y;
          vec3 col=tex*(.44*mix(vec3(.86,.9,1.05),vec3(1.),sh)+.14*sky+.70*lit*vec3(1.,.95,.86));
          if(night>0.){
            // the floodlit Mont: warm light from below, strongest on the abbey's outward walls
            vec2 rad=normalize(vWorld.xz-vec2(2.5,13.5)+1e-3);
            float out_=max(dot(normalize(n.xz+1e-4),rad),0.)*(1.-abs(n.y));
            float h=vWorld.y;
            float abbey=smoothstep(52.,70.,h)*(1.-smoothstep(150.,160.,h));
            float walls=smoothstep(4.,9.,h)*(1.-smoothstep(28.,40.,h));
            float flood=(1.15*abbey+.55*walls)*(.25+.75*out_)+.18*smoothstep(150.,157.,h);
            float lamps=.22*smoothstep(8.,20.,h)*(1.-smoothstep(45.,60.,h))*(.4+.6*max(n.y,0.));
            vec3 warm=vec3(1.,.66,.34);
            col=tex*(vec3(.035,.045,.08)*(.6+.4*sky)+lit*vec3(.10,.12,.18))+tex*warm*(flood*2.3+lamps*1.6)*night;
          }
          // Melt the scan's sandy apron into the orthophoto of the bay.
          float inside=islandDepth(vWorld.xz);
          float blend=1.-smoothstep(1.,14.,inside);
          float lowGround=1.-smoothstep(1.,4.,vWorld.y-groundHeight(vWorld.xz));
          float k=blend*lowGround;
          if(k>0.){
            vec3 o=seabedColor(vWorld.xz,vWorld.y)*(.86+.30*(lit-max(sunDir.y,.05))/max(sunDir.y,.25));
            float above=vWorld.y-tide;
            float wet=max(smoothstep(7.6,6.2,vWorld.y)*.42,1.-smoothstep(.02,1.1,above));
            o*=mix(1.,.58,wet)*mix(vec3(.50,.55,.66),vec3(1.),sh);
            o=o*mix(1.,.045,night)+night*seabedColor(vWorld.xz,vWorld.y)*vec3(1.,.6,.3)*.55;
            col=mix(col,o,k);
          }
          col=applyAtmosphere(col*exposure,vWorld);
          gl_FragColor=vec4(col,1.);
          #include <tonemapping_fragment>
          #include <colorspace_fragment>
        }`
    })
    Object.assign(m.uniforms, shared)
    return m
  }
}

// ---------------------------------------------------------------- water
function waveNormalTexture(size = 256) {
  // Tileable wave slopes from a sum of directional waves.
  const data = new Uint8Array(size * size * 4)
  const waves = []
  let seed = 7
  const rnd = () => (seed = (seed * 16807) % 2147483647) / 2147483647
  for (let i = 0; i < 48; i++) {
    const k = 1 + Math.floor(rnd() * (i < 8 ? 4 : 18)), a = rnd() * Math.PI * 2
    const kx = Math.round(Math.cos(a) * k), ky = Math.round(Math.sin(a) * k)
    if (!kx && !ky) continue
    waves.push([kx, ky, .9 / Math.pow(Math.hypot(kx, ky), 1.25), rnd() * 6.28])
  }
  for (let y = 0; y < size; y++) for (let x = 0; x < size; x++) {
    let dx = 0, dy = 0
    for (const [kx, ky, amp, ph] of waves) {
      const s = 2 * Math.PI * (kx * x + ky * y) / size + ph
      const c = Math.cos(s) * amp
      dx += c * kx; dy += c * ky
    }
    const i = (y * size + x) * 4
    data[i] = Math.max(0, Math.min(255, 128 + dx * 9)); data[i + 1] = Math.max(0, Math.min(255, 128 + dy * 9)); data[i + 3] = 255
  }
  const t = new THREE.DataTexture(data, size, size)
  t.wrapS = t.wrapT = THREE.RepeatWrapping
  t.magFilter = THREE.LinearFilter; t.minFilter = THREE.LinearMipmapLinearFilter; t.generateMipmaps = true
  t.needsUpdate = true
  return t
}

export function createWater(data, atmos, tier) {
  const g = new THREE.CircleGeometry(90000, 96)
  g.rotateX(-Math.PI / 2)
  const m = lightsMaterial({
    atmos,
    uniforms: {
      hFar: {value: data.hFarTex}, hNear: {value: data.hNearTex}, islandMask: {value: data.maskTex},
      orthoFar: {value: data.ortho.far}, orthoMid: {value: data.ortho.mid}, orthoNear: {value: data.ortho.near},
      waves: {value: waveNormalTexture()},
      reflection: {value: null}, reflectionMatrix: {value: new THREE.Matrix4()}, useReflection: {value: 0},
    },
    vertexShader: `#include <common>
      #include <shadowmap_pars_vertex>
      uniform mat4 reflectionMatrix;
      uniform float tide;
      varying vec3 vWorld;varying vec4 vRefl;
      void main(){
        vec4 worldPosition=modelMatrix*vec4(position,1.);
        worldPosition.y=tide;
        vWorld=worldPosition.xyz;
        vRefl=reflectionMatrix*worldPosition;
        vec3 transformedNormal=mat3(viewMatrix)*vec3(0.,1.,0.);
        gl_Position=projectionMatrix*viewMatrix*worldPosition;
        #include <shadowmap_vertex>
      }`,
    fragmentShader: `#include <common>
      #include <packing>
      #include <lights_pars_begin>
      #include <shadowmap_pars_fragment>
      #include <shadowmask_pars_fragment>
      ` + ATMOS + GROUND + `
      uniform sampler2D waves;
      uniform sampler2D reflection;
      uniform float useReflection;
      varying vec3 vWorld;varying vec4 vRefl;
      void main(){
        vec2 xz=vWorld.xz;
        float gh=groundHeight(xz);
        float inside=islandDepth(xz);
        if(inside>3.)gh=max(gh,tide+.1);
        float depth=tide-gh;
        if(depth<0.)discard;
        float dist=length(cameraPosition-vWorld);
        vec3 V=normalize(cameraPosition-vWorld);
        float calm=smoothstep(.0,2.5,depth);
        vec2 s1=texture2D(waves,xz*.031+vec2(time*.011,time*.007)).rg-.5;
        vec2 s2=texture2D(waves,xz*.093+vec2(-time*.017,time*.021)).rg-.5;
        vec2 s3=texture2D(waves,xz*.0071+vec2(time*.002,-time*.003)).rg-.5;
        float fade=1.-smoothstep(300.,6000.,dist)*.7;
        vec2 slope=(s1*.55+s2*.35+s3*.9)*(.25+.75*calm)*fade;
        vec3 n=normalize(vec3(-slope.x,1.,-slope.y));
        float f=.02+.98*pow(1.-max(dot(n,V),0.),5.);
        vec3 R=reflect(-V,n);
        R.y=abs(R.y);
        vec3 refl=skyRadiance(R);
        if(useReflection>.5){
          vec2 ruv=vRefl.xy/vRefl.w+slope*.06;
          vec4 rc=texture2D(reflection,ruv);
          refl=mix(refl,rc.rgb,rc.a);
        }
        float sh=min(getShadowMask(),mountLight(vWorld,vec3(0.,1.,0.)))*cloudShadow(vWorld);
        refl+=sunColor*14.*pow(max(dot(R,sunDir),0.),600.)*sh+sunColor*.6*pow(max(dot(R,sunDir),0.),60.)*sh;
        // The bay water carries silt: the bed shows through only in the shallows.
        vec2 refr=xz+slope*min(depth,2.)*.6;
        vec3 bed=seabedColor(refr,gh)*mix(.62,1.,sh)*(.82+.2*sunDir.y)*mix(1.,.04,night);
        vec3 silt=vec3(.27,.29,.26)*(sunColor*.18+zenithColor*.5);
        float clear=exp(-depth*1.9);
        vec3 body=mix(silt,bed*.75,clear);
        float foam=(1.-smoothstep(.0,.07,depth))*smoothstep(.62,.9,vnoise(xz*1.3+time*.25)+.25*vnoise(xz*.21))*.45;
        vec3 col=mix(body,refl,f);
        float edge=smoothstep(.0,.12,depth);
        col=mix(bed*.6*mix(1.,.9,f)+refl*f*.8,col,edge);
        col=mix(col,vec3(.85,.86,.84)*(sunColor*.3+zenithColor*.4),foam);
        col=applyAtmosphere(col*exposure,vWorld);
        gl_FragColor=vec4(col,1.);
        #include <tonemapping_fragment>
        #include <colorspace_fragment>
      }`
  })
  const mesh = new THREE.Mesh(g, m)
  mesh.receiveShadow = true
  mesh.frustumCulled = false
  mesh.name = 'water'
  return mesh
}

// ---------------------------------------------------------------- planar reflection (desktop)
export function createReflector(renderer, water, scale = .5) {
  const target = new THREE.WebGLRenderTarget(1, 1, {type: THREE.HalfFloatType})
  const cam = new THREE.PerspectiveCamera()
  const plane = new THREE.Plane(), clip = new THREE.Vector4(), q = new THREE.Vector4()
  const texMat = new THREE.Matrix4()
  water.material.uniforms.reflection.value = target.texture
  water.material.uniforms.useReflection.value = 1
  function update(scene, camera, tide) {
    const w = Math.max(1, Math.floor(renderer.domElement.width * scale)), h = Math.max(1, Math.floor(renderer.domElement.height * scale))
    if (target.width !== w || target.height !== h) target.setSize(w, h)
    if (camera.position.y < tide + .05) return
    cam.copy(camera)
    cam.position.y = 2 * tide - camera.position.y
    const look = new THREE.Vector3(0, 0, -1).applyQuaternion(camera.quaternion)
    look.y = -look.y
    const up = new THREE.Vector3(0, 1, 0).applyQuaternion(camera.quaternion)
    up.y = -up.y
    cam.up.copy(up)
    cam.lookAt(cam.position.clone().add(look))
    cam.updateMatrixWorld()
    cam.projectionMatrix.copy(camera.projectionMatrix)
    texMat.set(.5, 0, 0, .5, 0, .5, 0, .5, 0, 0, .5, .5, 0, 0, 0, 1)
    texMat.multiply(cam.projectionMatrix).multiply(cam.matrixWorldInverse)
    // oblique near plane clipping at the water surface
    plane.set(new THREE.Vector3(0, 1, 0), -tide).applyMatrix4(cam.matrixWorldInverse)
    clip.set(plane.normal.x, plane.normal.y, plane.normal.z, plane.constant)
    const P = cam.projectionMatrix.elements
    q.x = (Math.sign(clip.x) + P[8]) / P[0]; q.y = (Math.sign(clip.y) + P[9]) / P[5]; q.z = -1; q.w = (1 + P[10]) / P[14]
    clip.multiplyScalar(2 / clip.dot(q))
    P[2] = clip.x; P[6] = clip.y; P[10] = clip.z + 1; P[14] = clip.w
    water.material.uniforms.reflectionMatrix.value.copy(texMat)
    water.visible = false
    const prev = renderer.getRenderTarget()
    renderer.setRenderTarget(target)
    renderer.setClearColor(0x000000, 0)
    renderer.clear()
    renderer.render(scene, cam)
    renderer.setRenderTarget(prev)
    water.visible = true
  }
  return {update, target}
}

// ---------------------------------------------------------------- the Mont's cast shadow (static, re-rendered per light)
export function createMountShadow(renderer, scanGroup, atmos, size = 4096) {
  const rt = new THREE.WebGLRenderTarget(size, size)
  rt.depthTexture = new THREE.DepthTexture(size, size)
  rt.depthTexture.type = THREE.UnsignedIntType
  rt.depthTexture.compareFunction = THREE.LessEqualCompare
  rt.depthTexture.minFilter = rt.depthTexture.magFilter = THREE.LinearFilter
  const cam = new THREE.OrthographicCamera(-185, 185, 185, -185, 1, 2800)
  const center = new THREE.Vector3(2.5, 55, 13.5)
  const depthMat = new THREE.MeshDepthMaterial({side: THREE.DoubleSide})
  const bias = new THREE.Matrix4().set(.5, 0, 0, .5, 0, .5, 0, .5, 0, 0, .5, .5, 0, 0, 0, 1)
  const u = atmos.uniforms
  u.mountShadow.value = rt.depthTexture
  u.mountShadowTexel.value = 1 / size
  function render() {
    const parent = scanGroup.parent
    const tmp = new THREE.Scene()
    tmp.overrideMaterial = depthMat
    tmp.add(scanGroup)
    cam.position.copy(center).addScaledVector(u.sunDir.value, 1300)
    cam.up.set(0, 1, 0)
    cam.lookAt(center)
    cam.updateMatrixWorld(); cam.updateProjectionMatrix()
    const prev = renderer.getRenderTarget(), auto = renderer.shadowMap.autoUpdate
    renderer.setRenderTarget(rt)
    renderer.clear()
    renderer.render(tmp, cam)
    renderer.setRenderTarget(prev)
    if (parent) parent.add(scanGroup)
    u.mountShadowMatrix.value.copy(bias).multiply(cam.projectionMatrix).multiply(cam.matrixWorldInverse)
    u.mountShadowOn.value = 1
    void auto
  }
  return {render, target: rt}
}
