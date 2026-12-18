# Pack binary data losslessly into RGB PNG (4-byte little-endian length prefix), for hosts that only serve images.
import sys, struct, gzip, math, numpy as np
from PIL import Image
def pack(src, dst, gz=False):
    data = open(src, 'rb').read()
    if gz: data = gzip.decompress(data)
    buf = struct.pack('<I', len(data)) + data
    px = math.ceil(len(buf) / 3)
    W = 2048 if px <= 2048 * 4096 else 4096
    H = math.ceil(px / W)
    arr = np.zeros(W * H * 3, np.uint8); arr[:len(buf)] = np.frombuffer(buf, np.uint8)
    Image.fromarray(arr.reshape(H, W, 3), 'RGB').save(dst, optimize=False, compress_level=9)
    print(dst, len(data), '->', __import__('os').path.getsize(dst), (W, H))
if __name__ == '__main__':
    A = '/home/claude/aigle/site/assets/'
    for n in ['eagle', 'eagle_sd', 'scan_hd', 'scan_sd']: pack(A + n + '.bin', A + n + '.bin.png')
    for n in ['h_far.dem', 'h_near.dem', 'island_mask.dat', 'island_dsm.dat']: pack(A + n, A + n.replace('.', '_') + '.png', gz=True)
