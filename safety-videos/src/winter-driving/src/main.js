import {T,ss} from './kit.js';
import {SCENES} from './scenes.js';
import {hud} from './hud.js';
const W=1920,H=1080,Y=150,cv=document.getElementById('c'),g=cv.getContext('2d');
const R=new T.WebGLRenderer({antialias:false,preserveDrawingBuffer:true,powerPreference:'high-performance'});R.setPixelRatio(1);R.setSize(W,H-Y,false);R.shadowMap.enabled=true;R.shadowMap.type=T.PCFSoftShadowMap;R.toneMapping=T.NeutralToneMapping;window.R=R;
const RT=new T.WebGLRenderTarget(W,H-Y,{type:T.UnsignedByteType,colorSpace:T.SRGBColorSpace,depthBuffer:true,generateMipmaps:false,minFilter:T.LinearFilter,magFilter:T.LinearFilter}),
 PS=new T.Scene(),PC=new T.OrthographicCamera(-1,1,1,-1,0,1);const pm=new T.ShaderMaterial({vertexShader:'varying vec2 u;void main(){u=uv;gl_Position=vec4(position.xy,0.,1.);}',depthTest:false,depthWrite:false,uniforms:{t:{value:null},r:{value:new T.Vector2(1/W,1/(H-Y))}},fragmentShader:`varying vec2 u;uniform sampler2D t;uniform vec2 r;float l(vec3 c){return dot(c,vec3(.299,.587,.114));}
void main(){vec3 m=texture2D(t,u).rgb;float M=l(m),a=l(texture2D(t,u+vec2(-1,-1)*r).rgb),b=l(texture2D(t,u+vec2(1,-1)*r).rgb),c=l(texture2D(t,u+vec2(-1,1)*r).rgb),d=l(texture2D(t,u+vec2(1,1)*r).rgb);float mn=min(M,min(min(a,b),min(c,d))),mx=max(M,max(max(a,b),max(c,d)));
if(mx-mn<max(.03,mx*.07)){gl_FragColor=vec4(m,1.);return;}vec2 D=vec2(-((a+b)-(c+d)),((a+c)-(b+d)));float q=max((a+b+c+d)*.25*.125,1./128.);D=clamp(D/(min(abs(D.x),abs(D.y))+q),-8.,8.)*r;
vec3 A=.5*(texture2D(t,u+D*(1./3.-.5)).rgb+texture2D(t,u+D*(2./3.-.5)).rgb),B=A*.5+.25*(texture2D(t,u-D*.5).rgb+texture2D(t,u+D*.5).rgb);float lb=l(B);gl_FragColor=vec4(lb<mn||lb>mx?A:B,1.);}`});const pq=new T.Mesh(new T.PlaneGeometry(2,2),pm);pq.frustumCulled=false;PS.add(pq);
RT.isXRRenderTarget=true;
const C={};let logo;
window.ready=(async()=>{await document.fonts.load('700 40px Poppins');logo=new Image();logo.src='logo.png';await logo.decode()})();
window.info=()=>SCENES.map(s=>[s.id,s.d]);
window.frame=(i,t,q=.94)=>{const s=SCENES[i];let o={};const b=s.flat&&t<.62?i-1:i,S0=SCENES[b],v=S0.flat?0:C[b]||(C[b]=S0.make(R));if(v){o=v.upd(b<i?S0.d+t:t)||{};v.cam.aspect=W/(H-Y);v.cam.updateProjectionMatrix();if(v.S.follow)v.S.follow(v.cam.position);v.S.traverse(k=>{if(k.material&&k.material.uniforms&&k.material.uniforms.uH)k.material.uniforms.uH.value=(H-Y)/(2*Math.tan(v.cam.fov*Math.PI/360))});R.toneMappingExposure=v.exp||1;R.setRenderTarget(RT);R.render(v.S,v.cam);R.setRenderTarget(null);pm.uniforms.t.value=RT.texture;R.render(PS,PC);g.drawImage(R.domElement,0,Y)}else{g.fillStyle='#062a66';g.fillRect(0,0,W,H)}
 const pr=p=>{const q=new T.Vector3(...p).project(v.cam);return[(q.x+1)/2*W,Y+(1-q.y)/2*(H-Y),q.z]};hud(g,s,i,t,SCENES,logo,o,pr);return cv.toDataURL('image/jpeg',q)};
