'use strict';
// The SLIM scene: everything on screen follows from which of the four ingredients are checked
const KEYS=['S','L','I','M'],ROWS=[['S','SHEAR','Winds change with height'],['L','LIFT','A push to get air rising'],['I','INSTABILITY','Warm air keeps rising'],['M','MOISTURE','Fuel for the storm']];
function verdict(o){const n=KEYS.filter(k=>o[k]).length,need=ROWS.filter(r=>!o[r[0]]).map(r=>r[1].toLowerCase());
 if(!n)return['NO STORM','Check off the ingredients',0];if(n===4)return['SEVERE STORM POSSIBLE','Tilted, organized, longer-lasting',3];
 if(o.L&&o.I&&o.M)return['ORDINARY STORM','No shear, so it rains itself out',2];if(o.M&&o.L)return['CLOUDS AND RAIN','Stable air won’t tower up',1];
 if(o.M&&o.I)return['NO STORM YET','Nothing to lift the air',0];if(o.L&&o.I)return['NO STORM','Too dry to build clouds',0];
 return['NO STORM','Still need '+need.join(need.length>2?', ':' and '),0]}
class Slim{constructor(){this.on={S:0,L:0,I:0,M:0};this.w={S:0,L:0,I:0,M:0};this.chg={S:-9,L:-9,I:-9,M:-9};this.t=0;this.up=0;this.sup=0;this.life=0;this.grow=0;this.sec=0;this.al=0;this.dk=0;this.rain=0;this.v=verdict(this.on);this.vt=-9;this.fa=[];this.nf=0}
 set(k,v){if(this.on[k]===v)return;this.on[k]=v;this.chg[k]=this.t;const n=verdict(this.on);this.v=n;this.vt=this.t}
 step(dt){const o=this.on;this.t+=dt;for(const k of KEYS)this.w[k]+=cl(o[k]-this.w[k],-dt/.9,dt/.9);
  const st=o.L&&o.I&&o.M,sv=st&&o.S;
  if(st){if(this.al<=.01){this.grow=this.life=this.sec=0;this.sup=sv?1:0}this.al=Math.min(1,this.al+dt/.5)}else this.al=Math.max(0,this.al-dt/1.4);
  this.sup=cl(this.sup+(sv?1:-1)*dt/1.3*(st?1:0));
  if(sv){if(this.sup<=dt*1.4&&this.life>0)this.grow=Math.max(this.grow,cl(this.life/.42)*(this.life>.75?0:1));this.grow=Math.min(1,this.grow+dt/4.5);if(this.grow>=1)this.sec+=dt;this.life=Math.min(.45,this.grow*.42)}
  else if(this.al>0){this.life+=dt/12;if(this.life>=1){this.life=st?0:1}this.grow=cl(this.life/.42)*(this.life>.75?0:1);this.sec=0}
  const big=Math.max(this.sup*ss(this.grow,.3,1),(1-this.sup)*ss(this.life,.2,.42)*(1-ss(this.life,.65,.95)))*this.al;this.big=big;this.dk+=cl(big-this.dk,-dt/1.5,dt/1.5);
  this.rain+=cl((o.L&&o.M&&!o.I?1:0)-this.rain,-dt/1.2,dt/1.2);this.up=ss(this.al,0,1);
  this.nf-=dt;if(big>.85&&this.nf<0){const h=fr(Math.sin(this.t*91.7)*4375.5);this.fa.push([this.t,.3+.25*h,.35+.4*fr(h*7.3),h>.45?1:0,Math.floor(h*999)]);if(this.fa.length>6)this.fa.shift();this.nf=(this.sup>.5?1.5:2.6)+h*1.8}}
 draw(c,W,H,o={}){const{w,t}=this,gy=H-(o.gb||150),z=Math.min(W/1220,gy/760),cx=W*(o.cx||.40),st=this.al,sc=z*1.03,dk=this.dk,E=k=>ss(w[k],0,1),S=E('S'),L=E('L'),I=E('I'),M=E('M');
  c.save();skyland(c,W,H,gy,{dark:dk*.75});
  // instability: warm below, cold above
  if(I>0){const a=I*(1-.75*dk),g=c.createLinearGradient(0,0,0,gy);g.addColorStop(0,rgba('#1237a0',.55*a));g.addColorStop(.42,rgba('#3a6fd0',.12*a));g.addColorStop(.6,rgba('#ffb060',.10*a));g.addColorStop(1,rgba('#ff7a1c',.62*a));c.fillStyle=g;c.fillRect(0,0,W,gy)}
  // steady fair-weather drift
  const fw=(1-st)*(1-this.rain)*(.35+.65*M);if(fw>.02&&M>.02)for(let i=0;i<3;i++){const im=A.img['c'+i];if(!im)continue;const x=((i*.41+.08+t*.006)%1.3-.18)*W,s=z*(.62-.1*i);c.globalAlpha=fw*M*.95;c.drawImage(im,x,gy-(235+i*62)*z-im.height/A.res*s*.5,im.width/A.res*s,im.height/A.res*s)}c.globalAlpha=1;
  // layer cloud and steady rain
  if(this.rain>.01&&A.img.layer){const im=A.img.layer,s=W*1.12/(im.width/A.res),k=ss(this.rain,0,1);c.globalAlpha=k;c.drawImage(im,-W*.06+Math.sin(t*.1)*14,gy-(296)*Math.max(s,z)-20*z,W*1.12,im.height/A.res*Math.max(s,z)+22*z);c.globalAlpha=1;rainfall(c,0,W*1.05,gy-190*z,gy+30,t,130,.45*k,.1,5)}
  land(c,W,H,gy,dk*.7);
  // wind streaks
  const lev=[[170,.35,.05],[390,.62,.40],[610,1,.95]];if(S>0){const r=rnd(8);c.lineCap='round';for(let i=0;i<30;i++){const q=lev[i%3],y=gy-(q[0]+(r()-.5)*120)*z,L_=(50+190*q[1])*z,sp=(60+560*q[1])*z,x=(r()*(W+400)+t*sp)%(W+400)-300;c.globalAlpha=S*.34*(1-.3*dk);c.strokeStyle='#fff';c.lineWidth=3*z;c.beginPath();c.moveTo(x,y);c.lineTo(x+L_,y);c.stroke()}c.globalAlpha=1}
  const inkCl=1-ss(st*Math.max(this.sup*this.grow,(1-this.sup)*cl(this.life*2.4)*(1-ss(this.life,.7,.95))),.1,.6);
  // cold front wedge
  if(L>0){const nx=cx+lerp(-520,-10,ss(L,0,1))*z+4*Math.sin(t*1.4),hh=lerp(215,120,1-inkCl)*z;c.globalAlpha=.86*L;const g=c.createLinearGradient(0,0,nx,0);g.addColorStop(0,rgba('#1c5fd0',.95));g.addColorStop(.7,rgba('#3f86e8',.85));g.addColorStop(1,rgba('#6fa8f2',.75));c.fillStyle=g;c.beginPath();c.moveTo(0,gy+16);c.lineTo(0,gy-hh);for(let i=0;i<=40;i++){const u=i/40;c.lineTo(nx*u,gy+10-(hh+10)*Math.pow(1-u**2.2,.75)-3*z*Math.sin(u*22-t*2.4)*(1-u))}c.lineTo(nx,gy+16);c.fill();c.globalAlpha=L;
   c.globalAlpha=L*inkCl;text(c,'COLD FRONT',Math.max(nx*.36,130*z),gy-hh*.28,30*z,'#fff','center');c.globalAlpha=L;c.fillStyle='#1c5fd0';c.strokeStyle='#fff';c.lineWidth=2.5*z;c.beginPath();c.moveTo(0,gy+16);c.lineTo(nx,gy+16);c.lineWidth=5*z;c.strokeStyle='#1c5fd0';c.stroke();c.globalAlpha=1}
  // storm
  const fa=this.fa.map(f=>[f[0],f[1],f[2]]),fl=flashAt(t,fa),ph=1-this.sup,tilt=y=>.42*Math.pow(Math.max(0,y-.17),1.15)*474*z*this.sup;
  const ringP=Cam({yaw:0,pitch:.22,dist:9,at:[0,0,0],f:9*474*z,cx:cx+tilt(.62)-6*z,cy:gy-.60*474*z}),ra=this.sup*st*ss(this.grow,.85,1);
  if(ra>.01){c.globalAlpha=1;c.save();ring3(c,ringP,[0,0,0],.44,1,t*.8,'#fff',.034,'back');c.restore()}
  if(st>0){if(ph>.004)plainStorm(c,this.life,cx,gy+2,sc,st*ss(ph,0,.7),fl);if(this.sup>.004)superStorm(c,this.grow,this.sec,cx,gy+2,sc,st*ss(this.sup,0,.7),fl);
   const f=this.fa.find(f=>t-f[0]<.4&&t>=f[0]&&f[3]);if(f){const x=cx+(this.sup>.5?230:30)*z+(f[1]-.42)*300*z;bolt(c,x,gy-78*z,x+40*z*(f[2]-.5),gy+14,f[4],1-((t-f[0])/.4)**2)}
   const rn=this.big*.5;rainfall(c,cx+(this.sup>.5?70:-120)*z,cx+(this.sup>.5?430:150)*z,gy-85*z,gy+26*z,t,90,rn,.12,3)}
  if(ra>.01)ring3(c,ringP,[0,0,0],.44,1,t*.8,'#fff',.034,'front');
  // moisture: droplets rising off the ground
  if(M>0){const r=rnd(12),a=M*(1-.8*dk);const g=c.createLinearGradient(0,gy-150*z,0,gy);g.addColorStop(0,'rgba(225,240,255,0)');g.addColorStop(1,`rgba(225,240,255,${.42*a})`);c.fillStyle=g;c.fillRect(0,gy-150*z,W,150*z);
   for(let i=0;i<44;i++){const x=r()*W,p=fr(r()+t*(.05+.05*r())),y=gy+30*z-p*(210*z),s=(7+6*r())*z,al=a*Math.sin(p*Math.PI)*.95;c.globalAlpha=al;c.fillStyle='#1974ff';c.strokeStyle='#fff';c.lineWidth=2*z;c.beginPath();c.moveTo(x,y-s*1.7);c.bezierCurveTo(x+s*.5,y-s*.8,x+s,y-s*.2,x+s,y+s*.25);c.arc(x,y+s*.25,s,0,Math.PI);c.bezierCurveTo(x-s,y-s*.2,x-s*.5,y-s*.8,x,y-s*1.7);c.fill();c.stroke()}c.globalAlpha=1}
  // air parcels: pushed up by lift; keep going only when the air is unstable
  const pa=Math.max(L,I)*inkCl;if(pa>.01){const n=16;for(let i=0;i<n;i++){const p=fr(i/n+t*.085),jit=fr(i*.618)-.5;const x0=W*.98-(W*.98-cx-40*z)*ss(p,0,.42)*L-(1-L)*(W*.62*fr(i*.618+.1)),gyy=gy-34*z;let x=x0,y=gyy-(1-L)*(18*Math.abs(Math.sin(t*1.7+i*2)))*z*I;if(p>.36&&L>0){const q=(p-.36)/.64,sh=S*.22*W*q*q;const ys=(ss(q,0,.42)*265-ss(q,.40,.75)*62+6*Math.sin(t*2+i)*ss(q,.6,1))*z,xs=-q*W*.36,yr=q**1.7*(gy*.93),xr=jit*150*z*q-30*z*Math.sin(q*3)+sh;x+=L*lerp(xs,xr,I);y-=L*lerp(ys,yr,I)}
    const fade=ss(p,0,.05)*(1-ss(p,.93,1)),R=(17+17*cl((gy-y)/gy))*z,col=mix('#e9eef5','#ff8a1c',.25+.75*I);c.globalAlpha=pa*fade;const g=c.createRadialGradient(x-R*.3,y-R*.35,R*.1,x,y,R);g.addColorStop(0,'#fff');g.addColorStop(.45,col);g.addColorStop(1,mix(col,'#b03a00',.25*I));c.fillStyle=g;c.beginPath();c.arc(x,y,R,0,TAU);c.fill();c.lineWidth=2.5*z;c.strokeStyle='rgba(255,255,255,.85)';c.stroke()}c.globalAlpha=1}
  if(I>0&&inkCl>.02){const a=I*inkCl;c.globalAlpha=a;pill(c,'COLD',W-86*z,70*z,30*z,{bg:'#1237a0',fg:'#fff'});pill(c,'WARM',W-90*z,gy-150*z,30*z,{bg:'#e8641b',fg:'#fff'});c.globalAlpha=1}
  // updraft and rain arrows on a finished storm
  const ua=this.big*(this.sup>.5?1:1-ss(this.life,.46,.60));if(ua>.02){const X=y=>cx+tilt(y)-(this.sup)*26*z,Y=y=>gy-y*474*z,k=ss(ua,0,.8);flow(c,this.sup>.5?[[cx+-330*z,gy-30*z],[cx-170*z,gy-34*z],[X(.2)-20*z,Y(.24)],[X(.6),Y(.6)],[X(.98),Y(.98)]]:[[cx,Y(.06)],[cx,Y(.4)],[cx,Y(.95)]],46*z,WARM,t,{a:.92*ss(ua,0,.5),k:lerp(.4,1,k),v:170*z})}
  const da=this.sup>.5?this.big:this.big>0?ss(this.life,.36,.46)*(1-ss(this.life,.74,.88))*st:0;if(da>.02){const x=this.sup>.5?cx+285*z:cx+0*z,y0=this.sup>.5?gy-265*z:gy-330*z;flow(c,[[x,y0],[x-3*z,(y0+gy)/2],[x-6*z,gy+22*z]],46*z,COLD,t,{a:.94*da,v:200*z})}
  // wind arrows, longer and turning with height
  if(S>0){const P=(x,y)=>p=>[x+(p[0]+p[1]*.42)*100*z,y-(p[2]+p[1]*.36)*100*z,1,100*z];lev.forEach((q,i)=>{const k=out(w.S*1.6,.25*i,.8),len=lerp(1.3,3.1,i/2)*k,dir=[.35,.95,1.57][i];arrow3(c,P(44*z,gy-[262,440,650][i]*z),[0,0,0],dir,len,.34,[AMBER,WARM,RED][i],t,q[1]*1.7,.1,.6)})}
  c.restore()}
}
function panelRow(c,i,x,y,w,h,s,o={}){const[k,name,sub]=ROWS[i],on=s.on[k],e=ss(s.w[k],0,1),dt=s.t-s.chg[k];c.save();c.translate(x-(1-(o.k??1))*w*1.1,y);c.shadowColor='rgba(11,31,77,.18)';c.shadowBlur=18;c.shadowOffsetY=5;c.fillStyle=mix('#f7f9fc','#ffffff',e);rr(c,0,0,w,h,18);c.fill();c.shadowColor='transparent';c.lineWidth=5;c.strokeStyle=mix('#c5cfdf',GOOD,e);rr(c,2.5,2.5,w-5,h-5,16);c.stroke();
 const b=h-44;const g=c.createLinearGradient(22,0,22+b,b);g.addColorStop(0,'#0a3d91');g.addColorStop(1,'#1974ff');c.fillStyle=g;rr(c,22,22,b,b,14);c.fill();text(c,k,22+b/2,h/2+b*.29,b*.82,'#fff','center');
 const tx=22+b+26,cb=Math.min(92,h*.5),mw=w-tx-cb-48;text(c,name,tx,h/2-2,o.port?h*.34:Math.min(56,h*.31),NAVY,'left',700,mw);text(c,sub,tx,h/2+h*(o.port?.27:.235),h*(o.port?.225:.138),'#3b4a6b','left',500,mw);
 const bx=w-cb-26,by=(h-cb)/2,p=on?1+.28*Math.max(0,1-dt/.35)*Math.sin(cl(dt/.35)*Math.PI):1;c.translate(bx+cb/2,by+cb/2);c.scale(p,p);c.fillStyle=mix('#ffffff',GOOD,e);rr(c,-cb/2,-cb/2,cb,cb,cb*.22);c.fill();c.lineWidth=6;c.strokeStyle=mix('#8ea0bf',GOOD,e);c.stroke();
 if(e>0){const q=on?cl(dt/.4):e;c.beginPath();const P=[[-.26,.02],[-.07,.21],[.28,-.2]].map(p=>[p[0]*cb,p[1]*cb]);c.moveTo(...P[0]);const a=cl(q/.4),b2=cl((q-.4)/.6);c.lineTo(lerp(P[0][0],P[1][0],a),lerp(P[0][1],P[1][1],a));if(b2>0)c.lineTo(lerp(P[1][0],P[2][0],b2),lerp(P[1][1],P[2][1],b2));c.strokeStyle='#fff';c.globalAlpha=on?1:e;c.lineWidth=cb*.15;c.lineCap=c.lineJoin='round';c.stroke()}c.restore()}
function banner(c,x,y,w,h,s,k=1){const[a,b,lv]=s.v,q=out(s.t,s.vt,.45),col=['#33466f','#3f6ea8','#b86a00','#c01c2c'][lv];c.save();c.globalAlpha=k;c.shadowColor='rgba(8,20,50,.35)';c.shadowBlur=22;c.shadowOffsetY=6;c.fillStyle=col;rr(c,x,y,w,h,18);c.fill();c.shadowColor='transparent';c.beginPath();rr(c,x,y,w,h,18);c.clip();c.globalAlpha=k*q;const o=(1-q)*34;text(c,a,x+w/2,y+h*.48+o,h*.40,'#fff','center',700,w-60);text(c,b,x+w/2,y+h*.84+o,h*.27,'#fff','center',500,w-60);c.restore()}
