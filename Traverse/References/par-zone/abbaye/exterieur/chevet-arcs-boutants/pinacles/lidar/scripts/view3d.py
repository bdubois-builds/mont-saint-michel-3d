import sys;sys.path.insert(0,'/workspace/msm-lidar')
from common import *
import json
P=sel(-2,40,-24,26,z0=88)
P=P[P[:,2]<114]
blobs=json.load(open('blobs.json'))
def render(az,el,name):
    fig=plt.figure(figsize=(15,10));ax=fig.add_subplot(111,projection='3d')
    ax.scatter(P[:,0],P[:,1],P[:,2],c=P[:,2],s=1.5,cmap='turbo',vmin=90,vmax=112,depthshade=False)
    for b in blobs:
        if b['zmax']<113 and b['n']<200:
            ax.scatter([b['xz']],[b['yz']],[b['zmax']+0.3],c='k',s=25,marker='v')
    ax.view_init(elev=el,azim=az);ax.set_box_aspect((42,50,24));ax.set_zlim(88,114)
    ax.set_xlabel('x E');ax.set_ylabel('y N');
    plt.savefig(name,dpi=65,bbox_inches='tight');plt.close()
render(-60,22,'v3d_se.png');render(60,22,'v3d_ne.png');render(-20,18,'v3d_s.png')
