// Synthesized sound: wind over the feathers, wingbeats, distant surf. No files to download.
export function createAudio() {
  let ctx = null, master, wind, windF, windG, surfG, surfF, muted = false, lastBeat = 0
  function noiseBuffer(seconds, brown) {
    const n = Math.floor(ctx.sampleRate * seconds), b = ctx.createBuffer(1, n, ctx.sampleRate), d = b.getChannelData(0)
    let last = 0
    for (let i = 0; i < n; i++) {
      const w = Math.random() * 2 - 1
      if (brown) { last = (last + .02 * w) / 1.02; d[i] = last * 3.5 } else d[i] = w
    }
    return b
  }
  function start() {
    if (ctx) { if (ctx.state === 'suspended') ctx.resume(); return }
    const AC = window.AudioContext || window.webkitAudioContext
    if (!AC) return
    ctx = new AC()
    master = ctx.createGain(); master.gain.value = muted ? 0 : .8; master.connect(ctx.destination)
    // wind: brown noise through a moving band-pass
    const src = ctx.createBufferSource(); src.buffer = noiseBuffer(4, true); src.loop = true
    windF = ctx.createBiquadFilter(); windF.type = 'bandpass'; windF.frequency.value = 400; windF.Q.value = .7
    windG = ctx.createGain(); windG.gain.value = 0
    src.connect(windF).connect(windG).connect(master); src.start()
    wind = src
    // surf: slow swells of filtered noise
    const s2 = ctx.createBufferSource(); s2.buffer = noiseBuffer(6, false); s2.loop = true
    surfF = ctx.createBiquadFilter(); surfF.type = 'lowpass'; surfF.frequency.value = 600
    surfG = ctx.createGain(); surfG.gain.value = 0
    s2.connect(surfF).connect(surfG).connect(master); s2.start()
  }
  function beat(strength) {
    if (!ctx || muted) return
    const t = ctx.currentTime
    const b = ctx.createBufferSource(); b.buffer = noiseBuffer(.35, false)
    const f = ctx.createBiquadFilter(); f.type = 'bandpass'; f.frequency.setValueAtTime(260, t); f.frequency.exponentialRampToValueAtTime(120, t + .3); f.Q.value = 1.4
    const g = ctx.createGain(); g.gain.setValueAtTime(0, t); g.gain.linearRampToValueAtTime(.32 * strength, t + .05); g.gain.exponentialRampToValueAtTime(.001, t + .32)
    b.connect(f).connect(g).connect(master); b.start(t); b.stop(t + .36)
  }
  function update(s, tide) {
    if (!ctx) return
    const t = ctx.currentTime
    const v = Math.min(1, Math.max(0, (s.speed - 6) / 40))
    windG.gain.setTargetAtTime(.05 + .55 * v * v + .1 * s.tuck, t, .15)
    windF.frequency.setTargetAtTime(260 + 1300 * v + 500 * s.tuck, t, .2)
    const low = Math.max(0, 1 - s.altitude / 60)
    const wet = s.onWater ? 1 : .35
    surfG.gain.setTargetAtTime((.05 + .25 * low * wet) * (.7 + .3 * Math.sin(t * .4)), t, .5)
    if (s.beats !== lastBeat) { lastBeat = s.beats; beat(.6 + .4 * s.strokePower) }
  }
  function toggle() {
    muted = !muted
    if (master) master.gain.setTargetAtTime(muted ? 0 : .8, ctx.currentTime, .05)
    return muted
  }
  return {start, update, toggle, get muted() { return muted }}
}
