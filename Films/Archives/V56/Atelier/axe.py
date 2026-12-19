"""Repère local orthonormé du pignon oriental. u croît vers le Châtelet, d vers la baie."""
from repere import *
k=.3891
ny=-k/(1+k*k)**.5
nx=1/(1+k*k)**.5
vec=np.array([[-ny,nx,0],[0,0,1],[nx,ny,0]])
origine=np.array([49.949,-8.,0.])
def proj(p):return (np.asarray(p)-origine)@vec.T
def nef(u,z,d):return tuple([49.949+u*(-ny)+d*nx,-8.+nx*u+ny*d,z])
def xyz3(u,z,d):return tuple(monde(nef(u,z,d)).tolist())
def placage(t):return np.asarray(t)@vec+origine

