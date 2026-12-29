// Satellite view of the storm (WebGL2). Created by Ricky Matthews for the Carolina Weather Group.
// Cloud pattern: NASA image of Hurricane Florence. 1 world unit = 300 miles, north up.
// Angles grow counter-clockwise, so adding time to them spins the storm the Northern Hemisphere way.
function StormView(canvas, img){
const VS=`#version 300 es
in vec2 a; void main(){ gl_Position=vec4(a,0.,1.); }`;
const FS=`#version 300 es
precision highp float; out vec4 o; const float PI=3.14159265;
uniform vec2 res,sh,mdir,ctr; uniform float sc,T,V,tilt,W,amb,dA,dD,tA,tD,land,sst,erc,size,et,wk; uniform int mode; uniform sampler2D sat;
float h2(vec2 p){ p=fract(p*vec2(123.34,456.21)); p+=dot(p,p+45.32); return fract(p.x*p.y); }
float vn(vec2 p){ vec2 i=floor(p),f=fract(p); f=f*f*(3.-2.*f); return mix(mix(h2(i),h2(i+vec2(1,0)),f.x),mix(h2(i+vec2(0,1)),h2(i+vec2(1,1)),f.x),f.y); }
float fbm(vec2 p){ float s=0.,a=.5; for(int i=0;i<5;i++){ s+=a*vn(p); p=mat2(1.6,1.2,-1.2,1.6)*p; a*=.5; } return s; }
vec2 rot(vec2 p,float a){ float c=cos(a),s=sin(a); return vec2(c*p.x-s*p.y,s*p.x+c*p.y); }
vec3 src(float r,float th){ float rs=.97*pow(r,1.2); vec2 q=rs*vec2(cos(th),sin(th)); return texture(sat,vec2(.5+.5*q.x,.5-.5*q.y)).rgb; }
vec3 spin(vec2 p,float R){                                  // real clouds, counter-clockwise, inner part faster
  float r=length(p)/R, th=atan(p.y,p.x), base=2.*PI/26.*T, s=.62*exp(-r*3.2), a=fract(T/8.), b=fract(T/8.+.5);
  return mix(src(r,th-base-s*(b-.5)*8.),src(r,th-base-s*(a-.5)*8.),1.-abs(2.*a-1.)); }
vec3 ramp5(float t,vec3 a,vec3 b,vec3 c,vec3 d,vec3 e){ t*=4.; return t<1.?mix(a,b,t):t<2.?mix(b,c,t-1.):t<3.?mix(c,d,t-2.):mix(d,e,clamp(t-3.,0.,1.)); }
void main(){
  vec2 p=(gl_FragCoord.xy-res*ctr)/sc; float n=fbm(p*1.9+7.), n2=fbm(p*5.+vec2(T*.02,0.)); float r0=length(p), R=size*(.72+.38*V);
  // dry air mass ahead of the storm, curling in around the circulation
  float curl=1.5*exp(-r0*1.3)*(.3+V); vec2 pw=rot(p,-curl);
  float da=dA*smoothstep(-.10,.40,dot(pw,mdir)-dD+.55*(n-.5));
  // trough arriving from the northwest: cloud band along its front, dry cool air behind it
  vec2 tn=normalize(vec2(-.86,.51)), tp=vec2(-tn.y,tn.x); float x=dot(p,tp), s=dot(p,tn)-tD+.16*x*x+.22*(n-.5);
  float st=fbm(vec2(x*1.1-T*.05,s*7.)), tband=tA*smoothstep(-.42,-.12,s)*(1.-smoothstep(-.02,.20,s))*smoothstep(.18,.62,st+.12);
  float td=tA*smoothstep(.02,.30,s);
  // high cloud canopy: pushed downwind by shear, eaten away on the upwind side
  float u=dot(p,sh), pull=tilt*.46; vec2 c=p-sh*pull; float cu=dot(c,sh); c-=sh*cu*(1.-1./(1.+tilt*(cu>0.?.75:-.25)));
  float ra=length(c)/R; vec3 m=spin(c,R);
  float ec=smoothstep(.50,.80,V)*clamp(1.-tilt*2.2,0.,1.)*clamp(1.-W*1.3,0.,1.);
  m=mix(m,vec3(.80+.2*(n2-.5),.80,.5+.5*(n2-.5)),(1.-ec)*(1.-smoothstep(.07,.20,ra)));      // no eye in the canopy unless it is clear
  float org=smoothstep(.20,.62,V), f=1.-smoothstep(.78,1.02,ra+.12*(m.b-.5));
  float hi=smoothstep(mix(.50,.20,org),mix(.86,.60,org),m.r)*f;
  float cdo=(1.-smoothstep(.10,.44,ra+.22*(n2-.5)))*smoothstep(.16,.42,V); hi=max(hi,cdo*.96);
  vec2 qr=rot(c,-2.*PI/26.*T); hi*=1.-(1.-org)*.95*smoothstep(.36,.60,fbm(qr*3.4+3.));
  hi*=smoothstep(.0,.28,V);
  hi*=mix(1.,smoothstep(-.12,.14,u-.12*tilt+.75*dot(p-sh*u,p-sh*u)-.02+.34*(n2-.5)+.20*(n-.5)),clamp(tilt*1.9,0.,1.));
  // dry slot: a tongue spiraling in toward the center
  float th=atan(p.y,p.x), g=cos(th+2.5*log(r0/R+.04)-2.*PI/60.*T-2.2+.9*(n2-.5)), rin=mix(.95,.03,min(1.,W*1.15));
  float dm=smoothstep(.55-1.0*W,1.15-1.0*W,g)*smoothstep(rin-.05,rin+.16,r0/R)*smoothstep(.02,.22,W)*(1.-smoothstep(1.,1.35,r0/R));
  hi*=1.-dm*min(1.,.55+W); hi*=1.-.30*W*smoothstep(.3,.7,n2);
  hi*=1.-.9*da*smoothstep(.45,1.,ra); hi*=1.-.8*td*smoothstep(.3,.9,ra); hi*=1.-.30*amb*smoothstep(.4,1.,ra);
  // eye
  float re=mix(.075,.05,smoothstep(.7,1.,V))*(1.+.9*smoothstep(.5,1.,erc));
  float rr=r0/R; hi=max(hi,cdo*(1.-ec)*(1.-smoothstep(.06,.12,rr))*(1.-tilt)*(1.-W*.7)); hi*=1.-ec*(1.-smoothstep(re,re+.022,rr));
  if(erc>0.) hi*=1.-(.42+.4*(n2-.5))*sin(PI*erc)*exp(-pow((rr-.18)/.045,2.));
  // low cloud: the swirl you see when shear exposes the center
  vec3 l=spin(p,R*.8); float lines=.5+.5*sin(2.*th+8.*log(r0/R+.03)-2.*PI/13.*T+2.*(n2-.5));
  float low=smoothstep(.42,.8,l.b)*(1.-smoothstep(.5,1.2,rr))*.55+lines*smoothstep(.30,.75,n2+.22)*exp(-rr*4.2)*smoothstep(.03,.07,rr)*1.05;
  low*=smoothstep(.04,.3,V)*(1.-.45*W);
  vec2 drift=p+mdir*T*wk*.02; float cumu=smoothstep(.56,.74,fbm(drift*9.))*smoothstep(.40,.60,fbm(drift*2.1+4.))*(1.-.75*max(da,max(td,amb*.6)));
  low=clamp(max(low,cumu*.6),0.,1.);
  hi=max(hi*(1.-et*.35),tband*.92); float hgt=max(max(m.g,cdo*.95),tband*.62);
  float dry=clamp(max(max(da,td*.9),max(dm*(.45+W*.6),amb*.55*smoothstep(.5,1.1,rr))),0.,1.);
  // land slides in from the west
  float lx=mix(-3.6,2.6,land), lm=smoothstep(.012,-.012,p.x+.35*p.y-lx+.5*(fbm(vec2(p.y*1.3,2.))-.5)+.05*(n2-.5));
  vec3 col;
  if(mode==0){
    vec3 sea=mix(vec3(.055,.13,.22),vec3(.02,.20,.36),sst)*(.86+.28*n); sea+=.012*vn(p*60.+T*.3);
    vec3 gnd=mix(vec3(.17,.27,.13),vec3(.36,.36,.22),smoothstep(.35,.7,fbm(p*4.+9.))); col=mix(sea,gnd,lm);
    col=mix(col,vec3(.70,.54,.33),dry*(.50+.22*n)*(1.-td*.55)); col=mix(col,vec3(.42,.52,.62),td*.22);
    col=mix(col,vec3(.74,.79,.84),low*.72);
    float lit=(spin(c+vec2(.012,-.008),R).r-m.r)*2.2;
    vec3 top=vec3(.95,.965,.985)*(.68+.30*m.r+.22*(m.b-.5)-lit*.35+cdo*.03); if(tband>.01) top=mix(top,vec3(.90,.93,.97)*(.72+.34*st),clamp(tband*1.4-f*hi,0.,1.));
    col=mix(col,top,clamp(hi*1.05,0.,1.));
  } else if(mode==1){
    float cold=clamp(hi*(.30+.78*hgt+.14*(m.b-.5)),0.,1.); float base=mix(.20,.12,sst)+.05*n+lm*.05+low*.10; base-=dry*.05;
    vec3 gr=vec3(mix(base,.80,smoothstep(0.,.52,cold)));
    col=cold<.52?gr:ramp5((cold-.52)/.50,vec3(.30,.62,.90),vec3(.05,.25,.70),vec3(.12,.68,.32),vec3(.98,.84,.15),vec3(.86,.12,.10));
    col=mix(gr,col,smoothstep(.50,.55,cold)); if(cold>.97) col=mix(col,vec3(.25,.02,.05),smoothstep(.97,1.04,hi*(.30+.78*hgt+.14*(m.b-.5))));
  } else {
    float moist=.46-.12*amb+.10*(n-.5)+.24*(1.-smoothstep(.3,1.5,rr))*(V+.2)-dry*.46*(1.-hi*.8)+hi*(.02+.34*hgt+.30*(m.r-.5)+.22*(m.b-.5))+tband*.1; moist=clamp(moist,0.,1.);
    col=ramp5(moist,vec3(.80,.36,.05),vec3(.36,.18,.07),vec3(.30,.33,.38),vec3(.90,.94,.97),vec3(.08,.56,.62));
  }
  o=vec4(col,1.);
}`;
const gl=canvas.getContext('webgl2',{antialias:false,preserveDrawingBuffer:true}); if(!gl) return null;
const sh=(t,s)=>{ const x=gl.createShader(t); gl.shaderSource(x,s); gl.compileShader(x); if(!gl.getShaderParameter(x,gl.COMPILE_STATUS)) throw Error(gl.getShaderInfoLog(x)); return x };
const P=gl.createProgram(); gl.attachShader(P,sh(gl.VERTEX_SHADER,VS)); gl.attachShader(P,sh(gl.FRAGMENT_SHADER,FS)); gl.linkProgram(P); gl.useProgram(P);
gl.bindBuffer(gl.ARRAY_BUFFER,gl.createBuffer()); gl.bufferData(gl.ARRAY_BUFFER,new Float32Array([-1,-1,3,-1,-1,3]),gl.STATIC_DRAW);
const a=gl.getAttribLocation(P,'a'); gl.enableVertexAttribArray(a); gl.vertexAttribPointer(a,2,gl.FLOAT,false,0,0);
gl.bindTexture(gl.TEXTURE_2D,gl.createTexture()); gl.texImage2D(gl.TEXTURE_2D,0,gl.RGB,gl.RGB,gl.UNSIGNED_BYTE,img);
for(const [k,v] of [[gl.TEXTURE_MIN_FILTER,gl.LINEAR],[gl.TEXTURE_MAG_FILTER,gl.LINEAR],[gl.TEXTURE_WRAP_S,gl.CLAMP_TO_EDGE],[gl.TEXTURE_WRAP_T,gl.CLAMP_TO_EDGE]]) gl.texParameteri(gl.TEXTURE_2D,k,v);
const U={}, u=k=>U[k]??=gl.getUniformLocation(P,k);
return {draw(q){ gl.viewport(0,0,canvas.width,canvas.height);
  for(const k in q) Array.isArray(q[k])?gl.uniform2f(u(k),...q[k]):k==='mode'?gl.uniform1i(u(k),q[k]):gl.uniform1f(u(k),q[k]);
  gl.drawArrays(gl.TRIANGLES,0,3); }};
}
