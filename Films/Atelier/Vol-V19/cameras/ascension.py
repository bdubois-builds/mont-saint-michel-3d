"""V19, du triplet de la Merveille au retournement de la flèche, 24 i/s.
Python 3, NumPy et SciPy. Focale 36 mm horizontale. Les coordonnées sont en mètres.
"""
import json
from pathlib import Path
from math import atan2,cos,sin,degrees,radians
import numpy as np
from scipy.interpolate import CubicSpline
from scipy.spatial.transform import Rotation

def faire():
    # Repère IGN de la Merveille et raccord d'entrée sur l'orbite.
    angle=atan2(.102,.994)
    M=np.array([[cos(angle),-sin(angle),0],[sin(angle),cos(angle),0],[0,0,1]])
    origin=np.array([-14,26.96,78.36])
    E0=np.array([-82.23,17.975,90.51])
    E1=np.array([-11.,4.,134.])
    def g(x,y,z):
        return origin+M@[x,y,z]
    def curve(data,va,vb):
        u=np.array(data)
        return CubicSpline(u[:,0],u[:,1:],bc_type=((1,np.asarray(va)/24.),(1,np.asarray(vb)/24.)))
    # À partir de la tour on reste en coordonnées cylindriques autour de la croisée.
    # Ces tangentes garantissent la vitesse et la position convenues au raccord village.
    centre=np.array([.32,.38])
    direction=centre-E1[:2]
    R=np.linalg.norm(direction)
    alpha=degrees(atan2(direction[1],direction[0]))-360
    vr=-direction@[17.,6.]/R
    va=degrees((-direction[0]*6+direction[1]*17)/R**2)
    orb=curve([
        [990,22.6,-85.,107.],
        [1008,20.,-101.,124.],
        [1026,17.9,-121.,141.],
        [1044,16.4,-148.,152.7],
        [1062,15.4,-183.,156.9],
        [1080,14.8,-225.,157.8],
        [1092,14.7,-255.,158.],
        [1104,14.7,-286.,157.7],
        [1116,15.,-316.,156.1],
        [1128,15.8,-344.,152.5],
        [1140,15.8,-360.,145.8],
        [1152,R,alpha,134.],
    ],[-3.1,-17.,22.],[vr,va,-29.])
    def couronne(t):
        r,a,z=orb(t)
        return np.r_[centre-r*np.array([cos(radians(a)),sin(radians(a))]),z]
    voie=curve([
        [816,*E0],[840,*g(-35.,.01,5.75)],[856,*g(-21.2,.49,2.9)],
        [868,*g(-16.2,.64,1.98)],
        [876,*g(-13.34,.70,1.64)],
        [877,*g(-12.98,.71,1.62)],
        [886,*g(-9.94,.765,1.46)],
        [888,*g(-9.28,.698,1.46)],
        [900,*g(-5.5,.08,1.54)],
        [912,*g(-1.85,-.31,1.67)],
        [924,*g(1.14,-.71,1.98)],
        [936,*g(3.04,-.94,2.8)],
        [948,*g(4.28,-.94,4.85)],
        [960,*g(5.62,-.85,8.5)],
        [972,*g(6.83,-1.05,14.)],
        [981,*g(8.36,-1.99,20.55)],
        [990,*couronne(990)]
    ],[36.,6.,-7.],(couronne(990.01)-couronne(989.99))*1200)
    # Cadrage en azimut, site et dévers, en degrés. Après le cloître le
    # regard se relève sur le remplage puis accompagne la pointe de la flèche.
    cadre=curve([
        [816,2.29,-6.82,-2.41,21.,-.03],
        [840,4.8,-4.45,-.84,21.,.04],
        [856,6.7,-3.25,-.25,21.,.19],
        [868,6.8,-2.1,-.12,20.,.36],
        [879,5.,-.22,.0,19.,.49],
        [888,1.6,1.02,.42,18.55,.52],
        [904,1.5,2.8,.5,18.45,.48],
        [920,-1.05,3.8,.22,18.2,.45],
        [936,-15.,7.,1.,18.2,.42],
        [947,-38.,17.,1.8,18.4,.38],
        [957,-55.,23.,2.1,18.5,.31],
        [965,-65.,16.,1.3,18.5,.25],
        [972,-71.,8.,-.3,18.45,.22],
        [980,-76.,14.,-.65,18.45,.17],
        [990,-85.,29.,-.2,18.6,.13],
        [1008,-101.,38.,1.,19.,.04],
        [1026,-119.,33.,1.2,19.6,-.02],
        [1044,-145.5,6.4,.65,20.5,-.07],
        [1062,-181.,-7.,.4,21.,-.12],
        [1080,-224.,-9.,.52,21.4,-.17],
        [1092,-255.5,-9.4,1.,21.6,-.18],
        [1104,-287.6,-8.,1.2,21.65,-.15],
        [1116,-318.,-3.4,1.8,21.4,-.11],
        [1128,-347.,1.,2.6,20.6,-.045],
        [1140,-380.,-16.,2.,19.45,.01],
        [1152,-400.,-36.,.0,18.,.04],
    ],[2.5,2.3,1.6,0.,0.],[-8.,-26.,0.,0.,0.])
    poses=[]
    for t in range(816,1152):
        # Raccord dans l'axe, le vitrage de protection du triplet restant intact.
        eye=voie(t) if t<990 else couronne(t)
        yaw,pitch,roll,lens,expo=cadre(t)
        q=Rotation.from_euler('ZXZ',[yaw-90,90+pitch,roll],degrees=True).as_quat()[[3,0,1,2]]
        if poses and np.dot(q,poses[-1]['rotation'])<0:q=-q
        poses.append(dict(frame=t,eye=eye.tolist(),rotation=q.tolist(),lens=lens,expo=expo,shift_y=0.,
                     shot='Triplet' if t<=876 else 'Ascension',near=.04))
    return poses
if __name__=='__main__':
    Path(__file__).with_suffix('.json').write_text(json.dumps(faire(),indent=1)+'\n')
