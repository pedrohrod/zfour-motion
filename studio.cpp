// Orthographic software renderer. World units are metres, Y is up.
#include <cmath>
#include <algorithm>
#include <cstdint>
using namespace std;
constexpr int OUT=720;      // output size in pixels
constexpr int N=OUT*2;      // 2x supersampled raster
constexpr float SC=N/1080.f; // pixel radii below were tuned at N=1080
struct V{
 float x,y,z;
 V operator+(V b)const{return{x+b.x,y+b.y,z+b.z};}
 V operator-(V b)const{return{x-b.x,y-b.y,z-b.z};}
 V operator*(float s)const{return{x*s,y*s,z*s};}
 float dot(V b)const{return x*b.x+y*b.y+z*b.z;}
 V cross(V b)const{return{y*b.z-z*b.y,z*b.x-x*b.z,x*b.y-y*b.x};}
 V unit()const{return *this*(1/sqrtf(dot(*this)+1e-22f));}
};
V cam,rightv,up,origin;
constexpr int M=N/2;
float mask[M][M],tmp[M][M],surface[N][N];
float zoom,depth[N][N];
uint8_t rgb[N][N][3];
V project(V p){p=p-origin;return {N*.5f+zoom*rightv.dot(p),N*.5f-zoom*up.dot(p),cam.dot(p)};}
bool mat,measuring,decor=true;float matx,matlength;
double bu0,bu1,bv0,bv1; // projected extents (metres) collected while measuring
int bgr=249,bgg=248,bgb=245;
extern "C" void backdrop(int r,int g,int b){bgr=r;bgg=g;bgb=b;}
extern "C" int out_size(){return OUT;}
extern "C" void decorations(int on){decor=on;} // floor shadows; off to judge the silhouette alone
extern "C" void measure(int on){measuring=on;bu0=bv0=1e9;bu1=bv1=-1e9;}
extern "C" void bounds(double *o){o[0]=bu0;o[1]=bu1;o[2]=bv0;o[3]=bv1;}
extern "C" void pad(double x,double length){
 mat=true;matx=x;matlength=length;
 if(!measuring)return;
 // The floor mat is support: keep all of it (plus its soft edge) inside the frame.
 for(int i:{-1,1})for(int j:{-1,1}){
 V p={float(x+i*(length*.5+.04)),0,j*.44f};
 double a=rightv.dot(p),b=up.dot(p);
 bu0=min(bu0,a);bu1=max(bu1,a);bv0=min(bv0,b);bv1=max(bv1,b);
 }}
extern "C" void start(double x,double y,double size,double yaw,double tilt){
 mat=false;
 origin={(float)x,(float)y,0}; zoom=N/size;
 rightv={(float)cos(yaw),0,(float)-sin(yaw)};
 cam={(float)(sin(yaw)*cos(tilt)),(float)sin(tilt),(float)(cos(yaw)*cos(tilt))}; up=cam.cross(rightv);
 if(measuring)return;
 for(auto &row:mask)fill(row,row+M,0.f);
 for(int j=0;j<N;j++){
 for(int i=0;i<N;i++){
 depth[j][i]=-20;
 surface[j][i]=1;
 }}
}
extern "C" void shadow(double x,double z,double radius,double strength){
 if(measuring||!decor)return;
 V p=project({float(x),0,float(z)});
 float r=zoom*radius,h=r*cam.y+4;
 for(int j=max(0,int(p.y-h));j<min(N,int(p.y+h+1));j++)
 for(int i=max(0,int(p.x-r));i<min(N,int(p.x+r+1));i++){
 float a=(i-p.x)/r,b=(j-p.y)/h,f=max(0.f,1-a*a-b*b);
 surface[j][i]*=1-.29*strength*f*f;
 }}
// Render light-space silhouettes on the studio floor.
void cast(V a,V b,V c){
 V q=b-a,r=c-a;
 float det=q.x*r.y-q.y*r.x;
 if(abs(det)<.0001)return;
 int x0=max(0,(int)min({a.x,b.x,c.x})),x1=min(M-1,(int)max({a.x,b.x,c.x}));
 int y0=max(0,(int)min({a.y,b.y,c.y})),y1=min(M-1,(int)max({a.y,b.y,c.y}));
 float inv=1/det;
 for(int j=y0;j<=y1;j++)for(int i=x0;i<=x1;i++){
 float x=i-a.x,y=j-a.y,u=(x*r.y-y*r.x)*inv,v=(y*q.x-x*q.y)*inv;
 if(u<0||v<0||u+v>1)continue;
 float altitude=max(0.f,a.z+q.z*u+r.z*v);
 mask[j][i]=max(mask[j][i],.26f/(1+1.6f*altitude));
 }}
void blur(int radius){
 for(int y=0;y<M;y++){
 float s=0;
 for(int x=-radius;x<M;x++){
 if(x+radius<M)s+=mask[y][x+radius];
 if(x>radius)s-=mask[y][x-radius-1];
 if(x>=0)tmp[y][x]=s/(2*radius+1);
 }}
 for(int x=0;x<M;x++){
 float s=0;
 for(int y=-radius;y<M;y++){
 if(y+radius<M)s+=tmp[y+radius][x];
 if(y>radius)s-=tmp[y-radius-1][x];
 if(y>=0)mask[y][x]=s/(2*radius+1);
 }}
}
struct Point{V p,c;};
void triangle(Point a,Point b,Point c){
 V q=b.p-a.p,r=c.p-a.p;
 float det=q.x*r.y-q.y*r.x;
 if(abs(det)<.0001)return;
 int x0=max(0,(int)min({a.p.x,b.p.x,c.p.x})),x1=min(N-1,(int)max({a.p.x,b.p.x,c.p.x}));
 int y0=max(0,(int)min({a.p.y,b.p.y,c.p.y})),y1=min(N-1,(int)max({a.p.y,b.p.y,c.p.y}));
 V dc=b.c-a.c,ec=c.c-a.c;
 float inv=1/det;
 for(int j=y0;j<=y1;j++)for(int i=x0;i<=x1;i++){
 float x=i-a.p.x,y=j-a.p.y,u=(x*r.y-y*r.x)*inv,v=(y*q.x-x*q.y)*inv;
 if(u<-.0001||v<-.0001||u+v>1.0001)continue;
 float d=a.p.z+u*q.z+v*r.z;
 if(d<=depth[j][i])continue;
 depth[j][i]=d;V col=a.c+dc*u+ec*v;
 auto out=rgb[j][i];out[0]=min(255.f,col.x);out[1]=min(255.f,col.y);out[2]=min(255.f,col.z);
 }}
V shade(V n,V base){
 V key={.49,.82,.29},fill={-.57,.36,.735};
 float l=.48f+.43f*max(0.f,n.dot(key))+.26f*max(0.f,n.dot(fill))+.095*n.y;
 float edge=max(0.f,1-abs(n.dot(cam))),rim=edge*edge;
 float s=max(0.f,n.dot((cam+key).unit()));s*=s;s*=s;s*=s;s*=s;
 return base*l+V{1,.975,.95}*(rim*(8+24*max(0.f,n.y-n.x*.6f))+s*10+max(0.f,n.y)*6);
}
extern "C" void loft(double *v,int m,int color,int k){
 V a={(float)v[0],(float)v[1],(float)v[2]},b={(float)v[3],(float)v[4],(float)v[5]},hint={(float)v[6],(float)v[7],(float)v[8]};
 V t=(b-a).unit(),w=hint.cross(t).unit(),f=t.cross(w);
 V base={float(color>>16),float((color>>8)&255),float(color&255)};
 V pos[40][40],floorPts[40][40];Point pts[40][40];
 for(int j=0;j<m;j++){
 double *h=v+9+4*j;
 for(int i=0;i<k;i++){
 float angle=(i+(k==4?.5:0))*6.2831853/k;
 pos[j][i]=a+(b-a)*h[0]+f*(h[3]+h[1]*cosf(angle))+w*(h[2]*sinf(angle));
 }}
 if(measuring){
 for(int j=0;j<m;j++)for(int i=0;i<k;i++){
 double a=rightv.dot(pos[j][i]),b=up.dot(pos[j][i]);
 bu0=min(bu0,a);bu1=max(bu1,a);bv0=min(bv0,b);bv1=max(bv1,b);
 }
 return;
 }
 for(int j=0;j<m;j++)for(int i=0;i<k;i++){
 V u=pos[j][(i+1)%k]-pos[j][(i+k-1)%k],d=pos[min(m-1,j+1)][i]-pos[max(0,j-1)][i];
 V n=d.cross(u).unit();
 V p=pos[j][i];
 V flat=project(V{p.x-p.y*.31f,0,p.z-p.y*.34f})*.5;
 flat.z=p.y;
 floorPts[j][i]=flat;
 pts[j][i]={project(pos[j][i]),shade(n,base)};
 }
 for(int j=1;j<m;j++)for(int i=0;i<k;i++){
 int h=(i+1)%k;
 if(decor){
 cast(floorPts[j-1][i],floorPts[j][i],floorPts[j][h]);
 cast(floorPts[j-1][i],floorPts[j][h],floorPts[j-1][h]);
 }
 triangle(pts[j-1][i],pts[j][i],pts[j][h]);triangle(pts[j-1][i],pts[j][h],pts[j-1][h]);
 }}
extern "C" void finish(unsigned char *out){
 blur(round(3*SC));blur(round(4*SC));blur(round(3*SC));
 for(int y=0;y<N;y+=2)for(int x=0;x<N;x+=2){
 float f=surface[y][x]*min(1.f,1-mask[y/2][x/2]);
 V c={(float)bgr,(float)bgg,(float)bgb};
 if(mat){
 float a=(x-N*.5f)/zoom,b=((y-N*.5f)/zoom-origin.y*up.y)/cam.y;
 float dx=max(0.f,abs(origin.x+a*rightv.x-b*rightv.z-matx)-matlength*.5f+.084f);
 float dz=max(0.f,abs(a*rightv.z+b*rightv.x)-.313f);
 float d=sqrtf(dx*dx+dz*dz)-.084f;
 if(d<.004)c=d<-.004?V{79,89,90}:V{57,64,64};
 else if(d<.033)f*=1-.18f*(1-d/.033f);
 }
 for(int j=y;j<y+2;j++)for(int i=x;i<x+2;i++)if(depth[j][i]<-10){
 auto o=rgb[j][i];o[0]=c.x*f;o[1]=c.y*f;o[2]=c.z*f;
 }}
 // Short range contact occlusion and antialiasing
 for(int y=0;y<N;y+=2)for(int x=0;x<N;x+=2){
 float d=depth[y][x],factor=.25;
 const int E=round(16*SC),R1=round(5*SC),R2=round(14*SC),A=round(3*SC);
 if(d>-10&&x>=E&&x<N-E&&y>=E&&y<N-E){
 float occ=0;
 for(int r:{R1,R2})for(int j=-r;j<=r;j+=r)for(int i=-r;i<=r;i+=r){
 float h=(depth[y+j][x+i]-d)*zoom;
 if(h>r*.7f&&h<zoom*.25f)occ+=min(1.f,h/r-.7f);
 }
 factor*=1-.028f*occ;
 }
 for(int i=0;i<3;i++){
 float value=.25f*(rgb[y][x][i]+rgb[y+1][x][i]+rgb[y][x+1][i]+rgb[y+1][x+1][i]);
 if(d>-10 && x>2*A+1 && y>2*A+1 && x<N-2*A-2 && y<N-2*A-2){
 float sum=0,weight=0;
 for(int dy=-2*A;dy<=2*A;dy+=A)for(int dx=-2*A;dx<=2*A;dx+=A){
 float w=max(0.f,1-abs(d-depth[y+dy][x+dx])*37);
 if(abs(int(rgb[y+dy][x+dx][0])-int(rgb[y][x][0]))<80){
 sum+=w*rgb[y+dy][x+dx][i];weight+=w;
 }}
 if(weight>2)value=value*.31f+.69f*sum/weight;
 }
 *out++=4*factor*value;
 }
 }}
