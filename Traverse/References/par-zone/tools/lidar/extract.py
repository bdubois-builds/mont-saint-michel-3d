import laspy,numpy as np
OX,OY=367760.0,6846810.0
f=laspy.open('/workspace/msm-lidar/LHD_0367_6847.copc.laz')
keep=[]
tot=0
cls_all={}
for pts in f.chunk_iterator(1_000_000):
    x=np.asarray(pts.x);y=np.asarray(pts.y)
    tot+=len(x)
    c=np.asarray(pts.classification)
    for k,v in zip(*np.unique(c,return_counts=True)): cls_all[int(k)]=cls_all.get(int(k),0)+int(v)
    m=(abs(x-OX)<450)&(abs(y-OY)<450)
    if m.any():
        keep.append(np.column_stack([x[m]-OX,y[m]-OY,np.asarray(pts.z)[m],c[m],np.asarray(pts.return_number)[m],np.asarray(pts.number_of_returns)[m],np.asarray(pts.intensity)[m],np.asarray(pts.scan_angle)[m] if hasattr(pts,'scan_angle') else np.zeros(m.sum())]).astype(np.float32))
A=np.vstack(keep)
np.save('/workspace/msm-lidar/mont_pts.npy',A)
print('total',tot,'classes tile',cls_all)
print('kept',A.shape)
u,cn=np.unique(A[:,3],return_counts=True);print(dict(zip(u.tolist(),cn.tolist())))
print('z range',A[:,2].min(),A[:,2].max())
