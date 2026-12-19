// Tampon de profondeur. Coordonnées du centre du pixel, trois axes orthonormés par caméra.
#include <algorithm>
#include <cmath>
#include <cstdint>
#include <vector>
extern "C" void projet(int n,int k,int m,int W,int H,const float *c,const float *p,const int *t,const uint32_t *codes,float *buf,uint32_t *ids){
 #pragma omp parallel for num_threads(3) schedule(dynamic,1)
 for(int j=0;j<m;j++){
    auto R=c+12*j; auto B=buf+j*W*H;auto I=ids+j*W*H;
    std::vector<float> v(3*n);
    for(int q=0;q<3*n;q+=3) for(int a=0;a<3;a++)
      v[q+a]=p[q]*R[4*a]+p[q+1]*R[4*a+1]+p[q+2]*R[4*a+2]+R[4*a+3];
    for(int h=0;h<k;h++){
        auto a=&v[3*t[h*3]],b=&v[3*t[h*3+1]],d=&v[3*t[h*3+2]];
        double x=a[0],y=a[1],u=b[0],l=b[1],r=d[0],s=d[1];
        int i0=std::max(0,int(ceil(std::min({x,u,r})))),i1=std::min(W-1,int(floor(std::max({x,u,r}))));
        int j0=std::max(0,int(ceil(std::min({y,l,s})))),j1=std::min(H-1,int(floor(std::max({y,l,s}))));
        if(i1<i0||j1<j0)continue;
        u-=x;l-=y;r-=x;s-=y;double det=u*s-l*r;if(std::abs(det)<1e-10)continue;
        for(int w=j0;w<=j1;++w)for(int i=i0;i<=i1;++i){
            double A=((i-x)*s-(w-y)*r)/det,C=((w-y)*u-(i-x)*l)/det;
            if(A< -1e-7||C< -1e-7||A+C>1.0000001)continue;
            float z=a[2]+A*(b[2]-a[2])+C*(d[2]-a[2]);int Q=w*W+i;
            if(z>B[Q]){B[Q]=z;I[Q]=codes[h];}
        }
    }
 }
}
