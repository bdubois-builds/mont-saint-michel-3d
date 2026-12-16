from pathlib import Path
import json,numpy as np
p=Path(__file__).resolve().parents[1]
cache=p/'calculs'
R=json.loads((cache/'noms.json').read_text())
V=np.load(cache/'HT.npz')
def nom(n):return next(i for i,x,*_ in R if x==n)
def vert(n):return V[nom(n)+'v'].astype(float)
A='Croisée et deux bras du transept'
def matrice(name):return np.array(next(m for j,n,k,m,c,t in R if n==name))
def T():
    M=matrice('Croisée • quatre ogives et œil de cloches')
    M[2,3]=0
    return np.linalg.inv(M)
U=T()
def local(v):return v@U[:3,:3].T+U[:3,3]
def geo(i):return local(V[i+'v']),V[i+'t']
if __name__=='__main__':
 print(U)
 for i,n,k,m,c,t in R:
    if n.startswith(('SM • Petit app','SM • Dall','Croisée et','TC • Deux','TC • Péné','Croisée • supports','Croisée • quatre','Pile 00','Pile 11','Arc triomph','Arc oriental','TC • Dall','Bras nord','Bras sud','TC • Abside','CR • SM','SM • Clave','SM • Lit','TC • Arc ')):
        v,t=geo(i)
        print(i,n,*np.r_[v.min(0),v.max(0),local(np.array(m)[:3,3])[:2]].round(3))
