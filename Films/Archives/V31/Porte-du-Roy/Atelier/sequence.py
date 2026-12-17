"""Photogrammes issus directement de la caméra active dans la scène autonome sauvegardée."""
from vues import *
s=ouvrir(Path(os.getenv('SORTIE',str(D/'Scenes')))/'Descente.blend')
assert s.camera.name.startswith('V31 • Descente')
os.environ['EPREUVE']='1';os.environ['RATIO']='.5625'
indices=list(map(int,sys.argv[1:])) or [1,137,229,350,415,505,565,622,704,779,888,960]
filmer(os.getenv('DESTINATION','Rendus/Parcours'),indices,480,3,4,True)
