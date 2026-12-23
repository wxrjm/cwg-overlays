import * as T from 'three';
import {RoundedBoxGeometry} from 'three/examples/jsm/geometries/RoundedBoxGeometry.js';
import {mergeGeometries} from 'three/examples/jsm/utils/BufferGeometryUtils.js';
export {T,RoundedBoxGeometry,mergeGeometries};
export const cl=(x,a=0,b=1)=>x<a?a:x>b?b:x, ss=(t,a,b)=>{const k=cl((t-a)/(b-a));return k*k*(3-2*k)}, lerp=(a,b,k)=>a+(b-a)*k;
export const out=(t,a,d=.5)=>1-(1-cl((t-a)/d))**3, pop=(t,a,d=.45)=>{const k=cl((t-a)/d);if(k<=0)return 0;const c=1.70158;return 1+(c+1)*(k-1)**3+c*(k-1)**2};
export function rng(s){return()=>{s|=0;s=s+0x6D2B79F5|0;let t=Math.imul(s^s>>>15,1|s);t=t+Math.imul(t^t>>>7,61|t)^t;return((t^t>>>14)>>>0)/4294967296}}
const h2=(x,y)=>{let n=Math.sin(x*127.1+y*311.7)*43758.5453;return n-Math.floor(n)};
export function vn(x,y){const i=Math.floor(x),j=Math.floor(y);let u=x-i,v=y-j;u=u*u*(3-2*u);v=v*v*(3-2*v);return lerp(lerp(h2(i,j),h2(i+1,j),u),lerp(h2(i,j+1),h2(i+1,j+1),u),v)}
export const fbm=(x,y,o=4)=>{let a=.5,s=0;for(let i=0;i<o;i++){s+=a*vn(x,y);x=x*2.03+7.1;y=y*2.03+3.7;a*=.5}return s};
export const NOISEP=`float h21(vec2 p){vec3 q=fract(vec3(p.xyx)*.1031);q+=dot(q,q.yzx+33.33);return fract((q.x+q.y)*q.z);}
float vn(vec2 p){vec2 i=floor(p),f=fract(p);f=f*f*(3.-2.*f);return mix(mix(h21(i),h21(i+vec2(1,0)),f.x),mix(h21(i+vec2(0,1)),h21(i+vec2(1,1)),f.x),f.y);}
float fb(vec2 p){return .5*vn(p)+.25*vn(p*2.03+7.)+.125*vn(p*4.1+3.)+.0625*vn(p*8.3+1.);}`;
export const NOISE=`uniform sampler2D uN;float h21(vec2 p){vec3 q=fract(vec3(p.xyx)*.1031);q+=dot(q,q.yzx+33.33);return fract((q.x+q.y)*q.z);}
float vn(vec2 p){return texture2D(uN,p/32.).g;}float fb(vec2 p){return texture2D(uN,p/32.).r;}vec2 fbd(vec2 p){return (texture2D(uN,p/32.).ba-.5)*8.;}`;
export const uN={value:(()=>{const n=1024,P=32,r=rng(77),D=new Uint8Array(n*n*4),F=new Float32Array(n*n),pt=[1,2,4,8].map(k=>Float32Array.from({length:(P*k)**2},()=>r()));const at=(o,x,y)=>{const m=P*(1<<o),i=Math.floor(x),j=Math.floor(y);let u=x-i,v=y-j;u=u*u*(3-2*u);v=v*v*(3-2*v);const q=(a,b)=>pt[o][((b%m+m)%m)*m+((a%m+m)%m)];return (q(i,j)*(1-u)+q(i+1,j)*u)*(1-v)+(q(i,j+1)*(1-u)+q(i+1,j+1)*u)*v};
 for(let j=0;j<n;j++)for(let i=0;i<n;i++){const x=i/n*P,y=j/n*P,k=j*n+i,a=at(0,x,y);F[k]=.5*a+.25*at(1,x*2,y*2)+.125*at(2,x*4,y*4)+.0625*at(3,x*8,y*8);D[k*4]=F[k]*255;D[k*4+1]=a*255}
 const e=n/P;for(let j=0;j<n;j++)for(let i=0;i<n;i++){const k=j*n+i,dx=(F[j*n+(i+1)%n]-F[k])*e,dy=(F[((j+1)%n)*n+i]-F[k])*e;D[k*4+2]=Math.max(0,Math.min(255,(dx/8+.5)*255));D[k*4+3]=Math.max(0,Math.min(255,(dy/8+.5)*255))}
 const t=new T.DataTexture(D,n,n);t.wrapS=t.wrapT=T.RepeatWrapping;t.minFilter=T.LinearMipmapLinearFilter;t.magFilter=T.LinearFilter;t.generateMipmaps=true;t.needsUpdate=true;return t})()};
export function pchip(P){const n=P.length,x=P.map(p=>p[0]),y=P.map(p=>p[1]),d=[],m=[];for(let i=0;i<n-1;i++)d[i]=(y[i+1]-y[i])/(x[i+1]-x[i]);m[0]=d[0];m[n-1]=d[n-2];
 for(let i=1;i<n-1;i++)m[i]=d[i-1]*d[i]<=0?0:2*d[i-1]*d[i]/(d[i-1]+d[i]);
 return q=>{if(q<=x[0])return y[0];if(q>=x[n-1])return y[n-1];let i=0;while(q>x[i+1])i++;const h=x[i+1]-x[i],t=(q-x[i])/h,a=t*t*t,b=t*t;return(2*a-3*b+1)*y[i]+(a-2*b+t)*h*m[i]+(3*b-2*a)*y[i+1]+(a-b)*h*m[i+1]}}
export const M=(c,r=.8,m=0,o={})=>new T.MeshStandardMaterial({color:c,roughness:r,metalness:m,...o});
export function mesh(g,m,x=0,y=0,z=0,p=null,sh=true){const o=new T.Mesh(g,m);o.position.set(x,y,z);o.castShadow=sh;o.receiveShadow=true;if(p)p.add(o);return o}
export const rbox=(w,h,d,r=.03)=>new RoundedBoxGeometry(w,h,d,3,Math.min(r,w/2.01,h/2.01,d/2.01));
export function rod(a,b,r,m,p,r2=r){const A=new T.Vector3(...a),B=new T.Vector3(...b),L=A.distanceTo(B),o=mesh(new T.CylinderGeometry(r2,r,L,14),m,0,0,0,p);o.position.copy(A).add(B).multiplyScalar(.5);o.quaternion.setFromUnitVectors(new T.Vector3(0,1,0),B.sub(A).normalize());return o}
/* ---------- the car: one lofted shell, painted in object space ---------- */
const top=pchip([[-2.24,.60],[-2.19,.70],[-2.05,.79],[-1.7,.865],[-1.2,.93],[-.98,.965],[-.62,1.19],[-.28,1.375],[.05,1.45],[.5,1.475],[.95,1.45],[1.3,1.36],[1.62,1.17],[1.84,1.06],[2.08,1.035],[2.19,.97],[2.26,.84]]),
 belt=pchip([[-2.24,.56],[-2.19,.64],[-2.05,.71],[-1.2,.85],[-.98,.90],[0,.935],[1.2,.965],[1.84,.985],[2.08,.96],[2.19,.90],[2.26,.80]]),
 bot=pchip([[-2.24,.34],[-2.1,.24],[-1.6,.2],[1.6,.21],[2.1,.29],[2.26,.42]]),
 wid=pchip([[-2.24,.62],[-2.19,.74],[-2.05,.83],[-1.7,.885],[-1.2,.905],[0,.90],[1.2,.915],[1.8,.89],[2.08,.845],[2.19,.79],[2.26,.68]]),
 rf=pchip([[-2.24,.86],[-1.2,.88],[-.98,.87],[-.28,.70],[.3,.665],[1.0,.675],[1.62,.79],[1.84,.86],[2.26,.88]]);
export function carGeo(){
 const NZ=150,pos=[],seg=[],idx=[];let NR=0;
 for(let i=0;i<=NZ;i++){let u=i/NZ,z=-2.24+4.5*(u<.12?u*u/.12*.5+u*.5:u>.88?1-((1-u)**2/.12*.5+(1-u)*.5):u);
  const t=top(z),b=bot(z),w=wid(z),bl=Math.min(belt(z),t-.03),r=w*rf(z),g=t-bl,h=bl-b;
  const P=[[0,b,0],[w*.86,b,.15],[w*.955,b+h*.10,.25],[w*.992,b+h*.32,.42],[w,b+h*.56,.6],[w*.99,b+h*.74,.74],[w*.985,b+h*.78,.77],[w*.965,b+h*.94,.93],[w*.935,bl,1],[lerp(w*.93,r,.5)+g*.03,bl+g*.44,1.5],[r+g*.02,bl+g*.80,1.86],[r*.95,bl+g*.90,2],[r*.8,bl+g*.965,2.3],[r*.45,bl+g*.992,2.65],[0,t,3]];
  const S=[];P.forEach((p,k)=>{if(k){const q=P[k-1],n=k==8||k==9||k==10?5:3;for(let j=0;j<n;j++)S.push([0,1,2].map(c=>lerp(q[c],p[c],j/n)))}});S.push(P[P.length-1]);
  const R=[...S,...S.slice(1,-1).reverse().map(p=>[-p[0],p[1],p[2]])];NR=R.length;R.forEach(p=>{pos.push(p[0],p[1],z);seg.push(p[2],g)})}
 for(let i=0;i<NZ;i++)for(let j=0;j<NR;j++){const a=i*NR+j,b=i*NR+(j+1)%NR,c=a+NR,d=b+NR;idx.push(a,b,c,b,d,c)}
 for(const [i,f] of [[0,0],[NZ,1]]){const c=pos.length/3;let my=0;for(let j=0;j<NR;j++)my+=pos[(i*NR+j)*3+1];pos.push(0,my/NR,f?2.265:-2.245);seg.push(.6,.03);for(let j=0;j<NR;j++){const a=i*NR+j,b=i*NR+(j+1)%NR;f?idx.push(a,b,c):idx.push(b,a,c)}}
 const g=new T.BufferGeometry();g.setAttribute('position',new T.Float32BufferAttribute(pos,3));g.setAttribute('aS',new T.Float32BufferAttribute(seg,2));g.setIndex(idx);g.computeVertexNormals();return g}
let CG;
export function makeCar({color='#0f55c4',snow=.35}={}){
 CG=CG||carGeo();const car=new T.Group(),U={uPaint:{value:new T.Color(color)},uSnow:{value:snow},uHead:{value:0},uTail:{value:.25},uBrake:{value:0},uHazR:{value:0},uDome:{value:0},uDirt:{value:.5}};
 const m=new T.MeshStandardMaterial({color:'#fff',roughness:.3,metalness:.35,envMapIntensity:1.7});
 m.onBeforeCompile=s=>{Object.assign(s.uniforms,U,{uN});
  s.vertexShader=s.vertexShader.replace('#include <common>','#include <common>\nattribute vec2 aS;varying vec2 vS;varying vec3 vP;varying vec3 vON;').replace('#include <begin_vertex>','#include <begin_vertex>\nvS=aS;vP=position;vON=normal;');
  s.fragmentShader=s.fragmentShader.replace('#include <common>','#include <common>\nvarying vec2 vS;varying vec3 vP;varying vec3 vON;uniform vec3 uPaint;uniform float uSnow,uHead,uTail,uBrake,uHazR,uDome,uDirt;float gR;vec3 gE;'+NOISE+`
float bx(float v,float a,float b,float e){return smoothstep(a-e,a+e,v)*(1.-smoothstep(b-e,b+e,v));}`)
  .replace('#include <color_fragment>',`
   vec3 p=vP;float ax=abs(p.x),e=.006;vec3 N=normalize(vON);gE=vec3(0);gR=.28;
   if(ax>.5&&(length(p.yz-vec2(.34,-1.36))<.405||length(p.yz-vec2(.34,1.36))<.405))discard;
   vec3 c=uPaint;float g=vS.y,s=vS.x;
   // seams
   float L=0.;if(s>.18&&s<1.05&&ax>.6){L=max(bx(p.z,-.80,-.788,.003),max(bx(p.z,.262,.274,.003),bx(p.z,1.12,1.132,.003)*step(.62,p.y)));L*=step(.30,p.y);}
   if(s>1.99&&p.z<-1.02)L=max(L,bx(ax,.735,.747,.003)*step(-2.0,p.z)); if(s>1.99&&p.z>1.74&&p.z<2.1)L=max(L,bx(ax,.70,.71,.003));
   if(p.z>2.08&&ax<.7)L=max(L,bx(p.y,.60,.612,.003));
   c=mix(c,uPaint*.12,L*.9);
   // lower cladding
   float cd=1.-smoothstep(.335,.345,p.y);c=mix(c,vec3(.022,.024,.028),cd);gR=mix(gR,.75,cd);
   // glass
   float gl=0.;
   if(s>1.&&s<2.&&g>.10){float q=s-1.;float z0=-.70+.50*q*1.05,z1=1.42-.36*q;gl=bx(q,.10,.90,.02)*bx(p.z,z0,z1,.008)*(1.-bx(p.z,.235,.305,.006))*(1.-bx(p.z,1.0,1.045,.006));}
   if(s>1.93&&p.z>-.945&&p.z<-.27)gl=max(gl,bx(ax,-1.,(s>2.?1.:0.)*mix(.76,.575,(p.z+.945)/.675),.008)*bx(p.z,-.93,-.285,.006));
   if(s>1.93&&p.z>1.16&&p.z<1.72)gl=max(gl,(s>2.?1.:0.)*bx(ax,-1.,mix(.55,.67,(p.z-1.16)/.56),.008)*bx(p.z,1.18,1.70,.006));
   c=mix(c,vec3(.018,.024,.032),gl);gR=mix(gR,.06,gl);
   float hd=0.;if(p.z>1.1&&s>1.93){hd=max(1.-smoothstep(.95,1.05,length((p.xy-vec2(-.33,1.29))/vec2(.095,.10))),0.);hd=max(hd,1.-smoothstep(.95,1.05,length((p.xy-vec2(-.33,1.08))/vec2(.20,.12))));}else if(s<2.){hd=1.-smoothstep(.95,1.05,length((p.zy-vec2(.10,1.24))/vec2(.095,.115)));hd=max(hd,1.-smoothstep(.95,1.05,length((p.zy-vec2(.12,1.0))/vec2(.15,.13))));hd=max(hd,step(.0,p.z-.335)*(1.-smoothstep(.95,1.05,length((p.zy-vec2(.38,1.10))/vec2(.07,.22)))));}
   gE+=gl*uDome*vec3(1.,.55,.20)*(.40+.45*smoothstep(.95,1.42,p.y))*(1.-hd*.93);
   // front: lamps, grille
   if(p.z<-1.72){float hl=bx(p.y,.60,.715-.10*smoothstep(.45,.8,ax)*0.,.006)*bx(ax,.44,.86,.008)*step(p.z,-1.80);
    c=mix(c,vec3(.75,.8,.85),hl);gR=mix(gR,.1,hl);gE+=hl*uHead*vec3(1.,.95,.82)*2.2*smoothstep(.75,.5,ax);gE+=hl*uHazR*vec3(1.,.30,.0)*1.3*smoothstep(.62,.76,ax);
    float gr=bx(p.y,.38,.57,.006)*bx(ax,-1.,.50,.008)*step(p.z,-2.05);c=mix(c,vec3(.02)+.05*step(.6,fract(p.y*28.)),gr);gR=mix(gR,.5,gr);
    float lg=bx(p.y,.585,.655,.004)*bx(ax,-1.,.035,.004)*step(p.z,-2.05);c=mix(c,vec3(.7),lg);}
   // rear: lamps, plate
   if(p.z>1.88){float tl=bx(p.y,.735,.89,.006)*bx(ax,.42,.90,.008)*step(1.98,p.z+.12*smoothstep(.7,.85,ax));
    c=mix(c,vec3(.42,.01,.015),tl);gR=mix(gR,.12,tl);gE+=tl*vec3(1.,.035,.02)*(uTail*1.1+uBrake*1.1)*(.6+.4*step(.4,fract(p.y*26.)));
    float am=tl*bx(ax,.66,.90,.01);gE+=am*uHazR*vec3(1.,.27,.0)*1.3;
    float pl=bx(p.y,.625,.73,.004)*bx(ax,-1.,.155,.004)*step(2.1,p.z);c=mix(c,vec3(.80,.84,.88)-.6*bx(p.y,.655,.70,.003)*step(.35,fract(p.x*24.))*step(ax,.12),pl);gR=mix(gR,.5,pl);
    float rf_=bx(p.y,.40,.43,.004)*bx(ax,.5,.75,.006)*step(2.0,p.z);c=mix(c,vec3(.4,.02,.02),rf_);}
   // road grime, then settled snow
   float gm=uDirt*(1.-smoothstep(.2,.72,p.y))*smoothstep(.3,.75,fb(p.zy*5.+p.x*3.)+.18);c=mix(c,vec3(.62,.65,.70),gm*.75*(1.-gl));gR=mix(gR,.9,gm);
   float up=smoothstep(.55,.9,N.y+.35*(fb(p.xz*4.)-.45)),sn=up*smoothstep(1.02-uSnow,1.1-uSnow,fb(p.xz*2.2+4.)*.75+.30+.12*fb(p.xz*14.))*(1.-gl*smoothstep(.9,.6,uSnow));c=mix(c,vec3(.90,.93,.97),sn);gR=mix(gR,.95,sn);gE*=1.-sn*.8;
   diffuseColor.rgb=c;`)
  .replace('#include <roughnessmap_fragment>','float roughnessFactor=gR;').replace('#include <emissivemap_fragment>','totalEmissiveRadiance+=gE;')};
 m.customProgramCacheKey=()=>'car';mesh(CG,m,0,0,0,car);
 const blk=M('#0b0c0e',.95),trim=M('#15171a',.7);mesh(new T.BoxGeometry(1.24,.52,4.0),blk,0,.52,0,car,false);
 for(const s of[-1,1])for(const z of[-1.36,1.36]){const o=mesh(new T.TorusGeometry(.415,.028,8,40,Math.PI*1.12),trim,s*.885,.34,z,car);o.rotation.set(0,Math.PI/2,0);o.rotateZ(-Math.PI*.06)}
 const pm=M(color,.3,.15);for(const s of[-1,1]){const k=mesh(rbox(.20,.125,.10,.045),pm,s*1.0,1.0,-.60,car);mesh(rbox(.10,.03,.05,.012),trim,s*.93,.95,-.60,car);for(const z of[.12,.99])mesh(rbox(.028,.028,.17,.012),M('#c9d1da',.3,.6),s*.893,.80,z,car)}
 rod([-.3,1.462,.75],[-.3,1.60,.92],.006,trim,car);
 const pipe=mesh(new T.CylinderGeometry(.042,.042,.22,24,1,true),M('#c4c9cf',.25,.9,{side:T.DoubleSide}),.52,.285,2.18,car);pipe.rotation.x=Math.PI/2;mesh(new T.CircleGeometry(.04,20),M('#050505',1),.52,.285,2.2,car);
 const tire=M('#16181b',.92),rim=M('#aab2bb',.35,.75),W=[];
 for(const z of[-1.36,1.36])for(const s of[-1,1]){const st=new T.Group(),sp=new T.Group();st.position.set(s*.775,.34,z);st.add(sp);car.add(st);
  const pts=[[.21,-.11],[.30,-.115],[.335,-.09],[.342,-.04],[.342,.04],[.335,.09],[.30,.115],[.21,.11]].map(p=>new T.Vector2(...p)),tg=new T.LatheGeometry(pts,44);tg.rotateZ(Math.PI/2);mesh(tg,tire,0,0,0,sp);
  for(let i=0;i<34;i++){const a=i/34*6.2832,b=mesh(new T.BoxGeometry(.19,.012,.022),tire,0,Math.sin(a)*.343,Math.cos(a)*.343,sp,false);b.rotation.x=-a}
  const hub=mesh(new T.CylinderGeometry(.222,.222,.10,40,1,true),M('#7f8790',.4,.8,{side:T.DoubleSide}),s*.05,0,0,sp);hub.rotation.z=Math.PI/2;const bk=mesh(new T.CircleGeometry(.215,32),M('#1b1d21',.8),s*.02,0,0,sp);bk.rotation.y=s*Math.PI/2;
  for(let i=0;i<5;i++){const a=i/5*6.2832;for(const d of[-.13,.13]){const q=a+d;rod([s*.095,0,0],[s*.085,Math.sin(q)*.21,Math.cos(q)*.21],.017,rim,sp,.013)}}const cp=mesh(new T.CylinderGeometry(.045,.05,.03,20),rim,s*.105,0,0,sp);cp.rotation.z=Math.PI/2;W.push({st,sp,s,z})}
 car.userData={U,W,steer:a=>W.forEach(w=>{if(w.z<0)w.st.rotation.y=a}),roll:d=>W.forEach(w=>w.sp.rotation.x=-d/.342)};
 // soft contact shadow
 const sh=new T.Mesh(new T.PlaneGeometry(3.1,5.9),new T.ShaderMaterial({transparent:true,depthWrite:false,uniforms:{a:{value:.62}},vertexShader:'varying vec2 u;void main(){u=uv*2.-1.;gl_Position=projectionMatrix*modelViewMatrix*vec4(position,1.);}',fragmentShader:'varying vec2 u;uniform float a;void main(){vec2 q=max(abs(u)-vec2(.42,.66),0.)/vec2(.58,.34);float k=1.-smoothstep(0.,1.,length(q));gl_FragColor=vec4(.02,.035,.07,a*k*k);}'}));sh.rotation.x=-Math.PI/2;sh.position.y=.022;sh.renderOrder=3;car.add(sh);car.userData.sh=sh;return car}
/* ---------- soft sprites: falling snow, spray, exhaust ---------- */
const SPV='attribute float aZ;attribute float aA;varying float vA;uniform float uH,uM;void main(){vec4 m=modelViewMatrix*vec4(position,1.);gl_Position=projectionMatrix*m;gl_PointSize=min(aZ*uH/max(-m.z,.05),190.);vA=aA*smoothstep(.12,.7,-m.z)*(1.-uM*smoothstep(12.,34.,gl_PointSize));}',
 SPF='varying float vA;uniform vec3 uC;void main(){float d=length(gl_PointCoord-.5)*2.;float k=smoothstep(1.,.15,d);if(k<=0.)discard;gl_FragColor=vec4(uC,vA*k);}';
export function sprites(n,color='#ffffff'){const g=new T.BufferGeometry();for(const[k,c]of[['position',3],['aZ',1],['aA',1]])g.setAttribute(k,new T.BufferAttribute(new Float32Array(n*c),c).setUsage(T.DynamicDrawUsage));
 const m=new T.ShaderMaterial({transparent:true,depthWrite:false,vertexShader:SPV,fragmentShader:SPF,uniforms:{uH:{value:900},uM:{value:0},uC:{value:new T.Color(color)}}}),p=new T.Points(g,m);p.frustumCulled=false;p.renderOrder=6;
 p.set=(i,x,y,z,s,a)=>{const P=g.attributes.position.array;P[i*3]=x;P[i*3+1]=y;P[i*3+2]=z;g.attributes.aZ.array[i]=s;g.attributes.aA.array[i]=a};p.done=()=>{for(const k in g.attributes)g.attributes[k].needsUpdate=true};p.n=n;return p}
export function snowfall(n,{wind=[1.2,-2.2,.6],box=[34,16,34],size=.032,a=.9,color='#ffffff'}={}){const p=sprites(n,color),r=rng(9);p.material.uniforms.uM.value=.93;const B=Array.from({length:n},()=>[r()*box[0],r()*box[1],r()*box[2],.6+r()*.9,r()*6.28]);
 p.upd=(t,c)=>{const w=(v,m)=>((v%m)+m)%m;for(let i=0;i<n;i++){const b=B[i],q=b[4];p.set(i,c.x-box[0]/2+w(b[0]+wind[0]*b[3]*t+.25*Math.sin(t*1.3+q)-c.x,box[0]),c.y-box[1]/2+w(b[1]+wind[1]*b[3]*t-c.y,box[1]),c.z-box[2]/2+w(b[2]+wind[2]*b[3]*t+.25*Math.cos(t*1.1+q)-c.z,box[2]),size*(.6+b[3]*.5),a)}p.done()};return p}
