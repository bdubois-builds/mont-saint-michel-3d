"""Relief, orthophotos and island grids for the bay (run after extracting Sources-geographiques.zip).

    python3 prepare_bay.py /path/to/Sources-geographiques  ../site/assets
Orthophotos come from the IGN Géoplateforme WMS (Licence Ouverte 2.0), three nested squares around the origin.
"""
import sys, gzip, urllib.request, io, numpy as np
from scipy import ndimage
from PIL import Image
Image.MAX_IMAGE_PIXELS = None
SRC, OUT = sys.argv[1], sys.argv[2].rstrip('/') + '/'
CX, CY = 367760, 6846810          # local origin, Lambert-93
ctx = SRC + '/sources/contexte/'

def delta_gzip(z, name):
    q = np.clip(np.round((z + 30) * 100), 0, 65535).astype('<u2')
    d = q.astype(np.int32); d[:, 1:] = d[:, 1:] - d[:, :-1]
    open(OUT + name, 'wb').write(gzip.compress((d & 0xffff).astype('<u2').tobytes(), 9))

z1 = np.fromfile(ctx + 'zone1', '<f4').reshape(1200, 1200).copy()     # 30 km at 25 m
z3 = np.fromfile(ctx + 'zone3', '<f4').reshape(1000, 1000).copy()     # 4 km at 4 m
sea = z1 < -30
z1[sea] = np.clip(-6 - ndimage.distance_transform_edt(sea)[sea] * 25 * .004, -25, -6)
delta_gzip(z1, 'h_far.dem'); delta_gzip(z3, 'h_near.dem')

for name, half in [('far', 15000), ('mid', 4000), ('near', 1000)]:
    url = ('https://data.geopf.fr/wms-r/wms?SERVICE=WMS&VERSION=1.3.0&REQUEST=GetMap&LAYERS=ORTHOIMAGERY.ORTHOPHOTOS'
           f'&STYLES=&CRS=EPSG:2154&BBOX={CX-half},{CY-half},{CX+half},{CY+half}&WIDTH=4096&HEIGHT=4096&FORMAT=image/jpeg')
    im = Image.open(io.BytesIO(urllib.request.urlopen(url, timeout=300).read())).convert('RGB')
    im.save(OUT + f'ortho_{name}_hd.webp', 'WEBP', quality=80, method=4)
    im.resize((2048, 2048), Image.LANCZOS).save(OUT + f'ortho_{name}_sd.webp', 'WEBP', quality=80, method=4)

# Island footprint (metres inside, 1/8 m units) and highest surface per 1 m cell, from the simplified scan
# written by build-scan.mjs (scan_sd_raw.bin: per part nv, ni, float32 xyz, uint32 indices).
raw = open('scan_sd_raw.bin', 'rb').read(); P = []; T = []; o = 0; base = 0
while o < len(raw):
    nv, ni = np.frombuffer(raw, '<u4', 2, o); o += 8
    P.append(np.frombuffer(raw, '<f4', nv * 3, o).reshape(-1, 3)); o += nv * 12
    T.append(np.frombuffer(raw, '<u4', ni, o).reshape(-1, 3) + base); o += ni * 4; base += nv
P = np.concatenate(P); T = np.concatenate(T); R, N = 160, 320
a, b, c = P[T[:, 0]], P[T[:, 1]], P[T[:, 2]]
S = np.concatenate([P] + [a * w[0] + b * w[1] + c * w[2] for w in [(1/3,1/3,1/3),(.5,.5,0),(0,.5,.5),(.5,0,.5),(2/3,1/6,1/6),(1/6,2/3,1/6),(1/6,1/6,2/3)]])
ix = np.floor(S[:, 0] + R).astype(int); iz = np.floor(S[:, 2] + R).astype(int)
ok = (ix >= 0) & (ix < N) & (iz >= 0) & (iz < N)
dsm = np.full((N, N), -50.0); np.maximum.at(dsm, (iz[ok], ix[ok]), S[ok, 1])
mask = ndimage.binary_fill_holes(ndimage.binary_closing(dsm > -50, iterations=3))
for _ in range(6):
    d = ndimage.grey_dilation(dsm, size=3); hole = mask & (dsm <= -50); dsm[hole] = d[hole]
dsm[~mask] = -50
open(OUT + 'island_mask.dat', 'wb').write(gzip.compress(np.clip(ndimage.distance_transform_edt(mask) * 8, 0, 255).astype(np.uint8).tobytes(), 9))
open(OUT + 'island_dsm.dat', 'wb').write(gzip.compress(np.clip(np.round((dsm + 30) * 100), 0, 65535).astype('<u2').tobytes(), 9))
