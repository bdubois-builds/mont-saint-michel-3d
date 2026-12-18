// Projection orthographique verticale. Le pixel contient le triangle le plus haut.
// Les positions de calcul sont les centres de carrés de 10 cm.
#include <algorithm>
#include <cmath>
#include <cstdint>
extern "C" void projet(int n,int id,const float *p,const int *t,float *buf,uint16_t *ids){
    constexpr int W=3200,H=3000;
    for(int k=0;k<n;k++,t+=3){
        auto a=p+3*t[0],b=p+3*t[1],c=p+3*t[2];
        if(std::max({a[2],b[2],c[2]})<4)continue;
        double x=a[0]*10.+1599.5, y=a[1]*10.+1499.5;
        double u=b[0]*10.+1599.5, v=b[1]*10.+1499.5;
        double r=c[0]*10.+1599.5, s=c[1]*10.+1499.5;
        int i0=std::max(0,int(ceil(std::min({x,u,r})))),i1=std::min(W-1,int(floor(std::max({x,u,r}))));
        int j0=std::max(0,int(ceil(std::min({y,v,s})))),j1=std::min(H-1,int(floor(std::max({y,v,s}))));
        if(i1<i0||j1<j0)continue;
        u-=x;v-=y;r-=x;s-=y;
        double d=u*s-v*r;if(std::abs(d)<1e-9)continue;
        for(int j=j0;j<=j1;j++)for(int i=i0;i<=i1;i++){
            double A=((i-x)*s-(j-y)*r)/d, B=((j-y)*u-(i-x)*v)/d;
            if(A<-1e-7||B<-1e-7||A+B>1.0000001)continue;
            float z=a[2]+A*(b[2]-a[2])+B*(c[2]-a[2]);
            int q=j*W+i;if(z>buf[q]){buf[q]=z;ids[q]=id;}
        }
    }
}
