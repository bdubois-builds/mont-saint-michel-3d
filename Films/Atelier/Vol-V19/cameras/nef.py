"""Vol continu depuis le pont fortifié jusqu’aux ogives de l’abside.
Repère du Grand Degré depuis scripts/degre_nav.py. Axes X est, Y nord du modèle
abbatiale. Le portail et l’axe des travées diffèrent de 92 cm. Leur raccord
est donc progressif, à l’intérieur des vantaux. Échantillonnage au 1/24 s.
"""
import json
from pathlib import Path
from math import atan2,cos,sin,degrees
import numpy as np
from scipy.interpolate import CubicSpline
from scipy.spatial.transform import Rotation

A = atan2(.102,.994)+.162
C,S = cos(A),sin(A)
# Image depuis t=65 s, x, y et altitude dans le repère du Grand Degré.
CHEMIN=[
(0,58.124,-11.799,66.94),
(7,54.61,-14.36,67.55),
(14,50.5,-16,68.72),
(24,44.43,-18.10,71.06),
(30,41.18,-20.13,71.54),
(38,37.0,-22.27,71.9),
(45,32.75,-21.98,72.23),
(54,26.91,-21.79,72.98),
(62,21.79,-21.65,74.73),
(72,15.48,-21.15,77.42),
(81,10.01,-19.06,80.73),
(89,5.87,-16.93,85.05),
(95,3.08,-15.6,89.55),
(101,.1,-14.10,93.21),
(111,-5.54,-11.26,95.01),
(120,-10.54,-8.29,93.18),
(130,-14.27,-4.60,91.63),
(140,-15.74,-1.26,89.71),
(150,-14.95,.05,87.23),
(160,-12.36,.23,84.65),
(175,-6.6,.14,82.4),
(186,-2.4,.07,81.87),
(194,.86,.07,81.84),
(197,2.11,.15,81.85),
(204,5.1,.82,81.91),
(209,7.13,.986,81.94),
(217,10.31,.986,81.97),
(240,18.36,.986,82.06),
(264,25.04,.986,82.43),
(286,30.5,.986,82.8),
(310,35.36,.986,83.25),
(336,39.36,.986,83.92),
(360,41.92,.986,85.72),
(384,43.43,.986,88.1),
(400,44.1,.986,89.8),
]
# Azimut depuis X, élévation, roulis. Les angles restent déroulés
# jusque sous la voûte pour ne pas basculer au passage du zénith.
REGARD=[
(0,235-degrees(A),14,0),
(8,210,17,-1.2),
(16,205,17,.6),
(24,205,12,1.4),
(31,195,11,-1.5),
(40,182,12,-3),
(47,178,14,-.3),
(60,177,19,.4),
(73,170,22,-1),
(84,156,20,-2.7),
(92,145,9,-3.5),
(99,134,-4,-4),
(110,108,-15,-5),
(121,79,-21,-4),
(134,43,-24,-3.2),
(147,17,-18,-1),
(160,2,-10,0),
(176,-.35,-2,0),
(184,.24,.4,0),
(193,1.55,1.15,0),
(201,1.7,3.3,0),
(212,.3,6.5,0),
(228,0,11.45,0),
(243,0,16.15,0),
(260,0,18.4,0),
(281,0,22.8,0),
(306,0,29.75,0),
(330,0,41.85,0),
(346,0,54.3,0),
(364,0,71.51,0),
(380,0,81.8,0),
(394,0,86.8,0),
]
# Focale équivalente 36 mm et exposition de la vue AgX
OPT=[
(0,16,1.04),
(16,16,1.02),
(36,15.7,.99),
(56,16,1.18),
(76,16,1.18),
(91,16,.54),
(104,16.4,.08),
(126,17,.04),
(151,17.8,.05),
(176,18,.06),
(187,18.2,.11),
(198,18.3,.28),
(219,18.7,.34),
(246,18.1,.33),
(288,17.6,.31),
(333,16.4,.27),
(357,16.6,.18),
(384,16.6,.14)
]

# Progression du vol. Les vitesses sont raccordées au Grand Degré, puis
# ralentissent vers l’est avant l’élévation finale du regard.
TEMPS=np.arange(384)
CLES=np.array([[0,0],[18,2.5],[42,7.2],[77,11.6],[108,12],[141,7.1],
               [172,3.9],[190,3.4],[230,7],[285,7.2],[338,3.2],[383,0]])
T=TEMPS+CubicSpline(CLES[:,0],CLES[:,1],bc_type='clamped')(TEMPS)
assert np.diff(T).min() > 0

def interpoler(cles,d):
    k=np.asarray(cles)
    return CubicSpline(k[:,0],k[:,1:],bc_type=((1,d),'natural'))(T)

def prises():
    prec=None
    for n,((x,y,z),(az,el,roll),(lens,expo)) in enumerate(zip(interpoler(CHEMIN,[-.352*C-.499*S,.352*S-.499*C,.065]),interpoler(REGARD,[-.84,.304,-.112]),interpoler(OPT,[.0057,-.00054]))):
        rotation=Rotation.from_euler('ZXZ',[az+degrees(A)-90,90+el,roll],degrees=True)
        q=np.roll(rotation.as_quat(),1)
        if prec is not None and q@prec<0:q=-q
        prec=q
        yield dict(frame=1560+n,eye=[-28.026+x*C-y*S,-8.314+x*S+y*C,z],
                   rotation=q.tolist(),lens=lens,expo=expo,shift_y=0,shot='nef',near=.03)

if __name__=='__main__':
    Path(__file__).with_suffix('.json').write_text(json.dumps(list(prises()),indent=1)+'\n')
