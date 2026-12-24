/* Renders the winter Tennessee-to-North Carolina mountain landscape used by cwg-explain-nw-flow-snow.html.
   Created by Ricky Matthews for the Carolina Weather Group
   gcc -O3 -march=native -ffast-math -fopenmp terrain.c -o terrain -lm ; ./terrain OUTDIR
   vertical: add -DH=1806 and write to OUTDIR/tall */
#include <stdio.h>
#include <stdlib.h>
#include <math.h>
#include <string.h>
#define SC 1.4f
#define W 2688
#ifndef H
#define H 1302 /* 1806 for the vertical version */
#endif
#define SS 2
typedef struct{float r,g,b;}V;
static float cl(float v,float a,float b){return v<a?a:v>b?b:v;}
static float sm(float a,float b,float v){float u=cl((v-a)/(b-a),0,1);return u*u*(3-2*u);}
static float mx(float a,float b,float u){return a+(b-a)*u;}
static V mv(V a,V b,float u){V c={mx(a.r,b.r,u),mx(a.g,b.g,u),mx(a.b,b.b,u)};return c;}
static float hs(int x,int y){unsigned n=(unsigned)x*374761393u+(unsigned)y*668265263u;n=(n^(n>>13))*1274126177u;n^=n>>16;return (n&0xffffff)/16777216.f;}
static float vn(float x,float y){int i=floorf(x),j=floorf(y);float u=x-i,v=y-j;u=u*u*u*(u*(u*6-15)+10);v=v*v*v*(v*(v*6-15)+10);return mx(mx(hs(i,j),hs(i+1,j),u),mx(hs(i,j+1),hs(i+1,j+1),u),v);}
static float fbm(float x,float y,int o){float a=.5,s=0,t=0;for(int k=0;k<o;k++){s+=a*vn(x,y);t+=a;a*=.5;float nx=x*1.6f+y*1.2f+17.3f;y=-x*1.2f+y*1.6f+9.1f;x=nx;}return s/t;}
static float rdg(float x,float y,int o){float a=.5,s=0,t=0;for(int k=0;k<o;k++){float n=1-fabsf(2*vn(x,y)-1);s+=a*n*n;t+=a;a*=.5;float nx=x*1.6f+y*1.2f+5.3f;y=-x*1.2f+y*1.6f+2.1f;x=nx;}return s/t;}


/* camera: pinhole at (960,HC,-D); at Z=0 one world unit is one 1080p pixel; ground 0 sits at y=900 */
#define D 1900.f
#define HC 430.f
static float crestX(float z){return 850-.40f*z+90*(fbm(z/620+3,1.7,3)-.5f);}
static float base(float x,float z){
  float d=x-crestX(z),n=fbm(x/210+4,z/210+8,5)-.5f;
  float top=505+120*(fbm(z/300+11,4.4,3)-.5f)+60*rdg(z/260+1.3f,9.1,2)-30;
  float sp=rdg((z*.9f+x*.30f)/250+7,x/900+2,2)-.5f,h;
  if(d<=0){float sl=sm(-520,-40,d)*(1-sm(-90,0,d));float dd=-d-190*sp*sl;
    float west=80+30*fbm(x/300,z/300+5,4)+70*powf(cl(fbm(x/330+20,z/420+3,4)*1.9f-.98f,0,1),1.1f)*sm(520,800,-d);
    float u=sm(-40,520,dd)*.55f+sm(60,430,dd)*.45f;h=mx(top,west,u)+n*(70*sl+10)+(rdg(x/95+1,z/95+6,3)-.4f)*28*sl;}
  else{float val=165+34*n,r2=330+90*(fbm(z/260+31,7.7,3)-.5f)+30*rdg(z/200+4,2.2,2),low=70+36*fbm(x/300+9,z/300+2,4)+60*powf(cl(fbm(x/340+50,z/420+13,4)*1.9f-.98f,0,1),1.1f)*sm(960,1300,d);
    float a=sm(-30,300,d),e=d+70*sp*(1-sm(0,120,fabsf(d-330)));h=mx(top,val,a);float rs=sm(395,640,e);h=mx(h,r2,rs);h=mx(h,low,sm(650,960,d+60*sp));
    float k=sm(20,120,d)*(1-sm(230,320,d))+sm(430,520,d)*(1-sm(820,960,d));h+=n*(60*k+10)+(rdg(x/95+1,z/95+6,3)-.4f)*24*k;}
  return h<4?4:h;}
#define NX 2900
#define NZ 1500
#define X0 -400
static float *G,*GT,*KIND,*TID;
#define NP 500
static void curve(const float(*c)[2],int n,float*ox,float*oz,int m){for(int i=0;i<m;i++){float u=(float)i/(m-1)*(n-1);int k=u;if(k>n-2)k=n-2;float t=u-k;const float*p0=c[k?k-1:0],*p1=c[k],*p2=c[k+1],*p3=c[k+2<n?k+2:n-1];
  for(int a=0;a<2;a++){float v=.5f*(2*p1[a]+(p2[a]-p0[a])*t+(2*p0[a]-5*p1[a]+4*p2[a]-p3[a])*t*t+(3*p1[a]-p0[a]-3*p2[a]+p3[a])*t*t*t);if(a)oz[i]=v;else ox[i]=v;}}}
static const float RD[][2]={{1212,-30},{1190,80},{1160,170},{1110,280},{1040,420},{960,620},{880,900}};
static const float RE[][2]={{170,-30},{130,80},{200,190},{90,330},{-60,480},{-250,640}};
typedef struct{float x,z,w,d,h,rot;V roof;}House;
static House HO[]={{1172,42,44,29,23,.1,{.55,.20,.15}},{1098,62,40,27,21,-.15,{.32,.35,.42}},{1232,40,40,27,21,.05,{.42,.28,.20}},{1140,112,40,27,21,-.1,{.30,.34,.40}},{1072,128,40,27,21,.2,{.55,.22,.16}},{1105,180,38,26,20,0,{.35,.37,.43}},
  {80,60,48,31,25,.1,{.50,.24,.17}},{215,80,44,29,23,-.1,{.34,.36,.42}},{40,150,44,29,23,.1,{.42,.30,.22}},{255,175,42,28,22,.1,{.52,.22,.16}},{140,230,42,28,22,-.12,{.36,.38,.44}},{20,270,40,27,21,.1,{.5,.24,.18}}};
#define NHO (int)(sizeof(HO)/sizeof(HO[0]))
static float HG0[64],XA[NP],ZA[NP],XB[NP],ZB[NP];
static float dc(float x,float z,const float*px,const float*pz){float b=1e12;for(int i=0;i<NP;i++){float a=px[i]-x,c=pz[i]-z,d=a*a+c*c;if(d<b)b=d;}return sqrtf(b);}
static void grid(void){
  size_t n=(size_t)NX*NZ;G=malloc(n*4);GT=malloc(n*4);KIND=malloc(n*4);TID=malloc(n*4);curve(RD,sizeof(RD)/8,XA,ZA,NP);curve(RE,sizeof(RE)/8,XB,ZB,NP);
  for(int q=0;q<NHO;q++)HG0[q]=base(HO[q].x,HO[q].z);
  #pragma omp parallel for schedule(dynamic,16)
  for(int j=0;j<NZ;j++)for(int i=0;i<NX;i++){size_t p=(size_t)j*NX+i;float x=i+X0,z=j,h=base(x,z),kind=0,forest=1,d0=x-crestX(z);TID[p]=0;
    if(d0<-500||d0>930||(d0>255&&d0<430))forest=sm(.46,.53,fbm(x/120+3,z/85+1,3));
    float r=1e9;if(x>850&&x<1400)r=dc(x,z,XA,ZA);else if(x<400)r=dc(x,z,XB,ZB);if(r<8)kind=4+(r<1.f?.5f:0);if(r<16)forest=0;
    float ht=h;
    for(int q=0;q<NHO;q++){House*o=&HO[q];float a=x-o->x,b=z-o->z,c=cosf(o->rot),s=sinf(o->rot),u=a*c+b*s,v=-a*s+b*c;if(fabsf(u)<o->w*1.0f&&fabsf(v)<o->d*1.3f)forest=0;
      if(fabsf(u)<o->w/2+2&&fabsf(v)<o->d/2+2){ht=HG0[q]+o->h+(1-fabsf(v)/(o->d/2+2))*o->d*.55f;kind=10+q;}}
    if(forest>.02f&&kind<3){float best=0,id=0,cs=7.f;int ci=floorf(x/cs),cj=floorf(z/cs);for(int b=-1;b<2;b++)for(int a=-1;a<2;a++){float ox=(ci+a+.15f+.7f*hs(ci+a,cj+b))*cs,oz=(cj+b+.15f+.7f*hs(ci+a+91,cj+b))*cs,r=cs*(.62f+.3f*hs(ci+a,cj+b+57)),e=hypotf(x-ox,z-oz)/r;if(hs(ci+a+7,cj+b+3)>forest*1.02f)continue;if(e<1){float t=(6+6*hs(ci+a+31,cj+b+77))*sqrtf(1-e*e);if(t>best){best=t;id=hs(ci+a+11,cj+b+5)+.001f;}}}
      if(best>0){ht=h+best;TID[p]=id;kind=1;}else kind=1.5f;}
    G[p]=h;GT[p]=ht;KIND[p]=kind;}
}
static float bi(const float*g,float x,float z){x-=X0;if(x<0)x=0;if(z<0)z=0;if(x>NX-2)x=NX-2;if(z>NZ-2)z=NZ-2;int i=x,j=z;float u=x-i,v=z-j;const float*p=g+(size_t)j*NX+i;return mx(mx(p[0],p[1],u),mx(p[NX],p[NX+1],u),v);}
static int nearg(float x,float z){return x>X0+3&&x<X0+NX-4&&z<NZ-4;}
static float hgt(float x,float z){return nearg(x,z)?bi(GT,x,z):base(x,z)+7;}
static const float SUN[3]={-.40f,.66f,-.60f};
static float shadow(float x,float h,float z){float s=1;for(int i=1;i<46;i++){float t=i<12?i*2.2f:26+(i-12)*13;float zz=z+SUN[2]*t;if(zz<-5)break;float y=h+1.5f+SUN[1]*t*1.05f,g=hgt(x+SUN[0]*t,zz<0?0:zz);float k=1-cl((g-y)/(2+t*.07f)+.5f,0,1);if(k<s)s=k;if(s<=0)break;}return s;}
/* how much snow: grows with height, most on the northwest side, little downwind */
static float cover(float x,float h,float z,int lv){if(!lv)return 0;float d=x-crestX(z),n=fbm(x/70+5,z/70+2,3)-.5f;
  float wind=1-.90f*sm(-10,250,d),e=lv==1?sm(300,470,h+90*n):.20f*sm(60,110,h+60*n)+.80f*sm(130,330,h+90*n);
  float c=e*wind;if(lv==2&&d>300)c=mx(c,.34f*sm(235,360,h+80*n)*(1-sm(700,900,d)),1);if(lv==1&&d>200)c=0;return cl(c,0,1);}
static V shade(float x,float h,float z,int storm,int vert,int lv){
  int nr=nearg(x,z);float e=nr?1.f:4+z*.004f;
  float nx=hgt(x-e,z)-hgt(x+e,z),nz=hgt(x,z>e?z-e:0)-hgt(x,z+e),ny=2*e,gx,gz;
  {float E=14;gx=base(x-E,z)-base(x+E,z);gz=z>E?base(x,z-E)-base(x,z+E):base(x,z)-base(x,z+2*E);float L=sqrtf(gx*gx+gz*gz+4*E*E);gx/=L;gz/=L;}
  float l=sqrtf(nx*nx+ny*ny+nz*nz);nx/=l;ny/=l;nz/=l;
  V c;float kind=1,tid=.5f;
  if(nr){size_t p=(size_t)((int)(z+.5f))*NX+(int)(x-X0+.5f);kind=KIND[p];tid=TID[p];if(kind<10)for(int e=1;e<4;e++)if((int)z+e<NZ&&KIND[p+(size_t)e*NX]>=10){kind=KIND[p+(size_t)e*NX];break;}}
  V bark={.40,.33,.27},twig={.29,.235,.20},fir={.10,.17,.12},pine={.17,.24,.13},field={.56,.52,.33},tan={.62,.54,.36};
  float big=fbm(x/160+30,z/160+2,3),gr=nr?bi(G,x,z):h,sn=cover(x,gr,z,lv),spruce=sm(395,490,gr+60*(big-.5f));int roof=0,trees=0;
  if(kind>=10){int q=kind-10;House*o=&HO[q];float up=h-HG0[q],a=x-o->x,b=z-o->z,u=a*cosf(o->rot)+b*sinf(o->rot);c=vert?(V){.90,.88,.83}:o->roof;roof=!vert;if(vert){float m=fmodf(u+o->w/2,o->w/3);if(up>9&&up<17&&fabsf(m-o->w/6)<2.7f)c=(V){.98,.80,.42};nx*=.3f;nz=-.6f;ny=.5f;sn=0;}}
  else if(kind>=4){c=(V){.25,.27,.31};if(kind>4.2f)c=(V){.85,.70,.20};sn*=.25f;}
  else if(kind>=1.4f&&nr){c=mv(twig,bark,.3f);}
  else if(kind>=1&&(nr||(x-crestX(z)>-500&&x-crestX(z)<930)||fbm(x/120+3,z/85+1,3)>.5f)){trees=1;float v=nr?tid:vn(x/9,z/9);int ev=v*97-floorf(v*97)<.16f+.75f*spruce;c=ev?mv(pine,fir,spruce):mv(twig,bark,v);c=mv(c,mv(pine,fir,spruce),.25f*spruce);}
  else c=mv(field,tan,sm(.45,.62,big));
  if(trees){float cap=nr?cl(.30f+.095f*(h-gr),0,1):.75f;sn*=mx(.55f,1,cap)*(.72f+.35f*vn(x/2.3f,z/2.3f));}
  if(roof&&lv==2)sn=sn<.12f?.12f:sn*1.1f;
  c=mv(c,storm?(V){.95,.97,1.02}:(V){.66,.68,.74},cl(sn,0,.97f));
  float dl=cl(nx*SUN[0]+ny*SUN[1]+nz*SUN[2],0,1),dg=cl(gx*SUN[0]+.9f*SUN[1]+gz*SUN[2],0,1.2f),sh=nr?shadow(x,h,z):sm(.1,.5,dg);
  float ao=nr&&kind<2?cl(.55f+.045f*(h-gr),.55f,1):1;ao=mx(ao,1,.45f*sn);
  V sun={1.20,1.10,.92},sky={.40,.50,.66};if(storm){sun=(V){.40,.42,.45};sky=(V){.56,.62,.70};}
  float lit=(dl*.65f+dg*.5f)*sh,am=(.45f+.4f*ny+.25f*dg)*ao;
  V o={c.r*(sun.r*lit+sky.r*am),c.g*(sun.g*lit+sky.g*am),c.b*(sun.b*lit+sky.b*am)};
  float dist=z+.25f*fabsf(x-960),f=1-expf(-powf(cl(dist-200,0,1e9)/(storm?3300:4600),1.05f));
  V hz=storm?(V){.56,.62,.69}:(V){.62,.75,.90};return mv(o,hz,cl(f,0,1));}
static V face(float x,float y,float top,int storm,int lv){
  float d=top-y,w=14*(fbm(x/90,y/60,4)-.5f);V c;float a=9+w*.3f,b=62+w*2.2f+.10f*top;
  V clay=mv((V){.44,.30,.21},(V){.36,.24,.17},fbm(x/26,y/9,4));
  float fold=y*.95f+34*sinf(x/210+.6f)+26*fbm(x/240+3,y/300,3)+w;float bnd=vn(fold/15,3.3)*.65f+vn(fold/5,8.1)*.35f;
  V rock=mv((V){.33,.33,.35},(V){.52,.50,.49},bnd);rock=mv(rock,(V){.26,.26,.28},.4f*fbm(x/12,y/12,3));
  c=d<a?mv((V){.20,.16,.11},(V){.28,.21,.14},vn(x/4,y/4)):d<b?clay:mv(clay,rock,sm(b,b+16,d));
  float g=(storm?.76f:1.f)*(1.02f-.30f*sm(0,420,d));c.r*=g;c.g*=g;c.b*=g;
  float sn=cover(x,top,0,lv),th=17*sn*(.8f+.4f*vn(x/30,2));if(d<th)c=storm?(V){.80,.85,.93}:(V){.93,.96,1.02};return c;}
static unsigned char u8(float v){v=v<0?0:v;v=v/(1+.16f*v)*1.13f;return (unsigned char)(cl(powf(v,1/1.12f),0,1)*255+.5f);}
static void render(int storm,int lv,const char*fn){
  int w=W*SS,h=H*SS;float k=SC*SS;V*im=calloc((size_t)w*h,sizeof(V));float*al=calloc((size_t)w*h,4);
  #pragma omp parallel for schedule(dynamic,8)
  for(int i=0;i<w;i++){float sx=(i+.5f)/k-960;int top=h;
    float x=sx+960,hh=hgt(x,0),y=(900-hh-150)*k;int t=(int)ceilf(y);if(t<0)t=0;
    for(int r=t;r<h;r++){im[(size_t)r*w+i]=face(x,900-150-(r+.5f)/k,hh,storm,lv);al[(size_t)r*w+i]=1;}
    top=t;
    for(float z=.6f;z<60000;z+=z<1450?.55f+z*.0003f:z*.0022f){float s=D/(D+z);x=960+sx/s;hh=hgt(x,z);if(z>1300&&z<NZ)hh=mx(hh,base(x,z)+7,sm(1300,NZ-10,z));
      y=((900-HC)-(hh-HC)*s-150)*k;t=(int)ceilf(y);if(t<0)t=0;if(t>=top)continue;
      if(top-t>2&&nearg(x,z)){size_t p=(size_t)((int)(z+.5f))*NX+(int)(x-X0+.5f);float kd=KIND[p];int e=0;while(kd<10&&e<3&&(int)z+e+1<NZ)kd=KIND[p+(size_t)(++e)*NX];
        if(kd>=10){for(int r=t;r<top;r++){float hr=HC+((900-HC-150)-(r+.5f)/k)/s;V c=shade(x,hr,z,storm,hr<hh-1.2f,lv);size_t q=(size_t)r*w+i;im[q]=c;al[q]=1;}top=t;continue;}}
      V c=shade(x,hh,z,storm,0,lv);for(int r=t;r<top;r++){size_t p=(size_t)r*w+i;im[p]=c;al[p]=1;}top=t;}}
  unsigned char*o=malloc((size_t)W*H*4);
  for(int r=0;r<H;r++)for(int i=0;i<W;i++){float a=0,cr=0,cg=0,cb=0;for(int v=0;v<SS;v++)for(int u=0;u<SS;u++){size_t p=(size_t)(r*SS+v)*w+i*SS+u;a+=al[p];cr+=im[p].r*al[p];cg+=im[p].g*al[p];cb+=im[p].b*al[p];}
    float q=a>0?1/a:0;size_t p=((size_t)r*W+i);o[p*4]=u8(cr*q);o[p*4+1]=u8(cg*q);o[p*4+2]=u8(cb*q);o[p*4+3]=a/(SS*SS)*255;}
  FILE*f=fopen(fn,"wb");fwrite(o,4,(size_t)W*H,f);fclose(f);free(o);free(im);free(al);}
int main(int c,char**v){char a[400];const char*o=v[1];grid();
  static const char*N[]={"sun-bare","storm-bare","storm-peaks","storm-snow","sun-snow"};static const int S[]={0,1,1,1,0},L[]={0,0,1,2,2};
  for(int i=0;i<5;i++){if(c>2&&!strchr(v[2],'0'+i))continue;snprintf(a,400,"%s/%s.raw",o,N[i]);render(S[i],L[i],a);}
  snprintf(a,400,"%s/hgt.json",o);FILE*f=fopen(a,"w");fprintf(f,"{\"x0\":-320,\"dx\":40,\"nx\":64,\"dz\":50,\"nz\":27,\"h\":[");for(int j=0;j<27;j++)for(int i=0;i<64;i++){float s=0;int n=0;for(int q=-2;q<3;q++)for(int p=-2;p<3;p++){float z=j*50+q*12;if(z<0)z=0;s+=bi(G,-320+i*40+p*10,z);n++;}fprintf(f,"%s%d",i||j?",":"",(int)(s/n+.5f));}fprintf(f,"]}");fclose(f);return 0;}
