"""Cotes en mètres, axe x vers le pignon oriental, y vers la baie."""
import math
from mathutils import Matrix as M
X,Y,Z=4.60,31.51,61.79
L=34.40
R=4.955
H=3.854
CLE=6.995
ENTREE=33.045
CELLIER=1.546
REP=M.Rotation(math.atan(.104),4,'Z') @ M.Translation((X,Y,Z))
AXES=[0.,4.987,10.017,14.981,19.927,24.934,29.73,L]
# (axe intérieur, axe extérieur, profondeur, demi-largeur du verre).
# À l'est du dernier contrefort, l'ébrasement est oblique.
NORD=[(a,b-X,38.652-Y-R,.332) for a,b in zip((2.49,7.58,17.61,22.64,27.59,32.08),
        (7.136,12.329,22.444,27.551,32.638,38.158))]
EST=[(-2.535,29.065-Y,41.965-X-L,.445),(2.72,34.885-Y,42.015-X-L,.445)]
FENETRES=[('N',*p) for p in NORD]+[('E',*p) for p in EST]
def axe(f,dep,dx=.067,z=2.27):
    face,c,b,d,r=f
    u=c+(b-c)*min(dep/(d-.36),1.)+dx
    return (u,R+dep,z) if face=='N' else (L+dep,u,z)

