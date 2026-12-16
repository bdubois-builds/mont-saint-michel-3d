import math
from mathutils import Matrix as M,Vector
L=12.45
R=2.61
SEUIL=-1.685
NIVEAU=1.167
ROUE=M.Translation((-18.80,-31.20,69.91))@M.Rotation(math.atan(.65/22.2),4,'Z')
OBLIQUE=math.atan(.104)+.162-math.atan(.65/22.2)
PORTE=8.938
LOCAL=M.Translation((-5.096,PORTE,-NIVEAU))@M.Rotation(OBLIQUE,4,'Z')@M.Translation((-L-2.068,-SEUIL,0))
REP=ROUE@LOCAL
