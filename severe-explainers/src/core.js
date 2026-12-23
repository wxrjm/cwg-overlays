'use strict';
const NAVY='#0b1f4d',BLUE='#0a3d91',LITE='#4d8ef0',WARM='#ff8a1c',COLD='#2f7be0',AMBER='#ffb81c',RED='#d92332',GOOD='#1fa35b';
const cl=(x,a=0,b=1)=>x<a?a:x>b?b:x, lerp=(a,b,k)=>a+(b-a)*k, ss=(x,a,b)=>{const k=cl((x-a)/(b-a));return k*k*(3-2*k)}, out=(t,a,d=.5)=>1-(1-cl((t-a)/d))**3,
 pop=(t,a,d=.45)=>{const k=cl((t-a)/d);return k<=0?0:1+2.70158*(k-1)**3+1.70158*(k-1)**2}, fr=x=>x-Math.floor(x), TAU=Math.PI*2;
const rnd=s=>{let a=s*2654435761>>>0;return()=>{a=a+0x6D2B79F5|0;let t=Math.imul(a^a>>>15,1|a);t=t+Math.imul(t^t>>>7,61|t)^t;return((t^t>>>14)>>>0)/4294967296}};
const hex=c=>[1,3,5].map(i=>parseInt(c.slice(i,i+2),16)), rgba=(c,a)=>{const h=hex(c);return`rgba(${h[0]},${h[1]},${h[2]},${a})`}, mix=(a,b,k)=>{a=hex(a);b=hex(b);return'#'+a.map((v,i)=>Math.round(lerp(v,b[i],k)).toString(16).padStart(2,'0')).join('')};
const font=(c,s,w=700)=>{c.font=`${w} ${s}px Poppins`};
function text(c,s,x,y,size,col,al='left',w=700,maxw){font(c,size,w);if(maxw){const m=c.measureText(s).width;if(m>maxw)font(c,size*maxw/m,w)}c.textAlign=al;c.textBaseline='alphabetic';c.fillStyle=col;c.fillText(s,x,y);return c.measureText(s).width}
function rr(c,x,y,w,h,r){c.beginPath();c.roundRect(x,y,w,h,r)}
function pill(c,s,x,y,size,o={}){const{bg='#fff',fg=NAVY,k=1,al='center',edge,pad=.62,w:ww=700}=o;if(k<=.01)return;font(c,size,ww);const w=c.measureText(s).width+size*pad*2+(edge?size*.3:0),h=size*1.62;c.save();c.translate(x,y);c.scale(k,k);const x0=al==='center'?-w/2:al==='right'?-w:0;
 c.save();c.shadowColor='rgba(8,20,50,.28)';c.shadowBlur=16;c.shadowOffsetY=5;c.fillStyle=bg;rr(c,x0,-h/2,w,h,size*.24);c.fill();c.restore();
 if(edge){c.save();rr(c,x0,-h/2,w,h,size*.24);c.clip();c.fillStyle=edge;c.fillRect(x0,-h/2,size*.26,h);c.restore()}
 text(c,s,x0+w/2+(edge?size*.12:0),size*.36,size,fg,'center',ww);c.restore();return w}
function header(c,W,h,title,o={}){const g=c.createLinearGradient(0,0,W,0);g.addColorStop(0,'#062a66');g.addColorStop(1,BLUE);c.fillStyle=g;c.fillRect(0,0,W,h);c.fillStyle=LITE;c.fillRect(0,h-9,W,9);
 const lh=(h-9)*.86,lw=lh*A.logo.width/A.logo.height;c.drawImage(A.logo,W-lw-34,(h-9-lh)/2,lw,lh);
 c.globalAlpha=o.k??1;const sz=o.size||74;text(c,title,(o.x||52)-(1-(o.k??1))*160,(h-9)/2+sz*.355,sz,'#fff','left',700,W-lw-34-52-40);c.globalAlpha=1}
const A={img:{}};
async function loadImg(src){const i=new Image();i.src=src;await i.decode();return i}
// ---------- cloud sequences
const scr={};function scratch(n,w,h){let s=scr[n];if(!s||s.width!==w||s.height!==h){s=scr[n]=document.createElement('canvas');s.width=w;s.height=h}const c=s.getContext('2d');c.setTransform(1,0,0,1,0,0);c.globalAlpha=1;c.globalCompositeOperation='source-over';c.clearRect(0,0,w,h);return[s,c]}
const pick=(n,i)=>A.img[n+String(i).padStart(2,'0')];
// i0,i1 = images, k = blend; draws at (x,y) = ground under the updraft. ox = that point inside the full-size (460/unit) picture
function cloud(c,a,b,k,x,y,sc,ox,al=1,fl){if(!a||al<=.004)return;const r=A.res,w=a.width,h=a.height;const[s,g]=scratch('cl'+w,w,h);
 g.globalAlpha=1-k;g.drawImage(a,0,0);if(b&&k>0){g.globalCompositeOperation='lighter';g.globalAlpha=k;g.drawImage(b,0,0)}
 if(fl&&fl.a>.01){g.globalCompositeOperation='source-atop';g.globalAlpha=1;const G=g.createRadialGradient(fl.x*w,fl.y*h,0,fl.x*w,fl.y*h,h*.62);G.addColorStop(0,`rgba(235,240,255,${.95*fl.a})`);G.addColorStop(.35,`rgba(190,205,255,${.45*fl.a})`);G.addColorStop(1,'rgba(160,180,255,0)');g.fillStyle=G;g.fillRect(0,0,w,h)}
 c.save();c.globalAlpha=al;c.imageSmoothingQuality='high';c.drawImage(s,x-ox*sc,y-640*sc,w/r*sc,h/r*sc);c.restore()}
function plainStorm(c,life,x,y,sc,al=1,fl){const n=A.PN,f=cl(life)*(n-1),i=Math.min(n-1,Math.floor(f));cloud(c,pick('p',i),pick('p',Math.min(n-1,i+1)),f-i,x,y,sc,510,al,fl)}
// grow 0..1, then sec = seconds since mature
function superStorm(c,grow,sec,x,y,sc,al=1,fl){let a,b,k;if(grow<1){const f=grow*A.SG,i=Math.floor(f);a=pick('s',i);b=pick('s',i+1);k=f-i}else{const f=sec*A.LF,i=Math.floor(f);k=f-i;const p=j=>j<A.SX?pick('s',A.SG+j):pick('m',j%A.SL);a=p(i);b=p(i+1)}cloud(c,a,b,k,x,y,sc,465,al,fl)}
function flashAt(t,times,d=.55){for(const q of times){const k=t-q[0];if(k>=0&&k<d)return{x:q[1],y:q[2],a:Math.exp(-k*6)*(k<.09?1:.75)}}return null}
function bolt(c,x0,y0,x1,y1,seed,a){if(a<=.02)return;const r=rnd(seed);let P=[[x0,y0],[x1,y1]],d=Math.abs(y1-y0)*.18;for(let n=0;n<5;n++){const Q=[P[0]];for(let i=1;i<P.length;i++){const p=P[i-1],q=P[i];Q.push([(p[0]+q[0])/2+(r()*2-1)*d,(p[1]+q[1])/2],q)}P=Q;d*=.52}
 c.save();c.lineJoin='round';for(const[w,s,o]of[[22,'#7fb0ff',.2],[10,'#b9d3ff',.4],[3.6,'#fff',1]]){c.beginPath();P.forEach((p,i)=>i?c.lineTo(...p):c.moveTo(...p));c.strokeStyle=s;c.globalAlpha=o*a;c.lineWidth=w;c.stroke()}c.restore()}
// ---------- landscape
function skyland(c,W,H,gy,o={}){const{dark=0,warm=0}=o;const g=c.createLinearGradient(0,0,0,gy);g.addColorStop(0,mix(mix('#2f6fb8','#22406f',dark),'#1f4fa8',warm*.6));g.addColorStop(.6,mix(mix('#8dbbe2','#6d89ab',dark),'#9fb9d8',warm*.5));g.addColorStop(1,mix(mix('#d6e8f5','#b4c4d2',dark),'#ffc48a',warm));c.fillStyle=g;c.fillRect(0,0,W,gy+2)}
function land(c,W,H,gy,dark=0){const r=rnd(4);
 c.fillStyle=mix('#7d9fb8','#5c7488',dark);c.beginPath();c.moveTo(0,gy);for(let x=0;x<=W;x+=20)c.lineTo(x,gy-20-13*Math.sin(x*.0061+1)-8*Math.sin(x*.017));c.lineTo(W,gy);c.fill();
 c.fillStyle=mix('#3d6b52','#2b4a42',dark);c.beginPath();c.moveTo(0,gy+4);for(let x=0;x<=W+12;x+=11)c.lineTo(x,gy-9-r()*11);c.lineTo(W,gy+4);c.fill();
 const g=c.createLinearGradient(0,gy,0,H);g.addColorStop(0,mix('#5a9a63','#3d6f52',dark));g.addColorStop(1,mix('#2f6b4a','#1f4a38',dark));c.fillStyle=g;c.fillRect(0,gy,W,H-gy)}
function house(c,x,y,s){c.save();c.translate(x,y);c.scale(s,s);c.fillStyle='#eef2f8';c.fillRect(-60,-62,120,62);c.fillStyle='#33466f';c.beginPath();c.moveTo(-74,-60);c.lineTo(0,-108);c.lineTo(74,-60);c.fill();c.fillStyle='#ffdf8f';c.fillRect(-44,-46,28,26);c.fillRect(16,-46,28,26);c.fillStyle=BLUE;c.fillRect(-10,-36,20,36);c.restore()}
function pine(c,x,y,s,col='#23503f'){c.fillStyle=col;for(let i=0;i<4;i++){const w=30-i*6,yy=y-(8+i*19)*s;c.beginPath();c.moveTo(x-w*s,yy);c.lineTo(x+w*s,yy);c.lineTo(x,yy-38*s);c.fill()}}
function rainfall(c,x0,x1,y0,y1,t,n,a,slant=.12,seed=1){if(a<=.01)return;const r=rnd(seed),h=y1-y0;c.beginPath();for(let i=0;i<n;i++){const x=lerp(x0,x1,r()),v=700+r()*300,p=(r()*h+v*t)%h;c.moveTo(x-slant*p,y0+p);c.lineTo(x-slant*(p+22),y0+p+22)}c.strokeStyle=`rgba(225,236,255,${a})`;c.lineWidth=2;c.stroke()}
// flowing curved 2D arrow through points (screen space). w = width, chevrons run at speed v
function flow(c,P,w,col,t,o={}){const{a=1,v=150,k=1}=o;if(a<=.01||k<=.02)return;const N=60,pt=u=>{const n=P.length-1,f=cl(u)*n,i=Math.min(n-1,Math.floor(f)),s=f-i,q=j=>P[cl(j,0,n)],h=d=>.5*(2*q(i)[d]+(q(i+1)[d]-q(i-1)[d])*s+(2*q(i-1)[d]-5*q(i)[d]+4*q(i+1)[d]-q(i+2)[d])*s*s+(3*q(i)[d]-q(i-1)[d]-3*q(i+1)[d]+q(i+2)[d])*s**3);return[h(0),h(1)]};
 const L=[],R=[],C=[];let len=0,pr;for(let i=0;i<=N;i++){const p=pt(i/N*k);if(pr)len+=Math.hypot(p[0]-pr[0],p[1]-pr[1]);C.push([...p,len]);pr=p}
 const hd=Math.min(w*1.25,len*.5);let e=C.findIndex(p=>p[2]>=len-hd);e=Math.max(2,e);const nrm=i=>{const p=C[Math.max(0,i-1)],q=C[Math.min(N,i+1)],m=Math.hypot(q[0]-p[0],q[1]-p[1])||1;return[-(q[1]-p[1])/m,(q[0]-p[0])/m]};
 for(let i=0;i<=e;i++){const n=nrm(i),ww=w/2*(.62+.38*i/e);L.push([C[i][0]+n[0]*ww,C[i][1]+n[1]*ww]);R.push([C[i][0]-n[0]*ww,C[i][1]-n[1]*ww])}
 const n=nrm(Math.min(N,e+1)),b=C[e],T=C[N];c.save();c.globalAlpha*=a;c.lineJoin='round';c.beginPath();L.forEach((p,i)=>i?c.lineTo(...p):c.moveTo(...p));c.lineTo(b[0]+n[0]*w,b[1]+n[1]*w);c.lineTo(T[0],T[1]);c.lineTo(b[0]-n[0]*w,b[1]-n[1]*w);R.reverse().forEach(p=>c.lineTo(...p));c.closePath();
 c.strokeStyle='#fff';c.lineWidth=7;c.stroke();c.fillStyle=col;c.fill();c.clip();c.strokeStyle='rgba(255,255,255,.5)';c.lineWidth=w*.13;const gap=w*1.15;
 for(let s=(t*v)%gap;s<len;s+=gap){const i=C.findIndex(p=>p[2]>=s);if(i<1)continue;const m=nrm(i),p=C[i],f=[m[1],-m[0]];c.beginPath();c.moveTo(p[0]+m[0]*w*.3-f[0]*w*.22,p[1]+m[1]*w*.3-f[1]*w*.22);c.lineTo(p[0],p[1]);c.lineTo(p[0]-m[0]*w*.3-f[0]*w*.22,p[1]-m[1]*w*.3-f[1]*w*.22);c.stroke()}c.restore()}
// ---------- 3D: x east, y north, z up
const Cam=o=>{const{yaw=0,pitch=.2,dist=9,at=[0,0,1],f=1300,cx=960,cy=600}=o,sy=Math.sin(yaw),cyw=Math.cos(yaw),sp=Math.sin(pitch),cp=Math.cos(pitch);const F=[sy*cp,cyw*cp,-sp],R=[cyw,-sy,0],U=[sy*sp,cyw*sp,cp],dot=(a,b)=>a[0]*b[0]+a[1]*b[1]+a[2]*b[2];
 const P=p=>{const d=[p[0]-at[0],p[1]-at[1],p[2]-at[2]],z=dot(d,F)+dist,s=f/Math.max(z,.2);return[cx+dot(d,R)*s,cy-dot(d,U)*s,z,s]};P.hor=cy-f*Math.tan(pitch);P.F=F;return P};
const poly=(c,P,pts)=>{c.beginPath();pts.forEach((p,i)=>{const q=P(p);i?c.lineTo(q[0],q[1]):c.moveTo(q[0],q[1])});c.closePath()};
// flat arrow lying in the horizontal plane. dir = heading, radians clockwise from north
function arrow3(c,P,o,dir,len,w,col,t=0,v=1,th=.09,be=0){if(len<=.03)return;w*=Math.min(1,len/(w*2.4));const d=[Math.sin(dir),Math.cos(dir)],cb=Math.cos(be),n=[d[1]*cb,-d[0]*cb,-Math.sin(be)],hl=Math.min(w*1.5,len*.6),g=(a,b,z)=>[o[0]+d[0]*a+n[0]*b,o[1]+d[1]*a+n[1]*b,o[2]+z+n[2]*b];
 const S=z=>[g(0,-w/2,z),g(len-hl,-w/2,z),g(len-hl,-w*1.05,z),g(len,0,z),g(len-hl,w*1.05,z),g(len-hl,w/2,z),g(0,w/2,z)];
 c.lineJoin='round';const dk=mix(col,'#101828',.42);for(let i=0;i<=7;i++){poly(c,P,S(-th+th*i/7));c.fillStyle=c.strokeStyle=dk;c.lineWidth=1.5;c.fill();c.stroke()}
 poly(c,P,S(0));c.fillStyle=col;c.fill();c.strokeStyle='rgba(255,255,255,.9)';c.lineWidth=3;c.stroke();c.save();c.clip();c.strokeStyle='rgba(255,255,255,.6)';const gap=.62;for(let s=fr(t*v/gap)*gap;s<len;s+=gap){const q=[g(s-w*.26,-w*.3,0),g(s,0,0),g(s-w*.26,w*.3,0)].map(P);c.lineWidth=q[1][3]*w*.13;c.beginPath();c.moveTo(q[0][0],q[0][1]);c.lineTo(q[1][0],q[1][1]);c.lineTo(q[2][0],q[2][1]);c.stroke()}c.restore()}
// spin arrow around a vertical axis. ccw as seen from above when s=1
function ring3(c,P,o,R,s,t,col='#fff',w=.14,part){const n=64,a0=t*s*2.2,sp=5.1;const seg=[];for(let i=0;i<=n;i++){const a=a0+s*sp*i/n;seg.push([[o[0]+R*Math.cos(a),o[1]+R*Math.sin(a),o[2]],a])}
 c.save();c.lineCap='round';for(const pass of[0,1])for(let i=0;i<n-3;i++){const p=P(seg[i][0]),q=P(seg[i+1][0]),far=p[2]>P(o)[2];if(part==='back'&&!far||part==='front'&&far)continue;c.globalAlpha=(far?.45:1)*Math.min(1,.15+i/n*1.4);c.strokeStyle=pass?col:NAVY;c.lineWidth=p[3]*w*(pass?1:1.6);c.beginPath();c.moveTo(p[0],p[1]);c.lineTo(q[0],q[1]);c.stroke()}
 const e=seg[n-4],a=e[1],tn=[-Math.sin(a)*s,Math.cos(a)*s],rd=[Math.cos(a),Math.sin(a)],h=w*2.1,b=e[0],far=P(b)[2]>P(o)[2];if(!(part==='back'&&!far||part==='front'&&far)){c.globalAlpha=far?.55:1;poly(c,P,[[b[0]+rd[0]*h,b[1]+rd[1]*h,b[2]],[b[0]+tn[0]*h*1.9,b[1]+tn[1]*h*1.9,b[2]],[b[0]-rd[0]*h,b[1]-rd[1]*h,b[2]]]);c.fillStyle=col;c.strokeStyle=NAVY;c.lineWidth=5;c.lineJoin='round';c.stroke();c.fill()}c.restore()}
function endcard(c,W,H,t,lines){const k=ss(t,0,.6);if(k<=0)return;const h=lerp(150,H,k),g=c.createLinearGradient(0,0,W,0);g.addColorStop(0,'#062a66');g.addColorStop(1,BLUE);c.fillStyle=g;c.fillRect(0,0,W,h);if(h<H-3){c.fillStyle=LITE;c.fillRect(0,h-9,W,9)}
 if(k>.55){const q=Math.max(.01,pop(t,.4,.5)),lw=600,lh=lw*A.logo.height/A.logo.width;c.save();c.translate(W/2,330);c.scale(q,q);c.drawImage(A.logo,-lw/2,-lh/2,lw,lh);c.restore();lines.forEach((s,i)=>{const kk=out(t,.65+i*.15);c.globalAlpha=kk;text(c,s,W/2,725+i*138+(1-kk)*50,112,'#fff','center',700,W-160);c.globalAlpha=1})}}
