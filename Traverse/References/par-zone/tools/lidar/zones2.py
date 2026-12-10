# -*- coding: utf-8 -*-
import json
from zonelib import *
def vmask(P):
    S=P[np.isin(P[:,3].astype(int),[1,6,67,17])]
    t=cKDTree(S[:,:3]);d,i=t.query(S[:,:3],k=10)
    nb=S[i][:,:,:3];c=nb-nb.mean(1,keepdims=True)
    cov=np.einsum('nki,nkj->nij',c,c)/10
    w,v=np.linalg.eigh(cov);nrm=v[:,:,0];lin=w[:,0]/(w.sum(1)+1e-9)
    vert=(d[:,-1]<1.0)&(abs(nrm[:,2])<0.35)&(lin<0.2)
    az=(np.degrees(np.arctan2(nrm[:,0],nrm[:,1]))%360);az=np.where(az>=180,az-180,az)
    return S,vert,az
def wall_density(P,xr,yr,zr,area,axis='NS'):
    S,v,az=vmask(P)
    m=v&(S[:,0]>=xr[0])&(S[:,0]<=xr[1])&(S[:,1]>=yr[0])&(S[:,1]<=yr[1])&(S[:,2]>=zr[0])&(S[:,2]<=zr[1])
    if axis=='NS': m&=((az<30)|(az>=150))
    else: m&=((az>=60)&(az<120))
    return dict(pts_verticaux=int(m.sum()),aire_mur_m2_estimee=area,densite_pts_par_m2_mur=round(m.sum()/area,2))
M={}
Pz=sel(-30,70,-5,70)
M['merveille_mur_nord']=wall_density(Pz,(-20,45),(28,50),(48,95),65*40)
M['pignon_nord']=wall_density(sel(-20,5,5,25),(-14,0),(12,20),(80,102),14*20)
M['tourelle']=wall_density(sel(-15,5,-18,2),(-8,2),(-16,-6),(80,110),20*10,axis='NS')
# hauteurs caracteristiques
def zmax(x0,x1,y0,y1,cls=(6,)):
    P=sel(x0,x1,y0,y1);P=P[np.isin(P[:,3].astype(int),cls)];return round(float(np.percentile(P[:,2],99.9)),2) if len(P) else None
M['hauteurs']=dict(fleche_archange_zmax=zmax(-8,8,-8,8,(6,1,67)),bras_nord_zmax_99_9=zmax(-14,0,6,22),
   merveille_toit_zmax=zmax(-20,45,28,40),tour_liberte_zmax=zmax(80,100,-99,-79),tour_basse_zmax=zmax(125,145,-43,-23),tour_roy_zmax=zmax(32,52,-130,-110),tour_arcade_zmax=zmax(50,62,-120,-108))
json.dump(M,open('/workspace/msm-lidar/metrics_walls.json','w'),indent=1)
print(M)
# ---- bois nord / rochers
Z={}
Z['bois-nord']=fig_zone('site/bois-nord-rochers','lidar_bois-nord-rochers','Versant nord : bois, falaises, rochers',(-130,110,10,135),
  elev=[dict(hax=1,hmin=-40,hmax=135,zmin=0,zmax=115,depthax=0,sign=-1,dlim=(-8,8),res=0.4,hfill=60,label='coupe N-S, tranche x=-8..8 (vue de l\'OUEST) ; abscisse = y')],cls_panel=True)
# ---- tours
for nom,(cx,cy),dirs in [('liberte',(90,-89),'SE'),('basse',(135,-33),'E'),('roy',(42,-120),'S')]:
    h=24
    Z['tour-'+nom]=fig_zone('remparts/tour-'+{'liberte':'de-la-liberte','basse':'basse','roy':'du-roi'}[nom],'lidar_tour-'+nom,'Tour '+nom.capitalize()+' (position OSM)',(cx-h,cx+h,cy-h,cy+h),
      elev=[dict(hax=0,hmin=cx-h,hmax=cx+h,zmin=0,zmax=45,depthax=1,sign=-1,dlim=(cy-h,cy+h),res=0.2,hfill=20,label='elevation vue du SUD'),
            dict(hax=1,hmin=cy-h,hmax=cy+h,zmin=0,zmax=45,depthax=0,sign=+1,dlim=(cx-h,cx+h),res=0.2,hfill=20,label='elevation vue de l\'EST')],extra={nom:(cx,cy)})
# ---- Grande Rue (bas -> milieu, cote est) etages
Z['grande-rue']=fig_zone('village/grande-rue','lidar_grande-rue-haut-du-bourg','Grande Rue : toitures et egouts (cote est), classes',(40,125,-120,-15),
  elev=[dict(hax=1,hmin=-120,hmax=-15,zmin=0,zmax=60,depthax=0,sign=+1,dlim=(40,125),res=0.3,hfill=30,label='elevation vue de l\'EST (couleur = profondeur x)')],cls_panel=True)
# ---- ruelles : escalier de la Poste, ruelle des Cocus, tour Basse impasse
Z['ruelles']=fig_zone('village/ruelles-escaliers','lidar_ruelles-escaliers','Escalier de la Poste, ruelle des Cocus, escalier du Gue',(55,115,-110,-35),
  elev=[dict(hax=0,hmin=55,hmax=115,zmin=0,zmax=45,depthax=1,sign=-1,dlim=(-110,-35),res=0.3,hfill=25,label='elevation vue du SUD')],cls_panel=True,
  extra={'Cocus':(94,-57),'Poste':(66,-85),'Gue':(72,-42)})
json.dump(Z,open('/workspace/msm-lidar/metrics_site.json','w'),ensure_ascii=False,indent=1,default=float)
for k,v in Z.items(): print(k,v['points'],v['pts_par_m2_emprise'],v['classes'],v['verticalite'].get('face_verticale_pct'))
