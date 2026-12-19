from repere import *
origine=np.array([44.697,24.756])
N=np.array([.959,-.149]);N=N/np.linalg.norm(N);U=np.array([-N[1],N[0]])
def face(v):
    xy=v[:,:2]-origine
    return np.c_[xy@U,v[:,2],xy@N]
def monde_est(v):
    return monde(np.c_[origine+v[:,0,None]*U+v[:,2,None]*N,v[:,1]])

