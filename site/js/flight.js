// Flight of the eagle over the bay: gliding physics, contact with sand, water and stone, chase camera.
import * as THREE from 'three'

const {sin, cos, abs, min, max, PI, atan2, hypot, sqrt, tan} = Math
const clamp = (x, a = 0, b = 1) => max(a, min(b, x))
const damp = (a, b, k, dt) => a + (b - a) * (-Math.expm1(-k * dt))
const smooth = (a, b, x) => { const f = clamp((x - a) / (b - a)); return f * f * (3 - 2 * f) }
const wrap = a => atan2(sin(a), cos(a))

export const SPAWNS = [
  {name: 'Depuis la grève, cap sur le Mont', p: [-430, 58, 520], yaw: -0.69},
  {name: 'Au ras du Couesnon', p: [60, 12, 1300], yaw: 0.05},
  {name: 'Autour de la flèche', p: [230, 170, 40], yaw: 1.75},
  {name: 'Depuis Tombelaine', p: [300, 70, -3350], yaw: 3.05},
]

export function createFlight(eagle, bay, atmos) {
  const s = {
    p: new THREE.Vector3(), yaw: 0, glide: 0, bank: 0, speed: 15,
    flap: 0, tuck: 0, skim: 0, brake: 0, turn: 0, strokePower: 0, phase: .2,
    altitude: 50, ground: 0, onWater: false, time: 0, crash: 0, splash: 0, beats: 0,
    yawRate: 0, stall: 0,
  }
  const fwd = new THREE.Vector3()

  function reset(i = 0) {
    const sp = SPAWNS[i % SPAWNS.length]
    s.p.set(...sp.p); s.yaw = sp.yaw; s.glide = 0; s.bank = 0; s.speed = 15
    s.flap = s.tuck = s.skim = s.brake = s.turn = s.strokePower = 0; s.phase = .2; s.crash = 0
    eagle.rig.reset()
  }

  function wingbeat(dt) { // CDMX Eagle, air.js (MIT)
    const target = s.flap * (1 - .94 * s.tuck) * (1 - .76 * s.skim)
    if (s.strokePower < .029 && target > .081) s.phase = .206
    s.strokePower += (target - s.strokePower) * (-Math.expm1(-(target > s.strokePower ? 12 : 5.1) * dt))
    const cadence = 1.498 + .556 * s.strokePower + .267 * smooth(16, 48, s.speed) + .103 * abs(s.turn)
    const prior = s.phase
    s.phase = (prior + 2 * PI * dt * cadence) % (2 * PI)
    if (prior < 1.98 && s.phase >= 1.98 && s.strokePower > .104) s.beats++
    const pressure = .956 - .626 * cos(s.phase - .421) + .192 * cos(2 * (s.phase - .421))
    return max(0, min(2.17, pressure))
  }

  function step(dt, input) {
    s.time += dt
    const tide = atmos.uniforms.tide.value
    // controls
    const stoop = input.stoop, brake = input.brake
    s.tuck = damp(s.tuck, stoop ? 1 : 0, stoop ? 6 : 4, dt)
    s.brake = damp(s.brake, brake ? 1 : 0, 6, dt)
    const lowSpeed = smooth(9, 6, s.speed)
    const wantFlap = clamp(input.flap + .55 * lowSpeed * (1 - s.tuck) + (input.pitch > .2 ? .35 * input.pitch : 0))
    s.flap = damp(s.flap, wantFlap, 7.6, dt)
    s.turn = damp(s.turn, input.roll, abs(input.roll) > .03 ? 8.4 : 10.5, dt)
    // bank and heading: a coordinated turn
    const bankTarget = -input.roll * (.82 - .3 * s.tuck) - .2 * s.brake * input.roll
    s.bank = damp(s.bank, bankTarget, 3.6, dt)
    const v = max(s.speed, 5)
    s.yawRate = .8 * 9.81 * tan(clamp(s.bank, -1.1, 1.1)) / v * (1 + .6 * s.brake)
    s.yaw = wrap(s.yaw + s.yawRate * dt)
    // pitch: climb converts speed into height, a dive gives it back
    s.stall = smooth(7.5, 5, s.speed)
    let glideTarget = -input.pitch * (input.pitch > 0 ? .75 : .55) - .9 * s.tuck * max(.35, input.pitch > 0 ? 1 : .55)
    glideTarget = glideTarget * (1 - s.stall) - .35 * s.stall
    s.glide = damp(s.glide, clamp(glideTarget, -1.25, .85), glideTarget > s.glide ? 2.6 : 3.4, dt)
    // airspeed
    const pressure = wingbeat(dt)
    const thrust = s.strokePower * (2.2 + 1.6 * pressure)
    const drag = .0025 * s.speed * s.speed * (1 - .72 * s.tuck + 3.2 * s.brake) + .02 * abs(s.bank) * s.speed * .1
    s.speed = clamp(s.speed + (-9.81 * sin(s.glide) + thrust - drag) * dt, 3, 62)
    // lift sinks a little when slow, a level glide holds height
    const sink = (s.stall * 2.4 + .25 * (1 - s.strokePower)) * (1 - s.tuck)
    fwd.set(-sin(s.yaw) * cos(s.glide), sin(s.glide), -cos(s.yaw) * cos(s.glide))
    s.p.addScaledVector(fwd, s.speed * dt)
    s.p.y -= sink * dt
    // soft ceiling and bay boundary
    if (s.p.y > 420) s.glide = damp(s.glide, -.2, 2, dt)
    const r = hypot(s.p.x, s.p.z)
    if (r > 9000) { // turn back toward the Mont
      const diff = wrap(atan2(s.p.x, s.p.z) - s.yaw)
      s.bank = damp(s.bank, clamp(diff * 1.5, -.9, .9), 2.5 * smooth(9000, 10500, r), dt)
    }
    // contact with the ground, water and stone
    const solid = bay.solid(s.p.x, s.p.z)
    s.ground = solid
    const floor = max(solid, tide)
    s.onWater = tide > solid
    s.altitude = s.p.y - floor
    const clearance = .45
    s.skim = damp(s.skim, s.altitude < 1.4 && !s.onWater ? clamp((1.4 - s.altitude) / 1) : 0, 14, dt)
    if (s.p.y < floor + clearance) {
      const depth = floor + clearance - s.p.y
      const ahead = bay.solid(s.p.x + fwd.x * 2, s.p.z + fwd.z * 2)
      const wall = !s.onWater && (ahead - solid > 1.8 || depth > 2.2)
      if (wall && s.speed > 9) {
        // struck masonry: rebound and recover
        s.crash = 1
        s.speed *= .35
        s.yaw = wrap(s.yaw + PI * .75 * (s.bank >= 0 ? 1 : -1))
        s.p.y = max(s.p.y, ahead) + 2.5
        s.glide = .4
      } else {
        s.p.y = floor + clearance
        if (s.glide < .05) s.glide = damp(s.glide, .08, 9, dt)
        s.speed = damp(s.speed, s.speed * (s.onWater ? .985 : .97), 30, dt)
        if (s.onWater) s.splash = 1
      }
    }
    s.crash = damp(s.crash, 0, 1.6, dt)
    s.splash = damp(s.splash, 0, 4, dt)
    return s
  }

  function pose(dt) {
    const bob = .006 * (1 - s.skim) * sin(s.time * 1.55)
    eagle.group.position.set(s.p.x, s.p.y + bob, s.p.z)
    eagle.rig.root.rotation.set(s.glide + .023 * sin(s.time * 2.1) * (1 - s.skim), s.yaw, s.bank + .013 * sin(s.time * 1.65))
    eagle.pose(dt, {
      time: s.time, speed: s.speed, bank: s.bank, pitch: s.glide, tuck: s.tuck, skim: s.skim, brake: s.brake,
      yawRate: s.yawRate, altitude: max(.3, s.altitude), phase: s.phase, strokePower: s.strokePower, manual: true,
      turn: s.turn, stall: s.stall, gust: .3 * sin(s.time * .7)
    })
  }

  return {state: s, step, pose, reset, forward: fwd}
}

// ---------------------------------------------------------------- chase camera
export function createChaseCamera(camera, flight, bay, atmos) {
  const s = flight.state
  const pos = new THREE.Vector3(), offset = new THREE.Vector3(), look = new THREE.Vector3()
  const target = new THREE.Vector3(), tmp = new THREE.Vector3()
  let roll = 0, fov = camera.fov, first = true, mode = 0
  const orbit = {az: 0, el: .25, dist: 7}
  function setMode(m) { mode = m }
  function update(dt, lookInput = {x: 0, y: 0}) {
    const speedK = smooth(12, 45, s.speed)
    const dist = 3.3 + 2.2 * speedK + .5 * s.tuck
    const height = .78 + .45 * speedK
    const yaw = s.yaw + lookInput.x * 1.8
    const back = new THREE.Vector3(sin(yaw), 0, cos(yaw))
    target.copy(s.p).addScaledVector(back, dist)
    target.y += height - sin(s.glide) * dist * .55 + lookInput.y * 3
    if (mode === 1) { // free orbit around the bird (photo mode)
      target.set(s.p.x + sin(orbit.az) * cos(orbit.el) * orbit.dist, s.p.y + sin(orbit.el) * orbit.dist, s.p.z + cos(orbit.az) * cos(orbit.el) * orbit.dist)
    }
    // follow in the bird's frame: no lag at constant speed, a swing in the turns
    target.sub(s.p)
    if (first) { offset.copy(target); first = false }
    const kk = -Math.expm1(-(mode === 1 ? 7 : 4.2) * dt)
    offset.lerp(target, kk)
    pos.copy(s.p).add(offset)
    // keep the lens out of the stone and the water
    const tide = atmos.uniforms.tide.value
    const floor = max(bay.solid(pos.x, pos.z), tide) + .6
    if (pos.y < floor) pos.y = floor
    camera.position.copy(pos)
    look.set(-sin(s.yaw), 0, -cos(s.yaw)).multiplyScalar(mode === 1 ? 0 : 5 + 6 * speedK)
    look.add(s.p)
    look.y += mode === 1 ? 0 : .3
    camera.up.set(0, 1, 0)
    camera.lookAt(look)
    roll = damp(roll, mode === 1 ? 0 : s.bank * .28, 3, dt)
    camera.rotateZ(roll)
    if (s.crash > .05) camera.rotateZ(.04 * s.crash * sin(s.time * 47))
    const wantFov = (mode === 1 ? 50 : 54 + 16 * speedK + 6 * s.tuck)
    fov = damp(fov, wantFov, 2.5, dt)
    if (abs(camera.fov - fov) > .01) { camera.fov = fov; camera.updateProjectionMatrix() }
  }
  return {update, setMode, orbit, get mode() { return mode }, snap() { first = true }}
}
