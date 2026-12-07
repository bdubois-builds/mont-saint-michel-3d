#include <vector>
#include <cmath>
#include <algorithm>
using namespace std;
struct P {
 double x,y,z;
 P operator-(P b)const{return {x-b.x,y-b.y,z-b.z};}
 P cross(P b)const{return {y*b.z-z*b.y,z*b.x-x*b.z,x*b.y-y*b.x};}
 double dot(P b)const{return x*b.x+y*b.y+z*b.z;}
};
static const int W=681,H=1081;
static vector<int> grid[W*H];
static int sizeP;
P* pos;
int ix(double x){return min(W-1,max(0,int((x+160)*2)));}
int iy(double y){return min(H-1,max(0,int((y+370)*2)));}
extern "C" void park(int n,P* p){
 pos=p;sizeP=n;
 for(int i=0;i<n;i++)grid[iy(p[i].y)*W+ix(p[i].x)].push_back(i);
}
extern "C" void scan(int id,int n,const int* ids,const P* pts,double* h,int* hit,int* block){
 for(int k=0;k<n;k++,ids+=3){
  const auto &A=pts[ids[0]],&B=pts[ids[1]],&C=pts[ids[2]];
  auto zmin=min({A.z,B.z,C.z}),zmax=max({A.z,B.z,C.z});
  if(zmin>83 || zmax<4.)continue;
  auto xmin=min({A.x,B.x,C.x}),xmax=max({A.x,B.x,C.x});
  auto ymin=min({A.y,B.y,C.y}),ymax=max({A.y,B.y,C.y});
  if(xmin>155||xmax<-135||ymin>155||ymax<-367)continue;
  P u=B-A,v=C-A,w=u.cross(v);
  double inv=fabs(w.z)<1e-13 ? 0. : 1./w.z;
  int x=ix(xmin-.051),last=ix(xmax+.051),top=iy(ymax+.051);
  for(int j=iy(ymin-.051);j<=top;j++)for(int i=x;i<=last;i++)for(int p:grid[W*j+i]){
   auto const &d=pos[p];
   if(d.z+2.1<zmin||d.z-.4>zmax||d.x<xmin-.051||d.x>xmax+.051||d.y<ymin-.051||d.y>ymax+.051)continue;
   P r=d-A;
   if(inv){
    double t=(r.x*v.y-r.y*v.x)*inv,q=(u.x*r.y-u.y*r.x)*inv;
    if(t>=-1.e-7&&q>=-1.e-7&&q+t<=1.0000001){
     double diff=t*u.z+q*v.z-r.z;
     if(diff>.245&&diff<1.9)block[p]=id;
     if(diff>h[p]&&diff<=.245){h[p]=diff;hit[p]=id;}
    }
   }
   if(p+1<sizeP && d.z+.39<zmax&&d.z+1.94>zmin){
    P dir=pos[p+1]-d;
    if(fabs(dir.x)>.055||fabs(dir.y)>.055||fabs(dir.z)>.246)continue;
    auto det=-dir.dot(w);
    if(fabs(det)<1e-13)continue;
    P sv=dir.cross(v);
    for(double val:{.53,1.17,1.63}){
     P test=r;test.z+=val;
     double m=test.dot(w)/det;
     if(m>=0&&m<=1){
      double a=test.dot(sv)/det,b=dir.dot(test.cross(u))/det;
      if(a>=0&&b>=0&&a+b<=1)block[p]=id;
     }
    }
   }
  }
 }
}
