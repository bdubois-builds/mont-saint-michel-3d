import sys;sys.path.insert(0,'/workspace/msm-lidar')
from common import *
import json,csv
cx,cy,R=json.load(open('out/circles.json'))['circleA']
rows=list(csv.DictReader(open('out/lidar_pinacles_chevet.csv')))
P=sel(-2,40,-24,26,z0=95)
sel_ids=['A03','A07','B04','C01','A09','A01']
fig,axs=plt.subplots(2,3,figsize=(15,9))
for ax,i in zip(axs.flat,sel_ids):
    r=[q for q in rows if q['id']==i][0];x,y,z=float(r['x']),float(r['y']),float(r['z_tip_NGF'])
    ux,uy=(x-cx),(y-cy);n=np.hypot(ux,uy);ux/=n;uy/=n   # radial
    dx=P[:,0]-x;dy=P[:,1]-y
    rad=dx*ux+dy*uy; tan=-dx*uy+dy*ux
    m=(np.hypot(dx,dy)<3.5)
    mm=m&(np.abs(tan)<1.2)
    ax.scatter(rad[mm],P[mm,2],s=10,c='k',label='tranche tangentielle +-1.2 m (vue depuis le centre du chevet)')
    m2=m&(np.abs(rad)<0.9)
    ax.scatter(tan[m2]+6,P[m2,2],s=10,c='r')
    ax.set_title('%s  tip %.2f m NGF'%(i,z));ax.set_ylim(z-7,z+0.5);ax.set_xlim(-3.6,9.6);ax.grid(alpha=.3)
    ax.axvline(0,c='gray',lw=.5);ax.axvline(6,c='gray',lw=.5)
    ax.set_xlabel('noir: distance radiale (m, + = vers l\'exterieur) | rouge: lateral (decale de +6)')
    ax.set_ylabel('altitude NGF (m)')
plt.tight_layout();plt.savefig('out/lidar_profils_pinacles.png',dpi=70)
