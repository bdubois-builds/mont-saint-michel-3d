// Binary data travels as lossless RGB PNG (4-byte length, then the bytes), so any static host serves it as an image.
export async function fetchBytes(url, onProgress) {
  const res = await fetch(url)
  if (!res.ok) throw new Error(url + ' : ' + res.status)
  let blob
  const total = +res.headers.get('content-length') || 0
  if (res.body && onProgress) {
    const reader = res.body.getReader(), chunks = []
    let got = 0
    for (;;) {
      const {done, value} = await reader.read()
      if (done) break
      chunks.push(value); got += value.length
      onProgress(got, total)
    }
    blob = new Blob(chunks, {type: 'image/png'})
  } else blob = await res.blob()
  const src = URL.createObjectURL(blob)
  try {
    const img = new Image()
    img.src = src
    await img.decode()
    const w = img.naturalWidth, h = img.naturalHeight
    const canvas = document.createElement('canvas')
    canvas.width = w; canvas.height = h
    const ctx = canvas.getContext('2d', {willReadFrequently: true, colorSpace: 'srgb'})
    ctx.drawImage(img, 0, 0)
    const rgba = ctx.getImageData(0, 0, w, h).data
    canvas.width = canvas.height = 1
    const n = rgba[0] | rgba[1] << 8 | rgba[2] << 16 | rgba[4] << 24
    const out = new Uint8Array(n)
    // byte k of the payload sits at stream position k + 4, three bytes per pixel
    let p = 4
    for (let k = 0; k < n; k++, p++) out[k] = rgba[(p / 3 | 0) * 4 + p % 3]
    return out
  } finally {
    URL.revokeObjectURL(src)
  }
}
