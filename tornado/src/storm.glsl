#version 300 es
precision highp float;precision highp sampler3D;
// x right, y up, z away from the camera. Cloud base is y=1, ground is y=0. Counter-clockwise from above = near side moves right.
uniform vec2 res;uniform float T,wide,wall,slot,tip,fun,dust,flash;uniform vec3 ro,cr,cu,cf;uniform vec2 lens;uniform sampler3D tx;
out vec4 o;
const vec3 L=vec3(-.70,.52,-.49),FL=vec3(-.62,-.22,-.75);
vec2 rot(vec2 v,float a){float c=cos(a),s=sin(a);return vec2(c*v.x-s*v.y,s*v.x+c*v.y);}
float ss(float a,float b,float x){return smoothstep(a,b,x);}
float smx(float a,float b,float k){float h=clamp(.5+.5*(a-b)/k,0.,1.);return mix(b,a,h)+k*h*(1.-h);}
float h1(float n){return fract(sin(n*127.1)*43758.5453);}
float n1(float x){float i=floor(x),f=x-i;f=f*f*(3.-2.*f);return mix(h1(i),h1(i+1.),f);}
float slotM(vec3 p){float r=length(p.xz),a=mod(atan(p.z,p.x)-2.2,6.28318);return slot*ss(0.,.6,a)*(1.-ss(3.1*slot-.3,3.1*slot+.5,a))*exp(-pow((r-1.08)/.35,2.));}
vec2 axis(float y){float k=1.-clamp(y/.7,0.,1.);return vec2(.07*k*sin(1.6*k+T*.23)+.10*k*k,.03*sin(T*.31)*k)+.010*k*vec2(sin(y*11.-T*2.1),cos(y*9.-T*1.7));}
float storm(vec3 p){
  float d=1.72+.26*sin(p.y*1.75+.4)-length(p.xz-vec2(.14*(p.y-1.),0.));
  d=smx(d,min(2.55-length((p.xz-vec2(.75,-.85))*vec2(.58,1.))-.75*abs(p.y-1.2),2.15-p.y-.13*length(p.xz)),.35);
  d=smx(d,1.15-length((p-vec3(-2.75,1.75,.5))*vec3(1.,.72,1.)),.3);
  d=smx(d,.85-length((p-vec3(-3.95,1.35,.7))*vec3(1.,.9,1.)),.3);
  float ar=length((p.xz-vec2(3.0,.5))*vec2(.62,.9));
  d=smx(d,min(3.9-ar,.46*(1.-.12*ar)-abs(p.y-4.72-.05*ar)),.5);
  return smx(d,.95-length((p-vec3(.35,4.95,0.))*vec3(.9,1.1,.9)),.4);
}
// signed: above 0 is inside cloud. m = funnel share
float map(vec3 p,out float m){
  m=0.;float r=length(p.xz),sp=1.-ss(1.7,2.5,r);
  vec3 q=vec3(rot(p.xz,-T*.17),p.y).xzy;
  vec3 a=texture(tx,q*vec3(.21,.26,.21)+vec3(.1,.0,.3)).rgb,e=texture(tx,q*vec3(.71,.85,.71)).rgb;
  float n=a.r*.62+a.g*.38,k=e.r*.4+e.g*.6;
  if(sp<1.){vec3 w=p+vec3(T*.012,0.,0.);vec3 a2=texture(tx,w*vec3(.21,.26,.21)).rgb,e2=texture(tx,w*vec3(.71,.85,.71)).rgb;n=mix(a2.r*.62+a2.g*.38,n,sp);k=mix(e2.r*.4+e2.g*.6,k,sp);}
  float nn=(n-.5)*1.5+(k-.5)*mix(.46,.36,wide);
  float up=ss(1.0,1.9,p.y),stri=sin(2.*atan(p.z,p.x)-p.y*4.6-T*.34)*.10*up*(1.-ss(3.8,4.6,p.y))*sp;
  float d=storm(p)+nn*mix(.34,1.0,up)+stri;
  float s=slotM(p);
  d=min(d,p.y-1.0-(n-.5)*.34-(k-.5)*.13-s*.80);
  // wall cloud and its tail toward the rain
  if(wall>.01&&p.y<2.1){
    float bt=mix(1.05,.47,wall)+.10*fun+.05*sin(atan(p.z,p.x)*2.-T*.34)+.06*(p.x+.1),
      w=min(.66*mix(.8,1.,wall)-.10*fun-.24*clamp((1.-p.y)/.52,0.,1.)-r,p.y-bt);
    w+=(n-.5)*.30+(k-.5)*.19;
    vec3 A=vec3(.38,.68,.0),B=vec3(1.45,.90,.30);float h=clamp(dot(p-A,B-A)/dot(B-A,B-A),0.,1.);
    float tl=mix(.17,.05,h)*wall-length((p-A-(B-A)*h)*vec3(1.,1.25,1.))+(k-.5)*.15+(n-.5)*.08;
    d=smx(d,smx(w,tl,.06),.10);
  }
  if(fun>.01&&p.y<1.&&p.y>tip-.04){
    float u=clamp((p.y-tip)/(.74-tip),0.,1.);vec2 v=p.xz-axis(p.y);
    float rf=mix(.014+.034*fun*fun,.17+.13*fun,pow(u,1.35))*ss(-.03,.10,p.y-tip+.02*step(tip,.01));
    vec2 z=rot(v,-T*1.9-p.y*7.);float g=texture(tx,vec3(z.x*2.2,p.y*.8-T*.10,z.y*2.2)).g-.5;
    float f=(rf-length(v))+g*rf*.75;
    if(f>d-.02)m=1.-ss(.46,.66,p.y);
    d=smx(d,f,.035);
  }
  return d;
}
float dustD(vec3 p){
  if(dust<.01||p.y>.5)return 0.;vec2 v=p.xz-axis(p.y);float r=length(v),h=p.y/(.08+.17*dust);
  vec2 z=rot(v,-T*2.3+r*5.);float n=texture(tx,vec3(z.x*1.5,p.y*1.6-T*.25,z.y*1.5)).g*.65+texture(tx,vec3(z.x*4.,p.y*4.-T*.4,z.y*4.)).g*.35;
  float R=(.10+.17*dust)*(1.+.55*sqrt(max(h,0.)));
  return dust*(1.-ss(.35,1.15,h+(.5-n)*.9))*(1.-ss(.45,1.05,r/R+(.5-n)*.9))*ss(.25,.6,n);
}
vec3 skyC(vec3 d){float y=max(d.y,0.);vec3 a=vec3(.86,.83,.72),b=vec3(.50,.66,.80),c=vec3(.16,.35,.62);
  vec3 s=mix(a,b,ss(0.,.20,y));s=mix(s,c,ss(.12,.62,y));return mix(s,vec3(.82,.85,.78)*mix(1.,.5,ss(.0,.5,y)),(1.-wide)*.75);}
vec3 ground(vec3 p,float t){
  vec2 g=rot(p.xz,.32)*vec2(.9,1.25);vec2 c=floor(g),f=fract(g);float h=h1(c.x*7.3+c.y*31.7);
  vec3 a=mix(vec3(.23,.31,.12),vec3(.40,.42,.17),h);a=mix(a,vec3(.36,.29,.18),step(.78,h));
  float far=exp(-t*.28);a*=1.+.16*far*sin(g.x*80.*(h>.5?1.:.6));
  a*=.80+.42*texture(tx,vec3(p.xz*.8,.3)).r+.25*far*(texture(tx,vec3(p.xz*5.,.7)).g-.5);
  float e=min(min(f.x,1.-f.x),min(f.y,1.-f.y));a*=mix(.62,1.,ss(.0,.03+.01*t,e));
  float sh=1.-ss(2.6,6.,length(p.xz-vec2(.9,.4)));a*=mix(1.25,mix(.66,.55,wide),sh);
  float dd=length(p.xz-axis(0.));a*=1.-.55*dust*(1.-ss(.05,.42,dd));return a;
}
void main(){
  vec2 uv=(gl_FragCoord.xy/res*2.-1.)*lens;vec3 rd=normalize(cf+cr*uv.x+cu*uv.y);
  vec3 bg=skyC(rd);float tB=60.;vec3 hz=mix(vec3(.60,.66,.64),vec3(.72,.76,.76),wide);
  // high thin cloud behind the storm
  if(rd.y>.01){vec2 q=rd.xz/(rd.y+.12);float n=texture(tx,vec3(q*.16,.2)).r*.6+texture(tx,vec3(q*.5,.6)).r*.4;bg=mix(bg,vec3(.93,.92,.88)*mix(.8,1.,wide),.55*ss(.48,.75,n));}
  if(rd.y<0.){float t=-ro.y/rd.y;if(t<60.){tB=t;bg=mix(hz,ground(ro+rd*t,t),exp(-t*.045));}else bg=hz;}
  // tree lines
  for(int i=0;i<3;i++){float z=i==0?11.:i==1?5.6:2.7,t=(z-ro.z)/rd.z;vec3 p=ro+rd*t;float s=float(i)*37.,x=p.x*(i==0?2.2:i==1?4.5:9.)+s;
    float h=(i==0?.16:i==1?.10:.055)*(.35+.9*n1(x*.35)*ss(.25,.6,n1(x*.11+s)))*(.72+.4*n1(x*2.1)+.22*n1(x*7.));
    if(p.y<h&&p.y>-.01&&t<=tB+1.5){float q=texture(tx,vec3(p.xy*7.,s*.1)).g;vec3 c=mix(vec3(.06,.10,.06),vec3(.17,.24,.12),q*ss(0.,h,p.y)+.1);bg=mix(hz*.85,c,exp(-t*.055));tB=min(tB,t);}}
  // rain core, right and behind
  for(int i=0;i<2;i++){float z=1.9-float(i)*.8,t=(z-ro.z)/rd.z;vec3 p=ro+rd*t;if(p.y>-.02&&p.y<1.35){float x=p.x+.22*(p.y-1.);
    float k=texture(tx,vec3(x*1.3,p.y*.10+T*.16,float(i)*.4)).r*.6+texture(tx,vec3(x*4.6,p.y*.22+T*.34,.3)).r*.4;
    float a=ss(1.25+.35*float(i),2.6,x+.8*(k-.5))*(1.-ss(4.4,5.6,x))*ss(-.02,.06,p.y);a*=.50+.62*k;bg=mix(bg,mix(vec3(.42,.47,.51),vec3(.27,.32,.37),ss(1.5,3.,x)),min(.86,a));}}
  // march
  float tr=1.,t=.0;vec3 col=vec3(0.);
  float j=fract(sin(dot(gl_FragCoord.xy,vec2(12.9898,78.233)))*43758.5453);
  if(rd.y>0.)t=max(0.,(min(.5,tip+.4)*0.-ro.y)/rd.y);
  float D=length(ro),sg=mix(20.,6.5,wide),st0=mix(.040,.105,wide);t=max(t,wide>.5?D-7.:max(0.,D-4.2));t+=st0*j;
  for(int i=0;i<120;i++){
    if(t>tB||t>26.)break;vec3 p=ro+rd*t;if(p.y>6.4&&rd.y>0.)break;
    j=fract(j+.61803);float m;float d=map(p,m),w=length(p.xz);float near=w<.45&&p.y<.85?1.:0.,st=mix(st0*(1.+.05*t),.016+.02*wide,near);
    float du=near>.5||(w<.7&&p.y<.5)?dustD(p):0.;
    if(du>.01){st=min(st,.028);float a=1.-exp(-du*10.*st);float q=dustD(p+vec3(-.05,.03,-.05));vec3 c=mix(vec3(.43,.35,.26),vec3(.21,.165,.12),clamp(q*1.1,0.,1.));col+=tr*a*c;tr*=1.-a;}
    if(d>0.){
      float a=1.-exp(-min(d*11.,1.)*mix(sg,75.,m)*st);
      if(a>.004){
        float mm,hi=ss(1.05,2.0,p.y);vec3 c;
        float f=map(p+FL*mix(.10+.13*wide,.035,m),mm);f=exp(-max(f,0.)*mix(mix(17.,8.,wide),44.,m));
        vec3 lo=mix(vec3(.135,.160,.190),vec3(.50,.545,.565),f)*(.72+.42*ss(1.15,.45,p.y));
        lo=mix(lo,mix(vec3(.12,.125,.135),vec3(.55,.56,.55),f),m*.85);
        lo=mix(lo,vec3(.84,.86,.82)*(.80+.25*f),min(1.,slotM(p)*1.05));
        c=lo;
        if(hi>.01){float s=map(p+L*.20,mm),s2=map(p+L*.62,mm);s=exp(-max(s,0.)*5.-max(s2,0.)*1.7);
          vec3 up=mix(vec3(.33,.40,.52),vec3(.56,.64,.75),ss(1.5,5.,p.y))*(.62+.38*f)+vec3(1.,.90,.74)*.62*s;c=mix(lo,up,hi);}
        c+=flash*vec3(.55,.6,.75)*exp(-length(p-vec3(1.3,2.,.4))*.9);
        c=mix(c,hz,1.-exp(-t*.012));col+=tr*a*c;tr*=1.-a;
      }
      t+=st*(.55+.9*j);
    }else t+=max(st,-d*.70)*(.62+.42*j);
    if(tr<.015)break;
  }
  col+=max(tr-.015,0.)/.985*bg;
  col=pow(max(col,0.),vec3(1.08))*1.08;col=mix(vec3(dot(col,vec3(.3,.59,.11))),col,1.10);
  o=vec4(col,1.);
}
