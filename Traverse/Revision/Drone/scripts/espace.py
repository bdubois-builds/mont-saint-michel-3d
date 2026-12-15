"""Coordonnées absolues en m. Base NGF identique à celle du projet IGN."""
from repere import eglise,position,ANG,CT,ST
import math
BASE=80.08
DZ=BASE-78.36
N=-15.2625
S=-32.4375
W=-.918
def nef(x,y,z=0):return position(x,y,DZ+z)
C=math.cos(ANG-.162);T=math.sin(ANG-.162)
def local(x,y):return ((x+14)*C+(y-26.96)*T,(y-26.96)*C-(x+14)*T)
def abbaye(x,y,z=0):return (-14+x*C-y*T,26.96+x*T+y*C,78.36+z)
def nord(v):return -DZ*min(10,max(0,int((v-12.33)/.43)+1 if v>=12.33 else 0))/10
