"""Origine de la salle des Chevaliers, à l’altitude de l’Aumônerie."""
import math
from mathutils import Matrix as M
K=math.hypot(1,.104)
Z=61.79
REP=M.Translation((0,39.98,Z))@M.Rotation(math.atan(.104),4,'Z')
O=-27.02*K
E=-1.424
S=-13.91
N=-2.137
H=4.817
CLE=8.024
AXES=[O]+[-x*K for x in (23.21,19.39,15.56,11.72,7.9,4.06)]+[E]
RANGS=[S,-11.36,-5.67,N]
PORTAIL=-8.76
AUM=31.51+1.546-39.98/K
SEUIL=4.60-39.98*.104/K
# Cinq jours entre les contreforts. Deux compartiments aveugles.
JOURS=[(AXES[i]+AXES[i+1])/2 for i in (0,1,3,4,5)]
NICHES=(AXES[2]+AXES[3])/2

FOYERS=[(AXES[i]+AXES[i+1])/2 for i in [1,3,5]]
