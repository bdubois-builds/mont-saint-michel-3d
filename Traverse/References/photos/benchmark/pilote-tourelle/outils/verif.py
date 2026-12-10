# Vérifications après tourelle_escalier.py : intrusions dans l’église, hauteurs mesurées sur le modèle (rayons)
import bpy, math
from mathutils import Vector
D=bpy.data; sc=bpy.context.scene; dg=bpy.context.evaluated_depsgraph_get()
CTR=Vector((0.29,0.46,0)); A=math.radians(14.684); eu=Vector((math.cos(A),math.sin(A),0)); ev=Vector((-math.sin(A),math.cos(A),0))
W=lambda u,v,z: CTR+eu*u+ev*v+Vector((0,0,z))
NOM='Tourelle d’escalier • fût, corniche et cône'
hits=[]
for z in [x*0.5 for x in range(162,200)]:
    for v in (-13.5,-12.5,-12,-11.5,-10.8):
        h,l,n,i,ob,m=sc.ray_cast(dg,W(-1.5,v,z),-eu,distance=6)
        if h and ob.name==NOM: hits.append((z,v,round((l-CTR).dot(eu),2)))
    for u in (-8,-7,-6.5,-6,-5.5):
        h,l,n,i,ob,m=sc.ray_cast(dg,W(u,-7.5,z),-ev,distance=4)
        if h and ob.name==NOM and z<89.6: hits.append(('bc',z,u))
print('INTRUSIONS_INTERIEURES',len(hits),hits[:10])
o=D.objects[NOM]; import numpy as np
v=np.array([o.matrix_world@x.co for x in o.data.vertices])
L=v-np.array(CTR); u_=L@np.array(eu); w_=L@np.array(ev)
r=np.hypot(u_+6.0,w_+12.02)
def rad(z0,z1):
    k=(v[:,2]>z0)&(v[:,2]<z1); return round(float(np.percentile(r[k],98)),3)
print('MESURES_MODELE',dict(z_max=round(float(v[:,2].max()),3),r_fut_haut_93_97=rad(93,97.5),r_fut_bas_85_91=rad(85,91.5),r_egout=round(float(r[(v[:,2]>98.4)&(v[:,2]<98.6)].max()),3)))
# cône : hauteur sur le profil à r=0,5/1,0/1,5/2,0 par rayons verticaux
for rr in (0.25,0.5,1.0,1.5,2.0):
    zz=[]
    for az in range(0,360,45):
        p=W(-6+rr*math.cos(math.radians(az)),-12.02+rr*math.sin(math.radians(az)),120)
        h,l,n,i,ob,m=sc.ray_cast(dg,p,Vector((0,0,-1)))
        if h: zz.append(round(l.z,2))
    print('CONE r=%.2f'%rr,zz)
