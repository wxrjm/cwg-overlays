// Farmland, sky and a growing, rotating supercell. Created by Ricky Matthews for the Carolina Weather Group
// gcc -O3 -march=native -ffast-math -shared -fPIC storm.c -o build/storm.so -lm
// x east, y north, z up. 1 unit is roughly 1 mile, storm height exaggerated.
#include <math.h>
#include <string.h>
#define N 96
typedef struct{float eye[3],r[3],u[3],f[3],lens[2],T,rot,grow,lean,org,anvil,wall,rain,xray,haze;}P;
static float A[N*N*N],Bn[N*N*N];static P p;
static unsigned h3(int x,int y,int z,int s){unsigned h=x*374761393u+y*668265263u+z*2147483647u+s*1274126177u;h=(h^(h>>13))*1274126177u;h^=h>>16;h*=2654435761u;return h^(h>>15);}
static float rf(unsigned h){return (h&0xffffff)/16777216.f;}
static float worley(float x,float y,float z,int Q,int s){int X=floorf(x),Y=floorf(y),Z=floorf(z);float m=9;for(int k=-1;k<2;k++)for(int j=-1;j<2;j++)for(int i=-1;i<2;i++){int a=((X+i)%Q+Q)%Q,b=((Y+j)%Q+Q)%Q,c=((Z+k)%Q+Q)%Q;float px=X+i+rf(h3(a,b,c,s))-x,py=Y+j+rf(h3(a,b,c,s+7))-y,pz=Z+k+rf(h3(a,b,c,s+13))-z,d=px*px+py*py+pz*pz;if(d<m)m=d;}return 1-fminf(1,sqrtf(m));}
static float val(float x,float y,float z,int Q,int s){int X=floorf(x),Y=floorf(y),Z=floorf(z);float u=x-X,v=y-Y,w=z-Z;u=u*u*(3-2*u);v=v*v*(3-2*v);w=w*w*(3-2*w);float r=0;for(int k=0;k<2;k++)for(int j=0;j<2;j++)for(int i=0;i<2;i++)r+=rf(h3((X+i)%Q,(Y+j)%Q,(Z+k)%Q,s))*(i?u:1-u)*(j?v:1-v)*(k?w:1-w);return r;}
void init(void){for(int k=0;k<N;k++)for(int j=0;j<N;j++)for(int i=0;i<N;i++){float x=(float)i/N,y=(float)j/N,z=(float)k/N;A[(k*N+j)*N+i]=.56f*worley(x*5,y*5,z*5,5,1)+.29f*worley(x*10,y*10,z*10,10,2)+.15f*worley(x*20,y*20,z*20,20,3);float f=0,a=.5f;int Q=4;for(int o=0;o<5;o++){f+=a*val(x*Q,y*Q,z*Q,Q,20+o);a*=.5f;Q*=2;}Bn[(k*N+j)*N+i]=f;}}
static inline float tx(const float*T,float x,float y,float z){x=(x-floorf(x))*N;y=(y-floorf(y))*N;z=(z-floorf(z))*N;int i=(int)x,j=(int)y,k=(int)z;float u=x-i,v=y-j,w=z-k;i%=N;j%=N;k%=N;int i1=i+1==N?0:i+1,j1=j+1==N?0:j+1,k1=k+1==N?0:k+1;
#define T_(a,b,c) T[((c)*N+(b))*N+(a)]
 float q=T_(i,j,k)*(1-u)+T_(i1,j,k)*u,b=T_(i,j1,k)*(1-u)+T_(i1,j1,k)*u,r=T_(i,j,k1)*(1-u)+T_(i1,j,k1)*u,s=T_(i,j1,k1)*(1-u)+T_(i1,j1,k1)*u;return (q*(1-v)+b*v)*(1-w)+(r*(1-v)+s*v)*w;}
static inline float mx(float a,float b){return a>b?a:b;}static inline float mn(float a,float b){return a<b?a:b;}static inline float cl(float x){return x<0?0:x>1?1:x;}
static inline float ss(float a,float b,float x){x=cl((x-a)/(b-a));return x*x*(3-2*x);}static inline float lerp(float a,float b,float u){return a+(b-a)*u;}
static inline float smax(float a,float b,float k){float h=mx(k-fabsf(a-b),0)/k;return mx(a,b)+h*h*k*.25f;}
#define ZB 1.75f
#define ZA 7.15f
void axis(float z,float lean,float*o){float h=mx(0,z-.9f);float q=lean*.135f*powf(h,1.5f);o[0]=q;o[1]=q*.32f;}
// signed "inside-ness" of the cloud (positive inside)
static float field(float x,float y,float z,int fine){
 float s=-9,o[2];if(p.grow<=0)return -9;axis(z,p.lean,o);
 float X=x-o[0],Y=y-o[1],rho=sqrtf(X*X+Y*Y),cr=cosf(p.rot),sr=sinf(p.rot),xr=X*cr+Y*sr,yr=-X*sr+Y*cr;           // noise turns with the storm, counter-clockwise from above
 float g=p.grow,zt=ZB+.25f+g*5.75f,t=(z-ZB)/(zt-ZB),near=rho<3.6f;
 if(near&&z<zt+.9f){
  float r0=lerp(.55f,1.30f,ss(0,.8f,g))*(1+.42f*p.org*expf(-mx(0,z-ZB)/.75f))*(1+.16f*sinf(z*1.55f+1)*(1-.5f*p.org));
  r0*=lerp(1,.86f+.5f*ss(5.2f,7.1f,z),p.anvil);
  float d=cl((t-.55f)/.5f);float R=r0*sqrtf(mx(0,1-d*d));
  s=mn(R-rho,(zt-z)*1.2f);
  float lowk=p.org*ss(ZB+2.7f,ZB+.9f,z);
  float zr=z-.16f*p.T*(1-.6f*p.org),n=tx(A,xr*.155f+.3f,yr*.155f,zr*.155f)-.47f;
  s+=n*1.75f*(1-.62f*lowk);
  if(lowk>0){float th=atan2f(yr,xr);float ph=th*.4775f+z*1.35f+.25f*(tx(Bn,xr*.12f,yr*.12f,z*.1f)-.5f);ph-=floorf(ph);float b=ph<.7f?ph/.7f:(1-ph)/.3f;s+=lowk*.26f*(b-.5f);} // corkscrew bands
  if(fine&&s>-.8f){s+=.62f*(1-.55f*lowk)*(tx(A,xr*.40f,yr*.40f+.2f,zr*.40f)-.47f);if(s>-.3f&&s<.35f)s+=.17f*(tx(A,xr*1.05f,yr*1.05f,zr*1.05f+.1f)-.47f)+.12f*(tx(Bn,xr*.8f,yr*.8f,zr*.8f)-.5f);}
  s=mn(s,(z-ZB+.22f*(tx(Bn,xr*.16f,yr*.16f,.3f)-.5f))*1.5f);
 }
 if(p.wall>0&&rho<1.5f&&z<ZB+.4f&&z>.7f){float w=mn(.66f*(.75f+.5f*ss(ZB-.7f,ZB,z))-rho,(z-(ZB-.52f*p.wall))*1.3f);w+=.38f*(tx(A,xr*.5f,yr*.5f,z*.42f)-.48f)+(fine?.16f*(tx(A,xr*1.2f,yr*1.2f,z)-.47f):0);w-=(1-p.wall)*.6f;s=smax(s,w,.2f);}
 if(p.org>0){ // forward deck toward the northeast, and the flanking line to the southwest
  float dx=x-2.25f,dy=y-1.35f,e=(1-sqrtf(dx*dx/6.8f+dy*dy/3.6f))*1.7f;float q=mn(e,(ZB+1.05f+.5f*(tx(Bn,x*.07f,y*.07f,.6f)-.3f)-z));q-=(1-p.org)*2.f;
  q+=1.0f*ss(ZB-.1f,ZB+.7f,z)*(tx(A,x*.16f-.01f*p.T,y*.16f,z*.17f+.6f)-.47f);if(fine&&q>-.6f)q+=.5f*(tx(A,x*.42f,y*.42f,z*.42f)-.47f);q=mn(q,(z-ZB+.05f+.16f*(tx(Bn,x*.13f,y*.13f,.8f)-.5f))*2.2f);s=smax(s,q,.4f);
  static const float F[3][4]={{-1.75f,-1.05f,.95f,2.35f},{-2.95f,-1.85f,.75f,1.45f},{-3.95f,-2.6f,.55f,.8f}};
  for(int i=0;i<3;i++){float a=x-F[i][0],b=y-F[i][1],r=sqrtf(a*a+b*b);if(r>2.2f||z>ZB+3.4f)continue;float k=(z-ZB)/F[i][3],R=F[i][2]*sqrtf(mx(0,1-k*k*.9f));float w=mn(R-r,(F[i][3]*1.05f+ZB-z));w-=(1-p.org)*1.5f;w+=1.25f*(tx(A,x*.22f+i*.3f,y*.22f,z*.22f-.02f*p.T)-.47f);if(fine&&w>-.6f)w+=.5f*(tx(A,x*.5f,y*.5f+.3f,z*.5f-.03f*p.T)-.47f);w=mn(w,(z-ZB+.05f)*1.5f);s=smax(s,w,.25f);}
 }
 return s;}
// thin, wind-swept anvil; returns density directly
static float anvil(float x,float y,float z,int fine){if(p.anvil<=0||z<ZA-1.6f||z>ZA+.9f)return 0;float o[2];axis(ZA-.2f,p.lean,o);float X=x-o[0],Y=y-o[1],c=.952f,q=.305f,a=X*c+Y*q,b=-X*q+Y*c;
 float L=a>0?1.6f+7.2f*p.anvil:1.0f+1.1f*p.anvil,Wd=(1.3f+1.7f*p.anvil)*(1+.10f*mx(0,a));float e=1-sqrtf(a*a/(L*L)+b*b/(Wd*Wd));if(e<=-.25f)return 0;
 e+=.95f*(tx(Bn,a*.040f-.004f*p.T,b*.15f,z*.1f)-.5f)+(fine?.42f*(tx(A,a*.10f,b*.24f,z*.2f)-.47f)+.22f*(tx(Bn,a*.22f,b*.7f,z*.5f)-.5f):0);
 float th=.20f+.50f*cl(e*1.5f),zc=ZA+.03f*mx(0,a);float v=1-fabsf(z-zc+(z<zc?0:.12f))/(z<zc?th*1.45f:th*.75f);if(z<zc)v+=.35f*(tx(A,x*.3f,y*.3f,z*.35f)-.47f);
 return cl(e*3.f)*cl(v*2.6f)*lerp(1.f,.5f,ss(2,8,a));}
static float raind(float x,float y,float z){if(p.rain<=0||z>ZB+.35f)return 0;float k=(ZB-z)*.10f,dx=x-2.45f-k,dy=y-1.45f,e=1-sqrtf(dx*dx/4.0f+dy*dy/2.2f);if(e<=0)return 0;float n=tx(Bn,x*.42f+z*.03f,y*.42f,z*.035f+.045f*p.T);return p.rain*cl(e*2.4f)*mx(.25f,(n-.36f)*4.2f)*1.9f;}
static inline float cden(float s){return cl(s*5.5f);}
// coarse grid of the field, plus sunlight reaching each cell
#define GX 80
#define GY 72
#define GZ 52
static const float X0=-7,Y0=-6,Z0=0,CS=.19f;static float S[GZ][GY][GX],D[GZ][GY][GX],Li[GZ][GY][GX],Sh[160][160];
static const float SUN[3]={-.60f,-.55f,.58f};
static inline float gs(float g[GZ][GY][GX],float x,float y,float z,float out){x=(x-X0)/CS;y=(y-Y0)/CS;z=(z-Z0)/CS;if(x<0||y<0||z<0||x>=GX-1||y>=GY-1||z>=GZ-1)return out;int i=x,j=y,k=z;x-=i;y-=j;z-=k;
 #define G_(a,b,c) g[k+c][j+b][i+a]
 return ((G_(0,0,0)*(1-x)+G_(1,0,0)*x)*(1-y)+(G_(0,1,0)*(1-x)+G_(1,1,0)*x)*y)*(1-z)+((G_(0,0,1)*(1-x)+G_(1,0,1)*x)*(1-y)+(G_(0,1,1)*(1-x)+G_(1,1,1)*x)*y)*z;}
static float sund(float x,float y,float z){float t=0,st=.2f,a=0;for(int i=0;i<13;i++){t+=st;a+=st*gs(D,x+SUN[0]*t,y+SUN[1]*t,z+SUN[2]*t,0);st*=1.22f;}return a;}
void setup(const P*q){p=*q;for(int i=0;i<160;i++)for(int j=0;j<160;j++)Sh[i][j]=1;if(p.grow<=0){memset(D,0,sizeof D);return;}
 for(int k=0;k<GZ;k++)for(int j=0;j<GY;j++)for(int i=0;i<GX;i++){float x=X0+i*CS,y=Y0+j*CS,z=Z0+k*CS,s=field(x,y,z,0),a=anvil(x,y,z,0);S[k][j][i]=a>0?mx(s,.05f):s;D[k][j][i]=cden(s)+a*.35f+raind(x,y,z)*.12f;}
 for(int k=0;k<GZ;k++)for(int j=0;j<GY;j++)for(int i=0;i<GX;i++)Li[k][j][i]=S[k][j][i]>-.8f?sund(X0+i*CS,Y0+j*CS,Z0+k*CS):0;
 for(int j=0;j<160;j++)for(int i=0;i<160;i++){float x=-16+i*.2f,y=-16+j*.2f,a=0;for(int k=0;k<34;k++){float t=(ZB-.1f)/SUN[2]+k*.3f;a+=.3f*gs(D,x+SUN[0]*t,y+SUN[1]*t,SUN[2]*t,0);}Sh[j][i]=lerp(1,.40f+.60f*expf(-a*.9f),1-.45f*p.xray);}}
// how much of a point is visible through the cloud
void see(const float*q,int n,float*o){for(int i=0;i<n;i++,q+=3){float d[3],l=0;for(int m=0;m<3;m++){d[m]=q[m]-p.eye[m];l+=d[m]*d[m];}l=sqrtf(l);float a=0;if(p.grow>0)for(float t=mx(0,l-11);t<l-.06f;t+=.14f){float k=t/l;a+=.14f*gs(D,p.eye[0]+d[0]*k,p.eye[1]+d[1]*k,p.eye[2]+d[2]*k,0);}o[i]=expf(-a*5.5f*(1-.86f*p.xray));}}
static float vn(float x,float y,int s){int X=floorf(x),Y=floorf(y);float u=x-X,v=y-Y;u=u*u*(3-2*u);v=v*v*(3-2*v);return lerp(lerp(rf(h3(X,Y,3,s)),rf(h3(X+1,Y,3,s)),u),lerp(rf(h3(X,Y+1,3,s)),rf(h3(X+1,Y+1,3,s)),u),v);}
static void sky(const float*d,float*c){float e=cl(d[2]*1.9f);float k=powf(1-e,2.6f);static const float a[3]={.16f,.40f,.74f},b[3]={.74f,.85f,.94f};float w=.055f*p.anvil;for(int m=0;m<3;m++)c[m]=lerp(a[m],b[m],k)-w*(1-k);
 float q=d[2]+.10f,u=d[0]/q,v=d[1]/q,n=tx(Bn,u*.050f+v*.02f+.002f*p.T,v*.13f-u*.03f,.21f);float ci=ss(.53f,.80f,n)*.42f*ss(.02f,.16f,d[2]);for(int m=0;m<3;m++)c[m]=lerp(c[m],1,ci);}
static void ground(float x,float y,float dist,float*c){
 static const float G[7][3]={{.30f,.44f,.16f},{.37f,.49f,.19f},{.56f,.53f,.27f},{.25f,.39f,.15f},{.44f,.50f,.21f},{.33f,.46f,.18f},{.47f,.40f,.25f}};
 float a=.32f,X=x*cosf(a)+y*sinf(a),Y=-x*sinf(a)+y*cosf(a);X+=.10f*(vn(x*.5f,y*.5f,8)-.5f);float fy=Y*.80f;int J=floorf(fy);float fx=X*.46f+rf(h3(J,0,0,5))*3;int I=floorf(fx);float ex=fx-I,ey=fy-J;unsigned h=h3(I,J,0,9);const float*g=G[h%7];float far=ss(26,7,dist);
 float n=.6f*vn(x*3.1f,y*3.1f,2)+.4f*vn(x*9,y*9,3);float row=(h>>5)%3==0?sinf((h&1?X:Y)*95):0;float k=.86f+.34f*(n-.5f)*ss(40,10,dist)+.055f*row*ss(13,6,dist)+.10f*(vn(x*34,y*34,4)-.5f)*ss(14,5,dist);
 for(int m=0;m<3;m++)c[m]=g[m]*k;
 float de=mn(mn(ex,1-ex)/.46f,mn(ey,1-ey)/.80f)+.035f*(vn(x*5,y*5,6)-.5f);            // hedgerows and woods
 float hd=(h>>9)%3?ss(.060f,.030f,de):0;float wd=ss(.60f,.66f,vn(x*.33f+4,y*.33f,12)+.10f*(vn(x*4,y*4,13)-.5f));float tr=mx(hd,wd)*(.6f+.4f*far);float tn=vn(x*17,y*17,15);
 static const float TC[3]={.115f,.20f,.085f};for(int m=0;m<3;m++)c[m]=lerp(c[m],TC[m]*(.70f+.75f*tn*far+.3f*(1-far)),tr);
 float rx=fabsf(x*.94f+y*.34f+2.75f);float rd=ss(.050f,.040f,rx);if(rd>0){float ln=ss(.005f,.002f,rx)*far;for(int m=0;m<3;m++)c[m]=lerp(c[m],lerp(.38f,m==2?.2f:.75f,ln),rd);}
 int i=(x+16)/.2f,j=(y+16)/.2f;if(i>=0&&j>=0&&i<159&&j<159){float u=(x+16)/.2f-i,v=(y+16)/.2f-j,s=(Sh[j][i]*(1-u)+Sh[j][i+1]*u)*(1-v)+(Sh[j+1][i]*(1-u)+Sh[j+1][i+1]*u)*v;for(int m=0;m<3;m++)c[m]*=lerp(s,1,m*.05f);}}
void render(const P*q,unsigned char*out,int w,int h,int stride,int cw,int ch){
 setup(q);static float C[1200*1200*4];memset(C,0,sizeof(float)*4*cw*ch);
 if(p.grow>0)for(int j=0;j<ch;j++)for(int i=0;i<cw;i++){
  float a=((i+.5f)/cw*2-1)*p.lens[0],b=(1-(j+.5f)/ch*2)*p.lens[1],d[3],l=0;for(int m=0;m<3;m++){d[m]=p.f[m]+p.r[m]*a+p.u[m]*b;l+=d[m]*d[m];}l=1/sqrtf(l);for(int m=0;m<3;m++)d[m]*=l;
  float t0=.5f,t1=60;const float lo[3]={X0+.05f,Y0+.05f,.02f},hi[3]={X0+(GX-1)*CS-.05f,Y0+(GY-1)*CS-.05f,Z0+(GZ-1)*CS-.05f};for(int m=0;m<3;m++){float v=fabsf(d[m])<1e-5f?1e-5f:d[m],u0=(lo[m]-p.eye[m])/v,u1=(hi[m]-p.eye[m])/v;t0=mx(t0,mn(u0,u1));t1=mn(t1,mx(u0,u1));}
  float R=0,Gc=0,B=0,Al=0,t=t0+.10f*rf(h3(i,j,1,5)),om=5.5f*(1-.86f*p.xray);
  while(t<t1&&Al<.985f){float x=p.eye[0]+d[0]*t,y=p.eye[1]+d[1]*t,z=p.eye[2]+d[2]*t,g=gs(S,x,y,z,-1),rn=raind(x,y,z);
   if(g<-.75f&&rn<=0){t+=mx(.10f,mn(.45f,(-g-.55f)*.5f));continue;}
   float st=.085f,s=g>-.75f?field(x,y,z,1):-1,dn=cden(s)*om+anvil(x,y,z,1)*1.7f*(1-.6f*p.xray);
   if(dn>0){float al=1-expf(-dn*st),sh=gs(Li,x,y,z,0),li=.82f*expf(-sh*2.1f)+.18f*expf(-sh*.45f),up=ss(ZB-.5f,ZA-.4f,z);
    float cr_=.80f+.75f*(tx(A,x*.33f,y*.33f,z*.33f-.02f*p.T)-.30f);cr_=mn(1.08f,cr_);li*=cr_;
    float r1=lerp(.19f,.40f,up)+li*.60f,g1=lerp(.23f,.475f,up)+li*.555f,b1=lerp(.30f,.61f,up)+li*.455f;
    if(p.xray>0){r1=lerp(r1,1,.30f*p.xray);g1=lerp(g1,1,.32f*p.xray);b1=lerp(b1,1,.36f*p.xray);}float k=(1-Al)*al;R+=k*r1;Gc+=k*g1;B+=k*b1;Al+=k;}
   if(rn>0){float k=(1-Al)*(1-expf(-rn*st*1.25f)),zz=cl(z/ZB);R+=k*lerp(.47f,.27f,zz);Gc+=k*lerp(.55f,.33f,zz);B+=k*lerp(.61f,.41f,zz);Al+=k;}
   t+=st*(1+.0f*Al);}
  float*o=C+(j*cw+i)*4;float hz=1-expf(-mx(0,t0-14)*.012f);o[0]=lerp(R,.70f*Al,hz);o[1]=lerp(Gc,.79f*Al,hz);o[2]=lerp(B,.88f*Al,hz);o[3]=Al;}
 for(int j=0;j<h;j++){unsigned char*o=out+j*stride;for(int i=0;i<w;i++,o+=4){
  float c[3]={0,0,0};
  float b0=(1-(j+.5f)/h*2)*p.lens[1],zz=p.f[2]+p.u[2]*b0;int ns=zz<.02f&&zz>-.35f?2:1;
  for(int s=0;s<ns*ns;s++){float a=((i+(s%ns+.5f)/ns)/w*2-1)*p.lens[0],b=(1-(j+(s/ns+.5f)/ns)/h*2)*p.lens[1],d[3],l=0,e[3];for(int m=0;m<3;m++){d[m]=p.f[m]+p.r[m]*a+p.u[m]*b;l+=d[m]*d[m];}l=1/sqrtf(l);for(int m=0;m<3;m++)d[m]*=l;
   float az=atan2f(d[0],d[1]),rg=.006f+.011f*vn(az*9+40,.5f,31)+.004f*vn(az*46,.5f,32);
   if(d[2]<0){float t=-p.eye[2]/d[2];ground(p.eye[0]+d[0]*t,p.eye[1]+d[1]*t,t,e);float f=1-expf(-mx(0,t-5)*.0165f);e[0]=lerp(e[0],.52f,f);e[1]=lerp(e[1],.655f,f);e[2]=lerp(e[2],.70f,f);}
   else if(d[2]<rg){float k=.10f*vn(az*300,d[2]*900,33);e[0]=.47f+k*.4f;e[1]=.585f+k*.4f;e[2]=.655f+k*.3f;}else sky(d,e);
   for(int m=0;m<3;m++)c[m]+=e[m];}
  for(int m=0;m<3;m++)c[m]/=ns*ns;
  if(p.grow>0){float x=(i+.5f)*cw/w-.5f,y=(j+.5f)*ch/h-.5f;x=mx(0,mn(cw-1.001f,x));y=mx(0,mn(ch-1.001f,y));int I=x,J=y;x-=I;y-=J;const float*a=C+(J*cw+I)*4,*b=a+4,*e=a+cw*4,*f=e+4;float v[4];for(int m=0;m<4;m++)v[m]=(a[m]*(1-x)+b[m]*x)*(1-y)+(e[m]*(1-x)+f[m]*x)*y;for(int m=0;m<3;m++)c[m]=c[m]*(1-v[3])+v[m];}
  float dz=(rf(h3(i,j,0,77))-.5f)/255;for(int m=0;m<3;m++)o[2-m]=255*cl(c[m]+dz)+.5f;o[3]=255;}}}
