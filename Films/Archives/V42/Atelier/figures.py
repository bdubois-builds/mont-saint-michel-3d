from secteur import *
import os,tempfile
os.environ.setdefault('MPLCONFIGDIR',tempfile.gettempdir()+'/cache/mpl')
import matplotlib as mpl
mpl.use('Agg')
from matplotlib import pyplot as plt
from matplotlib.collections import LineCollection
from matplotlib.colors import LinearSegmentedColormap
import csv
plt.rcParams.update({'font.size':10,'axes.edgecolor':'#ccd3d0','axes.labelcolor':'#405755','font.family':'DejaVu Sans','xtick.color':'#3e5b58','ytick.color':'#3e5b58','figure.facecolor':'#faf9f5','axes.facecolor':'#faf9f5'})
x,y,z,c,num,b=laser()
T=np.loadtxt(D/'Mesures/Trajet-V26.csv',delimiter=',',skiprows=1)
res=list(csv.DictReader(open(D/'Mesures/residus.csv')))
g=np.load(D/'Mesures/profils.npz')
fig,axs=plt.subplots(2,1,figsize=(10.8,6.65),sharex=True)
for ax,l in zip(axs,'AB'):
    Y=float(g[l]);ax.set_axisbelow(True)
    ax.grid(color='#e1e3df',lw=.58)
    for k,color in enumerate(['#aeb7b2','#508885']):
        ax.add_collection(LineCollection(g[l+str(k)],lw=.45,colors=color,alpha=.79))
    for a,color,ls in [('avant','#946641','--'),('apres','#073c3e','-')]:
        xx,zz=g[l+a].T
        ax.plot(xx,zz,c=color,lw=1.6,ls=ls,alpha=.9)
    q=(abs(y-Y)<=.163)&(x>38.4)&(x<49.1)&(z<60)&(z>45)&((c==1)|(c==6))&(num==1)
    ax.scatter(x[q],z[q],color='#d96537',edgecolor='#faf9f5',lw=.35,s=16,zorder=6)
    i=np.argmin(abs(T[865:966,5]-Y))+865
    ax.scatter(T[i,4],T[i,6],marker='D',s=30,color='#173e82',zorder=8)
    ax.set(xlim=(38.45,49),ylim=(45.7,58.8),xticks=np.arange(39,50),yticks=np.arange(46,59,2))
    ax.set_ylabel('Altitude IGN69 (m)')
    ax.set_title(l+'     /     '+('Volée à flanc de mur' if l=='A' else 'Deux circulations superposées')+'     ·     Y = '+str(round(Y,3)).replace('.',',')+' m',loc='left',size=11,color='#143b38',pad=8)
    for t,zz in [(41.45,54.75),(46.55,51.93)]:
        ax.annotate(('%.2f'%zz).replace('.',','),(t,zz),(t+.25,zz+1.57),arrowprops=dict(arrowstyle='-',lw=.65,color='#12403f'),color='#12403f',fontsize=10,bbox=dict(facecolor='#faf9f5',edgecolor='none',pad=1))
axs[1].set_xlabel('X local (m)     /     ouest vers est')
plt.tight_layout(h_pad=1.35);fig.savefig(D/'Images/Profils.png',dpi=166);plt.close(fig)
fig,ax=plt.subplots(figsize=(7,6.2))
cm=LinearSegmentedColormap.from_list('Relevé',['#264d55','#447a75','#93b3a5','#c1cc95','#d99f59','#9e4030'])
q=(x>37.7)&(x<50)&(y>41)&(y<53)&(z>45)&(z<59)&(num==1)&((c==6)|(c==1)|(c==2))
h=ax.scatter(x[q],y[q],c=z[q],s=7,lw=0,vmin=46,vmax=58,cmap=cm)
ax.plot(*T[745:1075,4:6].T,c='#faf9f5',lw=3)
ax.plot(*T[745:1075,4:6].T,c='#173e82',lw=1.6)
for l in 'AB':
    ax.axhline(g[l],color='#453f32',lw=1.25,ls='--')
    ax.text(38.06,float(g[l])+.09,l,fontsize=12,weight='bold',bbox=dict(facecolor='#faf9f5',edgecolor='none',pad=1))
ax.annotate('N',(49.42,52.60),ha='center',color='#173d3a',weight='bold')
ax.arrow(49.42,51.52,0,.81,lw=1.45,head_width=.16,head_length=.21,length_includes_head=True,color='#173d3a')
ax.set(aspect='equal',xlim=(37.7,50),ylim=(41,53),xlabel='X local (m)',ylabel='Y local (m)')
bar=plt.colorbar(h,ax=ax,shrink=.86,pad=.035);bar.set_label('Altitude IGN69 (m)')
fig.tight_layout();fig.savefig(D/'Images/Releve.png',dpi=165);plt.close(fig)
fig,axs=plt.subplots(1,2,figsize=(10.2,5.25),sharey=True)
sect=[a for a in res if a['zone']=='cadre']
for ax,ver in zip(axs,['41','42']):
    ax.set_axisbelow(True);ax.grid(color='#e3e5e0')
    ax.set(xlim=(38.62,48.78),ylim=(41.6,52.59),aspect='equal',xlabel='X local (m)')
    ax.set_title('V'+ver+'     /     '+('avant' if ver=='41' else 'après'),loc='left',color='#123f3e',fontsize=12)
    xx,yy,err=np.array([[float(a[k]) for k in ['x','y','delta'+ver]] for a in sect]).T
    dist=np.abs(err)
    for j,col in enumerate(['#157469','#d2a13f','#bb4e32']):
        k=np.digitize(dist,[.20,1.000001])==j
        ax.scatter(xx[k],yy[k],s=9.6,alpha=.91,color=col,lw=0)
axs[0].set_ylabel('Y local (m)');fig.tight_layout();fig.savefig(D/'Images/Ecarts.png',dpi=140);plt.close(fig)
