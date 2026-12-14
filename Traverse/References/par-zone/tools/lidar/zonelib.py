# -*- coding: utf-8 -*-
import json,os,sys
from common import *
R='/workspace/msm-refs-par-zone/'
def metrics(P,x0,x1,y0,y1):
    area=(x1-x0)*(y1-y0)
    n=len(P);m={}
    m['points']=int(n);m['pts_par_m2_emprise']=round(n/area,1)
    c=P[:,3].astype(int);m['classes']={CLS.get(k,str(k)):int((c==k).sum()) for k in np.unique(c)}
    # densite sur surfaces ayant des retours (cellules 0.5 m non vides)
    ix=((P[:,0]-x0)/0.5).astype(int);iy=((P[:,1]-y0)/0.5).astype(int)
    key=ix*100000+iy
    u,inv,cn=np.unique(key,return_inverse=True,return_counts=True)
    m['cellules_non_vides_pct']=round(100*len(u)*0.25/area,1)
    m['pts_par_m2_cellules_pleines']=round(n/(len(u)*0.25),1)
    b=P[c==6]
    if len(b):
        kb=((b[:,0]-x0)/0.5).astype(int)*100000+((b[:,1]-y0)/0.5).astype(int)
        ub,ib=np.unique(kb,return_inverse=True)
        zmax=np.full(len(ub),-1e9);np.maximum.at(zmax,ib,b[:,2])
        zmin=np.full(len(ub),1e9);np.minimum.at(zmin,ib,b[:,2])
        nn=np.bincount(ib)
        vert=((zmax-zmin)>=1.0)&(nn>=3)
        m['bati_cellules']=int(len(ub));m['bati_cellules_a_etendue_verticale_>=1m_pct']=round(100*vert.mean(),1)
        m['bati_pts_sous_le_toit_>1m_pct']=round(100*float((b[:,2]<zmax[ib]-1.0).mean()),1)
        m['bati_z_max']=round(float(b[:,2].max()),2)
    return m
from scipy.spatial import cKDTree
def vert(P):
    S=P[np.isin(P[:,3].astype(int),[1,6,67,17])]
    if len(S)<50: return {}
    t=cKDTree(S[:,:3]);d,i=t.query(S[:,:3],k=10)
    nb=S[i][:,:,:3];c=nb-nb.mean(1,keepdims=True)
    cov=np.einsum('nki,nkj->nij',c,c)/10
    w,v=np.linalg.eigh(cov)
    nrm=v[:,:,0];lin=(w[:,0]/(w.sum(1)+1e-9))
    ok=(d[:,-1]<1.0)
    vertical=ok&(abs(nrm[:,2])<0.35)&(lin<0.2)
    # orientation de la face : normale horizontale orientee vers l exterieur (loin du barycentre local grossier)
    az=(np.degrees(np.arctan2(nrm[:,0],nrm[:,1]))%360)
    az=np.where(az>=180,az-180,az) # ambiguite de signe : on garde l axe (0-180)
    axes={'N-S (faces N ou S)':((az<22.5)|(az>=157.5)),'NE-SO':((az>=22.5)&(az<67.5)),'E-O (faces E ou O)':((az>=67.5)&(az<112.5)),'SE-NO':((az>=112.5)&(az<157.5))}
    out={'pts_surface_bati':int(len(S)),'pts_face_verticale':int(vertical.sum()),'face_verticale_pct':round(100*vertical.mean(),1)}
    out['faces_par_axe']={k:int((vertical&m).sum()) for k,m in axes.items()}
    return out
def fig_zone(part,name,title,bbox,elev=None,extra=None,vminmax=None,cls_panel=False):
    """bbox=(x0,x1,y0,y1). elev=list of dict(hax,hmin,hmax,zmin,zmax,depthax,sign,ylim,label)"""
    x0,x1,y0,y1=bbox
    P=sel(x0,x1,y0,y1)
    mt=metrics(P,x0,x1,y0,y1);mt['verticalite']=vert(P)
    ne=len(elev) if elev else 0
    fig=plt.figure(figsize=(6*(1+ne),6.2),dpi=100)
    ax=fig.add_subplot(1,1+ne,1)
    res=0.25 if (x1-x0)<=80 else 0.5
    g=topdown(P,x0,x1,y0,y1,res)
    if cls_panel:
        # couleur par classe du point le plus haut
        nx=int((x1-x0)/res);ny=int((y1-y0)/res)
        ix=np.clip(((P[:,0]-x0)/res).astype(int),0,nx-1);iy=np.clip(((P[:,1]-y0)/res).astype(int),0,ny-1)
        o=np.argsort(P[:,2]);img=np.zeros((ny,nx,3),np.float32)+0.1
        col={2:(0.6,0.5,0.35),3:(0.7,0.9,0.4),4:(0.4,0.8,0.3),5:(0.0,0.5,0.1),6:(0.9,0.2,0.2),9:(0.2,0.4,0.9),17:(0.8,0.8,0.1),1:(0.6,0.6,0.6),67:(1,0,1)}
        for k,cv in col.items():
            mm=P[o,3]==k;img[iy[o][mm],ix[o][mm]]=cv
        ax.imshow(img,origin='lower',extent=[x0,x1,y0,y1],interpolation='nearest')
        ax.set_title('classes (rouge=bati, vert=vegetation, brun=sol)',fontsize=9)
    else:
        vm=vminmax or (np.nanpercentile(g,2),np.nanpercentile(g,99.5))
        shade(g,res,ax,[x0,x1,y0,y1],'turbo',vm[0],vm[1])
        ax.set_title('vue de dessus, altitude max (NGF) ; N en haut',fontsize=9)
    if extra:
        for lab,(x,y) in extra.items():
            ax.plot(x,y,'w+',ms=10);ax.text(x+1,y+1,lab,color='white',fontsize=8,bbox=dict(fc='black',alpha=.4,pad=1))
    ax.set_xlabel('x Blender (m)');ax.set_ylabel('y Blender (m)')
    emet=[]
    for k,e in enumerate(elev or []):
        mm=(P[:,e['depthax']]>=e['dlim'][0])&(P[:,e['depthax']]<=e['dlim'][1])
        Q=P[mm]
        img,cnt=elevation(Q,e['hax'],e['hmin'],e['hmax'],e['zmin'],e['zmax'],e['depthax'],e['sign'],e.get('res',0.2))
        a2=fig.add_subplot(1,1+ne,2+k)
        a2.imshow(img,origin='lower',extent=[e['hmin'],e['hmax'],e['zmin'],e['zmax']],cmap='viridis_r',interpolation='nearest',aspect='equal')
        a2.set_facecolor('#111111')
        a2.set_title(e['label'],fontsize=9);a2.set_xlabel('x (m)' if e['hax']==0 else 'y (m)');a2.set_ylabel('altitude NGF (m)')
        # remplissage vertical : pixels non vides / pixels entre sol-local et sommet par colonne
        filled=~np.isnan(img);top=np.where(filled.any(0),filled.shape[0]-1-np.argmax(filled[::-1],axis=0),-1)
        tot=0;fil=0
        for j in range(filled.shape[1]):
            if top[j]>=0:
                lo=max(0,top[j]-int(e.get('hfill',20)/e.get('res',0.2)));tot+=top[j]-lo+1;fil+=filled[lo:top[j]+1,j].sum()
        emet.append(dict(vue=e['label'],remplissage_vertical_pct=round(100*fil/max(tot,1),1),pts=int(len(Q))))
    fig.suptitle(title+'  |  LiDAR HD IGN (mission 25LHDEE, mars 2026)',fontsize=10)
    fig.tight_layout()
    out=R+part+'/lidar/';os.makedirs(out,exist_ok=True)
    fig.savefig(out+name+'.png',dpi=100);plt.close(fig)
    mt['vues_elevation']=emet;mt['bbox']=bbox;mt['figure']=part+'/lidar/'+name+'.png'
    return mt
