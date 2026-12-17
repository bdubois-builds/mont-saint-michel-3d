"""Pyramide de prévisualisation pour les grands JPEG de la copie transportable."""
import io,sys
from PIL import Image
b=sys.stdin.buffer.read()
im=Image.open(io.BytesIO(b));im.thumbnail((1536,1536),Image.Resampling.LANCZOS)
t=io.BytesIO();im.save(t,'JPEG',quality=92,subsampling=0,optimize=True)
sys.stdout.buffer.write(t.getvalue())
