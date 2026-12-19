"""Contrôle de la projection radiale des marches dans la partie tournante, sans garantie réglementaire de passage."""
import bpy,sys
from degager import *
from profil_gabriel import C
from repere import D
import json,csv
hist=json.load((D/'v46.json').open())
def vol(n):
    with bpy.data.libraries.load(n,link=False)as(a,b):
        b.objects=[hist[383][0]]
    sc=bpy.context.scene;o=b.objects[0];sc.collection.objects.link(o)
    bpy.context.view_layer.update()
    v=pts(o,False);a=np.linalg.norm(v[:,:2]-C,axis=1)
    theta=np.degrees(np.arctan2(v[:,1]-C[1],v[:,0]-C[0]))%360
    return v,a,theta
bpy.ops.wm.read_factory_settings(use_empty=True)
v,a,p=vol(sys.argv[1]);w,b,q=vol(sys.argv[2])
assert abs(v[:,2]-w[:,2]).max()<.0001
donnees=[]
for h in np.arange(14.55,18.51,.3):
    k=(a<11.4)&(a>6.1)&(p>13)&(p<75)&(abs(v[:,2]-h)<.15)
    if not k.any():continue
    donnees.append([round(h,3),int(k.sum()),round(np.ptp(a[k]),3),round(np.ptp(b[k]),3)])
with (D/'Mesures/projection-marches.csv').open('w')as f:
    t=csv.writer(f);t.writerow(['centre_z_m','sommets','etendue_radiale_avant_m','etendue_radiale_apres_m']);t.writerows(donnees)
print('Portée radiale',min(i[3]for i in donnees),max(i[3]for i in donnees),'niveaux',len(donnees))

