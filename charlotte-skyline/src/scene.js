// The view: sky and clouds, the city, rain/snow, lightning, haze from the forecast visibility.
function Scene(canvas) {
  const gl = canvas.getContext('webgl2', { antialias: false, alpha: false, preserveDrawingBuffer: true, powerPreference: 'high-performance' }); if (!gl) throw Error('WebGL2');
  const hdr = !!(gl.getExtension('EXT_color_buffer_float') || gl.getExtension('EXT_color_buffer_half_float')); gl.getExtension('OES_texture_float_linear');
  const cl = (x, a = 0, b = 1) => Math.max(a, Math.min(b, x)), mix = (a, b, t) => a + (b - a) * t, ss = (a, b, x) => { x = cl((x - a) / (b - a)); return x * x * (3 - 2 * x) }, mv = (a, b, t) => a.map((v, i) => mix(v, b[i], t));
  const HEAD = `#version 300 es
precision highp float;precision highp sampler3D;precision highp sampler2DShadow;
float h1(vec2 p){vec3 q=fract(vec3(p.xyx)*.1031);q+=dot(q,q.yzx+33.33);return fract((q.x+q.y)*q.z);}
float vn(vec2 p){vec2 i=floor(p),f=fract(p);f=f*f*(3.-2.*f);return mix(mix(h1(i),h1(i+vec2(1,0)),f.x),mix(h1(i+vec2(0,1)),h1(i+vec2(1,1)),f.x),f.y);}
uniform vec3 cam;uniform float T;`;
  const FSQ = `#version 300 es
out vec2 q;void main(){vec2 p=vec2(gl_VertexID==1?3.:-1.,gl_VertexID==2?3.:-1.);q=p*.5+.5;gl_Position=vec4(p,0,1);}`;
  function prog(v, f) { const P = gl.createProgram(); for (const [t, s] of [[gl.VERTEX_SHADER, v], [gl.FRAGMENT_SHADER, f]]) { const o = gl.createShader(t); gl.shaderSource(o, s); gl.compileShader(o); if (!gl.getShaderParameter(o, gl.COMPILE_STATUS) && !gl.isContextLost()) throw Error(gl.getShaderInfoLog(o)); gl.attachShader(P, o) }
    gl.linkProgram(P); if (!gl.getProgramParameter(P, gl.LINK_STATUS) && !gl.isContextLost()) throw Error(gl.getProgramInfoLog(P)); const U = {}, n = gl.getProgramParameter(P, gl.ACTIVE_UNIFORMS); for (let i = 0; i < n; i++) { const a = gl.getActiveUniform(P, i); U[a.name.replace('[0]', '')] = [gl.getUniformLocation(P, a.name), a.type] } return { P, U } }
  function set(p, vals) { gl.useProgram(p.P); for (const k in vals) { const u = p.U[k]; if (!u) continue; const v = vals[k], [l, t] = u; if (t === gl.FLOAT) gl.uniform1f(l, v); else if (t === gl.FLOAT_VEC2) gl.uniform2fv(l, v); else if (t === gl.FLOAT_VEC3) gl.uniform3fv(l, v); else if (t === gl.FLOAT_VEC4) gl.uniform4fv(l, v); else if (t === gl.FLOAT_MAT4) gl.uniformMatrix4fv(l, false, v); else if (t === gl.FLOAT_MAT3) gl.uniformMatrix3fv(l, false, v); else gl.uniform1i(l, v) } }

  // ---------- sky + volumetric clouds ----------
  const HAZE = `
uniform float kExt,fogTop;uniform vec3 uFog,uHor,uZen,uGlow,sunD;uniform float uNight;
vec3 clearSky(vec3 rd){float h=max(rd.y,0.),m=max(dot(rd,sunD),0.);vec3 c=mix(uHor,uZen,1.-exp(-h*6.5));float hz=max(dot(normalize(rd.xz),normalize(sunD.xz+1e-5)),0.);
 c+=vec3(.060,.040,.024)*uNight*exp(-h*7.);return c+uGlow*(pow(m,5.)*.30+pow(m,40.)*.55+hz*hz*exp(-h*7.)*.55);}`;
  const SKY = prog(FSQ, HEAD + HAZE + `
in vec2 q;out vec4 o;uniform mat3 view;uniform vec2 lens;uniform sampler3D N3;
uniform vec3 sunC,ambLo,ambHi,cityC,wind,flP,litD;uniform float cov,base,thick,dens,strat,fl;
float hf;
float den(vec3 p,bool fine){hf=(p.y-base)/thick;if(hf<0.||hf>1.)return 0.;vec3 w=p+wind+vec3(0,0,hf*300.);
 vec2 a=texture(N3,w*vec3(1./9000.,1./7000.,1./9000.)).rg;float n=mix(a.r,.5+.5*a.g,strat*.6);
 float top=mix(smoothstep(1.,.35,hf+(1.-n)*.35),1.,strat*.7),bot=smoothstep(0.,.10+.12*strat,hf);
 float d=n*.86+.14*texture(N3,w/2300.).r-(1.-cov);d=smoothstep(0.,.20,d)*top*bot;
 if(fine&&d>0.&&d<1.){vec2 e=texture(N3,w/1150.+vec3(0,T*.0012,0)).rg;d=max(0.,d-(1.-e.g)*.42*(1.-d*.6));}
 return d*(.35+.65*hf*(1.-strat)+.3*strat);}
void main(){vec2 s=q*2.-1.;vec3 rd=normalize(view*vec3(s*lens,1.));vec3 r=rd;if(r.y<.0008){r.y=.0008;r=normalize(r);}
 vec3 bg=clearSky(r);vec3 col=vec3(0);float Tr=1.;
 float t0=(base-cam.y)/r.y,t1=(base+thick-cam.y)/r.y;
 if(cov>.01&&t0<60000.){float L=min(t1-t0,7200.),dt=L/float(STEPS);
  float j=fract(52.9829189*fract(dot(gl_FragCoord.xy,vec2(.06711056,.00583715))));float mu=dot(r,litD),ph=mix(.75,1.6,pow(max(mu,0.),6.))+.25;
  for(int i=0;i<STEPS;i++){float t=t0+dt*(float(i)+j);vec3 p=cam+r*t;float d=den(p,true);
   if(d>.004){float h=hf,ld=0.,st=thick*.10;vec3 lp=p;for(int k=0;k<4;k++){lp+=litD*st;ld+=den(lp,false)*st;st*=1.7;}
    float lt=exp(-ld*dens*.55)*.75+exp(-ld*dens*.12)*.25;
    float un=texture(N3,(p+wind)/vec3(3800.,3800.,3800.)).g;
    vec3 c=sunC*lt*ph*(1.-exp(-d*dens*260.)*.45)+mix(ambLo*(.72+.5*un),ambHi,smoothstep(0.,.9,h)*(1.-strat*.85));
    c+=cityC*exp(-length((p-vec3(-50,base,0)).xz)/3200.)*(1.-h);
    float fd=length((p-flP)*vec3(1,1.6,1));c+=vec3(.72,.78,1.)*fl*(5.*exp(-fd/1100.)+.35*exp(-fd/5000.));
    float a=1.-exp(-d*dens*dt);col+=Tr*a*c;Tr*=1.-a;if(Tr<.012){Tr=0.;break;}}}
  float far=exp(-t0/mix(26000.,15000.,strat));vec3 deck=mix(ambLo*1.02,uHor,.35*(1.-strat));
  col=mix(deck*(1.-Tr),col,far);}   // distant cloud melts into the horizon
 col+=bg*Tr;
 float n=.75+.5*vn(vec2(atan(r.x,-r.z)*7.+T*.02,r.y*16.-T*.012));
 float tau=kExt*min(fogTop/max(r.y,.002),42000.)*mix(1.,n,.6);float H=exp(-tau);
 vec3 f=uFog+vec3(.7,.76,1.)*fl*.10;col=mix(f,col,H);o=vec4(col,Tr*H);}`.replace(/STEPS/g, '26'));

  // ---------- city ----------
  const SHv = `#version 300 es
precision highp float;layout(location=0)in vec3 p;layout(location=5)in vec4 it;uniform mat4 LM;uniform float tree;
void main(){vec3 w=p;if(tree>.5){w=vec3(it.x,it.z*.56,it.y)+p*vec3(it.z*.42,it.z*.46,it.z*.42);}gl_Position=LM*vec4(w,1);}`;
  const SHA = prog(SHv, `#version 300 es
precision mediump float;void main(){}`);
  const CITY = prog(`#version 300 es
precision highp float;layout(location=0)in vec3 p;layout(location=1)in vec3 n;layout(location=2)in vec2 uv;layout(location=3)in vec3 c;layout(location=4)in vec2 ms;layout(location=5)in vec4 it;
uniform mat4 VP,LM;uniform float tree,T,gustK;uniform vec3 leafA,leafB;out vec3 w,N,C;out vec2 u;flat out vec2 m;out vec4 ls;
void main(){w=p;N=n;C=c;u=uv;m=ms;
 if(tree>.5){float r=it.w*6.28,k=it.w;vec3 d=p*(1.+.20*sin(p.x*5.+r*3.)*cos(p.z*4.+r)+.10*sin(p.y*7.+r))*(fract(k*7.3)<.36?vec3(.72,1.12,.72)*(1.-.28*p.y):vec3(1));w=vec3(it.x,it.z*.56,it.y)+d*vec3(it.z*.42,it.z*.46,it.z*.42);
  w.x+=sin(T*1.7+it.x*.05+r)*gustK*it.z*.02*(p.y+1.);N=normalize(p+vec3(0,.25,0));C=fract(k*7.3)<.36?vec3(.024,.044,.022):mix(leafA,leafB,fract(k*13.7));C*=.75+.5*fract(k*31.);m=vec2(8.,k);u=vec2(p.y,0);}
 ls=LM*vec4(w+N*2.,1);gl_Position=VP*vec4(w,1);}`, HEAD + HAZE + `
in vec3 w,N,C;in vec2 u;flat in vec2 m;in vec4 ls;out vec4 o;uniform sampler2DShadow SM;uniform sampler3D N3;
uniform vec3 sunL,ambU,ambG,flP;uniform float night,lit,wet,snow,ice,fl,ceilH,direct,traffic,leafless;
float win(vec2 c,float s){return h1(c+s*17.31);}
void main(){vec3 n=normalize(N),v=w-cam;float D=length(v);v/=D;int k=int(m.x+.5);float s=m.y;vec3 al=C,em=vec3(0);float refl=0.,ro=.15;
 float up=smoothstep(.45,.8,n.y);
 if(k==1||k==2||k==4){ // window grids fade to an average when they get smaller than a pixel
  vec2 sz=k==1?vec2(3.,3.9):k==2?vec2(3.6,3.6):vec2(2.6,3.9),g=u/sz,c=floor(g),f=fract(g),fw=fwidth(g);float fad=1.-smoothstep(.35,.95,max(fw.x,fw.y));
  vec2 lo=k==1?vec2(.05,.16):k==2?vec2(.24,.26):vec2(.26,.08),hi=k==1?vec2(.95,.98):k==2?vec2(.78,.80):vec2(.80,.92);
  vec2 a=smoothstep(lo-fw,lo+fw,f)*(1.-smoothstep(hi-fw,hi+fw,f));float in_=a.x*a.y,av=(hi.x-lo.x)*(hi.y-lo.y);in_=mix(av,in_,fad);
  vec3 glz=k==1?al*vec3(.42,.52,.60):vec3(.045,.062,.078);al=mix(k==1?al*.95:al,glz,in_);refl=in_*(k==1?.85:.5);ro=.05;
  float fl2=h1(vec2(c.y,s))*.5+.5,on=step(1.-lit*fl2*1.25,win(c,s)),warm=win(c.yx+9.,s);vec3 lc=mix(vec3(1.,.63,.28),vec3(.86,.93,1.),step(.62,warm))*(.45+.8*win(c+3.,s));
  em=mix(vec3(1.,.74,.44)*lit*.5*av,lc*on*in_,fad)*night*.62;
 }else if(k==3){em=mix(vec3(.55,.74,1.),vec3(1.),.35)*night*(.95+.2*sin(s));refl=.35;}
 else if(k==7){al=vec3(.12);em=vec3(1.,.05,.02)*night*7.*smoothstep(-.1,.6,sin(T*2.2+s));}
 else if(k==5){ // ground: blocks and streets downtown, canopy beyond
  float core=1.-smoothstep(500.,800.,length((w.xz+vec2(60,0))*vec2(.75,1.3))),nz=vn(w.xz*.02)*.6+vn(w.xz*.11)*.4,far=smoothstep(1200.,2600.,length(w.xz));
  vec3 grass=mix(vec3(.085,.095,.045),vec3(.13,.115,.070),nz),lot=vec3(.17,.165,.16)*(.75+.5*nz),can=mix(vec3(.030,.044,.024),vec3(.085,.070,.052),leafless)*(.6+.9*vn(w.xz*.018))*(.7+.6*vn(w.xz*.06));
  al=mix(mix(grass,can,max(far,.25)),lot,core);vec2 st=abs(fract(w.xz/vec2(132.,132.))-.5)*132.;float r=(1.-smoothstep(7.,9.,min(st.x,st.y)))*max(core,.0);al=mix(al,vec3(.07),r);refl=wet*.35*max(r,core*.5);
  vec2 lp=fract(w.xz/33.)-.5;em+=vec3(1.,.62,.28)*night*(core*.26*exp(-min(st.x,st.y)/9.)+(1.-core)*.75*smoothstep(.86,1.,h1(floor(w.xz/46.)))*exp(-dot(fract(w.xz/46.)-.5,fract(w.xz/46.)-.5)*36.)*(1.-far*.4));
 }else if(k==6){ // roads with moving traffic
  float x=abs(u.x);al=vec3(.085)*(.9+.2*vn(u*.2));bool big=s<32.;float dir=u.x>0.?1.:-1.;
  float edge=smoothstep(.35,.0,abs(fract(u.x/3.7)-.5)*3.7)*step(.55,fract(u.y/12.));al=mix(al,vec3(.42),edge*.55);if(big&&x<2.2)al=vec3(.32,.31,.29);
  float ln=floor(u.x/3.7),sp=(big?27.:14.)*(.9+.2*h1(vec2(ln,s))),y=u.y-dir*T*sp,cell=floor(y/38.),r=h1(vec2(cell,ln+s)),yc=(fract(y/38.)-.5)*38.,xc=(fract(u.x/3.7)-.5)*3.7;
  if(r<traffic&&!(big&&x<2.2)){float car=step(abs(xc),.95)*step(abs(yc),2.3);vec3 cc=r<traffic*.35?vec3(.75):r<traffic*.6?vec3(.04):r<traffic*.8?vec3(.30,.02,.02):vec3(.22,.27,.33);al=mix(al,cc,car);
   float yy=yc*dir;bool toward=dir<0.;vec3 hl=toward?vec3(1.,.93,.78)*3.2:vec3(1.,.045,.02)*2.1;float g=exp(-(xc*xc*.8+yy*yy*(wet>.4?.03:.10)));em+=hl*g*max(night,.28*(1.-direct));}
  em+=vec3(1.,.66,.34)*night*.16*(.6+.4*sin(u.y*.14));refl=wet*.45;}
 else if(k==8){float ev=step(C.r*1.25,C.g)*step(C.g,.12),bare=leafless*(1.-ev);vec2 a=vec2(w.x+w.z*.6,w.y)*1.3;float nn=vn(a*.55)*.55+vn(a*1.7+m.y*40.)*.45,rim=1.-abs(dot(n,-v));float fade=smoothstep(900.,300.,D);
  if(nn<mix(.10,.43,bare)*mix(.6,1.,fade)+rim*rim*.42)discard;al*=(.45+.65*smoothstep(-1.,.8,u.x))*(.62+.76*vn(a*1.1+7.));n=normalize(n+vec3(nn-.5,vn(a+3.)-.5,vn(a+9.)-.5)*1.1);}
 vec3 sn=vec3(.86,.90,.96);float sp_=smoothstep(.0,.5,snow-.35*vn(w.xz*.09));float sc_=k==8?smoothstep(-.1,.75,n.y)*.85:k==6?up*.62*(1.-.35*smoothstep(1.2,.2,abs(fract(u.x/3.7)-.5)*3.7)):up;
 al=mix(al,sn,sc_*sp_);refl*=1.-sc_*sp_;if(k==8)al=mix(al,vec3(.62,.72,.82),ice*.55*(.5+.5*n.y));
 float sh=1.;if(direct>.01){vec3 q=ls.xyz*.5+.5;if(all(greaterThan(q,vec3(0)))&&all(lessThan(q,vec3(1)))){sh=0.;for(int i=0;i<4;i++)sh+=texture(SM,vec3(q.xy+(vec2(i&1,i>>1)-.5)*.0009,q.z-.0012));sh*=.25;}}
 float cs=direct>.05?smoothstep(.25,.6,texture(N3,vec3(w.x+T*30.,900.,w.z)/9000.).r+direct*.5):1.;
 float nl=max(dot(n,sunD),0.);if(k==8)nl=nl*.7+.3*max(sunD.y+.2,0.);
 float ao=k==5||k==6?1.:.62+.38*smoothstep(0.,38.,w.y);
 vec3 L=sunL*nl*sh*cs+mix(ambG,ambU,n.y*.5+.5)*ao+vec3(1.,.62,.32)*night*(.085*exp(-w.y/30.)+.018);
 float fd=length(w-flP);L+=vec3(.75,.82,1.)*fl*(.55+.9*max(dot(n,normalize(flP-w)),0.))*exp(-fd/7000.);
 vec3 col=al*L;
 if(refl>.01){vec3 r=reflect(v,n);r.y=abs(r.y)*.9+.02;r=normalize(r);float F=.10+.90*pow(1.-max(dot(-v,n),0.),4.);vec3 sk=mix(ambU*1.25,clearSky(r),direct*.8+.2*step(.5,night));sk+=sunL*pow(max(dot(r,sunD),0.),220.)*9.*sh*direct;col=mix(col,sk*(n.y>.5?.8:.95),refl*F*(n.y>.5?1.:.85));}
 col+=em;
 float tau=kExt*D*(.85+.3*vn(w.xz*.0021+T*.02));float Tv=exp(-tau);
 if(ceilH<900.&&w.y>ceilH-60.){float q=texture(N3,vec3(w.x*.8+T*9.,w.y*1.1,w.z)/900.).g;float c=smoothstep(ceilH-45.+(q-.5)*70.,ceilH+75.+(q-.5)*70.,w.y);Tv*=1.-c*(.97-.22*q);}
 o=vec4(col*Tv,Tv);}`);

  // ---------- put it together ----------
  const COMP = prog(FSQ, HEAD + `
in vec2 q;out vec4 o;uniform sampler2D S,C;uniform mat3 view;uniform vec2 lens,px;uniform float stars,shaft,fl,slant;uniform vec3 moonD,sunD,sunC,mist;uniform float moonL,sunK;
void main(){vec4 s=(texture(S,q)*2.+texture(S,q+px*vec2(1,.4))+texture(S,q+px*vec2(-.4,1))+texture(S,q-px*vec2(1,.4))+texture(S,q-px*vec2(-.4,1)))/6.;
 vec3 rd=normalize(view*vec3((q*2.-1.)*lens,1.));vec3 c=s.rgb;
 if(stars>.01&&rd.y>0.){vec2 g=vec2(atan(rd.x,-rd.z),asin(rd.y))*230.,i=floor(g);float h=h1(i);vec2 f=fract(g)-.5-(vec2(h1(i+7.),h1(i+3.))-.5)*.6;c+=vec3(.9,.95,1.)*step(.955,h)*exp(-dot(f,f)*70.)*(h-.955)*26.*stars*s.a*smoothstep(0.,.25,rd.y)*(.8+.2*sin(T*3.+h*900.));}
 float md=length(cross(rd,moonD));if(dot(rd,moonD)>0.){c+=vec3(1.,.97,.88)*moonL*s.a*(smoothstep(.0125,.0112,md)*(1.25-.35*vn(rd.xy*260.))+.10*exp(-md*26.));}
 if(sunK>.01){float d=length(cross(rd,sunD));if(dot(rd,sunD)>0.)c+=sunC*sunK*s.a*(smoothstep(.0085,.0070,d)*9.+.5*exp(-d*30.));}
 vec4 b=texture(C,q);c=b.rgb+c*(1.-b.a);
 if(shaft>.01){float x=q.x*1.78+q.y*slant;float n=vn(vec2(x*46.,q.y*2.6+T*2.6))*.5+vn(vec2(x*120.,q.y*5.+T*4.3))*.5,m=vn(vec2(x*2.6-T*.10,q.y*.6+T*.05));c=mix(c,mist,shaft*smoothstep(.25,.9,m)*(.10+.24*n)*smoothstep(.0,.35,q.y));}
 o=vec4(c,1);}`);
  const DROP = prog(`#version 300 es
precision highp float;layout(location=0)in vec2 k;layout(location=1)in vec4 r;uniform mat4 VP;uniform vec3 cam,vel,box,fwd,rgt,upv;uniform float T,kind,size,len;out vec2 q;out float a;
void main(){float sp=.82+.36*r.w;vec3 b=box;vec3 p=r.xyz*b+vel*sp*T;
 if(kind>.5&&kind<1.5)p+=vec3(sin(T*1.3+r.w*40.),0.,cos(T*1.1+r.x*50.))*.55;
 vec3 org=cam+fwd*b.z*.5-b*.5;p=mod(p-org,b)+org;vec3 d=p-cam;float D=length(d);
 if(kind<.5||kind>1.5){vec3 ax=normalize(vel),sd=normalize(cross(ax,d));float wd=size*max(1.,D*.055);p+=ax*(k.y-.5)*len+sd*(k.x-.5)*wd;a=1./max(1.,D*.055*.62);}
 else{float z=size*(.6+.9*r.w)*max(1.,D*.030);p+=(rgt*(k.x-.5)+upv*(k.y-.5))*z;a=1./max(1.,D*.030*.75);}
 a*=(kind>.5&&kind<1.5?smoothstep(1.5,4.,D):smoothstep(5.,11.,D))*(1.-smoothstep(b.z*.72,b.z*.96,D));q=k;gl_Position=VP*vec4(p,1);}`, `#version 300 es
precision highp float;in vec2 q;in float a;out vec4 o;uniform vec3 col;uniform float al,kind;
void main(){vec2 c=q*2.-1.;float s=(kind>.5&&kind<1.5)?smoothstep(1.,.15,length(c)):(1.-c.x*c.x)*(1.-c.y*c.y*c.y*c.y);o=vec4(col*s*a*al,s*a*al);}`);
  const BOLT = prog(`#version 300 es
precision highp float;layout(location=0)in vec3 p;layout(location=1)in float e;uniform mat4 VP;out float x,y;void main(){x=e;y=p.y;gl_Position=VP*vec4(p,1);}`, `#version 300 es
precision highp float;in float x,y;out vec4 o;uniform float I,base;uniform vec3 cam;void main(){float c=exp(-x*x*22.)*9.+exp(-x*x*3.4)*.75*(1.-x*x);o=vec4(vec3(.78,.84,1.)*c*I*smoothstep(base+160.,base-60.,y),0);}`);
  const BR = prog(FSQ, HEAD + `in vec2 q;out vec4 o;uniform sampler2D A;uniform vec2 px;void main(){vec3 c=vec3(0);for(int i=0;i<4;i++)c+=min(texture(A,q+px*(vec2(i&1,i>>1)*2.-1.)).rgb,vec3(12));c*=.25;float l=max(c.r,max(c.g,c.b));o=vec4(c*smoothstep(.75,1.7,l),1);}`);
  const BL = prog(FSQ, HEAD + `in vec2 q;out vec4 o;uniform sampler2D A;uniform vec2 px;void main(){vec3 c=texture(A,q).rgb*.16;float w=.16;for(int i=1;i<9;i++){float k=exp(-float(i*i)/26.)*.16;c+=(texture(A,q+px*float(i)*1.4).rgb+texture(A,q-px*float(i)*1.4).rgb)*k;w+=2.*k;}o=vec4(c/w,1);}`);
  const FIN = prog(FSQ, HEAD + `in vec2 q;out vec4 o;uniform sampler2D A,B,B2;uniform float bloom,expo;void main(){vec3 c=texture(A,q).rgb+(texture(B,q).rgb+texture(B2,q).rgb*1.2)*bloom;c*=expo*(1.-.16*dot(q-.5,q-.5)*2.);
 c=(c*(2.51*c+.03))/(c*(2.43*c+.59)+.14);c=pow(clamp(c,0.,1.),vec3(1./2.2));float lu=dot(c,vec3(.3,.59,.11));c=mix(vec3(lu),c,1.14);o=vec4(c+(h1(gl_FragCoord.xy+fract(T)*91.)-.5)/200.,1);}`);

  // ---------- buffers ----------
  const buf = d => { const b = gl.createBuffer(); gl.bindBuffer(gl.ARRAY_BUFFER, b); gl.bufferData(gl.ARRAY_BUFFER, d, gl.STATIC_DRAW); return b }, at = (l, n, st, of, dv = 0) => { gl.enableVertexAttribArray(l); gl.vertexAttribPointer(l, n, gl.FLOAT, false, st * 4, of * 4); gl.vertexAttribDivisor(l, dv) };
  const vao = f => { const a = gl.createVertexArray(); gl.bindVertexArray(a); f(); gl.bindVertexArray(null); return a };
  const nV = City.verts.length / 13, nT = City.trees.length / 4, nK = City.crown.length / 3;
  const aCity = vao(() => { buf(City.verts); at(0, 3, 13, 0); at(1, 3, 13, 3); at(2, 2, 13, 6); at(3, 3, 13, 8); at(4, 2, 13, 11) }), aTree = vao(() => { buf(City.crown); at(0, 3, 3, 0); buf(City.trees); at(5, 4, 4, 0, 1) }), aNone = gl.createVertexArray();
  const ND = 14000, rnd = new Float32Array(ND * 4); { let s = 1234567; for (let i = 0; i < rnd.length; i++) { s = (s * 16807) % 2147483647; rnd[i] = s / 2147483647 } }
  const aDrop = vao(() => { buf(new Float32Array([0, 0, 1, 0, 0, 1, 1, 1])); at(0, 2, 2, 0); buf(rnd); at(1, 4, 4, 0, 1) });
  const bBolt = gl.createBuffer(), aBolt = vao(() => { gl.bindBuffer(gl.ARRAY_BUFFER, bBolt); at(0, 3, 4, 0); at(1, 1, 4, 3) });
  // cloud noise: tileable 3D, R = billows evened out so "x% cover" really covers x% of the deck, G = finer cells
  const N3 = gl.createTexture(); { const n = 48, A = new Float32Array(n ** 3), W = new Float32Array(n ** 3), D = new Uint8Array(n ** 3 * 2); let s = 99; const rr = () => (s = (s * 48271) % 2147483647) / 2147483647;
    const latt = f => { const g = Float32Array.from({ length: f ** 3 }, rr), k = v => v * v * v * (v * (v * 6 - 15) + 10); return (x, y, z) => { x *= f; y *= f; z *= f; const X = x | 0, Y = y | 0, Z = z | 0, a = k(x - X), b = k(y - Y), c = k(z - Z), G = (i, j, l) => g[((X + i) % f) + ((Y + j) % f) * f + ((Z + l) % f) * f * f]; return mix(mix(mix(G(0, 0, 0), G(1, 0, 0), a), mix(G(0, 1, 0), G(1, 1, 0), a), b), mix(mix(G(0, 0, 1), G(1, 0, 1), a), mix(G(0, 1, 1), G(1, 1, 1), a), b), c) } };
    const cells = f => { const P = Array.from({ length: f ** 3 }, () => [rr(), rr(), rr()]); return (x, y, z) => { x *= f; y *= f; z *= f; const X = x | 0, Y = y | 0, Z = z | 0; let m = 9; for (let i = -1; i < 2; i++)for (let j = -1; j < 2; j++)for (let l = -1; l < 2; l++) { const p = P[((X + i + f) % f) + ((Y + j + f) % f) * f + ((Z + l + f) % f) * f * f], a = X + i + p[0] - x, b = Y + j + p[1] - y, c = Z + l + p[2] - z, d = a * a + b * b + c * c; if (d < m) m = d } return 1 - Math.min(1, Math.sqrt(m)) } };
    const p1 = latt(4), p2 = latt(8), p3 = latt(16), w1 = cells(5), w2 = cells(10), w3 = cells(20); let i = 0;
    for (let z = 0; z < n; z++)for (let y = 0; y < n; y++)for (let x = 0; x < n; x++, i++) { const a = x / n, b = y / n, c = z / n, u = w1(a, b, c), v = w2(a, b, c); A[i] = p1(a, b, c) * .55 + p2(a, b, c) * .22 + p3(a, b, c) * .08 + u * .42 + v * .16; W[i] = v * .6 + w3(a, b, c) * .4 }
    for (const [arr, o] of [[A, 0], [W, 1]]) { const ix = Uint32Array.from(arr.keys()).sort((a, b) => arr[a] - arr[b]); ix.forEach((id, r) => D[id * 2 + o] = r / arr.length * 255) }
    gl.bindTexture(gl.TEXTURE_3D, N3); gl.texImage3D(gl.TEXTURE_3D, 0, gl.RG8, n, n, n, 0, gl.RG, gl.UNSIGNED_BYTE, D); for (const [p, v] of [[gl.TEXTURE_MIN_FILTER, gl.LINEAR], [gl.TEXTURE_MAG_FILTER, gl.LINEAR], [gl.TEXTURE_WRAP_S, gl.REPEAT], [gl.TEXTURE_WRAP_T, gl.REPEAT], [gl.TEXTURE_WRAP_R, gl.REPEAT]]) gl.texParameteri(gl.TEXTURE_3D, p, v) }
  const SMN = 2048, SM = gl.createTexture(), smF = gl.createFramebuffer(); gl.bindTexture(gl.TEXTURE_2D, SM); gl.texStorage2D(gl.TEXTURE_2D, 1, gl.DEPTH_COMPONENT24, SMN, SMN); for (const [p, v] of [[gl.TEXTURE_MIN_FILTER, gl.LINEAR], [gl.TEXTURE_MAG_FILTER, gl.LINEAR], [gl.TEXTURE_COMPARE_MODE, gl.COMPARE_REF_TO_TEXTURE], [gl.TEXTURE_WRAP_S, gl.CLAMP_TO_EDGE], [gl.TEXTURE_WRAP_T, gl.CLAMP_TO_EDGE]]) gl.texParameteri(gl.TEXTURE_2D, p, v); gl.bindFramebuffer(gl.FRAMEBUFFER, smF); gl.framebufferTexture2D(gl.FRAMEBUFFER, gl.DEPTH_ATTACHMENT, gl.TEXTURE_2D, SM, 0); gl.drawBuffers([gl.NONE]); gl.readBuffer(gl.NONE);

  let W = 0, Hh = 0, F = {};
  const FMT = hdr ? gl.RGBA16F : gl.RGBA8;
  function target(w, h) { const t = gl.createTexture(), f = gl.createFramebuffer(); gl.bindTexture(gl.TEXTURE_2D, t); gl.texStorage2D(gl.TEXTURE_2D, 1, FMT, w, h); for (const [p, v] of [[gl.TEXTURE_MIN_FILTER, gl.LINEAR], [gl.TEXTURE_MAG_FILTER, gl.LINEAR], [gl.TEXTURE_WRAP_S, gl.CLAMP_TO_EDGE], [gl.TEXTURE_WRAP_T, gl.CLAMP_TO_EDGE]]) gl.texParameteri(gl.TEXTURE_2D, p, v); gl.bindFramebuffer(gl.FRAMEBUFFER, f); gl.framebufferTexture2D(gl.FRAMEBUFFER, gl.COLOR_ATTACHMENT0, gl.TEXTURE_2D, t, 0); return { t, f, w, h } }
  function size(w, h) {
    if (w === W && h === Hh) return; for (const k in F) { const o = F[k]; if (o.t) gl.deleteTexture(o.t); if (o.rb) o.rb.forEach(r => gl.deleteRenderbuffer(r)); gl.deleteFramebuffer(o.f) } W = w; Hh = h; canvas.width = w; canvas.height = h;
    const s = w > 1300 ? 2.4 : 2; F = { sky: target(Math.round(w / s), Math.round(h / s)), city: target(w, h), all: target(w, h), b1: target(w >> 2, h >> 2), b2: target(w >> 2, h >> 2), b3: target(w >> 4, h >> 4), b4: target(w >> 4, h >> 4) };
    const f = gl.createFramebuffer(), rb = [gl.createRenderbuffer(), gl.createRenderbuffer()], n = Math.min(4, gl.getInternalformatParameter(gl.RENDERBUFFER, FMT, gl.SAMPLES)[0] || 0, gl.getInternalformatParameter(gl.RENDERBUFFER, gl.DEPTH_COMPONENT24, gl.SAMPLES)[0] || 0); gl.bindFramebuffer(gl.FRAMEBUFFER, f);
    [[FMT, gl.COLOR_ATTACHMENT0], [gl.DEPTH_COMPONENT24, gl.DEPTH_ATTACHMENT]].forEach(([fm, a], i) => { gl.bindRenderbuffer(gl.RENDERBUFFER, rb[i]); gl.renderbufferStorageMultisample(gl.RENDERBUFFER, n, fm, w, h); gl.framebufferRenderbuffer(gl.FRAMEBUFFER, a, gl.RENDERBUFFER, rb[i]) }); F.ms = { f, rb } }

  const mul = (a, b) => { const o = new Float32Array(16); for (let c = 0; c < 4; c++)for (let r = 0; r < 4; r++) { let s = 0; for (let k = 0; k < 4; k++)s += a[k * 4 + r] * b[c * 4 + k]; o[c * 4 + r] = s } return o };
  const dot = (a, b) => a[0] * b[0] + a[1] * b[1] + a[2] * b[2], X = (a, b) => [a[1] * b[2] - a[2] * b[1], a[2] * b[0] - a[0] * b[2], a[0] * b[1] - a[1] * b[0]], nz = a => { const l = Math.hypot(...a) || 1; return a.map(v => v / l) };
  const look = (e, r, u, f) => new Float32Array([r[0], u[0], -f[0], 0, r[1], u[1], -f[1], 0, r[2], u[2], -f[2], 0, -dot(r, e), -dot(u, e), dot(f, e), 1]);
  const lin = h => [1, 3, 5].map(i => Math.pow(parseInt(h.slice(i, i + 2), 16) / 255, 2.2));
  // sky colours by sun height
  const KEY = [[-16, '#070d1e', '#1a2440', '#000000', 0], [-9, '#0c1738', '#2b3560', '#2a1c30', .02], [-5, '#1c2f66', '#6d6484', '#a8482c', .07], [-1.5, '#33538f', '#b08a86', '#f0763a', .20], [2, '#4470b0', '#d6b494', '#ffa050', .40], [8, '#2f68b4', '#b3c4d2', '#e8a866', .70], [20, '#1f5cb0', '#93b9dc', '#8f7c60', .92], [60, '#1550a8', '#84b2dc', '#807a6c', 1]].map(k => [k[0], lin(k[1]), lin(k[2]), lin(k[3]), k[4]]);
  const SUNC = [[-1.5, [0, 0, 0]], [0, [1.1, .30, .08]], [4, [2.3, 1.25, .55]], [12, [3.1, 2.4, 1.6]], [30, [3.6, 3.2, 2.7]], [70, [3.9, 3.6, 3.2]]];
  const keyed = (K, e, j) => { let i = 0; while (i < K.length - 2 && e > K[i + 1][0]) i++; const t = cl((e - K[i][0]) / (K[i + 1][0] - K[i][0])), a = K[i][j], b = K[i + 1][j]; return Array.isArray(a) ? mv(a, b, t) : mix(a, b, t) };
  const LEAF = [['#6a6158', '#786d61'], ['#6a6158', '#7a7060'], ['#8c8a5a', '#8f7f66'], ['#7fa04a', '#94ad58'], ['#4f7f34', '#5f9040'], ['#3f702e', '#4d8038'], ['#3c6c2c', '#4a7c36'], ['#3f6c2e', '#527c38'], ['#5a7a34', '#7d8a3c'], ['#b5712c', '#a5482a'], ['#a8662e', '#8a5a3c'], ['#6c6158', '#7a6c5e']];

  function bolt(seed, x, z, top) { // jagged channel with a few branches, as camera-facing ribbons
    let s = seed * 7919 % 2147483647 || 1; const R = () => (s = (s * 16807) % 2147483647) / 2147483647, out = []; const go = (x, y, z, yE, w, dr, dep) => { const P = [[x, y, z]]; const n = Math.max(5, Math.round((y - yE) / 34)), st = (y - yE) / n; for (let i = 0; i < n; i++) { x += (R() - .5) * st * 1.25 + dr * st; z += (R() - .5) * st * .5; y -= st; P.push([x, y, z]); if (dep < 2 && R() < .13) go(x, y, z, Math.max(20, y - (120 + R() * 360)), w * .42, (R() < .5 ? -1 : 1) * (.5 + R() * .7), dep + 1) }
      for (let i = 0; i < P.length - 1; i++) { const a = P[i], b = P[i + 1], k = w * (dep ? 1 - .7 * i / P.length : 1), dx = b[0] - a[0], dy = b[1] - a[1], l = Math.hypot(dx, dy) || 1, nx = -dy / l * k, ny = dx / l * k; const v = (p, e) => out.push(p[0] + nx * e, p[1] + ny * e, p[2], e); v(a, -1); v(a, 1); v(b, 1); v(a, -1); v(b, 1); v(b, -1) } }; go(x, top, z, 0, 15, (R() - .5) * .25, 0); return new Float32Array(out) }
  let boltId = -1, boltN = 0;
  const h01 = n => { const v = Math.sin(n * 127.1 + 11.7) * 43758.5453; return v - Math.floor(v) };

  // s: weather now (numbers already blended between hours), t: real time shown, T: seconds of animation, yaw/tilt: viewer drag
  function draw(s, t, T, yaw = 0, tilt = 0, still) {
    const sun = Wx.sun(t), moon = Wx.moon(t), D3 = d => { const [x, z] = City.dirXZ(d[0], d[1]); return [x, d[2], z] }, sd = D3(sun.dir), md = D3(moon.dir), e = sun.el, day = keyed(KEY, e, 4), night = 1 - ss(-5, 2.5, e), c = s.sky / 100, drop = s.cov * Math.max(s.rain, s.snow, s.sleet, s.ice), storm = s.storm > .3 ? s.storm * s.cov : 0;
    // camera: a drone over Midtown looking northwest at Uptown
    const a = -.265 + .055 * Math.sin(T * 2 * Math.PI / 96) + yaw, R = 1470, tgt = [-95, 88 + tilt, 30], eye = [tgt[0] + Math.sin(a) * R, 46, tgt[2] + Math.cos(a) * R], f = nz([tgt[0] - eye[0], tgt[1] - eye[1], tgt[2] - eye[2]]), r = nz(X(f, [0, 1, 0])), u = X(r, f), th = Math.tan(25.5 * Math.PI / 360), asp = W / Hh, lens = [th * asp, th], view = new Float32Array([...r, ...u, ...f]);
    const n = 1, fr = 60000, P = new Float32Array([1 / (th * asp), 0, 0, 0, 0, 1 / th, 0, 0, 0, 0, -(fr + n) / (fr - n), -1, 0, 0, -2 * fr * n / (fr - n), 0]), VP = mul(P, look(eye, r, u, f));
    // light
    const ov = ss(.45, .98, c), dark = 1 - .26 * drop - .45 * storm, zen0 = keyed(KEY, e, 1), hor0 = keyed(KEY, e, 2), glow = keyed(KEY, e, 3), sc = keyed(SUNC, cl(e, -1.5, 70), 1), direct = (1 - ss(.55, .97, c)) * (1 - .8 * drop), moonK = ss(-2, 12, moon.el) * moon.lit * night;
    const grey = [.60, .655, .72].map((v, i) => v * day * .60 * dark + [.030, .034, .046][i] * night * (1 + moonK * .5) + [.026, .020, .016][i] * night * ov);
    const zen = mv(zen0, grey, ov * .75), hor = mv(hor0, grey.map(v => v * 1.12), ov * .85), amb = mv(zen0.map((v, i) => v * .62 + hor0[i] * .42 + .022 * night), grey.map(v => v * 1.02), ov * .92), warm = ss(9, 0, e) * (1 - ov) * ss(-7, -2, e);
    const ambLo = mv(mv(hor0, zen0, .45).map((v, i) => v * .62 + .02 * day), grey.map(v => v * mix(.96, .80, storm)), ss(.3, .95, c)), ambHi = mv(hor0.map((v, i) => v * .50 + zen0[i] * .55 + .06 * day), grey.map(v => v * 1.35), ov);
    // haze: contrast falls to 2% at the forecast visibility (Koschmieder)
    const vm = (s.vis >= 9.6 ? mix(10, 34, ss(9.6, 10, s.vis)) : s.vis) * 1609.34, k = 3.912 / vm, thickFog = ss(5, .5, s.vis);
    let fog = mv(hor.map((v, i) => v * .94 + glow[i] * .10 * (1 - ov)), grey.map(v => v * 1.10), ss(.4, .95, Math.max(c, thickFog * .8))); fog = fog.map((v, i) => v + [.040, .029, .020][i] * night * Math.max(thickFog, .35));
    // clouds
    const low = s.ceil != null ? s.ceil : null, base = Math.max(78, low ?? mix(mix(1500, 820, ov), 620, ss(.1, .5, drop))) , strat = ss(.72, .97, c) * (1 - storm * .55), thick = mix(mix(900, 1500, ss(.2, .6, c)), 700, strat) + storm * 1900, cov = c < .03 ? 0 : c > .93 ? 1.12 + .1 * drop : mix(c * .62 + .03, c * 1.18, ss(.55, .93, c)), dens = mix(.0075, .0048, strat) + storm * .003;
    const wr = s.wd * Math.PI / 180, wv = City.dirXZ(-Math.sin(wr), -Math.cos(wr)), ws = s.ws;
    // lightning: soft single flashes, never faster than one every 1.1 s
    let fl = 0, flP = [0, base, -3000], bI = 0; if (storm > .05 && !(still && still.noFlash)) { const slot = 1.1 + 2.4 * (1 - Math.min(1, storm)), i = Math.floor(T / slot), ph = T - i * slot - h01(i) * .25, on = h01(i + .5) < .35 + .5 * storm; if (on && ph > 0) { fl = Math.exp(-ph * 5.5) * ss(0, .05, ph) * (.7 + .5 * h01(i + .2)); flP = [(h01(i + .7) - .5) * 3400 - 100, base + 260, -1300 - h01(i + .9) * 2300]; if (h01(i + .3) < .68) { bI = fl; if (boltId !== i) { boltId = i; const b = bolt(i * 31 + 17, flP[0], flP[2], base + 220); boltN = b.length / 4; gl.bindBuffer(gl.ARRAY_BUFFER, bBolt); gl.bufferData(gl.ARRAY_BUFFER, b, gl.DYNAMIC_DRAW) } } } }
    if (still && still.flash) { fl = .9; flP = [still.x ?? 420, base + 260, -1700]; bI = .9; boltId = -2; const b = bolt(still.flash, flP[0], flP[2], base + 220); boltN = b.length / 4; gl.bindBuffer(gl.ARRAY_BUFFER, bBolt); gl.bufferData(gl.ARRAY_BUFFER, b, gl.DYNAMIC_DRAW) }
    const mo = +Wx.part(t, { month: 'numeric' }) - 1, dm = +Wx.part(t, { day: 'numeric' }), nm = (mo + (dm > 15 ? 1 : 11)) % 12, lk = Math.abs(dm - 15) / 30, leaf = [0, 1].map(j => mv(lin(LEAF[mo][j]), lin(LEAF[nm][j]), lk).map(v => v * .62)), leafless = [1, 1, .7, .25, 0, 0, 0, 0, .1, .4, .8, 1][mo];
    const hr = Wx.hourOf(t) + (t % Wx.H) / Wx.H, lit = cl(mix(.34, .15, ss(18.5, 23.5, hr)) * (hr < 6.5 ? .5 : 1), 0, 1);
    const common = { cam: eye, T, kExt: k, fogTop: mix(1100, 420, thickFog), uFog: fog, uHor: hor, uZen: zen, uNight: night, uGlow: glow.map(v => v * (1 - ov) * (1 - drop)), sunD: sd, N3: 1, SM: 2, view, lens };
    const useL = e > -1.5 ? sd : moonK > .02 ? md : [0, 1, 0];
    gl.activeTexture(gl.TEXTURE1); gl.bindTexture(gl.TEXTURE_3D, N3); gl.activeTexture(gl.TEXTURE0); gl.disable(gl.BLEND); gl.disable(gl.DEPTH_TEST);
    const full = (p, o) => { gl.bindFramebuffer(gl.FRAMEBUFFER, o ? o.f : null); gl.viewport(0, 0, o ? o.w : W, o ? o.h : Hh); gl.useProgram(p.P); gl.bindVertexArray(aNone); gl.drawArrays(gl.TRIANGLES, 0, 3) };
    // 1 shadows
    let LM = new Float32Array(16); if (direct > .01 && e > .5) { const q = nz([sd[0], Math.max(sd[1], .09), sd[2]]), cx = [-60, 0, 180], ex = cx.map((v, i) => v + q[i] * 2600), ff = q.map(v => -v), rr = nz(X(ff, [0, 1, 0])), uu = X(rr, ff), S = 1050; LM = mul(new Float32Array([1 / S, 0, 0, 0, 0, 1 / (S * .75), 0, 0, 0, 0, -2 / 4800, 0, 0, 0, -1.02, 1]), look(ex, rr, uu, ff));
      gl.activeTexture(gl.TEXTURE2); gl.bindTexture(gl.TEXTURE_2D, null); gl.activeTexture(gl.TEXTURE0); gl.bindFramebuffer(gl.FRAMEBUFFER, smF); gl.viewport(0, 0, SMN, SMN); gl.enable(gl.DEPTH_TEST); gl.depthMask(true); gl.clear(gl.DEPTH_BUFFER_BIT); gl.enable(gl.POLYGON_OFFSET_FILL); gl.polygonOffset(1.5, 2); set(SHA, { LM, tree: 0 }); gl.bindVertexArray(aCity); gl.vertexAttrib4f(5, 0, 0, 0, 0); gl.drawArrays(gl.TRIANGLES, 0, nV); set(SHA, { tree: 1 }); gl.bindVertexArray(aTree); gl.drawArraysInstanced(gl.TRIANGLES, 0, nK, nT); gl.disable(gl.POLYGON_OFFSET_FILL); gl.disable(gl.DEPTH_TEST) }
    gl.activeTexture(gl.TEXTURE2); gl.bindTexture(gl.TEXTURE_2D, SM); gl.activeTexture(gl.TEXTURE0);
    // 2 sky
    const mv_ = 26 + ws * 2.4; set(SKY, { ...common, sunC: e > -1.5 ? sc.map(v => v * .44 * (1 - .75 * ov) * dark) : [.05, .06, .08].map(v => v * moonK), litD: useL, ambLo, ambHi, cityC: [.10, .068, .040].map(v => v * night * (.35 + .65 * c)), wind: [-wv[0] * T * mv_, 0, -wv[1] * T * mv_], flP, fl, cov, base, thick, dens, strat }); full(SKY, F.sky);
    // 3 city
    gl.bindFramebuffer(gl.FRAMEBUFFER, F.ms.f); gl.viewport(0, 0, W, Hh); gl.enable(gl.DEPTH_TEST); gl.depthMask(true); gl.clearColor(0, 0, 0, 0); gl.clear(gl.COLOR_BUFFER_BIT | gl.DEPTH_BUFFER_BIT);
    set(CITY, { ...common, VP, LM, tree: 0, gustK: cl(Math.max(ws, s.gust * .8) / 18, .1, 2.2), leafA: leaf[0], leafB: leaf[1], leafless, sunL: sc.map(v => v * direct * .78), ambU: amb.map(v => v * 1.12), ambG: amb.map(v => v * .52), flP, fl, night, lit, wet: s.wet, snow: cl(s.depth / .9), ice: cl(s.glaze / .12), ceilH: low != null && c > .8 ? low : 9999, direct, traffic: hr < 6 || hr > 22 ? .22 : .46 });
    gl.bindVertexArray(aCity); gl.drawArrays(gl.TRIANGLES, 0, nV); set(CITY, { tree: 1 }); gl.bindVertexArray(aTree); gl.drawArraysInstanced(gl.TRIANGLES, 0, nK, nT);
    if (bI > .01) { gl.enable(gl.BLEND); gl.blendFunc(gl.ONE, gl.ONE); gl.depthMask(false); set(BOLT, { VP, I: bI * Math.exp(-k * 1500) * 1.6, base: Math.max(base, 260) }); gl.bindVertexArray(aBolt); gl.drawArrays(gl.TRIANGLES, 0, boltN); gl.depthMask(true); gl.disable(gl.BLEND) }
    gl.disable(gl.DEPTH_TEST); gl.bindFramebuffer(gl.READ_FRAMEBUFFER, F.ms.f); gl.bindFramebuffer(gl.DRAW_FRAMEBUFFER, F.city.f); gl.blitFramebuffer(0, 0, W, Hh, 0, 0, W, Hh, gl.COLOR_BUFFER_BIT, gl.NEAREST);
    // 4 combine
    const tex = (i, t) => { gl.activeTexture(gl.TEXTURE0 + i); gl.bindTexture(gl.TEXTURE_2D, t) }; tex(0, F.sky.t); tex(3, F.city.t); const wx = dot([wv[0], 0, wv[1]], r) * Math.max(ws, 2), wa = Math.max(s.rain, s.ice, s.sleet * .6) * s.cov;
    set(COMP, { ...common, S: 0, C: 3, px: [1 / F.sky.w, 1 / F.sky.h], stars: ss(-6, -12, e) * (1 - ss(.0, .9, c)), moonD: md, moonL: moonK * .9, sunC: sc, sunK: e > -.6 ? 1 - ov : 0, shaft: Math.max(wa * 1.05, s.snow * s.cov * .8), mist: fog.map(v => v * .96), slant: -wx * .022, fl }); full(COMP, F.all);
    // 5 rain, sleet, snow in the air near the viewer
    gl.bindVertexArray(aDrop); gl.enable(gl.BLEND); gl.blendFunc(gl.ONE, gl.ONE_MINUS_SRC_ALPHA); const g3 = Math.max(ws, s.gust * .7) * .447, base3 = { cam: eye, T, VP, fwd: f, rgt: r, upv: u }, bright = mv(fog, amb, .3).map(v => v * 1.55 + .035 + fl * .5), dn = (kind, amt, o) => { if (amt < .02) return; set(DROP, { ...base3, kind, col: bright, ...o }); gl.drawArraysInstanced(gl.TRIANGLE_STRIP, 0, 4, Math.round(ND * cl(amt))) };
    dn(0, Math.max(s.rain, s.ice) * s.cov, { vel: [wv[0] * g3 * .8, -19, wv[1] * g3 * .8], box: [58, 36, 66], size: .012, len: mix(.7, 1.25, s.rain), al: .50 }); dn(2, s.sleet * s.cov * .8, { vel: [wv[0] * g3 * .9, -11, wv[1] * g3 * .9], box: [36, 24, 42], size: .028, len: .13, al: .95, col: bright.map(v => v * 1.35) });
    dn(1, Math.sqrt(s.snow) * s.cov, { vel: [wv[0] * g3 * .75, -2.3, wv[1] * g3 * .75], box: [34, 21, 40], size: .080, len: 0, al: 1, col: bright.map(v => v * 1.6 + .10 * day) }); gl.disable(gl.BLEND);
    // 6 glow and grade
    tex(0, F.all.t); set(BR, { A: 0, px: [1 / W, 1 / Hh] }); full(BR, F.b1); tex(0, F.b1.t); set(BL, { A: 0, px: [1 / F.b1.w, 0] }); full(BL, F.b2); tex(0, F.b2.t); set(BL, { px: [0, 1 / F.b1.h] }); full(BL, F.b1);
    tex(0, F.b1.t); set(BL, { px: [1 / F.b3.w, 0] }); full(BL, F.b3); tex(0, F.b3.t); set(BL, { px: [0, 1 / F.b3.h] }); full(BL, F.b4);
    tex(0, F.all.t); tex(3, F.b1.t); tex(4, F.b4.t); set(FIN, { A: 0, B: 3, B2: 4, T, bloom: .32 + .55 * thickFog * night, expo: mix(.92, 1.45, night) }); full(FIN, null); tex(4, null); tex(3, null); tex(0, null) }
  return { size, draw, gl, W: () => W };
}
