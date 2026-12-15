"""Intégration des rais du chœur par projection sur les baies et arrêt au premier obstacle.
Calcul additionnel dans l'espace d'affichage, distinct du volume natif de Cycles.
"""
from pathlib import Path
import numpy as np
import cv2 as cv
import json,math
from functools import lru_cache

@lru_cache(1)
def occultations():
    j=json.loads(Path('jour.json').read_text())
    libre=np.load('jour-libre.npy')
    res=[]
    for w,a in zip(j['windows'],libre):
        if a.max()<1.:continue
        # Distances libres aux trois profondeurs du faisceau, filtre progressif.
        couches=[]
        for distance,rayon in [(1.0,1.25),(11.,2.15),(21.,3.4)]:
            partage=np.pad(np.clip(.5+(a-distance)*.32,0.,1.),12)
            couches.append(cv.GaussianBlur(partage,(0,0),rayon))
        res.append((w,cv.merge(couches)))
    return j,res

def rais(p,rotation,Z):
    j,maps=occultations()
    H,W=Z.shape
    h,w=H//4,W//4
    zz=cv.resize(np.minimum(Z,90.),(w,h),interpolation=cv.INTER_NEAREST)
    f=w*p['lens']/36
    x=(np.arange(w,dtype='f')[None,:]+.5-w*.5)/f
    y=-(np.arange(h,dtype='f')[:,None]+.5-h*.5)/f
    inv=1/np.sqrt(1+x*x+y*y)
    def composante(row):
        return (row[0]*x+row[1]*y-row[2])*inv
    dx,dy,dz=(composante(r) for r in rotation)
    soleil=np.float32(j['direction'])
    cosang=-(soleil[0]*dx+soleil[1]*dy+soleil[2]*dz)
    g=j['scatter']['anisotropy']
    phase=(1-g*g)/(4*math.pi*(1+g*g-2*g*cosang)**1.5)
    total=np.zeros_like(dx)
    for win,trans in maps:
        n=np.float32(win['normal'])
        t=np.float32(win['tangent'])
        e=np.float32(p['eye'])-np.float32(win['center'])
        # Q est la distance de propagation depuis le vitrail. (U,V) dans son plan.
        q0=(n@e)/(n@soleil)
        q1=(dx*n[0]+dy*n[1])/(n@soleil)
        u0=e@t-q0*(t@soleil)
        u1=dx*t[0]+dy*t[1]-q1*(t@soleil)
        v0=e[2]-q0*soleil[2]
        v1=dz-q1*soleil[2]
        larg,haut=win['width'],win['height']
        a,b=np.zeros_like(zz),zz.copy()
        for origine,pente,L,Haut in ((q0,q1,.02,27.),(u0,u1,-larg/2-.34,larg/2+.34),(v0,v1,-haut/2-.34,haut/2+.34)):
            coef=1/np.where(np.abs(pente)<1.e-7,1.e-7,pente)
            l=(L-origine)*coef;r=(Haut-origine)*coef
            a=np.maximum(a,np.minimum(l,r));b=np.minimum(b,np.maximum(l,r))
        yy,xx=np.where(a<b)
        if not len(xx):continue
        # N'intégrer que les rayons qui traversent le volume délimité par la baie.
        seg=(yy,xx)
        d0=a[seg];pas=(b[seg]-d0)/36.
        inter=np.zeros_like(pas)
        q1=q1[seg];u1=u1[seg];v1=v1[seg]
        for k in range(36):
            d=d0+(k+.5)*pas
            q=q0+q1*d
            u=(u0+u1*d)*(50./larg)+36.5
            v=(v0+v1*d)*(180./haut)+101.5
            # Limite OpenCV à 32 767 pixels par côté.
            m=cv.remap(trans,np.resize(u,((u.size+255)//256,256)),np.resize(v,((v.size+255)//256,256)),cv.INTER_LINEAR).reshape(-1,3)[:u.size]
            c=m[:,0]+np.clip((q-1)*.1,0,1)*(m[:,1]-m[:,0])+np.clip((q-11)*.1,0,1)*(m[:,2]-m[:,1])
            inter+=c*np.clip((26.-q)*.2,0.,1.)
        total[seg]+=inter*pas
    champ=phase*total*j['scatter']['density']*j['energy']
    return cv.resize(cv.GaussianBlur(champ,(0,0),1.15),(W,H),interpolation=cv.INTER_LINEAR)
