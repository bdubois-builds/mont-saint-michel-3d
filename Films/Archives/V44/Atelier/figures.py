"""Figures des coupes et du seuil, ajustements locaux de la cour. Python 3, NumPy, Matplotlib."""
from secteur import *
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.colors import ListedColormap
import csv
R=D/'Mesures';I=D/'Images'
x,y,z,c,num,b=laser()
vert='#123c39';verm='#9f472d';ocre='#dc7928';fond='#faf9f5';brun='#8e7051';gris='#657d75'
plt.rcParams.update({'font.family':'DejaVu Sans','font.size':11,'axes.spines.top':False,'axes.spines.right':False,'axes.spines.left':False,'axes.spines.bottom':False,'axes.labelcolor':vert,'xtick.color':vert,'ytick.color':vert,'text.color':vert,'figure.facecolor':fond,'axes.facecolor':'#eff2eb','xtick.major.size':0,'ytick.major.size':0,'axes.grid':True,'grid.color':'#d4ddd7','axes.axisbelow':True})
def sauver(fig,nom):
    fig.tight_layout(pad=.55);fig.savefig(I/(nom+'.png'),dpi=170);plt.close(fig)
p=np.genfromtxt(R/'profils.csv',delimiter=',',skip_header=1,dtype='U24')
fig,ax=plt.subplots(2,1,figsize=(11.8,6.2))
for a,(sym,title,lim) in zip(ax,[('A','A    /    Terrasse d’ouest en est      •      Y = 18,75 m',(70.4,76)),('B','B    /    Toit et tourelle est, du sud vers le nord      •      X = 49,77 m',(70.4,80.5))]):
    X,Y,P,Q=p[p[:,0]==sym,1:].astype(float).T
    u,v,g=(x,y,X) if sym=='A' else (y,x,Y)
    m=(num==1)&(u>g[0])&(u<g[-1])&(abs(v-(Y[0] if sym=='A'else X[0]))<.155)&(z>lim[0])&(z<lim[1])
    a.set_xlim(g[0],g[-1]);a.set_ylim(lim)
    a.set_title(title,loc='left',size=12,pad=12);a.set_ylabel('IGN69  /  m')
    a.plot(g,P,'--',color=brun,label='V43',lw=1.6)
    a.plot(g,Q,color=vert,label='V44',lw=1.9)
    a.scatter(u[m],z[m],s=19,color=ocre,edgecolors='white',linewidths=.5,zorder=5,label='IGN')
    a.legend(frameon=False,ncol=3,fontsize=10,loc='upper right')
sauver(fig,'Profils')
# Réserver les deux plages de 54,20 à 54,54 m sans les confondre avec le pavement.
fits={}
Z=np.loadtxt(R/'cour-intensites.csv',skiprows=1,delimiter=',')
fig,(a,d)=plt.subplots(2,1,figsize=(10,6.8),gridspec_kw={'height_ratios':[1.13,1]})
for nom,lo,hi in [('ouest',46.53,48.84),('est',49.94,52.11)]:
    X,Y,H,C,r,t,i,n=Z.T
    k=(X>lo)&(X<hi)&(Y>28.51)&(Y<30.54)&(r==1)&(abs(H-54.37)<.16999)
    X,Y,H=X[k],Y[k],H[k]
    A=np.column_stack([X-X.mean(),Y-Y.mean(),np.ones_like(X)])
    u,v,w=np.linalg.lstsq(A,H,rcond=None)[0]
    fits[nom]=dict(points=len(X),bande21=int(sum(t[k]==21)),bande22=int(sum(t[k]==22)),multiples=int(sum(n[k]>1)),x=[X.min(),X.max()],y=[Y.min(),Y.max()],z=round(w,4),centre=[round(X.mean(),4),round(Y.mean(),4)],dx=round(u,4),dy=round(v,4),sigma_m=round(np.std(H-A@[u,v,w]),4))
    a.text(X.mean(),30.72,nom.upper()+'    /    '+str(len(X))+' points',ha='center',fontsize=10,color=vert)
    U=np.linspace(X.min(),X.max())
    d.plot(U,w+u*(U-X.mean()),color=vert,linewidth=2.4,zorder=4)
kbase=(x>45.91)&(x<52.46)&(y>=28.20)&(y<=31.02)&(num==1)&(z>51.25)&(z<54.9)
for f in (a,d):
    f.set_xlim(45.91,52.46);f.axvspan(48.78,50.0,alpha=.07,color=vert)
    val=y if f==a else z
    for vol,hue in [(21,ocre),(22,vert)]:
        m=kbase&(b==vol);select=m&(abs(z-54.37)<.16999)
        f.scatter(x[m&~select],val[m&~select],s=11,color=gris,alpha=.48)
        f.scatter(x[select],val[select],s=19,c=hue,edgecolors='white',linewidths=.5,label='Bande '+str(vol))
a.set_ylabel('Y local  /  m');a.set_ylim(28.19,31.01)
a.set_title('Plan    /    Les deux groupes et le passage central',loc='left',pad=9)
d.set_ylabel('IGN69  /  m');d.set_ylim(51.25,54.94)
d.set_xlabel('X local  /  m');d.set_title('Élévation    /    Du pavage aux deux surfaces hautes',loc='left',pad=9)
d.legend(loc='center left',frameon=False,fontsize=10)
(R/'cour.json').write_text(json.dumps(fits,indent=2,ensure_ascii=False))
sauver(fig,'Cour')
t=np.loadtxt(R/'seuil.csv',delimiter=',',skiprows=1)
fig,axes=plt.subplots(2,1,figsize=(7.9,5.7))
from matplotlib.colors import BoundaryNorm
for a,ind,tit in zip(axes,[2,3],['V43     /     Les vides latéraux apparaissent en terre cuite','V44     /     Les pierres et leur lit de pose']):
    a.grid(False)
    V=t[:,ind].reshape(93,225)
    a.imshow(V,extent=(-1.125,1.125,-.085,.845),origin='lower',aspect='auto',interpolation='nearest',cmap=ListedColormap(['#a44829','#42685b','#9eac94','#d3c49f','#eadabd']),norm=BoundaryNorm([40,53.20,53.49,53.59,53.66,55],5))
    a.set_title(tit,loc='left',fontsize=12,pad=8);a.set_ylabel('Avancée  /  m')
axes[-1].set_xlabel('Distance à l’axe de la porte  /  m')
sauver(fig,'Seuil')

