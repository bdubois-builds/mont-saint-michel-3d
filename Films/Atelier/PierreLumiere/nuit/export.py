"""Alléger la maquette de tournage de la baie pour le plan nord.

python3 export.py surface.bin ile.xz
Le format d'entrée est celui de revelation/exporter.py. Le raster auxiliaire
retient aussi les triangles visibles par réflexion sous le plan de la baie.
"""
import argparse
import lzma
from pathlib import Path
import subprocess
import tempfile
import numpy as np

# Les trois positions balaient la trajectoire et le champ réfléchi. Aucun
# effacement par normale, les deux côtés des feuilles doivent rester présents.
VISIBILITE = r"""
#include <algorithm>
#include <cmath>
#include <cstdint>
#include <cstdlib>
#include <fstream>
#include <iostream>
#include <vector>
using namespace std;

struct V {
    float x,y,z;
    V operator-(V q) const { return {x-q.x,y-q.y,z-q.z}; }
    V operator*(float f) const { return {x*f,y*f,z*f}; }
    float dot(V q) const { return x*q.x+y*q.y+z*q.z; }
    V unit() const { return *this*(1/sqrt(dot(*this))); }
    V cross(V q) const { return {y*q.z-z*q.y,z*q.x-x*q.z,x*q.y-y*q.x}; }
};
struct T { V p[3]; uint8_t r,g,b,k; };
static_assert(sizeof(T)==40);

int main(int argc,char** argv) {
    if (argc!=4) return 1;
    ifstream fin(argv[1],ios::ate|ios::binary);
    if (!fin || fin.tellg()<=0 || size_t(fin.tellg())%sizeof(T)) return 2;
    const int N=fin.tellg()/sizeof(T), W=atoi(argv[2]), H=W/2;
    fin.seekg(0);
    vector<T> a(N);
    if (!fin.read((char*)a.data(),N*sizeof(T))) return 3;
    vector<uint8_t> visible(N);
    for (int cam=0; cam<atoi(argv[3]); ++cam) {
        // Première et dernière poses de repérage, puis pose intermédiaire.
        // L'axe miroir anticipe les surfaces reflétées à marée haute.
        bool mirrored=cam%2;
        float u=cam/2==0?0:(cam/2==1?1:.5f);
        V eye{-135+55*u,475-110*u,13+15*u},target{0,4+8*u,72+6*u};
        float lens=36-5*u;
        if (mirrored) eye.z=15.92-eye.z;
        V f=(target-eye).unit(), r=f.cross({0,0,1}).unit(), up=r.cross(f);
        float scale=W*lens/36;
        vector<int> ids(W*H,-1);
        vector<float> z(W*H);
        for (int i=0;i<N;++i) {
            const T& t=a[i];
            V p[3];
            for (int j=0;j<3;++j) {
                V d=t.p[j]-eye;
                float w=1/f.dot(d);
                p[j]={W*.5f+scale*w*r.dot(d),H*.5f-scale*w*up.dot(d),w};
            }
            int xmin=max(0,(int)ceil(min({p[0].x,p[1].x,p[2].x})));
            int xmax=min(W-1,(int)floor(max({p[0].x,p[1].x,p[2].x})));
            if (xmin>xmax) continue;
            int ymin=max(0,(int)ceil(min({p[0].y,p[1].y,p[2].y})));
            int ymax=min(H-1,(int)floor(max({p[0].y,p[1].y,p[2].y})));
            if (ymin>ymax) continue;
            V b=p[1]-p[0],c=p[2]-p[0];
            float det=b.x*c.y-c.x*b.y;
            if (fabs(det)<1.e-9) continue;
            for (int y=ymin;y<=ymax;++y) for (int x=xmin;x<=xmax;++x) {
                float dx=x-p[0].x,dy=y-p[0].y;
                float u=(dx*c.y-dy*c.x)/det,v=(dy*b.x-dx*b.y)/det;
                if (u<0||v<0||u+v>1) continue;
                // L'inverse de la profondeur se conserve par interpolation.
                int idx=y*W+x;
                float iz=p[0].z+u*b.z+v*c.z;
                if (iz>z[idx]) { z[idx]=iz; ids[idx]=i; }
            }
        }
        for (int i:ids) if (i>=0) visible[i]=1;
        cout << "Pose " << cam << " • triangles retenus "
             << count(visible.begin(),visible.end(),1) << endl;
    }
    ofstream sortie("mask.bin",ios::binary);
    return sortie.write((char*)visible.data(),N)?0:4;
}
"""

TRI = np.dtype([('p','<f4',(3,3)),('rgb','u1',(3,)),('k','u1')])


def reunir(fichier, cible):
    a=np.memmap(fichier,dtype=TRI,mode='r')
    with tempfile.TemporaryDirectory() as d:
        Path(d,'carte.cpp').write_text(VISIBILITE)
        subprocess.run(['g++','-O3','-std=c++17','carte.cpp','-o','carte'],cwd=d,check=True)
        subprocess.run(['./carte',fichier.resolve(),'4096','6'],cwd=d,check=True)
        garde=np.fromfile(Path(d,'mask.bin'),dtype='?')
    # Conserver le gros œuvre et les volumes derrière les premières surfaces
    # pour la parallaxe, les ombres et les effets de réflexion sous la houle.
    for i in range(0,len(a),160000):
        t=a[i:i+160000]
        k,p=t['k'],t['p']
        _,y,z=p.mean(1).T
        aire=np.linalg.norm(np.cross(p[:,1]-p[:,0],p[:,2]-p[:,0]),axis=1)*.5
        centre=(y>18)&(z>7)
        garde[i:i+len(t)] |= ((aire>1.2) | ((k==0)&(y>20)) |
           ((k==5)&(y>32)&(z>45)&(aire>.004)) |
           ((k==7)&(aire>.005)) | (k==8) |
           (centre & (((k==9)&(aire>.24)) |
           ((k!=9)&(aire>.10)))) | ((k==6)&(aire>.35)))
    t=a[garde]
    brut=np.rint(t['p']*200)
    if not np.isfinite(brut).all() or np.abs(brut).max()>32767:
        raise ValueError("Le Mont doit tenir dans un cube de ±163,835 m autour de son origine")
    xyz=brut.astype('<i2')
    d=(xyz[:,1:]-xyz[:,:1]).astype('f')
    valide=np.any(np.cross(d[:,0],d[:,1]),axis=1)
    xyz,t=xyz[valide],t[valide]
    # Unités de cinq millimètres, codage différentiel entier sur les arêtes.
    xyz[:,1:]-=xyz[:,:1]
    q=np.concatenate((xyz.reshape(-1,9).view('u1'),t['rgb'],t['k'][:,None]),axis=1)
    with lzma.open(cible,'wb',preset=3) as f:
        f.write(np.ascontiguousarray(q.T))
    print(len(t),'triangles',cible.stat().st_size,'octets')


if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('source',type=Path)
    p.add_argument('cible',type=Path)
    args=p.parse_args()
    reunir(args.source,args.cible)
