// gcc -O3 -march=native -ffast-math -fopenmp -shared -fPIC cloud.c -o cloud.so -lm
#include <math.h>
#include <stdlib.h>
#include <string.h>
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
static inline float ss(float a,float b,float x){x=(x-a)/(b-a);x=x<0?0:x>1?1:x;return x*x*(3-2*x);}
static inline float mx(float a,float b){return a>b?a:b;} static inline float mn(float a,float b){return a<b?a:b;}
static inline float smax(float a,float b,float k){float h=mx(k-fabsf(a-b),0)/k;return mx(a,b)+h*h*k*.25f;}
// ---- cumulonimbus. returns signed "inside" distance, sets anvil weight
static inline float tower(float x,float y,float z,float cx,float cz,float r0,float r1,float top){float v=y/top;float r=r0+(r1-r0)*v;float cap=top-y;float dx=x-cx,dz=z-cz;float d=r-sqrtf(dx*dx+dz*dz);
 float e=y-(top-r1*.9f);if(e>0){float q=r1-sqrtf(dx*dx+dz*dz+e*e*1.2f);d=mn(d,q);}return mn(d,cap+.1f);}

// p: 0 grow  1 decay  2 tilt  3 anvil downwind  4 anvil upwind  5 rain amount  6 rain x  7 spin(1=supercell)  8 mode(1=layer cloud)
static float P[16];
static inline float gs(float a,float b){return ss(a,b,P[0]);}
static float dens(float x,float y,float z,float t,int fine){
 if(y<.08f||y>1.32f)return 0;
 float up=t*.040f,d,aw=0,Y=y;
 if(P[8]>.5f){ // flat rain cloud
  float th=.12f*ss(1.9f,.9f,fabsf(x)); d=mn(th-fabsf(y-.40f),.2f); if(d<-.12f)return 0;
  float w=tx(B,x*.5f-t*.01f,y*1.6f,z*.8f+.4f),n=tx(A,x*.8f-t*.01f,y*.9f,z*.8f); float q=d+.20f*(w-.5f)+.22f*(n-.5f);
  if(fine)q+=.07f*(tx(A,x*2.4f-t*.02f,y*2.4f,z*2.4f)-.5f); return mx(0,mn(1,q*7));}
 float spin=P[7],h=mx(0,y-.17f); float sh=P[2]*powf(h,1.15f);
 float g0=gs(0,.80f),g1=gs(.0f,.7f),g2=gs(.05f,.6f),g3=gs(.1f,.55f),ga=gs(.62f,1.f);
 float rb=.45f+.55f*gs(0,.45f);
 #define TP(a,g) (.20f+((a)-.20f)*(.10f+.90f*(g)))
 float s=tower(x,y,z,sh,0,(.31f-.03f*spin)*rb,(.25f+.04f*spin)*rb,TP(1.15f,g0));
 if(spin>.5f){
  s=smax(s,tower(x,y,z,-.34f+sh,-.10f,.17f*rb,.11f,TP(.62f,g1)),.08f);
  s=smax(s,tower(x,y,z,-.58f+sh,-.04f,.13f*rb,.08f,TP(.42f,g2)),.06f);
  s=smax(s,tower(x,y,z,.30f+sh*.6f,.02f,.25f*rb,.20f,TP(.70f,g1)),.12f); s=smax(s,tower(x,y,z,.62f+sh*.5f,.05f,.21f*rb,.17f,TP(.50f,g2)),.12f);
  // wall cloud under the updraft
  float wl=(.05f+.62f*mx(0,y-.105f))*gs(.75f,1.f)-sqrtf((x+.10f)*(x+.10f)+z*z); if(y<.26f)s=smax(s,mn(wl,y-.115f),.05f);
 }else{
  s=smax(s,tower(x,y,z,-.27f+sh,-.10f,.19f*rb,.14f,TP(.70f,g1)),.08f);
  s=smax(s,tower(x,y,z,.27f+sh,-.08f,.19f*rb,.14f,TP(.62f,g2)),.08f);}
 float cx=P[2]*.86f; float ax=x-cx,an=ax>0?ax/(P[3]*(.12f+.88f*ga)):-ax/(P[4]*(.15f+.85f*ga)),az=z/.66f,rr=sqrtf(an*an+az*az);
 float th=.105f*(1-rr*.80f)+.05f*ss(.45f,0,rr),yc=1.045f+.035f*rr-.05f*ss(.5f,0,rr); float a=ga>.01f?mn(th-fabsf(y-yc),(1-rr)*.30f)-.12f*(1-ga):-1;
 aw=ss(.12f,-.04f,s-a)*ss(.80f,.92f,y)*(ga>.01f);
 d=smax(s,a,.10f);
 float D=P[1]; if(D>0){float lo=ss(1.05f,.25f,y); d-=D*D*(.10f+.36f*lo);}
 if(d<-.17f)return 0;
 float bl=spin>.5f?ss(1.0f,.80f,y)*(1-aw):1; float nx=x-sh,nz=z; if(spin>.5f&&bl>0){float an_=t*.34f+ .9f*y; float c=cosf(an_),q=sinf(an_),k=1; float rx=c*(x-sh)+q*z,rz=-q*(x-sh)+c*z; nx=rx*k+(x-sh)*(1-k); nz=rz*k+z*(1-k); up*=.45f;}
 float ys=spin>.5f?1.35f:1.05f;
 float n=bl>0?tx(A,nx*1.05f+.3f,(y-up)*ys,nz*1.05f+.1f):0; if(bl<1)n=n*bl+(1-bl)*tx(A,(x-sh)*1.05f+.3f,(y-up)*ys,z*1.05f+.1f);
 float w=tx(B,x*.55f-t*.010f,y*2.2f,z*.9f+.4f);
 float q=d+(1-aw)*(.36f-.05f*spin)*(n-.52f)+aw*.24f*(w-.5f)-3.2f*mx(0,-.055f-d);
 if(q<-.08f)return 0;
 if(fine){float n2=bl>0?tx(A,nx*3.1f,(y-up*1.3f)*3.1f,nz*3.1f+.5f):0; if(bl<1)n2=n2*bl+(1-bl)*tx(A,(x-sh)*3.1f,(y-up*1.3f)*3.1f,z*3.1f+.5f);q+=(1-aw)*.10f*(n2-.52f)+aw*.085f*(tx(B,x*1.7f-t*.012f,y*5,z*3)-.5f);
  float n3=bl<1?.5f:tx(B,nx*7.3f,(y-up*1.5f)*7.3f,nz*7.3f);q+=.022f*(n3-.5f);}
 float bs=.17f; if(spin>.5f)bs=.17f-.055f*ss(.20f,.12f,sqrtf((x+.10f)*(x+.10f)+z*z))*gs(.75f,1.f);
 q*=ss(bs-.02f,bs+.02f,y+.03f*(w-.5f));
 float k=aw*6+(1-aw)*26; k*=1-.72f*D; return mx(0,mn(1,q*k))*(1-.25f*D);}
static float rainf(float x,float y,float z,float t){if(P[5]<=0)return 0;float top=P[8]>.5f?.36f:.30f;if(y>top)return 0;
 if(P[8]>.5f){float e=ss(1.7f,.8f,fabsf(x));float st=tx(B,(x-.1f*y)*3.f,y*.35f+t*.2f,z*1.4f);return P[5]*e*mx(0,st-.25f)*.55f;}
 float cx=P[6]+P[2]*.5f*(y-.2f);float wd=P[7]>.5f?.60f:.42f;float r=sqrtf((x-cx)*(x-cx)*(P[7]>.5f?.62f:1.f)+z*z*1.3f);float e=ss(wd,.04f,r);e*=e;if(e<=0)return 0;
 float st=tx(B,(x-.18f*y)*2.6f,y*.35f+t*.16f,z*1.4f);return P[5]*e*mx(0,st-.12f)*3.4f*ss(top,top-.12f-.16f*P[1],y);}
void setp(const float*q){memcpy(P,q,sizeof(P));}
#define LX 220
#define LY 92
#define LZ 80
static float LG[LZ][LY][LX];
static const float X0=-1.3f,X1=2.0f,Y0=.1f,Y1=1.34f,Z0=-.8f,Z1=.8f;
static inline float lg(float x,float y,float z){x=(x-X0)/(X1-X0)*(LX-1);y=(y-Y0)/(Y1-Y0)*(LY-1);z=(z-Z0)/(Z1-Z0)*(LZ-1);x=mx(0,mn(LX-1.01f,x));y=mx(0,mn(LY-1.01f,y));z=mx(0,mn(LZ-1.01f,z));int i=x,j=y,k=z;float u=x-i,v=y-j,w=z-k;
 #define L_(a,b,c) LG[c][b][a]
 float p=L_(i,j,k)*(1-u)+L_(i+1,j,k)*u,q=L_(i,j+1,k)*(1-u)+L_(i+1,j+1,k)*u,r=L_(i,j,k+1)*(1-u)+L_(i+1,j,k+1)*u,s=L_(i,j+1,k+1)*(1-u)+L_(i+1,j+1,k+1)*u;return (p*(1-v)+q*v)*(1-w)+(r*(1-v)+s*v)*w;}
// out: premultiplied float rgba. unit = pixels per world unit, hx,hy = screen position of world origin
void storm(float*out,int W,int H,float unit,float hx,float hy,float t,const float*fl,int nf){
 float sx=-.80f,sy=.36f,sz=-.48f;float m=sqrtf(sx*sx+sy*sy+sz*sz);sx/=m;sy/=m;sz/=m;
#pragma omp parallel for schedule(dynamic,2)
 for(int k=0;k<LZ;k++)for(int j=0;j<LY;j++)for(int i=0;i<LX;i++){float x=X0+(X1-X0)*i/(LX-1),y=Y0+(Y1-Y0)*j/(LY-1),z=Z0+(Z1-Z0)*k/(LZ-1),o=0,st=.022f;
  for(int q=1;q<=15&&o<.16f;q++){o+=dens(x+sx*st*q,y+sy*st*q,z+sz*st*q,t,0)*st;}LG[k][j][i]=expf(-o*30);}
 const float D=4.2f;
#pragma omp parallel for schedule(dynamic,4)
 for(int py=0;py<H;py++)for(int px=0;px<W;px++){float wx=(px+.5f-hx)/unit,wy=(hy-py-.5f)/unit;float r=0,g=0,b=0,T=1;float*o=out+(py*W+px)*4;o[0]=o[1]=o[2]=o[3]=0;if(wy<0||wy>1.6f)continue;
  float jit=rf(h3(px,py,0,99));float dz=.0095f;float z=Z0+dz*jit;
  while(z<Z1&&T>.012f){float s=1+z/D,x=wx*s,y=.03f+(wy-.03f)*s;float d=dens(x,y,z,t,1);float R=rainf(x,y,z,t);
   if(d<=0&&R<=0){z+=dz*1.5f;continue;}
   if(d>0){float ex=d*46*dz,al=1-expf(-ex);float L=lg(x,y,z);float h=ss(.16f,1.1f,y);
    float pw=.45f+.55f*(1-expf(-d*3.f));float dir=L*pw;
    float amr=.105f+.27f*h,amg=.135f+.31f*h,amb=.205f+.38f*h; float ao=.55f+.45f*L; 
    float cr=(amr+.15f)*ao+.90f*dir,cg=(amg+.16f)*ao+.86f*dir,cb=(amb+.17f)*ao+.78f*dir;
    float e=ss(.34f,.16f,y);cr*=1-.45f*e;cg*=1-.42f*e;cb*=1-.36f*e;
    for(int f=0;f<nf;f++){const float*q=fl+f*4;if(q[3]<=0.002f)continue;float dx=x-q[0],dy=y-q[1],dq=z-q[2],dd=dx*dx+dy*dy+dq*dq;float I=q[3]*(.5f+.5f*d)*(expf(-sqrtf(dd)*8.f)*1.15f+expf(-sqrtf(dd)*3.2f)*.22f);cr+=I*.80f;cg+=I*.86f;cb+=I*1.05f;}
    r+=T*al*cr;g+=T*al*cg;b+=T*al*cb;T*=1-al;}
   if(R>0){float al=1-expf(-R*5.2f*dz*1.f);float cr=.20f,cg=.235f,cb=.30f;for(int f=0;f<nf;f++){const float*q=fl+f*4;float dx=x-q[0],dy=y-.2f;float I=q[3]*.55f*expf(-sqrtf(dx*dx+dy*dy)*5);cr+=I*.8f;cg+=I*.87f;cb+=I;}
    r+=T*al*cr;g+=T*al*cg;b+=T*al*cb;T*=1-al;}
   z+=dz;}
  o[0]=r;o[1]=g;o[2]=b;o[3]=1-T;}
}
// ---- overcast storm ceiling seen from the ground. opaque rgb. horizon at row hz
static inline float deck(float x,float y,float z,float t,int fine){float u=x*.17f+t*.012f,v=z*.17f-t*.004f;float n=tx(B,u,y*.35f+t*.004f,v);float a=tx(A,u*1.9f+.2f,y*.5f,v*1.9f);float q=(y-.62f)*1.15f+1.25f*(n-.47f)+.95f*(a-.52f);
 if(fine){float fd=ss(9.f,2.5f,z);q+=fd*.42f*(tx(A,x*.9f+t*.05f,y*1.1f-t*.01f,z*.9f)-.52f)+fd*.16f*(tx(B,x*1.5f+t*.07f,y*1.7f,z*1.5f)-.5f);}return mx(0,mn(1,q*4.5f));}
void ceiling(float*out,int W,int H,float f,float hz,float t){
#pragma omp parallel for schedule(dynamic,4)
 for(int py=0;py<H;py++)for(int px=0;px<W;px++){float dx=(px+.5f-W*.5f)/f,dy=(hz-py-.5f)/f;float*o=out+(py*W+px)*3;
  float hr=.50f,hg=.575f,hb=.62f; float skyk=mn(1,mx(0,dy)*2.2f); float gr=hr-.14f*skyk,gg=hg-.13f*skyk,gb=hb-.07f*skyk;
  if(dy<.012f)dy=.012f;
  float s0=.28f/dy,s1=1.02f/dy;float r=0,g=0,b=0,T=1;int n=60;float ds=(s1-s0)/n;float jit=rf(h3(px,py,1,5));
  float fz=expf(-s0*.10f);
  if(fz>.02f)for(int i=0;i<n&&T>.02f;i++){float s=s0+ds*(i+jit);float x=dx*s,y=dy*s,z=s;float d=deck(x,y,z,t,1);if(d<=0)continue;float al=1-expf(-d*mn(ds,.35f)*(ds>.35f?ds/.35f:1)*7.0f);
   float o1=deck(x,y+.10f,z,t,0)*.10f+deck(x,y+.24f,z,t,0)*.14f; float below=deck(x+.02f,y-.09f,z-.05f,t,0);
   float lt=expf(-o1*5.5f);float ed=1-below; float c=.065f+.50f*lt*lt+.17f*ed*(.25f+.75f*lt);
   float k=expf(-s*.10f);float cr=c*.90f,cg=c*1.04f,cb=c*1.28f+.012f;cr=hr*(1-k)+cr*k;cg=hg*(1-k)+cg*k;cb=hb*(1-k)+cb*k;
   r+=T*al*cr;g+=T*al*cg;b+=T*al*cb;T*=1-al;}
  r+=T*gr;g+=T*gg;b+=T*gb; float q=mx(0,1-fz)*.0f;o[0]=r+q;o[1]=g+q;o[2]=b+q;}
}
