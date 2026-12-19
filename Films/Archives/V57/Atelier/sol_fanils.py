"""Récupérer la cote des triangles du sol avant chaque ajout d’un raccord de pavage."""
from lieux import *
def produire():
    v,t,m=get(70)
    z=np.full((230,190),-1e4)
    for u in v[t]:
        x,y,h=u.T;x=(x+105)*10;y=(y+75)*10
        x0=int(max(0,np.ceil(x.min())));x1=int(min(190,np.floor(x.max())+1))
        y0=int(max(0,np.ceil(y.min())));y1=int(min(230,np.floor(y.max())+1))
        if min(x1-x0,y1-y0)<1:continue
        j,i=np.indices((y1-y0,x1-x0))
        try:k=np.linalg.solve(np.stack((x,y,np.ones(3))),np.stack((i+x0,j+y0,np.ones_like(i))).reshape(3,-1))
        except np.linalg.LinAlgError:continue
        a=z[y0:y1,x0:x1]
        a[:]=np.maximum(a,np.where(k.min(0)>-1e-5,h@k,-1e4).reshape(a.shape))
    assert z[:180,73:170].min()>0
    np.savez_compressed('Mesures/talus.npz',cotes=z.astype('f'))
if __name__=='__main__':produire()

