// Volumetric tropical cyclone that can grow, spin, tilt with wind shear and dry out. Created by Ricky Matthews for the Carolina Weather Group
// gcc -O3 -march=native -ffast-math -shared -fPIC storm.c -o build/storm.so -lm
// World: x east, y north, z up. Angles grow counter-clockwise seen from above (Northern Hemisphere spin).
#include <math.h>
#include <stdlib.h>
#include <string.h>
typedef struct{
 float eye[3],r[3],u[3],f[3],lens[2];
 float T,rot,H;          // time, spin angle, cloud-top height
 float org,power;        // 0 = scattered storms, 1 = hurricane; strength
 float shear,shy,dry;    // sideways push at the top, its northward share, dry-air erosion
 float low,ycut,heat;    // low cloud swirl, cut plane, warm core glow
 float warm,slab,yf;     // ocean heat color, show the ocean slice, y of its front face
 float moist,gust;       // moist mid-level haze, spare
 int nt; float tw[40][4]; // thunderstorm towers: x,y,radius,height
}P;
#define NN 64
#define NX 312
#define NY 256
#define NZ 48
#define MN 560
#define SN 1024
static float NZT[NN*NN*NN],SAT[SN*SN*3],MAP[MN*MN*8],D[NZ][NY][NX],L[NZ][NY][NX],A[NZ][NY][NX],SH[NY][NX];
static unsigned char OC[NZ/4+1][NY/8+1][NX/8+1];
static const float X0=-1.18f,X1=1.66f,Y0=-1.15f,Y1=1.29f;
static inline float cl(float x){return x<0?0:x>1?1:x;}
static inline float ss(float a,float b,float x){x=cl((x-a)/(b-a));return x*x*(3-2*x);}
static inline float mx(float a,float b){return a>b?a:b;} static inline float mn(float a,float b){return a<b?a:b;}
static inline float mix(float a,float b,float t){return a+(b-a)*t;}
static unsigned hs(int x,int y,int z,int s){unsigned h=x*374761393u+y*668265263u+z*2147483647u+s*1274126177u;h=(h^(h>>13))*1274126177u;h^=h>>16;h*=2654435761u;return h^(h>>15);}
static float rf(unsigned h){return (h&0xffffff)/16777216.f;}
static float wor(float x,float y,float z,int p,int s){int X=x,Y=y,Z=z;float m=9;for(int k=-1;k<2;k++)for(int j=-1;j<2;j++)for(int i=-1;i<2;i++){int a=(X+i+p)%p,b=(Y+j+p)%p,c=(Z+k+p)%p;float u=X+i+rf(hs(a,b,c,s))-x,v=Y+j+rf(hs(a,b,c,s+7))-y,w=Z+k+rf(hs(a,b,c,s+13))-z,d=u*u+v*v+w*w;if(d<m)m=d;}return 1-mn(1,sqrtf(m));}
void init(const char*sat){extern int printf(const char*,...);
 for(int k=0;k<NN;k++)for(int j=0;j<NN;j++)for(int i=0;i<NN;i++){float x=(float)i/NN,y=(float)j/NN,z=(float)k/NN;NZT[(k*NN+j)*NN+i]=.6f*wor(x*6,y*6,z*6,6,1)+.4f*wor(x*13,y*13,z*13,13,2);}
 typedef struct _IO_FILE FILE;extern FILE*fopen(const char*,const char*);extern size_t fread(void*,size_t,size_t,FILE*);extern int fclose(FILE*);FILE*f=fopen(sat,"rb");if(fread(SAT,4,SN*SN*3,f)!=SN*SN*3)abort();fclose(f);}
static inline float n3(float x,float y,float z){x=(x-floorf(x))*NN;y=(y-floorf(y))*NN;z=(z-floorf(z))*NN;int i=x,j=y,k=z;float u=x-i,v=y-j,w=z-k;i&=63;j&=63;k&=63;int a=(i+1)&63,b=((j+1)&63)*NN,c=((k+1)&63)*NN*NN;j*=NN;k*=NN*NN;
 float p=mix(NZT[k+j+i],NZT[k+j+a],u),q=mix(NZT[k+b+i],NZT[k+b+a],u),r=mix(NZT[c+j+i],NZT[c+j+a],u),s=mix(NZT[c+b+i],NZT[c+b+a],u);return mix(mix(p,q,v),mix(r,s,v),w);}
static inline void src(float r,float th,float*o){float rs=.97f*powf(r,1.2f),x=(.5f+.5f*rs*cosf(th))*SN-.5f,y=(.5f-.5f*rs*sinf(th))*SN-.5f;x=mx(0,mn(SN-1.01f,x));y=mx(0,mn(SN-1.01f,y));int i=x,j=y;float u=x-i,v=y-j;const float*q=SAT+(j*SN+i)*3;
 for(int c=0;c<3;c++)o[c]=mix(mix(q[c],q[c+3],u),mix(q[c+SN*3],q[c+3+SN*3],u),v);
 o[3]=ss(.05f,.75f,sinf(2*th+5.6f*logf(r+.02f)+1.6f*o[2]));}
// top-down map: 0 cloud 1 height 2 detail 3 bands 4 smooth cloud 5 smooth height 6 tower field 7 tower height
static void bakemap(const P*p){
 float a=p->T/8,b;a-=floorf(a);b=a+.5f;b-=floorf(b);float w=1-fabsf(2*a-1);
 #define M(i,j) (MAP+((j)*MN+(i))*8)
 for(int j=0;j<MN;j++)for(int i=0;i<MN;i++){float x=((i+.5f)/MN*2-1)*1.1f,y=((j+.5f)/MN*2-1)*1.1f,r=sqrtf(x*x+y*y);float*m=M(i,j);
  if(p->org>.01f&&r<1.09f){float th=atan2f(y,x)-p->rot,s=.62f*expf(-r*3.2f)*8,u[4],v[4];src(r,th-s*(a-.5f),u);src(r,th-s*(b-.5f),v);for(int c=0;c<4;c++)m[c]=mix(v[c],u[c],w);
   float f=1-ss(.80f,1.02f,r+.10f*(m[2]-.5f));m[0]=ss(.20f,.62f,m[0])*f;m[3]*=f;}else{m[0]=m[1]=m[3]=0;m[2]=.5f;}
  float q=0,h=0,hw=1e-4f;for(int k=0;k<p->nt;k++){float dx=x-p->tw[k][0],dy=y-p->tw[k][1],R=p->tw[k][2];float d2=dx*dx+dy*dy;if(d2>R*R)continue;float g=1-sqrtf(d2)/R,g2=g*g;q=mx(q,g);h+=g2*g2*p->tw[k][3];hw+=g2*g2;}
  m[6]=q;m[7]=h/hw;}
 // cheap blur for the height field
 static float t[MN*MN*2];const int K=5;
 for(int c=0;c<2;c++){for(int j=0;j<MN;j++){float s=0;for(int i=-K;i<MN;i++){if(i+K<MN)s+=M(i+K,j)[c];if(i-K-1>=0)s-=M(i-K-1,j)[c];if(i>=0)t[(j*MN+i)*2+c]=s/(2*K+1);}}
  for(int i=0;i<MN;i++){float s=0;for(int j=-K;j<MN;j++){if(j+K<MN)s+=t[((j+K)*MN+i)*2+c];if(j-K-1>=0)s-=t[((j-K-1)*MN+i)*2+c];if(j>=0)M(i,j)[4+c]=s/(2*K+1);}}}}
static inline void mapat(float x,float y,float*o){x=(x/2.2f+.5f)*MN-.5f;y=(y/2.2f+.5f)*MN-.5f;x=mx(0,mn(MN-1.01f,x));y=mx(0,mn(MN-1.01f,y));int i=x,j=y;float u=x-i,v=y-j,a=(1-u)*(1-v),b=u*(1-v),c=(1-u)*v,d=u*v;const float*q=M(i,j),*r=q+MN*8;for(int k=0;k<8;k++)o[k]=a*q[k]+b*q[k+8]+c*r[k]+d*r[k+8];}
static float off(const P*p,float z){return p->shear*.70f*powf(z,1.15f);}
static void fill(const P*p){
 const float H=p->H,dz=H*1.14f/NZ,cs=cosf(p->rot),sn=sinf(p->rot);memset(OC,0,sizeof OC);
 for(int k=0;k<NZ;k++){float z=(k+.5f)*dz,zz=z/H,ox=off(p,zz),oy=ox*p->shy;
  for(int j=0;j<NY;j++){float y=Y0+(Y1-Y0)*(j+.5f)/NY;float*d=D[k][j];
   if(y<p->ycut){memset(d,0,NX*4);continue;}
   for(int i=0;i<NX;i++){float xs=X0+(X1-X0)*(i+.5f)/NX,x=xs+ox,ys=y-oy;d[i]=0;xs/=xs>0?1+.55f*p->shear*zz:1-.30f*p->shear*zz;
    float R=sqrtf(xs*xs+ys*ys),v=0,m[8];float in=R<1.09f;float wa=0;if(in){wa=n3(xs*2.1f+.6f,ys*2.1f+.1f,z*4.2f-p->T*.006f)-.5f;float wb=n3(xs*4.4f,ys*4.4f,z*7.f)-.5f,k=.11f*ss(.35f,.75f,R);mapat(xs+wa*k+wb*k*.6f,ys-wa*k*.7f+wb*k*.6f,m);}
    if(in&&p->org>.01f){ // the organized storm
     float ro=1.35f-.35f*p->org,eo=ss(.55f,1,p->org),re=(.082f+.075f*zz*zz)*eo;
     float wall=ss(re-.001f,re+.018f,R)*(1-ss(re+.085f,re+.15f,R)),near=1-ss(.16f,.42f,R),o1=ss(.45f,1.02f,R);
     float top=(mx(mix(m[5],.80f,.45f)*mix(1,.84f,o1),.95f*near)+(m[2]-.5f)*mix(.16f,.10f,o1)+(m[3]-.4f)*.07f*ss(.2f,.4f,R))*mix(.62f,1,p->power);
     float zb=mx(0,top-mix(.32f,.17f,ss(.3f,.9f,R))-.35f*near);
     float can=ss(zb-.05f,zb+.08f,zz)*(1-ss(top-.12f,top+.02f,zz))*m[0]*ss(re-.001f,re+.02f,R)*mix(1,.34f,o1);
     float bt=mn(top,mix(.46f+.30f*m[5],.36f+wa*.5f,ss(.55f,.9f,R))),band=m[3]*(1-ss(bt-.22f,bt,zz))*ss(.24f,.32f,R)*ss(.2f,.6f,m[4])*mix(.95f,.5f,o1);
     v=mx(wall*(1-ss(top-.12f,top+.02f,zz)),mx(can,band));v-=(1-p->org)*1.5f*mx(0,R*ro-.05f);v=mx(0,v*ss(0,.25f,p->org)); }
    if(p->nt&&p->org<.99f){float w1=n3(xs*1.25f+.2f,ys*1.25f,z*1.6f-p->T*.004f)-.5f,w2=n3(xs*3.1f,ys*3.1f+.4f,z*3.4f-p->T*.008f)-.5f,mm[8];mapat(xs+w1*.10f+w2*.05f,ys+w2*.09f-w1*.05f,mm);m[6]=mm[6]+(w1*.34f+w2*.26f)*ss(0,.3f,mm[6]);m[7]=mm[7]*(1+w1*.35f+w2*.25f);}else m[6]=0;
    if(in&&m[6]>.05f){float top=m[7],u=zz/mx(top,.05f),thr=mix(.54f,.62f,cl(u/.7f)),an=ss(.70f,.98f,u)*ss(.6f,.9f,top);thr=mix(thr,.20f,an);
     float q=ss(thr-.05f,thr+.22f,m[6])*(1-ss(top-.16f,top,zz))*ss(.055f,.085f,zz);v=mx(v,q*(1-ss(.62f,1,p->org)*.999f)*mix(1,.62f,an));}
    if(p->low>0&&zz<.22f){float r=sqrtf(x*x+y*y);if(r<.72f){float w=sinf(2*(atan2f(y,x)-p->rot*1.0f)+5.0f*logf(r+.03f));float s=ss(.0f,.65f,w)*ss(.018f,.06f,r)*(1-ss(.34f,.70f,r))*(1-ss(.13f,.20f,zz))*ss(.03f,.06f,zz);v=mx(v,s*p->low*.80f);}}
    if(v<.01f)continue;
    float qx=cs*xs+sn*ys,qy=-sn*xs+cs*ys,zu=z-p->T*.006f,nk=mix(.76f,.60f,ss(.2f,.9f,p->org)); // puffs ride with the spin
    float n=nk*n3(qx*1.9f,qy*1.9f,zu*2.6f)+(1-nk)*n3(qx*5.1f+.3f,qy*5.1f,zu*6.f);
    if(p->dry>0){float e=p->dry*ss(.30f,-.34f,xs+(n-.5f)*.7f)*mix(.38f*ss(.35f,.6f,R),1,ss(.10f,.34f,zz))+p->dry*.25f*ss(.5f,0,fabsf(xs))*ss(.2f,.5f,zz)*(1-n);v-=e*1.5f;}
    v=(v-(1-n)*.70f)/.52f;if(v<=0)continue;if(v>1)v=1;d[i]=v;OC[k/4][j/8][i/8]=1;}}}
 // light sweeps from the top slice down: slanted sun, then open sky
 float lx=-.60f,ly=-.42f,lz=.68f,sx=lx/lz*dz/((X1-X0)/NX),sy=ly/lz*dz/((Y1-Y0)/NY);int iy=floorf(sy);float fy=sy-iy;const float ks=30*dz/lz,ka=15*dz;
 for(int k=NZ-1;k>=0;k--){float sk=(off(p,(k+1.5f)*dz/H)-off(p,(k+.5f)*dz/H))/((X1-X0)/NX),s2=sx-sk;int ix=floorf(s2),ku=floorf(-sk);float fx=s2-ix,fu=-sk-ku;for(int j=0;j<NY;j++)for(int i=0;i<NX;i++){float a=0,b=0;if(k<NZ-1){int x=i+ix,y=j+iy;x=x<0?0:x>NX-2?NX-2:x;y=y<0?0:y>NY-2?NY-2:y;a=mix(mix(L[k+1][y][x],L[k+1][y][x+1],fx),mix(L[k+1][y+1][x],L[k+1][y+1][x+1],fx),fy);int g=i+ku;g=g<0?0:g>NX-2?NX-2:g;b=mix(A[k+1][j][g],A[k+1][j][g+1],fu);}
   float d=D[k][j][i];L[k][j][i]=a+d*ks;A[k][j][i]=b+d*ka;if(!k)SH[j][i]=expf(-a*.55f);}}
 for(int k=0;k<NZ;k++)for(int j=0;j<NY;j++)for(int i=0;i<NX;i++){L[k][j][i]=expf(-L[k][j][i]);A[k][j][i]=expf(-A[k][j][i]);}
 static float t2[NZ][NY][NX];for(int q=0;q<2;q++){for(int k=0;k<NZ;k++){int a=k?k-1:0,b=k<NZ-1?k+1:k;for(int j=0;j<NY;j++)for(int i=0;i<NX;i++)t2[k][j][i]=.25f*L[a][j][i]+.5f*L[k][j][i]+.25f*L[b][j][i];}
  for(int k=0;k<NZ;k++)for(int j=0;j<NY;j++){int a=j?j-1:0,b=j<NY-1?j+1:j;for(int i=1;i<NX-1;i++)L[k][j][i]=.4f*t2[k][j][i]+.15f*(t2[k][a][i]+t2[k][b][i]+t2[k][j][i-1]+t2[k][j][i+1]);}}
 // grow the occupancy one brick so interpolation never clips
 static unsigned char o2[sizeof OC];memcpy(o2,OC,sizeof OC);unsigned char(*o)[NY/8+1][NX/8+1]=(void*)o2;int kz=NZ/4,ky=NY/8,kx=NX/8;
 for(int k=0;k<=kz;k++)for(int j=0;j<=ky;j++)for(int i=0;i<=kx;i++)if(o[k][j][i])for(int c=-1;c<2;c++)for(int b=-1;b<2;b++)for(int a=-1;a<2;a++){int K=k+c,J=j+b,I=i+a;if(K>=0&&J>=0&&I>=0&&K<=kz&&J<=ky&&I<=kx)OC[K][J][I]=1;}}
static inline void ramp3(const float(*c)[3],int n,float t,float*o){t=cl(t)*(n-1);int i=t;if(i>n-2)i=n-2;t-=i;for(int k=0;k<3;k++)o[k]=mix(c[i][k],c[i+1][k],t);}
static inline float bil(float (*S)[NX],float x,float y){x=(x-X0)/(X1-X0)*NX-.5f;y=(y-Y0)/(Y1-Y0)*NY-.5f;if(x<0||y<0||x>NX-1.01f||y>NY-1.01f)return 1;int i=x,j=y;float u=x-i,v=y-j;return mix(mix(S[j][i],S[j][i+1],u),mix(S[j+1][i],S[j+1][i+1],u),v);}
static void ray(const P*p,float u,float v,float*d){float a=(u*2-1)*p->lens[0],b=(1-v*2)*p->lens[1],l=0;for(int k=0;k<3;k++){d[k]=p->f[k]+a*p->r[k]+b*p->u[k];l+=d[k]*d[k];}l=1/sqrtf(l);for(int k=0;k<3;k++)d[k]*=l;}
// out: BGRA, stride in bytes. zb: low-res distance at which clouds turn opaque
void render(const P*p,unsigned char*out,int W,int HH,int stride,int cw,int ch,float*zb){
 bakemap(p);fill(p);const float H=p->H,TOP=H*1.13f,dz=H*1.14f/NZ;float*C=malloc(cw*ch*16);
 const float gx=NX/(X1-X0),gy=NY/(Y1-Y0),gz=1/dz;
 for(int q=0;q<cw*ch;q++){int px=q%cw,py=q/cw;float d[3];ray(p,(px+.5f)/cw,(py+.5f)/ch,d);float*o=C+q*4;o[0]=o[1]=o[2]=0;o[3]=1;zb[q]=1e9f;
  float t0=0,t1=1e9f;const float lo[3]={X0,mx(Y0,p->ycut-.01f),0},hi[3]={X1+off(p,1.14f),Y1,TOP};for(int k=0;k<3;k++){float iv=1/(fabsf(d[k])<1e-7f?1e-7f:d[k]),a=(lo[k]-p->eye[k])*iv,b=(hi[k]-p->eye[k])*iv;t0=mx(t0,mn(a,b));t1=mn(t1,mx(a,b));}
  if(t1<=t0)continue;const float dt=.0085f;float t=t0+dt*rf(hs(px,py,3,9)),T=1,r=0,g=0,b=0;
  while(t<t1){float x=p->eye[0]+d[0]*t,y=p->eye[1]+d[1]*t,z=p->eye[2]+d[2]*t;
   if(p->heat>.01f){float zz=z/H,ox=off(p,zz),ex=x-ox,ey=y-ox*p->shy,q2=(ex*ex+ey*ey)/(.0105f*(1+2.2f*p->dry*zz));if(q2<5){float e=p->heat*expf(-q2)*ss(0,.12f,zz)*(1-ss(.78f,1.02f,zz))*(1-.72f*p->dry*ss(.1f,.6f,zz))*6.5f*dt*T;r+=e*1.35f;g+=e*.46f;b+=e*.05f;}}
   if(p->moist>.01f){float zz=z/H,e=p->moist*expf(-powf((zz-.42f)/.13f,2))*ss(1.15f,.75f,sqrtf(x*x*.6f+y*y))*(.35f+1.3f*n3(x*.8f-p->T*.01f,y*.8f,z*2))*1.15f*dt*T;r+=e*.10f;g+=e*.62f;b+=e*.95f;T*=1-e*.55f;}
   float fx=(x-off(p,z/H)-X0)*gx-.5f,fy=(y-Y0)*gy-.5f,fz=z*gz-.5f;if(fx<0||fx>NX-1){t+=dt;continue;}fx=mx(0,mn(NX-1.01f,fx));fy=mx(0,mn(NY-1.01f,fy));fz=mx(0,mn(NZ-1.01f,fz));int i=fx,j=fy,k=fz;
   if(!OC[k/4][j/8][i/8]){t+=(p->heat>.01f||p->moist>.01f)?dt:dt*2.6f;continue;}
   float u=fx-i,v=fy-j,w=fz-k,w0=(1-u)*(1-v),w1=u*(1-v),w2=(1-u)*v,w3=u*v;
   #define TR(V) ((V[k][j][i]*w0+V[k][j][i+1]*w1+V[k][j+1][i]*w2+V[k][j+1][i+1]*w3)*(1-w)+(V[k+1][j][i]*w0+V[k+1][j][i+1]*w1+V[k+1][j+1][i]*w2+V[k+1][j+1][i+1]*w3)*w)
   float dn=TR(D);if(dn>.015f){float cs=cosf(p->rot),sn=sinf(p->rot),ox=off(p,z/H),xs=x-ox;float n=n3((cs*xs+sn*y)*11.f,(-sn*xs+cs*y)*11.f,z*13.f);dn=cl(dn*1.22f-(1-n)*.34f*(1-dn*.6f));
    if(dn>.005f){float al=1-expf(-dn*62*dt),s=TR(L),a=TR(A),h=cl(z/H);s=s*.86f+.14f*powf(mx(s,1e-4f),.35f);float pw=.62f+.38f*(1-expf(-dn*3)),tx=.86f+.28f*n;if(p->org>.01f){float m[8];mapat(xs,y-ox*p->shy,m);tx*=mix(1,.60f+.74f*m[2]*(.75f+.4f*m[3]),p->org*ss(.25f,.6f,h));}
     float R=(s*1.02f*pw+(.13f+.24f*h)*(.30f+.70f*a))*tx,G=(s*.985f*pw+(.185f+.27f*h)*(.30f+.70f*a))*tx,B=(s*.93f*pw+(.29f+.31f*h)*(.30f+.70f*a))*tx;
     if(p->heat>.01f){float ex=x-ox,ey=y-ox*p->shy,q2=(ex*ex+ey*ey)/.034f;if(q2<4){float e=p->heat*expf(-q2)*(1-.72f*p->dry)*.55f;R+=e*1.1f;G+=e*.34f;}}
     r+=T*al*R;g+=T*al*G;b+=T*al*B;T*=1-al;if(T<.5f&&zb[q]>1e8f)zb[q]=t;if(T<.012f){T=0;break;}}}
   t+=dt;}
  o[0]=r;o[1]=g;o[2]=b;o[3]=T;}
 // full-size sea, sky and ocean slice, with the clouds laid over
 static const float WM[6][3]={{.86f,.16f,.07f},{.95f,.38f,.08f},{.98f,.66f,.16f},{.42f,.70f,.62f},{.08f,.36f,.66f},{.02f,.10f,.34f}},CO[3][3]={{.05f,.34f,.60f},{.03f,.20f,.45f},{.01f,.08f,.24f}};
 for(int j=0;j<HH;j++){unsigned char*o=out+j*stride;for(int i=0;i<W;i++,o+=4){float d[3];ray(p,(i+.5f)/W,(j+.5f)/HH,d);float c[3],e=ss(-.02f,.42f,d[2]);c[0]=mix(.50f,.10f,e);c[1]=mix(.70f,.30f,e);c[2]=mix(.90f,.62f,e);
   float ts=d[2]<-1e-4f?-p->eye[2]/d[2]:1e9f,tf=1e9f;int face=0;
   if(p->slab>.01f&&d[1]>1e-4f){tf=(p->yf-p->eye[1])/d[1];float zf=p->eye[2]+d[2]*tf;if(zf<0)face=1;}
   if(face){float x=p->eye[0]+d[0]*tf,z=-(p->eye[2]+d[2]*tf),wv=.012f*sinf(x*3.1f+p->T*.5f)+.008f*sinf(x*7.3f-p->T*.7f),q=(z+wv*cl(z*12))/.40f,a[3],b[3];ramp3(WM,6,q,a);ramp3(CO,3,q,b);float n=n3(x*.9f+p->T*.012f,z*2.2f,.3f+p->T*.02f);
    for(int k=0;k<3;k++)c[k]=mix(b[k],a[k],p->warm)*(.86f+.30f*n);float ed=cl(1-z/.008f);for(int k=0;k<3;k++)c[k]=mix(c[k],.92f,ed*.75f);}
   else if(ts<1e8f){float x=p->eye[0]+d[0]*ts,y=p->eye[1]+d[1]*ts,fd=ss(1.8f,14,ts);float n=n3(x*.33f*.8f+y*.2f,y*.33f*.8f-x*.2f,.2f+p->T*.008f),a1=.81f*x+.59f*y,b1=-.59f*x+.81f*y,m2=.5f*n3(a1*1.37f+n*.5f,b1*2.3f,.6f+p->T*.045f)+.5f*n3(x*2.93f-y*.7f,y*4.7f+n*.7f,.1f-p->T*.05f);
    float s=.55f*n+.45f*m2;c[0]=mix(.010f,.05f,s);c[1]=mix(.105f,.30f,s);c[2]=mix(.27f,.52f,s);if(p->warm>.01f){float k=p->warm*.86f;c[0]=mix(c[0],.72f+.36f*s,k);c[1]=mix(c[1],.20f+.34f*s,k);c[2]=mix(c[2],.05f+.10f*s,k);}
    float gl=powf(m2,8)*2.6f*(1-fd);c[0]+=gl*.5f;c[1]+=gl*.6f;c[2]+=gl*.65f;float sh=mix(.42f,1,bil(SH,x,y));sh=mix(sh,1,fd);for(int k=0;k<3;k++)c[k]*=sh;
    float hz=1-expf(-mx(0,ts-1.4f)/11);c[0]=mix(c[0],.50f,hz);c[1]=mix(c[1],.70f,hz);c[2]=mix(c[2],.90f,hz);}
   float fx=(i+.5f)*cw/W-.5f,fy=(j+.5f)*ch/HH-.5f;fx=mx(0,mn(cw-1.01f,fx));fy=mx(0,mn(ch-1.01f,fy));int a=fx,b=fy;float u=fx-a,v=fy-b;const float*q=C+(b*cw+a)*4,*r=q+cw*4;float K[4];for(int k=0;k<4;k++)K[k]=mix(mix(q[k],q[k+4],u),mix(r[k],r[k+4],u),v);
   for(int k=0;k<3;k++){float x=c[k]*K[3]+K[k];x=x<.75f?x:.75f+.25f*(1-expf(-(x-.75f)*3.2f));o[2-k]=(unsigned char)(cl(x)*255+.5f);}o[3]=255;}}
 free(C);}
