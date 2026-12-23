// Volumetric hurricane. World axes: x east, y north, z up. Storm radius = 1, cloud top = H.
// Angles increase counter-clockwise seen from above, so adding to them spins the storm the Northern Hemisphere way.
{
const NOISE = 64;
function makeNoise(){
  const N = NOISE, out = new Uint8Array(N*N*N);
  let s = 7; const rnd = () => (s = (s*16807)%2147483647)/2147483647;
  const layers = [[6,.62],[13,.38]].map(([c,w]) => ({c, w, p: Float32Array.from({length:c*c*c*3}, rnd)}));
  for (let z=0,i=0; z<N; z++) for (let y=0; y<N; y++) for (let x=0; x<N; x++,i++){
    let v = 0;
    for (const {c,w,p} of layers){
      const fx=x/N*c, fy=y/N*c, fz=z/N*c, ix=fx|0, iy=fy|0, iz=fz|0; let m = 9;
      for (let a=-1;a<2;a++) for (let b=-1;b<2;b++) for (let d=-1;d<2;d++){
        const k = (((iz+a+c)%c*c+(iy+b+c)%c)*c+(ix+d+c)%c)*3;
        const X=ix+d+p[k]-fx, Y=iy+b+p[k+1]-fy, Z=iz+a+p[k+2]-fz, q=X*X+Y*Y+Z*Z; if (q<m) m=q;
      }
      v += w*(1-Math.min(1,Math.sqrt(m)));
    }
    out[i] = v*255;
  }
  return out;
}
const VS = `#version 300 es
in vec2 a; out vec2 uv; void main(){ uv=a*.5+.5; gl_Position=vec4(a,0.,1.); }`;
const HEAD = `#version 300 es
precision highp float; precision highp sampler3D;
in vec2 uv; out vec4 o; const float PI=3.14159265, H=.30;
uniform float T;`;

// Top-down map: Florence's real cloud (r), cloud-top height (g), detail (b), rain bands (a), spun counter-clockwise.
const MAP = HEAD + `
uniform sampler2D sat;
vec4 src(float r, float th){
  float rs = .97*pow(r,1.2); vec2 q = rs*vec2(cos(th),sin(th));
  vec4 s = texture(sat, vec2(.5+.5*q.x, .5-.5*q.y));
  float w = sin(2.*th + 5.6*log(r+.02) + 1.6*s.b);           // bands curl inward counter-clockwise
  return vec4(s.rgb, smoothstep(.05,.75,w));
}
void main(){
  vec2 p = (uv*2.-1.)*1.1; float r = length(p), th = atan(p.y,p.x);
  float base = 2.*PI/24.*T, sh = .62*exp(-r*3.2);             // inner storm turns faster
  float a = fract(T/8.), b = fract(T/8.+.5);
  vec4 A = src(r, th-base-sh*(a-.5)*8.), B = src(r, th-base-sh*(b-.5)*8.);
  vec4 m = mix(B, A, 1.-abs(2.*a-1.));
  float f = 1.-smoothstep(.80,1.02,r+.10*(m.b-.5));
  o = vec4(smoothstep(.20,.62,m.r)*f, m.g, m.b, m.a*f);
}`;

const CAM = `
uniform vec3 eye, cr, cu, cf; uniform vec2 lens; uniform float cut; uniform vec4 foc; uniform float radar;
uniform sampler2D map; uniform sampler3D nz;
vec3 ray(vec2 u){ return normalize(cf + (u.x*2.-1.)*lens.x*cr + (u.y*2.-1.)*lens.y*cu); }
uniform float ppi, Tr;
vec3 dbz(float v){
  vec3 c = mix(vec3(.80,.87,.95),vec3(.42,.70,.93),smoothstep(12.,20.,v));
  c = mix(c,vec3(.10,.66,.26),smoothstep(20.,28.,v)); c = mix(c,vec3(.99,.86,.16),smoothstep(33.,39.,v));
  c = mix(c,vec3(.98,.50,.08),smoothstep(42.,46.,v)); return mix(c,vec3(.84,.07,.10),smoothstep(48.,53.,v));
}
float sector(vec2 p){ return smoothstep(-.012,.012,p.x)*smoothstep(-.012,.012,p.y); }`;

const VOL = HEAD + CAM + `
vec4 M; float R;
float dens(vec3 p, bool fine){
  R = length(p.xy); if (R>1.09) return 0.;
  vec2 mu=p.xy/2.2+.5; M = textureLod(map, mu, 0.); vec4 Mb = textureLod(map, mu, 3.); float hg = Mb.g, br = Mb.r;
  float z = p.z/H, re = .082+.075*z*z;
  float wall = smoothstep(re,re+.018,R)*(1.-smoothstep(re+.085,re+.15,R));
  float near = 1.-smoothstep(.16,.42,R);
  float out1 = smoothstep(.45,1.02,R);
  float top = max(hg*1.0*mix(1.,.62,out1), .96*near*step(.09,R)) + (M.b-.5)*mix(.24,.10,out1);
  float zb = max(0., top-mix(.30,.20,smoothstep(.3,.9,R)) - .35*near);
  float can = smoothstep(zb-.03,zb+.06,z)*(1.-smoothstep(top-.05,top,z))*M.r*smoothstep(re,re+.02,R)*mix(1.,.42,out1);
  float bt = min(top,.46+.30*hg);
  float band = M.a*(1.-smoothstep(bt-.16,bt,z))*smoothstep(.24,.32,R)*smoothstep(.2,.6,br)*mix(.95,.5,out1);
  float d = max(wall*(1.-smoothstep(top-.06,top,z)), max(can,band));
  float sc = (1.-smoothstep(.03,.085,z))*step(R,re)*smoothstep(.45,.75,M.b+.12)*.6;
  d = max(d,sc); if (d<.01) return 0.;
  if (fine){
    float c=cos(2.*PI/24.*T), s=sin(2.*PI/24.*T); vec2 q=vec2(c*p.x+s*p.y,-s*p.x+c*p.y);
    float n = texture(nz, vec3(q*1.9,p.z*3.1)).r*.62 + texture(nz, vec3(q*5.3,p.z*7.)+.3).r*.38;
    d = clamp((d-(1.-n)*.62)/(1.-.45),0.,1.);
  }
  return d;
}
float tint(vec3 p){                                            // which part is being pointed at
  float re=.082+.075*pow(p.z/H,2.);
  return max(max(foc.x*(1.-smoothstep(re,re+.02,R)), foc.y*smoothstep(re-.01,re+.01,R)*(1.-smoothstep(re+.11,re+.17,R))),
             max(foc.z*smoothstep(.30,.36,R)*smoothstep(.25,.6,M.a), foc.w*sector(p.xy)));
}
void main(){
  vec3 d = ray(uv), L = normalize(vec3(-.62,-.30,.52)); o = vec4(0.);
  float t0=(H*1.12-eye.z)/d.z, t1=-eye.z/d.z; if (d.z>=-1e-4){ return; } t0=max(t0,0.);
  float A=dot(d.xy,d.xy), B=dot(eye.xy,d.xy), C=dot(eye.xy,eye.xy)-1.19, D=B*B-A*C; if (D<0.) return;
  D=sqrt(D); t0=max(t0,(-B-D)/A); t1=min(t1,(-B+D)/A); if (t1<=t0) return;
  // the wedge taken out of the south side
  float w0=1e5, w1=-1e5;
  if (cut>.01){
    // inward normals of the two faces; a point is in the wedge when its angle from south is under cut
    float lo=-1e5, hi=1e5; vec2 a1=vec2(cos(cut),-sin(cut)), a2=vec2(-cos(cut),-sin(cut));
    for(int i=0;i<2;i++){ vec2 n=i==0?a1:a2; float nd=dot(n,d.xy), ne=dot(n,eye.xy);
      if(abs(nd)<1e-6){ if(ne<0.) hi=-1e6; } else { float t=-ne/nd; if(nd>0.) lo=max(lo,t); else hi=min(hi,t); } }
    if(hi>lo){ w0=lo; w1=hi; }
  }
  const int N=84; float dt=(t1-t0)/float(N), t=t0+dt*fract(52.9829*fract(dot(gl_FragCoord.xy,vec2(.06711,.00584))));
  float Tr=1.; vec3 col=vec3(0.); float k=70.;
  float anyf = max(max(foc.x,foc.y),max(foc.z,foc.w));
  for(int i=0;i<N;i++){
    if(t>t1||Tr<.015) break;
    if(t>w0&&t<w1){ t=w1+1e-4; 
      if(t>t1) break;
      vec3 p=eye+d*t; float dn=dens(p,true), cov=dens(p,false);
      if(cov>.02){
        float z=p.z/H, re=.082+.075*z*z, rc=re+.05+.02*z;
        float v = 56.*exp(-pow((R-rc)/.055,2.))*mix(1.,.55,smoothstep(.3,1.,z));
        v = max(v, 50.*M.a*smoothstep(.22,.32,R)*(1.-smoothstep(.12,.80,z)));
        v = max(v, 23.*(1.-smoothstep(.36,.62,z))*M.r+6.*exp(-pow((z-.31)/.03,2.))*M.r);
        v = max(v, 13.) + (dn-.5)*9.;
        float al = smoothstep(.02,.42,cov)*.97; vec3 c = mix(vec3(.86,.90,.95)*(.65+.35*dn), dbz(v)*(.86+.2*dn), radar);
        float q=tint(p); c = mix(c, c*mix(.72,1.1,q), anyf);
        col += Tr*al*c; Tr *= 1.-al;
      }
      t+=dt*.6; continue; }
    vec3 p=eye+d*t; float dn=dens(p,true);
    if(dn>.01){
      vec4 m0=M; float r0=R; float q=tint(p);
      float sh = dens(p+L*.022,true)*.8+dens(p+L*.06,false)*1.1+dens(p+L*.13,false)*1.2;
      float li = exp(-sh*.95), z=p.z/H;
      float tex = mix(1.,.55+.90*m0.b,smoothstep(.2,.5,r0+m0.g*.4));
      vec3 c = (vec3(1.,.965,.91)*li*.70 + mix(vec3(.09,.15,.25),vec3(.29,.35,.44),clamp(z*z,0.,1.)))*tex;
      vec3 hot = foc.x>.01&&foc.x>=foc.w ? vec3(.45,.85,1.25) : foc.y>=foc.w&&foc.y>.01 ? vec3(1.2,.55,.42) : foc.z>=foc.w&&foc.z>.01 ? vec3(.62,1.12,.66) : vec3(1.25,.50,.36);
      c = mix(c, mix(c*.90, c*hot, q), anyf);
      float al = 1.-exp(-dn*k*dt); col += Tr*al*min(c,1.); Tr *= 1.-al;
    }
    t+=dt;
  }
  o=vec4(col,1.-Tr);
}`;

const OUT = HEAD + CAM + `
uniform sampler2D vol; uniform vec2 px;
// Simulated radar seen from above. Outer cells sit on three inward-curling arms and drift counter-clockwise.
mat2 rot(float a){ float c=cos(a), s=sin(a); return mat2(c,-s,s,c); }
float echo(vec2 p){
  float r=length(p), az=atan(p.y,p.x); if(r>1.7) return 0.;
  vec4 m=textureLod(map,p/2.2+.5,1.);
  vec2 pi=rot(.2618*T)*p, po=rot(.0873*Tr)*p;                // frames that turn with the inner storm and the outer bands
  float a1=texture(nz,vec3(pi*1.3,.35)).r, a2=texture(nz,vec3(pi*3.7,.7)).r, a=a1*.6+a2*.4;
  float b1=texture(nz,vec3(po*.9,.15)).r, b2=texture(nz,vec3(po*2.7,.55)).r, b3=texture(nz,vec3(po*7.1,.8)).r;
  float inr=1.-smoothstep(.40,.70,r+.45*(a-.5));
  float v=(55.+8.*(a2-.5))*exp(-pow((r-.135-.02*(a1-.5))/.05,2.))*smoothstep(.045,.09,r)*(.88+.12*sin(az-.2));
  v=max(v,(10.+34.*a)*smoothstep(.10,.6,m.r)*inr*smoothstep(.07,.10,r));
  v=max(v,(24.+36.*a)*smoothstep(.10,.6,m.a+.6*(a-.5))*inr*smoothstep(.17,.24,r));
  float th=az-.0873*Tr, A=2.*PI/3., k=round((th+6.*log(max(r,.05)))/A), rb=exp((A*k-th)/6.), d=r-rb;
  float side=mix(.30,1.,smoothstep(-.55,.65,cos(az-.55))), ed=smoothstep(.56,.70,rb)*(1.-smoothstep(1.34,1.52,rb));
  float dl=d+.075*(b2-.5)+.06*(b1-.5), wide=.030+.085*b1*b1*2.;   // ragged edges, more rain on the outer side
  float lane=exp(-pow(dl/(wide*(dl>0.?1.5:.8)),2.))*ed;
  float brk=smoothstep(.30,.62,b1*.7+b2*.45+.22*(side-.6));
  v=max(v,(12.+30.*b2+14.*(b3-.5))*smoothstep(.12,.6,lane)*brk*mix(.8,1.,side));
  v=max(v,(30.+62.*(b2-.45))*smoothstep(.35,.9,lane)*brk*smoothstep(.42,.62,b2)*side);
  float D=2.*PI/9., c=round(th/D), u=(th-c*D)*r, h=fract(sin(dot(vec2(k-c/3.,mod(k-c/3.,3.)),vec2(12.9,78.2)))*437.5);
  float w=.062*mix(.85,1.15,h), on=ed*smoothstep(.55,.95,side);
  vec2 e=vec2(u-.020,d+.006)+.022*vec2(b3-.5,b2-.5);
  float core=exp(-(pow(e.x/w,2.)*(e.x>0.?.55:1.5)+pow(e.y/(w*.46),2.)));
  v=max(v,(62.*core+(b3-.5)*12.*core)*on);
  vec2 q=vec2(u+.034,d-.019); float ra=length(q), an=atan(q.y,q.x);  // small hook on the right rear of each cell
  float hook=exp(-pow((ra-.0155)/.0085,2.))*(1.-smoothstep(1.7,2.5,abs(an+.35)));
  v=max(v,54.*hook*on*smoothstep(.70,.80,rb));
  return v;
}
void main(){
  vec3 d=ray(uv), sky=mix(vec3(.28,.50,.80),vec3(.03,.10,.26),smoothstep(-.02,.45,d.z)), c=sky;
  if(d.z<-.001){
    float t=-eye.z/d.z; vec2 p=eye.xy+d.xy*t; float r=length(p);
    vec2 pr=mat2(.8,.6,-.6,.8)*p; float n=texture(nz,vec3(pr*.37,.2+.0417*sin(T*.2618))).r, n2=texture(nz,vec3(p*3.1+n*.3,.6+T/24.)).r;
    c=mix(vec3(.008,.07,.19),vec3(.03,.21,.40),.55*n+.35*n2);
    vec4 m=texture(map,(p+vec2(.10,.05))/2.2+.5); float ang=atan(abs(p.x),-p.y); c*=1.-.42*m.r*step(r,1.05)*(cut>.01?smoothstep(cut-.12,cut+.1,ang):1.);
    float e=fwidth(r)*1.3; 
    c=mix(c,vec3(.95,.28,.14),foc.w*.42*sector(p)*(1.-smoothstep(1.12,1.14,r)));
    vec2 g=abs(p); float ax=min(g.x,g.y), ea=fwidth(ax)*1.4;
    c=mix(c,vec3(1.),foc.w*.8*(1.-smoothstep(ea,ea*2.,ax))*step(r,1.13));
    if(ppi>.001){ float v=echo(p), e2=fwidth(v)+1.; vec3 b=c*.62;
      float q=floor(v/4.)*4.+4.*smoothstep(1.-min(e2/4.,.9),1.,fract(v/4.));   // stepped colors, like a radar display
      b=mix(b,dbz(max(q,15.)),smoothstep(14.,17.,v)*.96); c=mix(c,b,ppi); }
    c=mix(c,sky*vec3(.75,.85,1.)*.8,smoothstep(1.6,7.,t*.8));
  }
  vec4 v=vec4(0.); // 5-tap softening of the half-size cloud layer
  v+=texture(vol,uv)*.4; v+=(texture(vol,uv+px*vec2(.5,.2))+texture(vol,uv-px*vec2(.5,.2))+texture(vol,uv+px*vec2(-.2,.5))+texture(vol,uv+px*vec2(.2,-.5)))*.15;
  v*=1.-ppi; c=c*(1.-v.a)+v.rgb; o=vec4(pow(c,vec3(.94)),1.);
}`;

window.Storm = function(canvas, img){
  const gl = canvas.getContext('webgl2',{antialias:false,preserveDrawingBuffer:true,powerPreference:'high-performance'});
  if(!gl) return null;
  const sh=(t,s)=>{const x=gl.createShader(t);gl.shaderSource(x,s);gl.compileShader(x);if(!gl.getShaderParameter(x,gl.COMPILE_STATUS))throw Error(gl.getShaderInfoLog(x));return x};
  const prog=f=>{const p=gl.createProgram();gl.attachShader(p,sh(gl.VERTEX_SHADER,VS));gl.attachShader(p,sh(gl.FRAGMENT_SHADER,f));gl.bindAttribLocation(p,0,'a');gl.linkProgram(p);
    if(!gl.getProgramParameter(p,gl.LINK_STATUS))throw Error(gl.getProgramInfoLog(p));const c={};return{p,u:n=>n in c?c[n]:c[n]=gl.getUniformLocation(p,n)}};
  const pm=prog(MAP), pv=prog(VOL), po=prog(OUT);
  gl.bindBuffer(gl.ARRAY_BUFFER,gl.createBuffer());gl.bufferData(gl.ARRAY_BUFFER,new Float32Array([-1,-1,3,-1,-1,3]),gl.STATIC_DRAW);
  gl.enableVertexAttribArray(0);gl.vertexAttribPointer(0,2,gl.FLOAT,false,0,0);
  const tex=(unit,target,wrap)=>{const t=gl.createTexture();gl.activeTexture(gl.TEXTURE0+unit);gl.bindTexture(target,t);
    gl.texParameteri(target,gl.TEXTURE_MIN_FILTER,gl.LINEAR);gl.texParameteri(target,gl.TEXTURE_MAG_FILTER,gl.LINEAR);
    for(const w of[gl.TEXTURE_WRAP_S,gl.TEXTURE_WRAP_T,gl.TEXTURE_WRAP_R])if(target!==gl.TEXTURE_2D||w!==gl.TEXTURE_WRAP_R)gl.texParameteri(target,w,wrap);return t};
  tex(0,gl.TEXTURE_2D,gl.CLAMP_TO_EDGE);gl.texImage2D(gl.TEXTURE_2D,0,gl.RGB,gl.RGB,gl.UNSIGNED_BYTE,img);
  tex(1,gl.TEXTURE_3D,gl.REPEAT);gl.pixelStorei(gl.UNPACK_ALIGNMENT,1);gl.texImage3D(gl.TEXTURE_3D,0,gl.R8,NOISE,NOISE,NOISE,0,gl.RED,gl.UNSIGNED_BYTE,makeNoise());
  const target=(unit,w,h)=>{const t=tex(unit,gl.TEXTURE_2D,gl.CLAMP_TO_EDGE);gl.texImage2D(gl.TEXTURE_2D,0,gl.RGBA,w,h,0,gl.RGBA,gl.UNSIGNED_BYTE,null);
    const f=gl.createFramebuffer();gl.bindFramebuffer(gl.FRAMEBUFFER,f);gl.framebufferTexture2D(gl.FRAMEBUFFER,gl.COLOR_ATTACHMENT0,gl.TEXTURE_2D,t,0);return{t,f,w,h}};
  const map=target(2,1024,1024); let vol=null;
  gl.bindTexture(gl.TEXTURE_2D,map.t);gl.texParameteri(gl.TEXTURE_2D,gl.TEXTURE_MIN_FILTER,gl.LINEAR_MIPMAP_NEAREST);gl.generateMipmap(gl.TEXTURE_2D);
  return function draw(c, scale){                              // c: {T, eye, r, u, f, lens, cut, foc, radar}
    const w=Math.max(2,Math.round(canvas.width*scale)), h=Math.max(2,Math.round(canvas.height*scale));
    if(!vol||vol.w!==w||vol.h!==h){if(vol){gl.deleteTexture(vol.t);gl.deleteFramebuffer(vol.f)}vol=target(3,w,h)}
    gl.useProgram(pm.p);gl.bindFramebuffer(gl.FRAMEBUFFER,map.f);gl.viewport(0,0,1024,1024);
    gl.uniform1f(pm.u('T'),c.T);gl.uniform1i(pm.u('sat'),0);gl.drawArrays(gl.TRIANGLES,0,3);
    gl.activeTexture(gl.TEXTURE2);gl.bindTexture(gl.TEXTURE_2D,map.t);gl.generateMipmap(gl.TEXTURE_2D);
    for(const [p,f,W,Hh] of [[pv,vol.f,w,h],[po,null,canvas.width,canvas.height]]){
      if(f&&c.ppi>=1)continue;                              // clouds are fully hidden in the radar view
      gl.useProgram(p.p);gl.bindFramebuffer(gl.FRAMEBUFFER,f);gl.viewport(0,0,W,Hh);
      gl.uniform1f(p.u('T'),c.T);gl.uniform1i(p.u('map'),2);gl.uniform1i(p.u('nz'),1);gl.uniform1i(p.u('vol'),f?0:3);
      gl.uniform3fv(p.u('eye'),c.eye);gl.uniform3fv(p.u('cr'),c.r);gl.uniform3fv(p.u('cu'),c.u);gl.uniform3fv(p.u('cf'),c.f);
      gl.uniform2fv(p.u('lens'),c.lens);gl.uniform1f(p.u('cut'),c.cut);gl.uniform4fv(p.u('foc'),c.foc);gl.uniform1f(p.u('radar'),c.radar);gl.uniform1f(p.u('ppi'),c.ppi||0);gl.uniform1f(p.u('Tr'),c.Tr||0);
      gl.uniform2f(p.u('px'),1/w,1/h);gl.drawArrays(gl.TRIANGLES,0,3);
    }
  };
};
}
