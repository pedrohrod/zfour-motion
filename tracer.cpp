// Small studio ray tracer for skinned, textured bodies and simple equipment. Metres, Y up, no dependencies.
#include <cmath>
#include <vector>
#include <thread>
#include <atomic>
#include <algorithm>
#include <unordered_map>
#include <cstdint>
#include <cstring>
using namespace std;
struct V{float x=0,y=0,z=0;
 V operator+(V b)const{return{x+b.x,y+b.y,z+b.z};} V operator-(V b)const{return{x-b.x,y-b.y,z-b.z};}
 V operator*(float s)const{return{x*s,y*s,z*s};} V operator*(V b)const{return{x*b.x,y*b.y,z*b.z};}
 V&operator+=(V b){x+=b.x;y+=b.y;z+=b.z;return*this;}
 float dot(V b)const{return x*b.x+y*b.y+z*b.z;} V cross(V b)const{return{y*b.z-z*b.y,z*b.x-x*b.z,x*b.y-y*b.x};}
 float len()const{return sqrtf(dot(*this));} V unit()const{return *this*(1/sqrtf(dot(*this)+1e-20f));}
 float operator[](int i)const{return i==0?x:i==1?y:z;}};
static V mix(V a,V b,float t){return a*(1-t)+b*t;}
struct Tex{int w=0,h=0;vector<float>d;int c=3;
 void at(float u,float v,float*o)const{
  u=u-floorf(u);v=v-floorf(v);float x=u*w-.5f,y=(1-v)*h-.5f;int i=(int)floorf(x),j=(int)floorf(y);float a=x-i,b=y-j;
  auto X=[&](int q){return min(max(q,0),w-1);};auto Y=[&](int q){return min(max(q,0),h-1);};
  const float*p=&d[(Y(j)*w+X(i))*c],*q=&d[(Y(j)*w+X(i+1))*c],*r=&d[(Y(j+1)*w+X(i))*c],*s=&d[(Y(j+1)*w+X(i+1))*c];
  for(int k=0;k<c;k++)o[k]=(p[k]*(1-a)+q[k]*a)*(1-b)+(r[k]*(1-a)+s[k]*a)*b;}};
// colour (linear) + skin mask, tangent normal + gloss
static Tex colour[8],relief[8];
struct Tri{V p,e1,e2;V n[3],t[3];float uv[3][2];V base;float metal,rough;int tex;};
static vector<Tri> T;static vector<int> order_;
struct Node{V lo,hi;int a,n;};static vector<Node> B;
extern "C" void texture(int id,int w,int h,const float*rgbm,const float*nrmg){
 colour[id].w=relief[id].w=w;colour[id].h=relief[id].h=h;colour[id].c=relief[id].c=4;
 colour[id].d.assign(rgbm,rgbm+(size_t)w*h*4);relief[id].d.assign(nrmg,nrmg+(size_t)w*h*4);}
extern "C" void clear(){T.clear();}
extern "C" void body(int n,const float*p,const float*nr,const float*tg,const float*uv,const int*mat){
 for(int i=0;i<n;i++){Tri t;V q[3];for(int k=0;k<3;k++){const float*a=p+(i*3+k)*3,*b=nr+(i*3+k)*3,*c=tg+(i*3+k)*3;
  q[k]={a[0],a[1],a[2]};t.n[k]={b[0],b[1],b[2]};t.t[k]={c[0],c[1],c[2]};t.uv[k][0]=uv[(i*3+k)*2];t.uv[k][1]=uv[(i*3+k)*2+1];}
  t.p=q[0];t.e1=q[1]-q[0];t.e2=q[2]-q[0];t.tex=mat[i];t.metal=0;t.rough=.5f;t.base={1,1,1};T.push_back(t);}}
// untextured mesh with creased smooth normals
extern "C" void solid(int n,const float*p,const float*rgb,float metal,float rough,float crease){
 vector<V> f(n);unordered_map<uint64_t,vector<int>> at;
 auto P=[&](int i,int k){const float*a=p+(i*3+k)*3;return V{a[0],a[1],a[2]};};
 auto key=[&](V a){auto q=[](float v){return (uint64_t)(int64_t)llroundf(v*20000+2000000)&0x1fffff;};return q(a.x)|q(a.y)<<21|q(a.z)<<42;};
 for(int i=0;i<n;i++){f[i]=(P(i,1)-P(i,0)).cross(P(i,2)-P(i,0));for(int k=0;k<3;k++)at[key(P(i,k))].push_back(i);}
 for(int i=0;i<n;i++){if(f[i].len()<1e-10f)continue;Tri t;V u=f[i].unit();
  for(int k=0;k<3;k++){V s;for(int j:at[key(P(i,k))])if(f[j].unit().dot(u)>crease)s+=f[j];t.n[k]=s.unit();t.uv[k][0]=t.uv[k][1]=0;}
  t.p=P(i,0);t.e1=P(i,1)-t.p;t.e2=P(i,2)-t.p;t.base={rgb[0],rgb[1],rgb[2]};t.metal=metal;t.rough=rough;t.tex=-1;T.push_back(t);}}
static V cen(const Tri&t){return t.p+(t.e1+t.e2)*(1/3.f);}
static void split(int node,int a,int n){
 V lo{1e9f,1e9f,1e9f},hi=lo*-1,cl=lo,ch=hi;
 for(int i=a;i<a+n;i++){Tri&t=T[order_[i]];for(V q:{t.p,t.p+t.e1,t.p+t.e2}){lo={min(lo.x,q.x),min(lo.y,q.y),min(lo.z,q.z)};hi={max(hi.x,q.x),max(hi.y,q.y),max(hi.z,q.z)};}
  V c=cen(t);cl={min(cl.x,c.x),min(cl.y,c.y),min(cl.z,c.z)};ch={max(ch.x,c.x),max(ch.y,c.y),max(ch.z,c.z)};}
 B[node].lo=lo;B[node].hi=hi;B[node].a=a;B[node].n=n;if(n<=4)return;
 V d=ch-cl;int best=-1,cut=0;float cost=1e30f;const int K=12;
 for(int ax=0;ax<3;ax++){if(d[ax]<1e-7f)continue;int cnt[K]={};V l[K],h[K];for(int k=0;k<K;k++){l[k]={1e9f,1e9f,1e9f};h[k]=l[k]*-1;}
  for(int i=a;i<a+n;i++){Tri&t=T[order_[i]];int k=min(K-1,(int)((cen(t)[ax]-cl[ax])/d[ax]*K));cnt[k]++;for(V q:{t.p,t.p+t.e1,t.p+t.e2}){l[k]={min(l[k].x,q.x),min(l[k].y,q.y),min(l[k].z,q.z)};h[k]={max(h[k].x,q.x),max(h[k].y,q.y),max(h[k].z,q.z)};}}
  auto area=[](V l,V h){V e=h-l;return e.x<0?0:e.x*e.y+e.y*e.z+e.z*e.x;};
  float right[K];int rc[K];V L{1e9f,1e9f,1e9f},H=L*-1;int c=0;
  for(int k=K-1;k>0;k--){c+=cnt[k];L={min(L.x,l[k].x),min(L.y,l[k].y),min(L.z,l[k].z)};H={max(H.x,h[k].x),max(H.y,h[k].y),max(H.z,h[k].z)};right[k]=area(L,H);rc[k]=c;}
  L={1e9f,1e9f,1e9f};H=L*-1;c=0;
  for(int k=0;k<K-1;k++){c+=cnt[k];L={min(L.x,l[k].x),min(L.y,l[k].y),min(L.z,l[k].z)};H={max(H.x,h[k].x),max(H.y,h[k].y),max(H.z,h[k].z)};
   if(!c||!rc[k+1])continue;float s=area(L,H)*c+right[k+1]*rc[k+1];if(s<cost){cost=s;best=ax;cut=k;}}}
 int m;if(best<0)m=n/2;else m=int(partition(order_.begin()+a,order_.begin()+a+n,[&](int i){return min(K-1,(int)((cen(T[i])[best]-cl[best])/d[best]*K))<=cut;})-order_.begin())-a;
 if(m<=0||m>=n)m=n/2;
 int c=B.size();B.push_back({});B.push_back({});B[node].a=c;B[node].n=0;split(c,a,m);split(c+1,a+m,n-m);}
static void build(){order_.resize(T.size());for(size_t i=0;i<T.size();i++)order_[i]=i;B.clear();B.reserve(T.size()*2+2);B.push_back({});split(0,0,T.size());
 vector<Tri> s(T.size());for(size_t i=0;i<T.size();i++)s[i]=T[order_[i]];T.swap(s);}
struct Hit{float t,u,v;int i;};
static bool trace(V o,V d,float far,Hit&h,bool any){
 h.t=far;h.i=-1;V in{1/(fabsf(d.x)<1e-9f?1e-9f:d.x),1/(fabsf(d.y)<1e-9f?1e-9f:d.y),1/(fabsf(d.z)<1e-9f?1e-9f:d.z)};
 auto box=[&](const Node&n){float a=(n.lo.x-o.x)*in.x,b=(n.hi.x-o.x)*in.x,c=(n.lo.y-o.y)*in.y,e=(n.hi.y-o.y)*in.y,f=(n.lo.z-o.z)*in.z,g=(n.hi.z-o.z)*in.z;
  float lo=max(max(min(a,b),min(c,e)),max(min(f,g),0.f)),hi=min(min(max(a,b),max(c,e)),min(max(f,g),h.t));return lo<=hi?lo:1e30f;};
 int st[64],sp=0;if(box(B[0])>=1e30f)return false;st[sp++]=0;
 while(sp){const Node&n=B[st[--sp]];
  if(n.n){for(int i=n.a;i<n.a+n.n;i++){const Tri&t=T[i];V p=d.cross(t.e2);float det=t.e1.dot(p);if(fabsf(det)<1e-14f)continue;float k=1/det;V s=o-t.p;float u=s.dot(p)*k;if(u<0||u>1)continue;V q=s.cross(t.e1);float v=d.dot(q)*k;if(v<0||u+v>1)continue;float w=t.e2.dot(q)*k;if(w>1e-5f&&w<h.t){h={w,u,v,i};if(any)return true;}}}
  else{float a=box(B[n.a]),b=box(B[n.a+1]);if(a<b){if(b<1e30f)st[sp++]=n.a+1;st[sp++]=n.a;}else{if(a<1e30f)st[sp++]=n.a;if(b<1e30f)st[sp++]=n.a+1;}}}
 return h.i>=0;}
static bool blocked(V o,V d){Hit h;return trace(o,d,6,h,true);}
static V around(V d,float r,float a){V t=(fabsf(d.y)<.9f?V{0,1,0}:V{1,0,0}).cross(d).unit(),b=d.cross(t);return (d+t*(r*cosf(a))+b*(r*sinf(a))).unit();}
static V hemi(V n,float u,float a){V t=(fabsf(n.y)<.9f?V{0,1,0}:V{1,0,0}).cross(n).unit(),b=n.cross(t);float r=sqrtf(u);return (t*(r*cosf(a))+b*(r*sinf(a))+n*sqrtf(max(0.f,1-u))).unit();}
static int W,H;static vector<V> alb,irr,spc,nor,flo;static vector<float> cov,dep,ski,flr;
// studio lights: soft key in front of the athlete, cool strip behind, dome fill
static const V KEY=V{.55f,.80f,.62f}.unit(),RIM=V{-.62f,.52f,-.62f}.unit();
static V keyc,rimc;
static V sky(V d){float t=.5f+.5f*d.y;V c=mix(V{.11f,.108f,.11f},V{.50f,.54f,.60f},t*t);float front=max(0.f,d.dot(V{.25f,.2f,.95f}.unit()));return c+V{.26f,.255f,.25f}*(front*front);}
static float ggx(float nh,float r){float a=r*r;a*=a;float d=nh*nh*(a-1)+1;return a/(3.1416f*d*d);}
extern "C" void lights(float k,float r){keyc=V{3.35f,3.15f,2.90f}*k;rimc=V{1.75f,1.95f,2.25f}*r;}
extern "C" int triangles(){return T.size();}
// mat: x centre, length (0 = none). target/eye in metres, size = visible height at the target
extern "C" void render(int w,int h,int spp,int threads,const float*eye_,const float*target_,float size,float matx,float matlen){
 W=w;H=h;size_t N=(size_t)w*h;alb.assign(N,{});irr.assign(N,{});spc.assign(N,{});nor.assign(N,{});flo.assign(N,{});cov.assign(N,0);dep.assign(N,0);ski.assign(N,0);flr.assign(N,0);build();
 V eye{eye_[0],eye_[1],eye_[2]},tg{target_[0],target_[1],target_[2]},fw=(tg-eye).unit(),rt=fw.cross({0,1,0}).unit(),up=rt.cross(fw);float dist=(tg-eye).len(),half=size*.5f/dist;
 atomic<int> row{0};auto work=[&]{int y;while((y=row++)<h)for(int x=0;x<w;x++){
  size_t id=(size_t)y*w+x;uint32_t s=(x*73856093u)^(y*19349663u);s^=s>>13;s*=0x5bd1e995;s^=s>>15;auto rnd=[&](int k){uint32_t q=s+k*0x9e3779b9u;q^=q>>16;q*=0x85ebca6b;q^=q>>13;q*=0xc2b2ae35;q^=q>>16;return q*2.3283064e-10f;};
  float r0=rnd(1),r1=rnd(2),r2=rnd(3),r3=rnd(4),r4=rnd(5),r5=rnd(6),r6=rnd(7),r7=rnd(8);int hits=0,fl=0,lit=0;
  for(int k=0;k<spp;k++){if(k==6&&!hits&&lit==6)break; // open floor, nothing near
   auto F=[](float v){return v-floorf(v);};float g1=.7548777f*k,g2=.5698403f*k;
   float px=(x+F(r0+g1))/w*2-1,py=1-(y+F(r1+g2))/h*2;V d=(fw+rt*(px*half*w/h)+up*(py*half)).unit();Hit h1;bool ok=trace(eye,d,100,h1,false);
   float tf=d.y<-1e-4f?-eye.y/d.y:1e9f;
   if(!ok||tf<h1.t){if(tf>60){lit++;continue;}V p=eye+d*tf,o=p+V{0,1e-3f,0};fl++;
     float kv=blocked(o,around(KEY,.30f*sqrtf(F(r2+g1)),6.2832f*F(r3+g2)))?0:1;V a=hemi({0,1,0},F(r4+g1),6.2832f*F(r5+g2));float sv=blocked(o,a)?0:1;
     float l=.46f*kv+.54f*sv;V c{l,l,l};flo[id]+=c;lit+=l>.99f;
     if(matlen>0){float dx=max(0.f,fabsf(p.x-matx)-matlen*.5f+.05f),dz=max(0.f,fabsf(p.z)-.30f+0.f);if(dx*dx+dz*dz<.05f*.05f)flr[id]+=1;}
     continue;}
   const Tri&t=T[h1.i];float b=h1.u,c=h1.v,a=1-b-c;V p=eye+d*h1.t,gn=t.e1.cross(t.e2).unit();if(gn.dot(d)>0)gn=gn*-1;
   V n=(t.n[0]*a+t.n[1]*b+t.n[2]*c).unit();if(n.dot(gn)<0)n=n*-1;V al=t.base;float gloss=.2f,rough=t.rough,skin=0;
   if(t.tex>=0){float u=t.uv[0][0]*a+t.uv[1][0]*b+t.uv[2][0]*c,v=t.uv[0][1]*a+t.uv[1][1]*b+t.uv[2][1]*c,q[4];colour[t.tex].at(u,v,q);al={q[0],q[1],q[2]};skin=q[3];relief[t.tex].at(u,v,q);gloss=q[3];
    V tn=(t.t[0]*a+t.t[1]*b+t.t[2]*c);tn=(tn-n*n.dot(tn)).unit();V bt=n.cross(tn);n=(tn*q[0]+bt*q[1]+n*q[2]).unit();rough=skin>.5f?.44f:.72f;}
   if(n.dot(d)>-.02f)n=(n-d*(n.dot(d)+.02f)).unit();
   V o=p+gn*8e-4f,vw=d*-1;V L=around(KEY,.24f*sqrtf(F(r2+g1)),6.2832f*F(r3+g2)),R=around(RIM,.20f*sqrtf(F(r6+g1)),6.2832f*F(r7+g2)),S=hemi(n,F(r4+g1),6.2832f*F(r5+g2));
   V di,sp;float f0=t.tex>=0?(skin>.5f?.028f:.02f):.04f;float nv=max(.02f,n.dot(vw));V tint=t.metal>0?al:V{1,1,1};float fr=t.metal>0?.75f:f0*(1+gloss*5);
   auto lamp=[&](V l,V col){float nl=n.dot(l),wr=skin*.18f,df=max(0.f,(nl+wr)/(1+wr));if(df<=0||gn.dot(l)<-.25f)return;if(blocked(o,l))return;di+=col*(df*.3183f);
     if(nl>0){V hv=(l+vw).unit();float sc=powf(1-max(0.f,hv.dot(vw)),5.f);sp+=tint*col*(ggx(max(0.f,n.dot(hv)),rough)*(fr+(1-fr)*sc)*nl/(4*max(.12f,nv)*max(.2f,nl)+.05f));}};
   lamp(L,keyc);lamp(R,rimc);Hit h2;
   if(S.dot(gn)>0){if(trace(o,S,3,h2,false)){const Tri&t2=T[h2.i];V c2=t2.base;if(t2.tex>=0){float q[4];float a2=1-h2.u-h2.v;colour[t2.tex].at(t2.uv[0][0]*a2+t2.uv[1][0]*h2.u+t2.uv[2][0]*h2.v,t2.uv[0][1]*a2+t2.uv[1][1]*h2.u+t2.uv[2][1]*h2.v,q);c2={q[0],q[1],q[2]};}di+=c2*.34f;}else di+=sky(S);}
   V rf=d-n*(2*d.dot(n));float fz=fr+(1-fr)*powf(1-nv,5.f)*(t.metal>0?1:.45f);if(rf.dot(gn)>0&&(t.metal>0||fz>.03f)){V r9=around(rf,rough*.5f*sqrtf(F(r2+g2)),6.2832f*F(r6+g2));if(!blocked(o,r9))sp+=tint*sky(r9)*(fz*(t.metal>0?1.35f:.8f));}
   if(t.metal>0)al=al*.25f;
   alb[id]+=al;irr[id]+=di;spc[id]+=sp;nor[id]+=n;dep[id]+=h1.t;ski[id]+=skin;hits++;}
  if(hits){float q=1.f/hits;alb[id]=alb[id]*q;irr[id]=irr[id]*q;spc[id]=spc[id]*q;nor[id]=nor[id].unit();dep[id]*=q;ski[id]*=q;}
  if(fl){flo[id]=flo[id]*(1.f/fl);flr[id]/=fl;}else flo[id]=V{1,1,1};cov[id]=hits/(float)spp;}};
 vector<thread> th;for(int i=0;i<threads;i++)th.emplace_back(work);for(auto&t:th)t.join();
 // edge-aware a-trous filter on light only (texture stays sharp); skin gets a wider, redder diffusion
 auto par=[&](auto f){atomic<int> r{0};vector<thread> v;for(int i=0;i<threads;i++)v.emplace_back([&]{int y;while((y=r++)<h)f(y);});for(auto&t:v)t.join();};
 float ppm=h/size;vector<V> a,b,c;const float K[3]={.375f,.25f,.0625f};
 for(int pass=0;pass<3;pass++){int st=1<<pass;a=irr;b=spc;c=flo;
  par([&](int y){for(int x=0;x<w;x++){size_t i=(size_t)y*w+x;
   if(cov[i]>0){V s,q;float ws=0;for(int dy=-2;dy<=2;dy++)for(int dx=-2;dx<=2;dx++){int X=x+dx*st,Y=y+dy*st;if(X<0||Y<0||X>=w||Y>=h)continue;size_t j=(size_t)Y*w+X;if(cov[j]<=0)continue;float nd=max(0.f,nor[i].dot(nor[j]));nd*=nd;nd*=nd;nd*=nd;nd*=nd;float g=K[abs(dx)]*K[abs(dy)]*nd*expf(-fabsf(dep[i]-dep[j])*60)*(fabsf(ski[i]-ski[j])<.4f?1:.1f);s+=a[j]*g;q+=b[j]*g;ws+=g;}if(ws>1e-5f){irr[i]=s*(1/ws);spc[i]=pass<2?q*(1/ws):b[i];}}
   if(cov[i]<1){V s;float ws=0;int sf=st*2;for(int dy=-2;dy<=2;dy++)for(int dx=-2;dx<=2;dx++){int X=x+dx*sf,Y=y+dy*sf;if(X<0||Y<0||X>=w||Y>=h)continue;size_t j=(size_t)Y*w+X;if(cov[j]>=1)continue;float g=K[abs(dx)]*K[abs(dy)]*expf(-fabsf(c[i].x-c[j].x)*(pass?6:2));s+=c[j]*g;ws+=g;}if(ws>1e-5f)flo[i]=s*(1/ws);}}});}
 for(int ax=0;ax<2;ax++){a=irr;par([&](int y){for(int x=0;x<w;x++){size_t i=(size_t)y*w+x;if(cov[i]<=0||ski[i]<.5f)continue;V s,ws;int R=max(1,(int)(ppm*.011f));for(int k=-R;k<=R;k++){int X=ax?x:x+k,Y=ax?y+k:y;if(X<0||Y<0||X>=w||Y>=h)continue;size_t j=(size_t)Y*w+X;if(cov[j]<=0||ski[j]<.4f)continue;float m=k/ppm,e=expf(-fabsf(dep[i]-dep[j])*70);V g{expf(-m*m/(2*.0050f*.0050f))*e,expf(-m*m/(2*.0021f*.0021f))*e,expf(-m*m/(2*.0013f*.0013f))*e};s+=a[j]*g;ws+=g;}irr[i]={s.x/ws.x,s.y/ws.y,s.z/ws.z};}});}
}
static float enc(float v){v=max(0.f,v);v=v*(1+v/6.f)/(1+v*.62f);v=min(1.f,v*1.22f);return v<=.0031308f?v*12.92f:1.055f*powf(v,1/2.4f)-.055f;}
static float dec(float v){return v<=.04045f?v/12.92f:powf((v+.055f)/1.055f,2.4f);}
// bg 0..255, pool = extra floor light (0..255) fading to the exact background before the edges
extern "C" void compose(const float*bg,float pool,float shade,const float*matc,float expo,uint8_t*out){
 for(int y=0;y<H;y++)for(int x=0;x<W;x++){size_t i=(size_t)y*W+x;float dx=(x+.5f)/W*2-1,dy=((y+.5f)/H*2-1);
  V c=(alb[i]*irr[i]+spc[i])*expo;float f[3]={enc(c.x),enc(c.y),enc(c.z)};
  float r2=dx*dx*1.05f+(dy-.35f)*(dy-.35f)*1.5f,edge=max(0.f,min(1.f,(1-max(fabsf(dx),fabsf(dy)))*4)),pl=pool*expf(-r2*2.6f)*edge*edge*(3-2*edge);
  float l=flo[i].x>0?flo[i].x:1;l=1-(1-min(1.f,l/.985f))*shade*min(1.f,edge*1.6f);
  for(int k=0;k<3;k++){float g=(bg[k]+pl);g=g*(1-flr[i])+matc[k]*flr[i];g=dec(g/255)*l;g=g<=.0031308f?g*12.92f:1.055f*powf(g,1/2.4f)-.055f;
   float v=dec(f[k])*cov[i]+dec(g)*(1-cov[i]);v=v<=.0031308f?v*12.92f:1.055f*powf(v,1/2.4f)-.055f;out[i*3+k]=(uint8_t)min(255.f,max(0.f,v*255+.5f));}}
}
