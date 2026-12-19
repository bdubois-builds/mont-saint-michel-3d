"""Tracés sur l’extraction BVH. Les plans et la coupe partagent la même orientation."""
from secteur import *
import matplotlib as mpl
mpl.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.colors import LinearSegmentedColormap,Normalize
from matplotlib.patches import Rectangle
from matplotlib.lines import Line2D
import csv
I=D/'Images'
ink='#123c39';sub='#415e59';red='#a44829';grey='#b4c3b9';paper='#faf9f5';pale='#e9efea'
cmap=LinearSegmentedColormap.from_list('altitude',['#233b50','#376a7d','#72a8a6','#cad5ae','#f3d089','#df8754','#953f32'])
norm=Normalize(49,58,clip=True)
mpl.rcParams.update({'text.color':ink,'font.family':'DejaVu Sans','font.size':11,
 'axes.edgecolor':grey,'axes.labelcolor':ink,'xtick.color':sub,'ytick.color':sub,'figure.facecolor':paper,'axes.facecolor':paper})
U=np.load(D/'plans.npz')
x,y,z,c,num,b=laser()
M=(x>=41)&(x<56)&(y>=20)&(y<36)&(num==1)
L=list(csv.DictReader((D/'Mesures/cellules.csv').open()))
fig,axes=plt.subplots(1,3,figsize=(15.4,6.65));fig.subplots_adjust(left=.033,right=.992,top=.90,bottom=.18,wspace=.10)
for j,(titre,a) in enumerate(zip(['Maquette V42','Premiers retours IGN','Maquette V43'],axes)):
    a.set_title(titre,loc='left',fontsize=14,pad=12)
    if j==1:
        a.scatter(x[M],y[M],c=z[M],s=4,edgecolors='none',cmap=cmap,norm=norm)
    else:
        Z=U[['avant','','apres'][j]]
        a.imshow(Z,extent=(41,56,20,36),origin='lower',interpolation='nearest',norm=norm,cmap=cmap)
    for k in ['L15','L30','L33']:
        C=[(float(d['x']),float(d['y']))for d in L if d['id']==k]
        for u,v in C:
            for d,e in [(1,0),(-1,0),(0,1),(0,-1)]:
                if (u+d,v+e) in C:continue
                a.plot([u+.5*(d-e),u+.5*(d+e)],[v+.5*(e+d),v+.5*(e-d)],color=ink,lw=1)
    for u,v,t in [(45.0,31.72,'L15'),(50.95,29.52,'L30'),(47.86,29.47,'L33')]:
        a.text(u,v,t,ha='center',va='center',fontsize=9.7,color='white',bbox=dict(facecolor=ink,pad=2,edgecolor='none'))
    a.plot([42.30,54.1],[32.28]*2,color='white',ls=(0,(4,2)),lw=1.6)
    for u,t in [(42.14,'A'),(54.43,'A′')]:
        a.text(u,32.28,t,fontsize=9,ha='center',va='center',bbox=dict(facecolor='white',pad=1.3,edgecolor='none'))
    a.set_xlim(41,56);a.set_ylim(20,36);a.set_aspect('equal')
    a.set_xticks([42,45,48,51,54]);a.set_yticks([21,24,27,30,33,36])
    a.tick_params(labelsize=9.5,length=2.5)
    a.set_xlabel('X local (m)')
    if j>0:a.set_yticklabels([])
cb=fig.colorbar(mpl.cm.ScalarMappable(norm=norm,cmap=cmap),cax=fig.add_axes([.295,.062,.395,.022]),orientation='horizontal',extend='both',ticks=range(49,59))
cb.ax.tick_params(labelsize=9.5,length=2.5)
fig.text(.724,.064,'Altitude IGN69 (m)',fontsize=11)
fig.text(.035,.058,'Nord en haut    /    Y local (m)',fontsize=10)
fig.savefig(I/'Plans.png',dpi=166);plt.close(fig)

U=np.loadtxt(D/'Mesures/profils.csv',delimiter=',',skiprows=1,usecols=(1,2,3,4))[:1001]
fig,a=plt.subplots(figsize=(13,4.7))
fig.subplots_adjust(left=.056,bottom=.16,top=.86,right=.989)
a.grid(alpha=.21)
a.set_axisbelow(True)
a.plot(U[:,0],U[:,2],color='#9a6951',ls=(0,(4,3)),label='V42',lw=1.7)
a.plot(U[:,0],U[:,3],color=ink,label='V43',lw=2.05)
m=M&(abs(y-32.28)<.155)
a.scatter(x[m],z[m],s=23,c='#cf682d',edgecolors='white',lw=.58,zorder=4,label='LiDAR  •  bande de 31 cm')
a.set_xticks(np.arange(43,55));a.set_yticks(np.arange(48,59,2));a.set_xlim(42.32,54.07);a.set_ylim(47.78,58.4)
a.set_xlabel('X local (m)');a.set_ylabel('Altitude IGN69 (m)')
a.legend(frameon=False,ncol=3,loc='lower center',bbox_to_anchor=(.5,1.005),fontsize=11)
a.annotate('',xy=(45.15,55.44),xytext=(45.15,51.10),arrowprops=dict(arrowstyle='<->',color=red,lw=1.1))
a.text(45.29,53.35,'Palier ouest',fontsize=11,color=red)
a.text(49.68,49.88,'Passage public',ha='center',fontsize=11)
a.text(52.31,57.82,'Courtine est',ha='right',fontsize=11)
fig.savefig(I/'Coupe.png',dpi=180);plt.close(fig)
