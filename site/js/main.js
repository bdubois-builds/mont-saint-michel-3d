// L'Aigle du Mont — flight of the CDMX Eagle over the bay of Mont-Saint-Michel.
import * as THREE from 'three'
import {EffectComposer} from 'three/addons/postprocessing/EffectComposer.js'
import {RenderPass} from 'three/addons/postprocessing/RenderPass.js'
import {UnrealBloomPass} from 'three/addons/postprocessing/UnrealBloomPass.js'
import {OutputPass} from 'three/addons/postprocessing/OutputPass.js'
import {createAtmosphere, loadBayData, createSky, createTerrain, createWater, scanMaterialFactory, createReflector, createMountShadow} from './world.js'
import {createGodRays, createGrade} from './postfx.js'
import {loadScan} from './scan.js'
import {loadEagle} from './eagle.js'
import {createFlight, createChaseCamera, SPAWNS} from './flight.js'
import {createControls} from './controls.js'
import {createAudio} from './audio.js'
import {createGulls} from './gulls.js'

const $ = id => document.getElementById(id)
const params = new URLSearchParams(location.search)
const store = {get(k) { try { return localStorage.getItem('aigle.' + k) } catch { return null } }, set(k, v) { try { localStorage.setItem('aigle.' + k, v) } catch {} }}
const coarse = matchMedia('(pointer:coarse)').matches
const iOS = /iP(hone|ad|od)/.test(navigator.userAgent) || (navigator.platform === 'MacIntel' && navigator.maxTouchPoints > 1)
const mobile = coarse || iOS || /Android/i.test(navigator.userAgent)
const fromHash = {'#legere': 'sd', '#haute': 'hd'}[location.hash]
const tier = params.get('q') || fromHash || store.get('q') || (mobile ? 'sd' : 'hd')
const hd = tier === 'hd'
const fmt = (v, d = 0) => v.toLocaleString('fr-FR', {minimumFractionDigits: d, maximumFractionDigits: d})

// ---------------------------------------------------------------- loading screen
const steps = {sky: 0, bay: 0, mont: 0, eagle: 0}
const weights = {sky: .05, bay: .2, mont: .4, eagle: .35}
function progress(name, v, label) {
  steps[name] = v
  const total = Object.entries(steps).reduce((s, [k, x]) => s + weights[k] * x, 0)
  $('loadBar').style.width = (100 * total).toFixed(1) + '%'
  if (label) $('loadLabel').textContent = label
}
function fail(e) {
  console.error(e)
  $('loadError').classList.remove('hidden')
  $('loadError').textContent = 'Le chargement a échoué : ' + (e && e.message || e) + '. Rechargez la page ; sur téléphone, essayez la qualité légère (ajoutez #legere à l’adresse).'
}
addEventListener('unhandledrejection', e => fail(e.reason))

// ---------------------------------------------------------------- renderer
const renderer = new THREE.WebGLRenderer({antialias: !hd, powerPreference: 'high-performance', stencil: false})
const maxRatio = hd ? Math.min(devicePixelRatio, 1.5) : Math.min(devicePixelRatio, 1.6)
let resScale = 1
renderer.setPixelRatio(maxRatio)
renderer.setSize(innerWidth, innerHeight)
renderer.toneMapping = THREE.NeutralToneMapping
renderer.toneMappingExposure = 1
renderer.shadowMap.enabled = true
renderer.shadowMap.type = THREE.PCFSoftShadowMap
document.body.prepend(renderer.domElement)
renderer.domElement.addEventListener('webglcontextlost', e => { e.preventDefault(); fail(new Error('le processeur graphique a été réinitialisé')) })

const scene = new THREE.Scene()
const camera = new THREE.PerspectiveCamera(58, innerWidth / innerHeight, .35, 100000)
const atmos = createAtmosphere()
atmos.set(store.get('light') || 'soir')
atmos.uniforms.tide.value = +(store.get('tide') || 3)

let composer = null, bloom = null, godRays = null, grade = null
if (hd) {
  const rt = new THREE.WebGLRenderTarget(1, 1, {type: THREE.HalfFloatType, samples: 4})
  composer = new EffectComposer(renderer, rt)
  composer.addPass(new RenderPass(scene, camera))
  godRays = createGodRays()
  composer.addPass(godRays.pass)
  bloom = new UnrealBloomPass(new THREE.Vector2(256, 256), .24, .5, 1.0)
  composer.addPass(bloom)
  grade = createGrade()
  composer.addPass(grade)
  composer.addPass(new OutputPass())
}
function resize() {
  const w = innerWidth, h = innerHeight
  camera.aspect = w / h; camera.updateProjectionMatrix()
  renderer.setPixelRatio(maxRatio * resScale)
  renderer.setSize(w, h)
  if (composer) { composer.setPixelRatio(maxRatio * resScale); composer.setSize(w, h) }
}
addEventListener('resize', resize)
resize()

// ---------------------------------------------------------------- lights
const sun = new THREE.DirectionalLight(0xffffff, 1)
sun.castShadow = true
sun.shadow.mapSize.set(hd ? 2048 : 1024, hd ? 2048 : 1024)
Object.assign(sun.shadow.camera, {left: -3.2, right: 3.2, top: 3.2, bottom: -3.2, near: 1, far: 2400})
sun.shadow.bias = -.0004
sun.shadow.normalBias = .015
sun.shadow.radius = 2
scene.add(sun, sun.target)
const hemi = new THREE.HemisphereLight(0xffffff, 0xffffff, 1)
scene.add(hemi)
const montGlow = new THREE.PointLight(0xffb070, 0, 700, 2)
montGlow.position.set(2.5, 70, 13.5)
scene.add(montGlow)
function syncLights() {
  const u = atmos.uniforms
  sun.color.copy(u.sunColor.value)
  sun.intensity = 1
  montGlow.intensity = u.night.value * 12000
  hemi.color.copy(u.zenithColor.value).lerp(u.horizonColor.value, .35).multiplyScalar(2.1).add(new THREE.Color(.16, .19, .3).multiplyScalar(u.night.value))
  hemi.groundColor.setRGB(.42, .40, .35).multiply(u.hazeColor.value).multiplyScalar(1.6)
}
syncLights()

// ---------------------------------------------------------------- world
let flight, chase, eagle, water, reflector, terrain, gulls, mountShadow, bayData
const controls = createControls(document.body)
const audio = createAudio()

async function boot() {
  progress('sky', 1, 'Le ciel')
  scene.add(createSky(atmos))
  progress('bay', .1, 'Le relief de la baie et la marée')
  const bayP = loadBayData(tier).then(d => { progress('bay', 1); return d })
  const eagleP = loadEagle({lod: hd ? 0 : 1, url: new URL(`../assets/eagle${hd ? '' : '_sd'}.bin.png`, import.meta.url).href,
    onProgress: (a, b) => b && progress('eagle', .9 * a / b, 'L’aigle et son plumage')})
  const bay = await bayP
  bayData = bay
  terrain = createTerrain(bay, atmos, tier); scene.add(terrain)
  water = createWater(bay, atmos, tier); scene.add(water)
  gulls = createGulls(atmos, bay, hd ? 26 : 18); scene.add(gulls.mesh)
  progress('mont', .1, 'Le Mont, relevé par drone')
  const scanP = loadScan({level: tier, material: scanMaterialFactory(atmos, bay)}).then(s => { progress('mont', 1); return s })
  const [scan, e] = await Promise.all([scanP, eagleP])
  eagle = e
  progress('eagle', 1, 'Prêt')
  scene.add(scan.group, eagle.group)
  mountShadow = createMountShadow(renderer, scan.group, atmos, hd ? 4096 : 2048)
  mountShadow.render()
  flight = createFlight(eagle, bay, atmos)
  chase = createChaseCamera(camera, flight, bay, atmos)
  if (hd) reflector = createReflector(renderer, water, .5)
  flight.reset(+(store.get('spawn') || 0))
  attract.init()
  // compile before the first visible frame
  renderer.compile(scene, camera)
  $('loading').classList.add('done')
  showTitle(true)
  if (params.has('test')) {
    window.__aigle = {flight, chase, atmos, eagle, controls, start, renderer, scene, camera, attract,
      frame(dt) { loop(last + dt * 1000) }, get playing() { return playing }}
    document.title = 'READY'
    return
  }
  requestAnimationFrame(loop)
}

// ---------------------------------------------------------------- attract mode: the eagle circles the Mont
const attract = {
  on: true, t: 0, R: 210, H: 96,
  init() { this.t = 0 },
  step(dt) {
    this.t += dt
    const s = flight.state
    const w = 15 / this.R
    const a = this.t * w + 2.2
    s.p.set(Math.cos(a) * this.R, this.H + 6 * Math.sin(this.t * .23), -Math.sin(a) * this.R)
    // heading tangent to the circle (counter-clockwise seen from above)
    const tx = -Math.sin(a), tz = -Math.cos(a)
    s.yaw = Math.atan2(-tx, -tz)
    s.speed = 15; s.glide = .02 * Math.sin(this.t * .4)
    s.bank = Math.atan(15 * 15 / (9.81 * this.R)) + .04 * Math.sin(this.t * .7)
    s.flap = (this.t % 9) < 2.2 ? .8 : 0
    s.time += dt
    const tide = atmos.uniforms.tide.value
    s.altitude = s.p.y - Math.max(tide, 0); s.skim = 0; s.tuck = 0; s.turn = .2
    // wingbeat
    const target = s.flap
    if (s.strokePower < .029 && target > .081) s.phase = .206
    s.strokePower += (target - s.strokePower) * (-Math.expm1(-(target > s.strokePower ? 12 : 5.1) * dt))
    s.phase = (s.phase + 2 * Math.PI * dt * (1.5 + .556 * s.strokePower)) % (2 * Math.PI)
    flight.pose(dt)
    // camera: outside the circle, slightly behind, the Mont beyond the bird
    const b = a - .042
    camera.position.set(Math.cos(b) * (this.R + 7), s.p.y + 2.4, -Math.sin(b) * (this.R + 7))
    camera.up.set(0, 1, 0)
    camera.lookAt(s.p.x * .9, s.p.y - 2.2, s.p.z * .9)
    if (Math.abs(camera.fov - 52) > .01) { camera.fov = 52; camera.updateProjectionMatrix() }
  }
}

// ---------------------------------------------------------------- UI
let playing = false, paused = false, hudOn = true
const spawnSel = $('spawn')
SPAWNS.forEach((sp, i) => { const o = document.createElement('option'); o.value = i; o.textContent = sp.name; spawnSel.appendChild(o) })
spawnSel.value = store.get('spawn') || 0
spawnSel.addEventListener('change', () => store.set('spawn', spawnSel.value))
function tideLabel(v) {
  const t = (v >= 0 ? '+' : '−') + fmt(Math.abs(v), 1) + ' m'
  const name = v < 1 ? 'basse mer' : v < 4.5 ? 'mi-marée' : v < 6.8 ? 'pleine mer' : 'grande marée, le Mont est une île'
  return t + ' · ' + name
}
const tideInput = $('tide')
tideInput.value = atmos.uniforms.tide.value
$('tideVal').textContent = tideLabel(+tideInput.value)
tideInput.addEventListener('input', () => {
  atmos.uniforms.tide.value = +tideInput.value
  $('tideVal').textContent = tideLabel(+tideInput.value)
  store.set('tide', tideInput.value)
})
function segment(el, value, onPick) {
  for (const b of el.querySelectorAll('button')) {
    b.classList.toggle('on', b.dataset.v === value)
    b.addEventListener('click', () => { for (const x of el.querySelectorAll('button')) x.classList.toggle('on', x === b); onPick(b.dataset.v) })
  }
}
segment($('lightSeg'), atmos.preset, v => { atmos.set(v); syncLights(); if (mountShadow) mountShadow.render(); store.set('light', v) })
segment($('qualSeg'), tier, v => {
  if (v === tier) return
  store.set('q', v)
  location.hash = v === 'sd' ? 'legere' : 'haute'
  location.reload()
})
$('tierNote').textContent = hd ? 'Qualité haute : scan 1,4 M triangles, reflets.' : 'Qualité légère, pensée pour le téléphone.'
if (coarse) { $('keysDesktop').classList.add('hidden'); $('keysTouch').classList.remove('hidden') }
$('creditsBtn').onclick = () => { $('credits').classList.remove('hidden'); $('title').classList.add('hidden') }
$('creditsClose').onclick = () => { $('credits').classList.add('hidden'); $('title').classList.remove('hidden') }

function showTitle(first) {
  $('title').classList.remove('hidden')
  $('startBtn').textContent = first ? 'Prendre son envol' : 'Reprendre le vol'
  $('hud').classList.add('hidden'); $('topRight').classList.add('hidden'); $('touch').classList.add('hidden')
}
function start() {
  audio.start()
  $('title').classList.add('hidden'); $('credits').classList.add('hidden')
  $('topRight').classList.remove('hidden')
  if (hudOn) $('hud').classList.remove('hidden')
  if (coarse) $('touch').classList.remove('hidden')
  if (!playing) {
    playing = true; attract.on = false
    flight.reset(+spawnSel.value); chase.snap()
    hint(coarse ? 'Pouce gauche : virer et piquer · BATTRE pour prendre de la vitesse' : 'A / D pour virer · W / S pour piquer ou remonter · Espace pour battre des ailes · Maj pour plonger')
  }
  paused = false
}
$('startBtn').addEventListener('click', start)
$('pauseBtn').addEventListener('click', () => pause())
$('muteBtn').addEventListener('click', () => mute())
$('camBtn').addEventListener('click', () => toggleCamera())
function pause() {
  if (!playing) return
  if (paused) return start()
  paused = true; showTitle(false)
}
function mute() { const m = audio.toggle(); $('muteBtn').style.opacity = m ? .45 : 1; toast(m ? 'Son coupé' : 'Son rétabli') }
function toggleCamera() { if (!chase) return; chase.setMode(chase.mode ? 0 : 1); toast(chase.mode ? 'Caméra libre : faites glisser pour tourner autour de l’aigle' : 'Caméra de poursuite') }
let toastTimer = 0
function toast(text) { $('toast').textContent = text; $('toast').classList.add('show'); clearTimeout(toastTimer); toastTimer = setTimeout(() => $('toast').classList.remove('show'), 2600) }
let hintTimer = 0
function hint(text) { $('hint').textContent = text; $('hint').style.opacity = 1; clearTimeout(hintTimer); hintTimer = setTimeout(() => $('hint').style.opacity = 0, 9000) }
const tides = [[-1, 'Basse mer : les grèves à perte de vue'], [3, 'Mi-marée : l’eau gagne les chenaux'], [6.2, 'Pleine mer'], [7.7, 'Grande marée : le Mont redevient une île']]
controls.on('pause', pause)
controls.on('respawn', () => { if (playing && !paused) { flight.reset(+spawnSel.value); chase.snap() } })
controls.on('camera', toggleCamera)
controls.on('hud', () => { hudOn = !hudOn; $('hud').classList.toggle('hidden', !hudOn || !playing); $('topRight').classList.toggle('hidden', !hudOn) })
controls.on('mute', mute)
controls.on('tide', () => {
  const cur = atmos.uniforms.tide.value
  const next = tides.find(t => t[0] > cur + .05) || tides[0]
  tideTarget = next[0]; toast(next[1])
})
let tideTarget = null
// free camera drag
let drag = null
renderer.domElement.addEventListener('pointerdown', e => { if (chase && chase.mode === 1) drag = {x: e.clientX, y: e.clientY} })
addEventListener('pointermove', e => {
  if (!drag) return
  chase.orbit.az -= (e.clientX - drag.x) * .006; chase.orbit.el = Math.max(-.3, Math.min(1.3, chase.orbit.el + (e.clientY - drag.y) * .005))
  drag = {x: e.clientX, y: e.clientY}
})
addEventListener('pointerup', () => drag = null)
renderer.domElement.addEventListener('wheel', e => { if (chase && chase.mode === 1) chase.orbit.dist = Math.max(2.5, Math.min(40, chase.orbit.dist * (1 + e.deltaY * .001))) }, {passive: true})

// ---------------------------------------------------------------- spray when skimming the water
const spray = (() => {
  const N = 400, pos = new Float32Array(N * 3), vel = new Float32Array(N * 3), life = new Float32Array(N)
  const g = new THREE.BufferGeometry()
  g.setAttribute('position', new THREE.BufferAttribute(pos, 3).setUsage(THREE.DynamicDrawUsage))
  g.setAttribute('life', new THREE.BufferAttribute(life, 1).setUsage(THREE.DynamicDrawUsage))
  const m = new THREE.ShaderMaterial({
    transparent: true, depthWrite: false, blending: THREE.AdditiveBlending,
    uniforms: {scale: {value: innerHeight * .5}},
    vertexShader: `attribute float life;varying float vL;uniform float scale;void main(){vL=life;vec4 mv=modelViewMatrix*vec4(position,1.);gl_PointSize=min(40.,scale*.09*(.5+life)/-mv.z);gl_Position=projectionMatrix*mv;}`,
    fragmentShader: `varying float vL;void main(){float d=length(gl_PointCoord-.5);if(d>.5||vL<=0.)discard;gl_FragColor=vec4(vec3(.9,.92,.9)*vL*.55*(1.-2.*d),1.);}`
  })
  const pts = new THREE.Points(g, m); pts.frustumCulled = false
  let next = 0
  return {
    mesh: pts,
    emit(p, v, n) {
      for (let k = 0; k < n; k++) {
        const i = next; next = (next + 1) % N
        pos[i * 3] = p.x + (Math.random() - .5) * 1.2; pos[i * 3 + 1] = p.y - .3; pos[i * 3 + 2] = p.z + (Math.random() - .5) * 1.2
        vel[i * 3] = v.x * .4 + (Math.random() - .5) * 3; vel[i * 3 + 1] = 1.5 + Math.random() * 3.5; vel[i * 3 + 2] = v.z * .4 + (Math.random() - .5) * 3
        life[i] = 1
      }
    },
    update(dt) {
      for (let i = 0; i < N; i++) {
        if (life[i] <= 0) continue
        life[i] -= dt * 1.4
        vel[i * 3 + 1] -= 9.8 * dt
        pos[i * 3] += vel[i * 3] * dt; pos[i * 3 + 1] += vel[i * 3 + 1] * dt; pos[i * 3 + 2] += vel[i * 3 + 2] * dt
      }
      g.attributes.position.needsUpdate = true; g.attributes.life.needsUpdate = true
    }
  }
})()
scene.add(spray.mesh)

// ---------------------------------------------------------------- frame loop
let frameNo = 0, last = performance.now(), acc = 0, hudTimer = 0, perfT = 0, perfN = 0, perfLast = 0
const sunView = new THREE.Vector3(), tmpV = new THREE.Vector3()
let inShade = 1
const damp1 = (a, b, k, dt) => a + (b - a) * (-Math.expm1(-k * dt))
function shadeAt(p) { // march toward the sun over the surface heights of the island
  const d = atmos.uniforms.sunDir.value
  if (Math.abs(p.x) > 900 || Math.abs(p.z) > 900) return 1
  for (let k = 1; k <= 90; k++) {
    const t = k * 5, x = p.x + d.x * t, y = p.y + d.y * t, z = p.z + d.z * t
    if (y > 162) return 1
    if (Math.abs(x) < 160 && Math.abs(z) < 160 && bayData.solid(x, z) > y) return 0
  }
  return 1
}
function loop(now) {
  if (!params.has('test')) requestAnimationFrame(loop)
  let dt = Math.min(.1, (now - last) / 1000); last = now
  atmos.uniforms.time.value += dt
  if (tideTarget !== null) {
    const u = atmos.uniforms.tide
    u.value += Math.sign(tideTarget - u.value) * Math.min(Math.abs(tideTarget - u.value), dt * 2.2)
    tideInput.value = u.value; $('tideVal').textContent = tideLabel(u.value)
    if (Math.abs(u.value - tideTarget) < .01) { store.set('tide', u.value.toFixed(2)); tideTarget = null }
  }
  if (attract.on) attract.step(dt)
  else if (!paused) {
    const input = controls.poll(dt)
    acc += dt
    const h = 1 / 120
    while (acc >= h) { flight.step(h, input); acc -= h }
    flight.pose(dt)
    chase.update(dt, input.look)
    const s = flight.state
    if (s.splash > .4 && s.onWater) spray.emit(s.p, flight.forward.clone().multiplyScalar(s.speed), 3)
    audio.update(s, atmos.uniforms.tide.value)
  }
  spray.update(dt)
  gulls.update(dt, atmos.uniforms.time.value)
  // sun shadow box follows the bird
  const ep = eagle.group.position
  sun.position.copy(ep).addScaledVector(atmos.uniforms.sunDir.value, 600)
  sun.target.position.copy(ep)
  sun.target.updateMatrixWorld()
  camera.updateMatrixWorld()
  sunView.copy(atmos.uniforms.sunDir.value).transformDirection(camera.matrixWorldInverse)
  eagle.uniforms.sunDirView.value.copy(sunView)
  eagle.uniforms.sunTint.value.copy(atmos.uniforms.sunColor.value)
  // the bird darkens in the shadow of the Mont
  inShade = damp1(inShade, shadeAt(ep), 6, dt)
  sun.intensity = .12 + .88 * inShade
  if (godRays) {
    godRays.update(camera, atmos.uniforms.sunDir.value, atmos.uniforms.sunColor.value)
    grade.uniforms.time.value = atmos.uniforms.time.value
    const sp = flight && !attract.on ? flight.state : null
    grade.uniforms.speed.value = sp ? Math.max(0, Math.min(1, (sp.speed - 24) / 30)) : 0
    grade.uniforms.resolution.value.set(renderer.domElement.width, renderer.domElement.height)
  }
  const d = camera.position.distanceTo(ep)
  eagle.setLod(hd ? (d < 28 ? 0 : d < 110 ? 1 : 2) : (d < 40 ? 1 : 2))
  if (reflector && (frameNo++ % 2 === 0 || params.has('test'))) reflector.update(scene, camera, atmos.uniforms.tide.value)
  if (composer) composer.render(dt); else renderer.render(scene, camera)
  // HUD
  hudTimer += dt
  if (hudTimer > .15 && playing) {
    hudTimer = 0
    const s = flight.state
    $('hAlt').textContent = fmt(Math.max(0, s.altitude)) + ' m'
    $('hSpd').textContent = fmt(s.speed * 3.6) + ' km/h'
    const t = atmos.uniforms.tide.value
    $('hTide').textContent = (t >= 0 ? '+' : '−') + fmt(Math.abs(t), 1) + ' m'
  }
  // keep the frame rate: adapt the resolution every two seconds
  perfT += dt; perfN++
  if (now - perfLast > 2000) {
    const avg = perfT / perfN
    perfT = 0; perfN = 0; perfLast = now
    const old = resScale
    if (avg > 1 / 40) resScale = Math.max(.6, resScale - .12)
    else if (avg < 1 / 57) resScale = Math.min(1, resScale + .06)
    if (Math.abs(old - resScale) > .01) resize()
  }
}

boot().catch(fail)
