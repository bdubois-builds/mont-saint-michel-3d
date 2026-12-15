import sys;sys.path.insert(0,'/workspace/msm-lidar')
from common import *
from scipy.optimize import least_squares
import json,csv
OX,OY=367760.0,6846810.0
blobs=json.load(open('blobs.json'))
tips=[b for b in blobs if b["n"]<200 and b["zmax"]>105.5]
A=[b for b in tips if b['zmax']>106.8 and b['zmax']<108]
B=[b for b in tips if b['zmax']<106.5]
C=[b for b in tips if b['zmax']>108]
print(len(tips),len(A),len(B),len(C))
pts=np.array([[b['xz'],b['yz']] for b in A])
def res(p): return np.hypot(pts[:,0]-p[0],pts[:,1]-p[1])-p[2]
f=least_squares(res,[12,3,15]);cx,cy,R=f.x
print('circle A',cx,cy,R,'rms',np.sqrt(np.mean(f.fun**2)))
ptsB=np.array([[b['xz'],b['yz']] for b in B])
fB=least_squares(lambda p:np.hypot(ptsB[:,0]-p[0],ptsB[:,1]-p[1])-p[2],[12,3,10]);print('circle B',fB.x,np.sqrt(np.mean(fB.fun**2)))
P=sel(-2,40,-24,26,z0=85)
rows=[]
allt=[(b,'A') for b in A]+[(b,'B') for b in B]+[(b,'C') for b in C]
for b,t in allt:
    x,y,z=b['xz'],b['yz'],b['zmax']
    d=np.hypot(P[:,0]-x,P[:,1]-y)
    m=d<2.0
    pp=P[m]
    # tip refined: max z in 0.8m
    mm=d<0.8; ztip=float(P[mm][:,2].max())
    w={}
    for dz in (0.5,1.0,2.0,3.0):
        s=pp[pp[:,2]>ztip-dz]
        if len(s)>=3: w[dz]=float(max(s[:,0].max()-s[:,0].min(), s[:,1].max()-s[:,1].min()))
        else: w[dz]=float('nan')
    # base terrace estimate: low percentile of points in annulus 1.5-3m
    ann=P[(d>1.5)&(d<3.5)]
    az=float(np.degrees(np.arctan2(y-cy,x-cx)))
    rows.append(dict(tier=t,x=round(x,2),y=round(y,2),E_L93=round(OX+x,2),N_L93=round(OY+y,2),z_tip_NGF=round(ztip,2),n_pts_2m=int(m.sum()),w_tip05=round(w[0.5],2),w_tip1=round(w[1.0],2),w_tip2=round(w[2.0],2),w_tip3=round(w[3.0],2),azimut_deg=round(az,1),rayon_m=round(float(np.hypot(x-cx,y-cy)),2)))
rows.sort(key=lambda r:(r['tier'],r['azimut_deg']))
for i,r in enumerate(rows): r['id']=r['tier']+'%02d'%(i+1 if False else sum(1 for q in rows[:i] if q['tier']==r['tier'])+1)
cols=['id','tier','x','y','E_L93','N_L93','z_tip_NGF','azimut_deg','rayon_m','n_pts_2m','w_tip05','w_tip1','w_tip2','w_tip3']
w=csv.DictWriter(open('out/lidar_pinacles_chevet.csv','w'),fieldnames=cols);w.writeheader()
for r in rows: w.writerow({k:r[k] for k in cols}); print(r)
# spacing
for t in 'AB':
    az=sorted(r['azimut_deg'] for r in rows if r['tier']==t)
    print(t,'azimuts',az,'diffs',np.round(np.diff(az),1).tolist())
json.dump(dict(circleA=[cx,cy,R],circleB=list(fB.x)),open('out/circles.json','w'))
# figure plan
x0,x1,y0,y1=-2,40,-24,26
g=topdown(sel(x0,x1,y0,y1),x0,x1,y0,y1,res=0.2)
fig,ax=plt.subplots(figsize=(14,12))
shade(g,0.2,ax,(x0,x1,y0,y1),cmap='terrain',vmin=85,vmax=112)
for r in rows:
    col={'A':'red','B':'cyan','C':'magenta'}[r['tier']]
    ax.plot(r['x'],r['y'],'o',mfc='none',mec=col,ms=12,mew=2)
    ax.text(r['x']+.5,r['y']+.5,'%s %.2f'%(r['id'],r['z_tip_NGF']),fontsize=9,color='yellow',weight='bold')
ax.plot(cx,cy,'w+',ms=15);ax.set_aspect('equal');ax.grid(alpha=.25)
ax.set_title('LiDAR HD IGN (tuile 0367-6847) - sommets de pinacles/culees du chevet, altitude NGF (m)\nrouge=rang externe A, cyan=rang B, magenta=tourelle d escalier ; repere local x=E-367760, y=N-6846810')
plt.savefig('out/lidar_pinacles_chevet_plan.png',dpi=85,bbox_inches='tight')
