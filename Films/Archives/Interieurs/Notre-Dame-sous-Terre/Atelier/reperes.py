"""Repère des nefs aligné sur l’abbatiale du master, unité métrique."""
from mathutils import Matrix,Vector
import math
REP=Matrix.Rotation(math.atan(.104)+.162,4,'Z')@Matrix.Translation((-47.96,0.,70.17))
# Axes lus sur le plan des états de construction (échelle graphique, environ 63 pixels/m).
# Rectification des légers faux équerrages sur les raccords des berceaux.
O=0.; T=4.68; D=7.34; E=16.12
S=-3.882; N=3.924; A=.526
CS=-2.418;CN=2.393
P=11.437; Q=12.961
OUVERTURES=[(8.721,P),(Q,15.61)]
H=5.378
JOURS=[('S',11.786,4.075,.478),('S',15.682,4.344,.372),('N',12.268,4.206,.476),('N',3.327,2.579,.572)]
