"""Recompresse en Zstandard indexé avec une vérification octet par octet du flux Blender."""
import struct,sys
from pathlib import Path
from hashlib import sha256
import zstandard as zs

def somme(f):
    h=sha256()
    with f.open('rb') as s,zs.ZstdDecompressor().stream_reader(s,read_across_frames=True) as st:
        while b:=st.read(1048576):h.update(b)
    return h.hexdigest()
def compacter(entree,sortie,taille=8388608):
    z=zs.ZstdCompressor(level=19)
    idx=bytearray()
    with entree.open('rb') as f,zs.ZstdDecompressor().stream_reader(f,read_across_frames=True) as st,sortie.open('xb') as s:
        while b:=st.read(taille):
            if not idx:assert b.startswith(b'BLENDER')
            c=z.compress(b)
            idx+=struct.pack('<II',len(c),len(b))
            s.write(c)
        s.write(struct.pack('<II',0x184D2A5E,len(idx)+9))
        s.write(idx)
        s.write(struct.pack('<IBI',len(idx)//8,0,0x8F92EAB1))
    assert somme(entree)==somme(sortie)
    print(sortie,sortie.stat().st_size,'octets, données Blender identiques',somme(entree))
if __name__=='__main__':compacter(Path(sys.argv[1]),Path(sys.argv[2]))
