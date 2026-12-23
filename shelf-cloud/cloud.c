// Volumetric storm + shelf cloud for the CWG shelf cloud explainer. Created by Ricky Matthews for the Carolina Weather Group
// gcc -O3 -march=native -ffast-math -fopenmp -shared -fPIC cloud.c -o cloud.so -lm        (called by bake.py)
// 1 unit = 100 px at the cross-section plane (z=0). x: storm motion, y: height, z: into the screen, along the line of storms.
#include <math.h>
#define N 96
static float A[N*N*N],B[N*N*N];
static unsigned h3(int x,int y,int z,int s){unsigned h=x*374761393u+y*668265263u+z*2147483647u+s*1274126177u;h=(h^(h>>13))*1274126177u;h^=h>>16;h*=2654435761u;return h^(h>>15);}
static float rf(unsigned h){return (h&0xffffff)/16777216.f;}
static float worley(float x,float y,float z,int P,int s){int X=floorf(x),Y=floorf(y),Z=floorf(z);float m=9;
 for(int k=-1;k<2;k++)for(int j=-1;j<2;j++)for(int i=-1;i<2;i++){int a=((X+i)%P+P)%P,b=((Y+j)%P+P)%P,c=((Z+k)%P+P)%P;
  float px=X+i+rf(h3(a,b,c,s))-x,py=Y+j+rf(h3(a,b,c,s+7))-y,pz=Z+k+rf(h3(a,b,c,s+13))-z,d=px*px+py*py+pz*pz;if(d<m)m=d;}
 return 1-fminf(1,sqrtf(m));}
static float val(float x,float y,float z,int P,int s){int X=floorf(x),Y=floorf(y),Z=floorf(z);float u=x-X,v=y-Y,w=z-Z;u=u*u*(3-2*u);v=v*v*(3-2*v);w=w*w*(3-2*w);float r=0;
 for(int k=0;k<2;k++)for(int j=0;j<2;j++)for(int i=0;i<2;i++)r+=rf(h3((X+i)%P,(Y+j)%P,(Z+k)%P,s))*(i?u:1-u)*(j?v:1-v)*(k?w:1-w);return r;}
void init(void){
#pragma omp parallel for
 for(int k=0;k<N;k++)for(int j=0;j<N;j++)for(int i=0;i<N;i++){float x=(float)i/N,y=(float)j/N,z=(float)k/N;
  A[(k*N+j)*N+i]=.56f*worley(x*5,y*5,z*5,5,1)+.29f*worley(x*10,y*10,z*10,10,2)+.15f*worley(x*20,y*20,z*20,20,3);
  float f=0,a=.5f;int P=4;for(int o=0;o<5;o++){f+=a*val(x*P,y*P,z*P,P,20+o);a*=.5f;P*=2;}B[(k*N+j)*N+i]=f;}}
static inline float tx(const float*T,float x,float y,float z){x=(x-floorf(x))*N;y=(y-floorf(y))*N;z=(z-floorf(z))*N;int i=(int)x,j=(int)y,k=(int)z;float u=x-i,v=y-j,w=z-k;i%=N;j%=N;k%=N;int i1=i+1==N?0:i+1,j1=j+1==N?0:j+1,k1=k+1==N?0:k+1;
#define T_(a,b,c) T[((c)*N+(b))*N+(a)]
 float p=T_(i,j,k)*(1-u)+T_(i1,j,k)*u,q=T_(i,j1,k)*(1-u)+T_(i1,j1,k)*u,r=T_(i,j,k1)*(1-u)+T_(i1,j,k1)*u,s=T_(i,j1,k1)*(1-u)+T_(i1,j1,k1)*u;
 return (p*(1-v)+q*v)*(1-w)+(r*(1-v)+s*v)*w;}
static inline float mx(float a,float b){return a>b?a:b;} static inline float mn(float a,float b){return a<b?a:b;}
static inline float cl(float x){return x<0?0:x>1?1:x;}
static inline float ss(float a,float b,float x){x=cl((x-a)/(b-a));return x*x*(3-2*x);}
static inline float smax(float a,float b,float k){float h=mx(k-fabsf(a-b),0)/k;return mx(a,b)+h*h*k*.25f;}
static inline float lerp(float a,float b,float u){return a+(b-a)*u;}
// scene settings: G shelf growth 0..1, T churn time, NOSE x of the shelf tip, FRONT=1 for the view from the ground
static float G=1,T=0,NOSE=11.9f; static int FRONT=0;
#define BASE 4.25f
#define CAMD 50.f
// storm-scale shape. y of 2.2..4.3 is the shelf, above BASE is the storm itself
static float dens(float x,float y,float z,int fine){
 if(y<1.2f)return 0;
 float nose=NOSE+.55f*(tx(B,.31f,.17f,z*.021f+.2f)-.48f)*4; if(FRONT)nose-=.011f*z*z/(1+.012f*fabsf(z));
 float s=-9;
 if(y>BASE-1.f){                                   // storm: flat base, billowing leading face
  float e=nose-2.75f+.50f*(y-BASE)-.05f*(y-BASE)*(y-BASE);
  float n=FRONT?tx(A,x*.115f,y*.115f-T*.010f,z*.115f+.3f):tx(A,x*.075f,y*.075f-T*.008f,z*.075f+.3f);
  float b=y-BASE+(FRONT?1.5f*(tx(A,x*.13f,y*.2f,z*.10f+.4f)-.5f)+.5f*(tx(A,x*.4f,y*.5f,z*.33f)-.5f):.35f*(tx(B,x*.09f,.3f,z*.09f)-.5f));
  s=mn((e-x)*.85f,b)+((FRONT?.8f:3.4f)*(n-.50f))*ss(-.1f,1.3f,b);
  if(fine&&s>-.6f)s+=(FRONT?.26f:1.0f)*ss(-.1f,.9f,b)*(tx(A,x*.27f+.4f,y*.27f-T*.022f,z*.27f)-.5f)+.14f*(tx(B,x*.8f,y*.8f-T*.03f,z*.8f)-.5f);
 }
 float h=-9,u=nose-x;
 if(G>0&&u>-1.2f&&y<BASE+1.2f){                     // shelf: smooth layered top, ragged hollow underside
  float w=tx(B,x*.05f,y*.10f,z*.030f+T*.004f)-.5f;
  float lay=(y+w*1.1f)*2.35f; lay-=floorf(lay); float st=lay<.72f?lay/.72f:(1-lay)/.28f; // terraces
  float k=mx(0,y-2.45f), f=nose-1.02f*powf(k,1.28f)-.9f*powf(mx(0,2.45f-y),1.6f)*1.2f+(FRONT?.50f:.30f)*(st-.5f)*ss(.1f,.7f,k+.3f);
  float top=(f-x)*.80f;
  float und=y-(1.92f+.62f*powf(mx(0,u-.10f),.62f)*ss(0,.8f,u))+.22f;
  h=mn(top,und); float wb=ss(.55f,-.05f,und-top*.25f);
  h+=.26f*w+wb*1.05f*(tx(A,x*.20f,y*.26f+T*.008f,z*.16f+.6f)-.50f);
  h-=(1-G)*(1.15f+1.5f*(tx(A,x*.16f+.2f,y*.2f,z*.12f)-.5f)+.16f*u);
  h-=1.4f*ss(3.4f,4.6f,u);
  if(fine&&h>-.5f)h+=(.10f+.42f*wb)*(tx(A,x*.55f,y*.6f+T*.02f,z*.42f)-.5f)+(.07f+.16f*wb)*(tx(B,x*1.5f,y*1.9f,z*1.1f)-.5f);
 }
 float q=smax(s,h,.35f); if(q<=0)return 0;
 q=mn(1,q*(h>s?5.0f:3.2f));
 if(!FRONT)q*=ss(0,.45f,z+ss(3.6f,5.2f,y)*(3.4f*(tx(A,x*.105f+.1f,y*.105f-T*.012f,z*.05f)-.60f)+1.0f*(tx(A,x*.34f,y*.34f-T*.02f,z*.1f+.3f)-.5f))+.5f*(tx(A,x*.45f+.3f,y*.6f,z*.2f)-.5f))*ss(46.f,20.f,z);
 return q;}
static float LD[3]={.60f,.62f,-.50f};
static float shadow(float x,float y,float z){float t=0,st=.22f,acc=0;for(int i=0;i<6;i++){t+=st;acc+=st*dens(x+LD[0]*t,y+LD[1]*t,z+LD[2]*t,i<2);st*=1.55f;}return acc;}
void set(float g,float t,float nose,int front){G=g;T=t;NOSE=nose;FRONT=front;if(front){LD[0]=.62f;LD[1]=.74f;LD[2]=.26f;}else{LD[0]=.60f;LD[1]=.62f;LD[2]=-.50f;}}
// side: camera at (15,.8,-50), 100 px per unit at z=0, horizon at screen y 790. front: camera on the ground at camx looking back at the storm
void render(unsigned char*out,int w,int h,float sc,float y0,float camx,float foc,float hor,int jit){
#pragma omp parallel for schedule(dynamic,4)
 for(int j=0;j<h;j++)for(int i=0;i<w;i++){
  float X=(i+.5f)/sc,Y=(j+.5f)/sc+y0,ox,oy,oz,dx,dy,dz,t0,t1;
  if(!FRONT){ox=15;oy=.8f;oz=-CAMD;dx=(X-1500)/(100*CAMD);dy=(790-Y)/(100*CAMD);dz=1;}
  else{ox=camx;oy=.25f;oz=0;dx=-1;dy=(hor-Y)/foc;dz=(X-960)/foc;}
  float R=0,Gc=0,Bc=0,Al=0; unsigned char*o=out+(j*w+i)*4;o[0]=o[1]=o[2]=o[3]=0;
  if(dy<=.003f)continue;
  if(!FRONT){t0=mx(CAMD-1.6f,(1.3f-oy)/dy);t1=mn(CAMD+48,(12.f-oy)/dy);}else{t0=mx(1.5f,(1.3f-oy)/dy);t1=mn(camx+26,(22.f-oy)/dy);}
  float r=rf(h3(i,j,jit,5)),t=t0;t+=r*.12f;
  while(t<t1&&Al<.985f){float x=ox+dx*t,y=oy+dy*t,z=oz+dz*t; float st=(FRONT?.10f:.085f)*(1+.030f*mx(0,t-(FRONT?8:CAMD+4)));
   float d=dens(x,y,z,1);
   if(d<=0){t+=st*1.6f;continue;}
   float a=1-expf(-d*st*3.4f); if(a>.002f){
    float sh=shadow(x,y,z),li=.80f*expf(-sh*1.7f)+.20f*expf(-sh*.42f);
    float up=ss(1.9f,6.8f,y),u2=ss(2.0f,3.4f,y);
    float amb=.34f+.66f*up, r1,g1,b1;
    if(!FRONT){ // warm sun from the right, slate shade under the storm
     r1=lerp(.235f,.46f,up)+li*.50f;g1=lerp(.290f,.53f,up)+li*.455f;b1=lerp(.385f,.655f,up)+li*.35f;
    }else{      // seen from the ground: dark, blue-green underside
     r1=lerp(.075f,.135f,u2)+li*.36f;g1=lerp(.125f,.195f,u2)+li*.375f;b1=lerp(.155f,.265f,u2)+li*.38f;{float dk=lerp(1.f,.62f,ss(3.9f,8.5f,y));r1*=dk;g1*=dk;b1*=dk;}
    }
    if(FRONT){float m=.55f+3.4f*mx(0,tx(A,x*.12f+.2f,y*.16f+T*.006f,z*.085f)-.36f)+1.1f*(tx(A,x*.31f,y*.3f,z*.24f+.2f)-.45f);m=m<.45f?.45f:m;float q=ss(4.6f,3.2f,y)*ss(.5f,.05f,li);float k2=lerp(1,m*1.12f,q);r1*=k2;g1*=k2*1.02f;b1*=k2;}
    float hz=1-expf(-mx(0,t-(FRONT?9:CAMD+3))*(FRONT?.012f:.030f)); float hr=FRONT?.36f:.66f,hg=FRONT?.44f:.73f,hb=FRONT?.50f:.80f;
    r1=lerp(r1,hr,hz);g1=lerp(g1,hg,hz);b1=lerp(b1,hb,hz);(void)amb;
    float k=(1-Al)*a;R+=k*r1;Gc+=k*g1;Bc+=k*b1;Al+=k;}
   t+=st;}
  if(Al>.004f){float q=255.f/Al;o[0]=mn(255,R*q);o[1]=mn(255,Gc*q);o[2]=mn(255,Bc*q);o[3]=mn(255,Al*259);}
 }}

// Carolina farmland: ground plane plus rows of trees. mode 0 = side view, 1 = from the ground
static float fb(float x,float y,float s){return tx(B,x,y,s);}
static float vn(float x,float y,int s){int X=floorf(x),Y=floorf(y);float u=x-X,v=y-Y;u=u*u*(3-2*u);v=v*v*(3-2*v);return lerp(lerp(rf(h3(X,Y,3,s)),rf(h3(X+1,Y,3,s)),u),lerp(rf(h3(X,Y+1,3,s)),rf(h3(X+1,Y+1,3,s)),u),v);} // never repeats
static float grass(float X,float Y,float hor){float v=0,a=.5f,p=powf(mx(1,Y-hor),.62f);float fx=.030f,fy=.9f;for(int o=0;o<5;o++){v+=a*vn(X*fx+p*.13f*(o+1)+o*17,p*fy+o*9+X*.003f*(o-2),40+o);a*=.66f;fx*=2.1f;fy*=1.45f;}return v/1.29f;}
void land(unsigned char*out,int w,int h,float y0,float camh,float foc,float hor,float vx,float cx,int mode){
 static const float G0[6][3]={{.33f,.45f,.17f},{.42f,.50f,.20f},{.62f,.56f,.30f},{.29f,.41f,.17f},{.50f,.52f,.24f},{.36f,.47f,.21f}};
 static const float D0[7]={900,520,330,215,140,95,70},D1[7]={420,200,110,64,40,27,19};const float*DS=mode?D1:D0;
#pragma omp parallel for
 for(int j=0;j<h;j++)for(int i=0;i<w;i++){float X=i+.5f,Y=j+.5f+y0;float c[3]={0,0,0},al=0;
  float hz[3]={.70f,.78f,.86f};if(mode){hz[0]=.38f;hz[1]=.46f;hz[2]=.50f;}
  if(Y>hor+.3f){float d=camh*foc/(Y-hor),x=cx+(X-vx)*d/foc;al=1;
   float u=x*.035f+.25f*d*.01f+9,v=powf(d,.62f)*(mode?.55f:.34f)+.4f*(fb(x*.004f,.2f,.5f)-.5f);int a=floorf(u*(1+.0f)),b=floorf(v);a+=b*3;unsigned q=h3(a,b,3,9);const float*g=G0[q%6];
   float n=fb(x*.11f,d*.05f,.1f)*.6f+fb(x*.5f,d*.22f,.3f)*.4f, bl=grass(X,Y,hor),bl2=vn(X*.38f+vn(X*.05f,Y*.05f,77)*3,Y*.10f,71)*.6f+vn(X*.8f,Y*.2f,72)*.4f;
   float row=.5f+.5f*sinf((x+d*.3f)*(q%2?3.2f:0)),near=ss(mode?26:60,mode?3:16,d);
   float k=.80f+.55f*(n-.45f)+.10f*(row-.5f)*ss(110,45,d)*(1-near)+near*(1.05f*(bl-.5f)+.42f*(bl2-.5f));
   for(int m=0;m<3;m++)c[m]=lerp(g[m],G0[0][m],near*.85f)*k;
   float f=1-expf(-d/(mode?170.f:520.f));for(int m=0;m<3;m++)c[m]=lerp(c[m],hz[m],f);
   if(mode){float rx=x-(cx-.55f+.06f*d*.0f),rw=.34f;float e=fabsf(rx)-rw+.012f*(n-.5f);float pw=d/foc*1.2f;float r=ss(pw,-pw,e);float ln=ss(pw,-pw,fabsf(fabsf(rx)-.012f)-.005f)*ss(40,6,d),ed=ss(pw,-pw,fabsf(fabsf(rx)-.30f)-.006f)*ss(40,6,d);float rc=.30f+.10f*(bl-.5f)+.05f*(bl2-.5f);
    float R[3]={rc,rc*1.02f,rc*1.05f};R[0]=lerp(R[0],.72f,ln);R[1]=lerp(R[1],.58f,ln);R[2]=lerp(R[2],.16f,ln);for(int m=0;m<3;m++){R[m]=lerp(R[m],.72f,ed);R[m]=lerp(R[m],hz[m],f);c[m]=lerp(c[m],R[m],r);}}
  }
  for(int t=0;t<7;t++){float d=DS[t],by=hor+camh*foc/d,px=foc/d,x=cx+(X-vx)*d/foc;if(Y>by+2)continue;
   float cov=fb(x*.012f+t*.37f,.1f*t,.4f),pres=t<3?1:ss(.44f,.54f,cov);if(mode&&t>3){float rx=(X-vx)/ (foc/d)+.55f;pres*=ss(.7f,1.6f,fabsf(rx));}if(pres<=0)continue;
   float hh=(mode?.34f:.62f)*(.55f+.55f*fb(x*.05f,t*.2f,.6f)+.75f*(tx(A,x*(mode?.22f:.13f),t*.31f,.2f)-.35f))*pres*px*(1.f)+1;
   float y=(by-Y)/hh, edge=.10f*(fb(X*.03f,Y*.03f,.1f*t)-.5f)*2;if(y>1+edge||y<-.05f)continue;
   float lf=tx(A,X*.011f+t*.2f,Y*.016f,.3f*t+.1f),l2=fb(X*.05f,Y*.05f,.5f);float L=.30f+.75f*cl(y)*(.55f+.9f*(lf-.35f))+.35f*(l2-.5f);
   float g[3]={.20f*L*1.35f,.30f*L*1.35f,.13f*L*1.3f};float f=1-expf(-d/(mode?150.f:420.f));float aa=ss(1+edge+.5f/hh,1+edge-1.2f/hh,y);
   for(int m=0;m<3;m++)c[m]=lerp(c[m],lerp(g[m],hz[m],f),al>0?aa:1);al=mx(al,aa);}
  unsigned char*o=out+(j*w+i)*4;for(int m=0;m<3;m++)o[m]=255*cl(c[m]);o[3]=255*cl(al);}}
