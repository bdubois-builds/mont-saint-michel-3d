"""Abscisse suivant la nef depuis la croisée, distance transversale positive au nord."""
from pathlib import Path
import numpy as np,math
D=Path(__file__).resolve().parents[1]
a=math.atan2(2.96524062,11.31600235)
co,si=math.cos(a),math.sin(a)
T=np.array([[co,-si,0],[si,co,0],[0,0,1]])
O=np.array([.29,.46,0])
def local(q): return (np.asarray(q)-O)@T
def monde(q): return np.asarray(q)@T.T+O
def xyz(x,y,z):return tuple(monde([x,y,z]).tolist())

