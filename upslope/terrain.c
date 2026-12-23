/* Renders the Blue Ridge block landscape used by cwg-explain-upslope-flow.html. Created by Ricky Matthews for the Carolina Weather Group
   gcc -O3 -march=native -ffast-math -fopenmp terrain.c -o terrain -lm ; ./terrain OUTDIR */
#include <stdio.h>
#include <stdlib.h>
#include <math.h>
#include <string.h>
#define SC 1.4f
#define W 2688
#define H 1302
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
#define HC 400.f
static float crestX(float z){return 610+.46f*z+90*(fbm(z/620+3,1.7,3)-.5f);}
static float base(float x,float z){
  float d=x-crestX(z), q=(z*.9f-x*.30f)/250;
  float sp=rdg(q+7,x/900+2,2)-.5f, n=fbm(x/210+4,z/210+8,5)-.5f;
  float top=420+110*(fbm(z/300+11,4.4,3)-.5f)+60*rdg(z/260+1.3f,9.1,2)-30;
  float slope=sm(-40,90,d)*(1-sm(470,680,d));
  float dd=d-210*sp*slope;
  float east=top*(1-sm(-60,560,dd)*.62f-sm(60,420,dd)*.38f);
  float hills=16+40*fbm(x/300,z/300+5,4)*sm(150,700,d)+95*powf(cl(fbm(x/330+20,z/420+3,4)*1.9f-.98f,0,1),1.1f)*sm(560,900,d)*(1-sm(1250,2100,d));
  float h=d>0?mx(east,east+hills,sm(100,520,d)):0;
  if(d<=0){float w=205+130*rdg(x/300+3,z/420+1,4)+25*n;h=mx(top,w,sm(0,330,-d));}
  h+=n*(d>0?80*slope+10:60*sm(0,120,-d)+20);
  h+=(rdg(x/95+1,z/95+6,3)-.4f)*(26*slope+(d<=0?18:0));
  return h<4?4:h;
}
/* near grid with creek, town, road and trees; far terrain is evaluated on a coarse grid */
#define NX 2900
#define NZ 1500
#define X0 -400
static float *G,*GT,*HD,*FL,*SL,*SW,*KIND,*TID; /* ground, with trees, height above creek, along creek, slide coordinate, slide weight, surface kind, tree id */
#define NP 600
static float PX[NP],PZ[NP],PH[NP],PS[NP];
static void curve(const float(*c)[2],int n,float*ox,float*oz,int m){for(int i=0;i<m;i++){float u=(float)i/(m-1)*(n-1);int k=u;if(k>n-2)k=n-2;float t=u-k;const float*p0=c[k?k-1:0],*p1=c[k],*p2=c[k+1],*p3=c[k+2<n?k+2:n-1];
  for(int a=0;a<2;a++){float v=.5f*(2*p1[a]+(p2[a]-p0[a])*t+(2*p0[a]-5*p1[a]+4*p2[a]-p3[a])*t*t+(3*p1[a]-p0[a]-3*p2[a]+p3[a])*t*t*t);if(a)oz[i]=v;else ox[i]=v;}}}
static const float CR[][2]={{905,470},{985,425},{1070,380},{1160,350},{1255,300},{1345,250},{1430,215},{1510,150},{1560,70},{1575,0},{1580,-60}};
static const float SP[][2]={{770,150},{830,140},{900,150},{980,140},{1060,150},{1130,140},{1190,130}};
static const float RD[][2]={{2500,420},{2150,330},{1900,300},{1740,285},{1620,300},{1570,390},{1610,560},{1760,820},{1900,1000}};
typedef struct{float x,z,w,d,h,rot;V roof;}House;
static House HO[]={{1452,152,46,30,24,.1,{.55,.20,.15}},{1372,176,42,28,22,-.15,{.32,.35,.42}},{1640,120,50,32,25,.05,{.42,.28,.20}},{1720,190,46,30,24,-.1,{.30,.34,.40}},{1650,215,42,28,22,.2,{.55,.22,.16}},{1530,262,40,27,22,0,{.35,.37,.43}},{1810,130,50,32,26,.12,{.50,.24,.17}},{1450,262,38,26,21,.1,{.42,.30,.22}},{1790,250,42,28,22,-.05,{.34,.36,.42}},{1610,350,40,26,22,.1,{.52,.22,.16}},{1700,370,40,26,22,-.12,{.36,.38,.44}},{1500,390,38,26,21,.1,{.5,.24,.18}}};
#define NHO (int)(sizeof(HO)/sizeof(HO[0]))
static float dist_curve(float x,float z,const float*px,const float*pz,int n,int*bi){float b=1e12;int k=0;for(int i=0;i<n;i++){float a=px[i]-x,c=pz[i]-z,d=a*a+c*c;if(d<b){b=d;k=i;}}*bi=k;return sqrtf(b);}
static float RX[NP],RZ[NP],SX[NP],SZ[NP];
static int slideOn;static float HG0[64];
static void grid(void){
  size_t n=(size_t)NX*NZ;if(!G){G=malloc(n*4);GT=malloc(n*4);HD=malloc(n*4);FL=malloc(n*4);SL=malloc(n*4);SW=malloc(n*4);KIND=malloc(n*4);TID=malloc(n*4);}
  int nc=sizeof(CR)/8,ns=sizeof(SP)/8,nr=sizeof(RD)/8;curve(CR,nc,PX,PZ,NP);curve(SP,ns,SX,SZ,NP);curve(RD,nr,RX,RZ,NP);
  float m=1e9,acc=0;for(int i=0;i<NP;i++){float b=base(PX[i],PZ[i]>0?PZ[i]:0);if(b<m)m=b;PH[i]=m-12;if(i)acc+=hypotf(PX[i]-PX[i-1],PZ[i]-PZ[i-1]);PS[i]=acc;}
  for(int k=0;k<40;k++)for(int i=1;i<NP-1;i++)PH[i]=(PH[i-1]+PH[i]+PH[i+1])/3;
  for(int i=0;i<NP;i++)if(PH[i]<3)PH[i]=3;
  #pragma omp parallel for schedule(dynamic,16)
  for(int j=0;j<NZ;j++)for(int i=0;i<NX;i++){size_t p=(size_t)j*NX+i;float x=i+X0,z=j,h=base(x,z);float kind=0;HD[p]=999;FL[p]=0;SL[p]=-1;SW[p]=0;TID[p]=0;
    float forest=1;float d0=x-crestX(z);
    if(d0>470){float f=fbm(x/120+3,z/85+1,3);forest=sm(.44,.50,f);}
    if(x>780&&x<1900&&z<760){int k;float d=dist_curve(x,z,PX,PZ,NP,&k),s=(float)k/NP,c=mx(8,19,s),w=mx(34,130,sm(.1,.8,s));
      float hand=d<c?9*(d/c)*(d/c):9+(d-c)*mx(.5,.10,sm(.2,.7,s));float t=PH[k]+hand;h=mx(t,h,sm(w*.55f,w*1.9f,d));{float wm=mx(16,420,sm(.42,.80,s));HD[p]=(h>PH[k]?h-PH[k]:0)+mx(1.7f,.3f,sm(.55,.85,s))*(d>wm?d-wm:0);}FL[p]=PS[k];if(d>330)HD[p]=999;
      if(d<c*1.25f){kind=3;forest=0;}else if(d<c*2.1f||(s>.55f&&d<w*1.25f))forest=0;}
    {int k;float d=dist_curve(x,z,RX,RZ,NP,&k);if(d<30){float b=RX[k]>1230&&d<30?h:h;(void)b;}if(d<9){kind=4+(d<1.1f?.5f:0);}if(d<17)forest=0;}
    {int k;float d=dist_curve(x,z,SX,SZ,NP,&k),s=(float)k/NP,w=(20+46*sm(0,.8,s)+14*sm(.8,1,s))*(1+.35f*(fbm(x/22,z/22,3)-.5f)*2);
      if(d<w){SL[p]=s;SW[p]=1-sm(w*.8f,w,d);if(slideOn){forest=0;h-=7*(1-d/w)*(1-sm(.6,.85,s));h+=sm(.7,.95,s)*(12*fbm(x/9,z/9,3)+3)*(1-d/w);kind=5;}}}
    float ht=h;
    for(int q=0;q<NHO;q++){House*o=&HO[q];float a=x-o->x,b=z-o->z,c=cosf(o->rot),s=sinf(o->rot),u=a*c+b*s,v=-a*s+b*c;if(fabsf(u)<o->w*.9f&&fabsf(v)<o->d*1.1f)forest=0;
      if(fabsf(u)<o->w/2+2&&fabsf(v)<o->d/2+2){static float gb[32];float g=base(o->x,o->z);(void)gb;int k;float dd=dist_curve(o->x,o->z,PX,PZ,NP,&k),ss=(float)k/NP,ww=mx(34,130,sm(.1,.8,ss)),cc=mx(8,19,ss);g=mx(PH[k]+9+(dd-cc)*mx(.5,.10,sm(.2,.7,ss)),g,sm(ww*.55f,ww*1.9f,dd));
        HG0[q]=g;int in=fabsf(u)<o->w/2&&fabsf(v)<o->d/2;ht=g+o->h+(1-fabsf(v)/(o->d/2+2))*o->d*.55f-(in?0:0);kind=10+q;TID[p]=v;}}
    if(forest>.02f&&kind<3){ /* canopy: one rounded crown per jittered cell */
      float best=0,id=0;float cs=7.f;int ci=floorf(x/cs),cj=floorf(z/cs);for(int b=-1;b<2;b++)for(int a=-1;a<2;a++){float ox=(ci+a+.15f+.7f*hs(ci+a,cj+b))*cs,oz=(cj+b+.15f+.7f*hs(ci+a+91,cj+b))*cs,r=cs*(.62f+.3f*hs(ci+a,cj+b+57)),e=hypotf(x-ox,z-oz)/r;if(hs(ci+a+7,cj+b+3)>forest*1.02f)continue;if(e<1){float t=(6+6*hs(ci+a+31,cj+b+77))*sqrtf(1-e*e);if(t>best){best=t;id=hs(ci+a+11,cj+b+5)+.001f;}}}
      if(best>0){ht=h+best;TID[p]=id;kind=1;}else if(d0<470)kind=1.5f;}
    G[p]=h;GT[p]=ht;KIND[p]=kind;}
}
static float bi(const float*g,float x,float z){x-=X0;if(x<0)x=0;if(z<0)z=0;if(x>NX-2)x=NX-2;if(z>NZ-2)z=NZ-2;int i=x,j=z;float u=x-i,v=z-j;const float*p=g+(size_t)j*NX+i;return mx(mx(p[0],p[1],u),mx(p[NX],p[NX+1],u),v);}
static int nearg(float x,float z){return x>X0+3&&x<X0+NX-4&&z<NZ-4;}
static float hgt(float x,float z){return nearg(x,z)?bi(GT,x,z):base(x,z)+7;}
static const float SUN[3]={.52f,.62f,-.58f};
static float shadow(float x,float h,float z){float s=1;for(int i=1;i<46;i++){float t=i<12?i*2.2f:26+(i-12)*13;float y=h+1.5f+SUN[1]*t*1.05f,g=hgt(x+SUN[0]*t,z+SUN[2]*t<0?0:z+SUN[2]*t);if(z+SUN[2]*t<-5)break;float k=1-cl((g-y)/(2+t*.07f)+.5f,0,1);if(k<s)s=k;if(s<=0)break;}return s;}
static V shade(float x,float h,float z,int storm){
  int vert=storm&2;storm&=1;
  int nr=nearg(x,z);float e=nr?1.f:4+z*.004f;
  float nx=hgt(x-e,z)-hgt(x+e,z),nz=hgt(x,z>e?z-e:0)-hgt(x,z+e),ny=2*e;
  float gx=0,gz=0;{float E=14;if(z>E){gx=base(x-E,z)-base(x+E,z);gz=base(x,z-E)-base(x,z+E);}else{gx=base(x-E,z)-base(x+E,z);gz=base(x,z)-base(x,z+2*E);}float L=sqrtf(gx*gx+gz*gz+4*E*E);gx/=L;gz/=L;}
  float l=sqrtf(nx*nx+ny*ny+nz*nz);nx/=l;ny/=l;nz/=l;
  V c;float kind=1,tid=.5f,sw=0;
  if(nr){size_t p=(size_t)((int)(z+.5f))*NX+(int)(x-X0+.5f);kind=KIND[p];tid=TID[p];sw=SW[p];if(kind<10)for(int e=1;e<4;e++)if((int)z+e<NZ&&KIND[p+(size_t)e*NX]>=10){kind=KIND[p+(size_t)e*NX];tid=-99;break;}}
  V olive={.32,.36,.17},deep={.16,.22,.10},gold={.42,.40,.21},grass={.50,.55,.26},tan={.62,.56,.34},soil={.46,.33,.20};
  float big=fbm(x/160+30,z/160+2,3);
  if(kind>=10){int q=kind-10;House*o=&HO[q];float up=h-HG0[q],a=x-o->x,b=z-o->z,u=a*cosf(o->rot)+b*sinf(o->rot);int wall=vert;c=wall?(V){.92,.90,.84}:o->roof;if(wall){float m=fmodf(u+o->w/2,o->w/3);if(up>9&&up<17&&fabsf(m-o->w/6)<2.7f)c=(V){.16,.20,.27};nx*=.3f;nz=-.6f;ny=.5f;}}
  else if(kind>=5){c=mv((V){.50,.31,.17},(V){.33,.20,.11},fbm(x/7,z/7,3));}
  else if(kind>=4){c=kind>4.2f?(V){.85,.70,.20}:(V){.27,.29,.33};}
  else if(kind>=3){c=mv(soil,(V){.55,.50,.42},vn(x/3,z/3));}
  else if(kind>=1.4f){c=mv(deep,soil,.35f);}
  else if(kind>=1){float v=nr?tid:vn(x/9,z/9);c=mv(deep,olive,.25f+.75f*v);c=mv(c,gold,sm(.62,.95,v)*.55f+.2f*sm(.5,.7,big));}
  else{c=mv(grass,tan,sm(.45,.62,big));c=mv(c,olive,.3f*vn(x/14,z/14));}
  if(!nr){float f=x-crestX(z)>470?sm(.40,.54,fbm(x/120+3,z/85+1,3)):1;V o=mv(deep,olive,.55f);o=mv(o,gold,.25f*sm(.4,.7,big));c=mv(mv(grass,tan,sm(.45,.62,big)),o,f);}
  float dl=cl(nx*SUN[0]+ny*SUN[1]+nz*SUN[2],0,1),dg=cl(gx*SUN[0]+.9f*SUN[1]+gz*SUN[2],0,1.2f),sh=nr?shadow(x,h,z):sm(.1,.5,dg);
  float ao=nr&&kind<2?cl(.55f+.045f*(h-bi(G,x,z)),.55f,1):1;
  V sun={1.22,1.12,.92},sky={.40,.50,.64};float ks=1,ka=1;if(storm){sun=(V){.34,.36,.38};sky=(V){.52,.58,.64};}
  float lit=(dl*.65f+dg*.5f)*sh*ks,am=(.45f+.4f*ny+.25f*dg)*ao*ka;
  V o={c.r*(sun.r*lit+sky.r*am),c.g*(sun.g*lit+sky.g*am),c.b*(sun.b*lit+sky.b*am)};
  float dist=z+.25f*fabsf(x-960);float f=1-expf(-powf(cl(dist-200,0,1e9)/(storm?3300:4300),1.05f));
  V hz=storm?(V){.47,.53,.60}:(V){.60,.73,.88};return mv(o,hz,cl(f,0,1));
}
static V face(float x,float y,float top,int storm){ /* cut face: topsoil, red clay, folded rock */
  float d=top-y,w=14*(fbm(x/90,y/60,4)-.5f);V c;float a=9+w*.3f,b=62+w*2.2f+.10f*top;
  V clay=mv((V){.50,.31,.20},(V){.41,.25,.16},fbm(x/26,y/9,4));
  float fold=y*.95f+34*sinf(x/210+.6f)+26*fbm(x/240+3,y/300,3)+w;float bnd=vn(fold/15,3.3)*.65f+vn(fold/5,8.1)*.35f;
  V rock=mv((V){.36,.33,.31},(V){.55,.50,.45},bnd);rock=mv(rock,(V){.28,.26,.26},.4f*fbm(x/12,y/12,3));
  c=d<a?mv((V){.22,.16,.09},(V){.30,.21,.12},vn(x/4,y/4)):d<b?clay:mv(clay,rock,sm(b,b+16,d));
  float g=(storm?.72f:1.f)*(1.02f-.30f*sm(0,420,d));c.r*=g;c.g*=g;c.b*=g;return c;}
static unsigned char u8(float v){v=v<0?0:v;v=v/(1+.16f*v)*1.13f;return (unsigned char)(cl(powf(v,1/1.12f),0,1)*255+.5f);}
static void render(int storm,const char*fn,const char*dn){
  int w=W*SS,h=H*SS;float k=SC*SS;V*im=calloc((size_t)w*h,sizeof(V));float*al=calloc((size_t)w*h,4);float*dat=dn?calloc((size_t)w*h*4,4):0;
  #pragma omp parallel for schedule(dynamic,8)
  for(int i=0;i<w;i++){float sx=(i+.5f)/k-960;int top=h; /* front-to-back column sweep */
    float x=sx+960,hh=hgt(x,0),y=(900-hh-150)*k;int t=(int)ceilf(y);if(t<0)t=0;
    for(int r=t;r<h;r++){im[(size_t)r*w+i]=face(x,900-150-(r+.5f)/k,hh,storm);if(dat)dat[((size_t)r*w+i)*4]=999;al[(size_t)r*w+i]=1;}
    top=t;
    for(float z=.6f;z<60000;z+=z<1450?.55f+z*.0003f:z*.0022f){float s=D/(D+z);x=960+sx/s;hh=hgt(x,z);if(z>1300&&z<NZ)hh=mx(hh,base(x,z)+7,sm(1300,NZ-10,z));
      y=((900-HC)-(hh-HC)*s-150)*k;t=(int)ceilf(y);if(t<0)t=0;if(t>=top)continue;
      if(top-t>2&&nearg(x,z)){size_t p=(size_t)((int)(z+.5f))*NX+(int)(x-X0+.5f);float kd=KIND[p];int e=0;while(kd<10&&e<3&&(int)z+e+1<NZ)kd=KIND[p+(size_t)(++e)*NX];
        if(kd>=10){for(int r=t;r<top;r++){float hr=HC+((900-HC-150)-(r+.5f)/k)/s;V c=shade(x,hr,z,storm|(hr<hh-1.2f?2:0));size_t q=(size_t)r*w+i;im[q]=c;al[q]=1;if(dat){float dd[4]={HD[p]<900?HD[p]+(hr>G[p]?hr-G[p]:0):999,FL[p],-1,0};memcpy(dat+q*4,dd,16);}}top=t;continue;}}
      V c=shade(x,hh,z,storm);
      float dd[4]={999,0,-1,0};if(dat&&nearg(x,z)){size_t p=(size_t)((int)(z+.5f))*NX+(int)(x-X0+.5f);dd[0]=HD[p]<900?HD[p]+(hh>G[p]?hh-G[p]:0):999;dd[1]=FL[p];dd[2]=SL[p];dd[3]=SW[p];}
      for(int r=t;r<top;r++){size_t p=(size_t)r*w+i;im[p]=c;al[p]=1;if(dat)memcpy(dat+p*4,dd,16);}top=t;}
  }
  unsigned char*o=malloc((size_t)W*H*4);float*od=dat?malloc((size_t)W*H*16):0;
  for(int r=0;r<H;r++)for(int i=0;i<W;i++){float a=0,cr=0,cg=0,cb=0;for(int v=0;v<SS;v++)for(int u=0;u<SS;u++){size_t p=(size_t)(r*SS+v)*w+i*SS+u;a+=al[p];cr+=im[p].r*al[p];cg+=im[p].g*al[p];cb+=im[p].b*al[p];}
    float q=a>0?1/a:0;size_t p=((size_t)r*W+i);o[p*4]=u8(cr*q);o[p*4+1]=u8(cg*q);o[p*4+2]=u8(cb*q);o[p*4+3]=a/(SS*SS)*255;if(od)memcpy(od+p*4,dat+((size_t)(r*SS)*w+i*SS)*4,16);}
  FILE*f=fopen(fn,"wb");fwrite(o,4,(size_t)W*H,f);fclose(f);if(od){f=fopen(dn,"wb");fwrite(od,16,(size_t)W*H,f);fclose(f);free(od);}free(o);free(im);free(al);free(dat);
}
int main(int c,char**v){char a[400],b[400];const char*o=v[1];
  slideOn=0;grid();snprintf(a,400,"%s/sun.raw",o);render(0,a,0);snprintf(a,400,"%s/storm.raw",o);snprintf(b,400,"%s/data.raw",o);render(1,a,b);
  /* smooth ground heights for the wind and rain, every 40 units */
  snprintf(a,400,"%s/hgt.json",o);FILE*f=fopen(a,"w");fprintf(f,"{\"x0\":-320,\"dx\":40,\"nx\":64,\"dz\":50,\"nz\":27,\"h\":[");for(int j=0;j<27;j++)for(int i=0;i<64;i++){float s=0;int n=0;for(int q=-2;q<3;q++)for(int p=-2;p<3;p++){float z=j*50+q*12;if(z<0)z=0;s+=bi(G,-320+i*40+p*10,z);n++;}fprintf(f,"%s%d",i||j?",":"",(int)(s/n+.5f));}fprintf(f,"],\"fx\":1200,\"front\":[");for(int i=0;i<181;i++)fprintf(f,"%s%.1f",i?",":"",bi(G,1200+i*4,0));int q=0;while(PZ[q]>0)q++;fprintf(f,"],\"creek0\":%.1f}",PH[q]);fclose(f);
  slideOn=1;grid();snprintf(a,400,"%s/slide.raw",o);render(1,a,0);return 0;}
