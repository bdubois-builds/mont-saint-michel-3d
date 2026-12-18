// Keyboard, gamepad and touch input. roll: -1 left .. +1 right; pitch: +1 dive (nose down) .. -1 climb.
export function createControls(root) {
  const keys = new Set()
  const input = {roll: 0, pitch: 0, flap: 0, stoop: false, brake: false, look: {x: 0, y: 0}}
  const actions = {}
  const on = (name, fn) => { actions[name] = fn }
  const fire = name => actions[name] && actions[name]()
  const block = new Set(['Space', 'ArrowUp', 'ArrowDown', 'ArrowLeft', 'ArrowRight'])
  addEventListener('keydown', e => {
    if (e.target && (e.target.tagName === 'INPUT' || e.target.tagName === 'SELECT')) return
    if (block.has(e.code)) e.preventDefault()
    if (!keys.has(e.code)) {
      if (e.code === 'Escape' || e.code === 'KeyP') fire('pause')
      if (e.code === 'KeyR') fire('respawn')
      if (e.code === 'KeyC' || e.code === 'KeyV') fire('camera')
      if (e.code === 'KeyH') fire('hud')
      if (e.code === 'KeyM') fire('mute')
      if (e.code === 'KeyT') fire('tide')
    }
    keys.add(e.code)
  })
  addEventListener('keyup', e => keys.delete(e.code))
  addEventListener('blur', () => keys.clear())

  // ---- touch: a stick on the left, two buttons on the right
  const stick = {id: null, x0: 0, y0: 0, x: 0, y: 0}
  const pad = root.querySelector('#stick'), knob = root.querySelector('#knob')
  const zone = root.querySelector('#stickZone')
  const R = 56
  function stickMove(x, y) {
    let dx = x - stick.x0, dy = y - stick.y0
    const l = Math.hypot(dx, dy)
    if (l > R) { dx *= R / l; dy *= R / l }
    stick.x = dx / R; stick.y = dy / R
    knob.style.transform = `translate(${dx}px,${dy}px)`
  }
  if (zone) {
    zone.addEventListener('pointerdown', e => {
      if (stick.id !== null) return
      stick.id = e.pointerId; stick.x0 = e.clientX; stick.y0 = e.clientY
      pad.style.left = (e.clientX - 70) + 'px'; pad.style.top = (e.clientY - 70) + 'px'; pad.classList.add('on')
      zone.setPointerCapture(e.pointerId); stickMove(e.clientX, e.clientY); e.preventDefault()
    })
    zone.addEventListener('pointermove', e => { if (e.pointerId === stick.id) { stickMove(e.clientX, e.clientY); e.preventDefault() } })
    const end = e => { if (e.pointerId === stick.id) { stick.id = null; stick.x = stick.y = 0; knob.style.transform = ''; pad.classList.remove('on') } }
    zone.addEventListener('pointerup', end); zone.addEventListener('pointercancel', end)
  }
  const held = {flap: false, stoop: false, brake: false}
  for (const name of Object.keys(held)) {
    const b = root.querySelector(`[data-hold="${name}"]`)
    if (!b) continue
    b.addEventListener('pointerdown', e => { held[name] = true; b.classList.add('on'); b.setPointerCapture(e.pointerId); e.preventDefault() })
    const up = () => { held[name] = false; b.classList.remove('on') }
    b.addEventListener('pointerup', up); b.addEventListener('pointercancel', up); b.addEventListener('lostpointercapture', up)
  }

  // ---- gamepad
  let padFlapLatch = false
  function gamepad() {
    let gp = null
    try { gp = navigator.getGamepads ? [...navigator.getGamepads()].find(g => g && g.connected) : null } catch { gp = null }
    if (!gp) return null
    const dz = v => Math.abs(v) < .12 ? 0 : (v - Math.sign(v) * .12) / .88
    const btn = i => gp.buttons[i] && (gp.buttons[i].pressed || gp.buttons[i].value > .4)
    const start = btn(9)
    if (start && !padFlapLatch) fire('pause')
    padFlapLatch = start
    return {roll: dz(gp.axes[0] || 0), pitch: dz(gp.axes[1] || 0), flap: btn(0) ? 1 : 0, stoop: btn(7) || btn(5), brake: btn(6) || btn(4),
      look: {x: dz(gp.axes[2] || 0), y: dz(gp.axes[3] || 0)}}
  }

  let smoothRoll = 0, smoothPitch = 0
  function poll(dt) {
    const k = c => keys.has(c)
    // event.code is the physical key: WASD is also ZQSD on an AZERTY keyboard
    const roll = (k('KeyD') || k('ArrowRight') ? 1 : 0) - (k('KeyA') || k('ArrowLeft') ? 1 : 0)
    const pitch = (k('KeyW') || k('ArrowUp') ? 1 : 0) - (k('KeyS') || k('ArrowDown') ? 1 : 0)
    // keys ramp in so a tap is a gentle correction
    const r = 1 - Math.exp(-dt * 7)
    smoothRoll += (roll - smoothRoll) * r
    smoothPitch += (pitch - smoothPitch) * r
    input.roll = smoothRoll; input.pitch = smoothPitch
    input.flap = k('Space') ? 1 : 0
    input.stoop = k('ShiftLeft') || k('ShiftRight')
    input.brake = k('KeyE') || k('KeyB')
    input.look.x = 0; input.look.y = 0
    if (stick.id !== null || stick.x || stick.y) {
      const curve = v => Math.sign(v) * Math.pow(Math.abs(v), 1.4)
      input.roll = curve(stick.x)
      input.pitch = curve(stick.y)
    }
    if (held.flap) input.flap = 1
    if (held.stoop) input.stoop = true
    if (held.brake) input.brake = true
    const g = gamepad()
    if (g && (Math.abs(g.roll) + Math.abs(g.pitch) + g.flap + g.stoop + g.brake > 0 || Math.abs(g.look.x) + Math.abs(g.look.y) > 0)) {
      if (Math.abs(g.roll) > 0) input.roll = g.roll
      if (Math.abs(g.pitch) > 0) input.pitch = g.pitch
      input.flap = Math.max(input.flap, g.flap); input.stoop ||= g.stoop; input.brake ||= g.brake
      input.look.x = g.look.x; input.look.y = g.look.y
    }
    return input
  }
  return {poll, on, input, keys}
}
