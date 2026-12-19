// Présélection des maillages par caméra. Z inverse et marge périphérique.
// Les triangles coupés par le plan proche sont ignorés pour ce seul filtre de visibilité.
#include <algorithm>
#include <cmath>
#include <cstdint>
#include <vector>
struct Point {float x,y,z; unsigned hors;};
extern "C" void cadrer(int n,int k,int m,int W,int H,const float*c,const float*p,const int*t,
        const uint32_t*ids,float*depth,uint32_t*idx){
 #pragma omp parallel for num_threads(4) schedule(dynamic,1)
 for(int j=0;j<m;j++){
    auto a=c+12*j;auto B=depth+W*H*j;auto I=idx+W*H*j;
    std::vector<Point>v(n);unsigned out=31;
    for(int l=0;l<n;++l){
        float x=p[3*l],y=p[3*l+1],z=p[3*l+2];
        float D=x*a[8]+y*a[9]+z*a[10]+a[11];
        float r=1/std::max(.001f,D);
        float X=(x*a[0]+y*a[1]+z*a[2]+a[3])*r+W*.5f;
        float Y=(x*a[4]+y*a[5]+z*a[6]+a[7])*r+H*.5f;
        unsigned h=(D<.05f?16u:0u)|(X<0?1u:0u)|(X>=W?2u:0u)|(Y<0?4u:0u)|(Y>=H?8u:0u);
        v[l]={X,Y,r,h};out&=h;
    }
    if(out)continue;
    for(int l=0;l<k;l++){
        const Point &u=v[t[l*3]],&q=v[t[l*3+1]],&w=v[t[l*3+2]];
        if((u.hors&q.hors&w.hors)||((u.hors|q.hors|w.hors)&16))continue;
        int i0=std::max(0,int(ceilf(std::min({u.x,q.x,w.x}))));
        int i1=std::min(W-1,int(floorf(std::max({u.x,q.x,w.x}))));
        if(i0>i1)continue;
        int j0=std::max(0,int(ceilf(std::min({u.y,q.y,w.y}))));
        int j1=std::min(H-1,int(floorf(std::max({u.y,q.y,w.y}))));
        if(j0>j1)continue;
        float dx=q.x-u.x,dy=q.y-u.y,ex=w.x-u.x,ey=w.y-u.y;
        float det=dx*ey-dy*ex;if(fabsf(det)<1.e-9f)continue;
        for(int y=j0;y<=j1;++y)for(int x=i0;x<=i1;++x){
            float A=((x-u.x)*ey-(y-u.y)*ex)/det,D=((y-u.y)*dx-(x-u.x)*dy)/det;
            if(A<-.000001f||D<-.000001f||D+A>1.000001f)continue;
            float z=u.z+A*(q.z-u.z)+D*(w.z-u.z);
            int e=y*W+x;if(z>B[e]){B[e]=z;I[e]=ids[l];}
        }
    }
 }
}

