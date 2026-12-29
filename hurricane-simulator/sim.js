// Hurricane intensity model. Created by Ricky Matthews for the Carolina Weather Group.
// Teaching model, not a forecast. Core equation: logistic growth, dV/dt = kV - bV(V/Vmpi)^n (DeMaria 2009; b=.0256/h, n=2.6).
// Vmpi from sea temperature: DeMaria & Kaplan (1994). Decay over land: Kaplan & DeMaria (1995).
// How hard shear, dry air, troughs and cool water push on k is hand-tuned to behave like real storms.
// Units inside: knots, statute miles, Celsius, hours.
const Sim = (() => {
const B=.0256, N=2.6, DT=.25, END=168;
const cl=(x,a=0,b=1)=>Math.min(b,Math.max(a,x)), sm=(a,b,x)=>{x=cl((x-a)/(b-a));return x*x*(3-2*x)};
const BASE={shear:9,sdir:270,rh:70,wrap:0,dryA:0,dryD:900,trA:0,trD:1200,sst:29,ohc:60,speed:10,out:0,land:0};
const start=(V=55,c={},ramps=[])=>({t:0,V,tilt:0,dry:0,cool:0,erc:-1,size:1,et:0,landT:0,c:{...BASE,...c},ramps:ramps.map(r=>({...r}))});
const clone=s=>({...s,c:{...s.c},ramps:s.ramps.map(r=>({...r}))});
const mpi=T=>(28.2+55.8*Math.exp(.1813*(T-30)))*1.944;

function env(s){                                   // what the storm actually feels
  const c=s.c, A=c.trA/100;
  const near=A*sm(700,120,c.trD), ts=48*near;       // trough shear blows from the southwest
  const rad=d=>d*Math.PI/180, x=-c.shear*Math.sin(rad(c.sdir))-ts*Math.sin(rad(240)), y=-c.shear*Math.cos(rad(c.sdir))-ts*Math.cos(rad(240));
  const S=Math.hypot(x,y);
  const boost=A*Math.exp(-(((c.trD-700)/230)**2));  // at a distance a trough vents the top of the storm
  const amb=cl((62-c.rh)/32), ahead=c.dryA/100*sm(480,130,c.dryD), tdry=.75*A*sm(380,60,c.trD);
  const vent=cl(.22+.036*S)*(1.15-.35*cl(s.V/140));  // shear is what lets dry air reach the core
  return {S,ux:S?x/S:1,uy:S?y/S:0,near,boost,envDry:Math.max(amb,ahead,tdry),dryT:cl(Math.max(c.wrap/100,Math.max(amb,ahead,tdry)*vent)),
          head:290+110*A*sm(950,220,c.trD), T:c.sst-s.cool};
}
function parts(s,e=env(s)){                        // knots per hour from each factor
  const V=s.V, k=B*V, M=mpi(e.T);
  if(s.c.land) return {fuel:0,out:0,shear:0,dry:0,eye:0,land:-.095*(V-26.7*(V>27?1:.8))-(V<=27?.12:0)};
  const cold=.85*cl((27-e.T)/3,0,1.7);
  return {fuel:k*(1-Math.min(4,(V/M)**N)-cold), out:k*(.22*s.c.out/100+.55*e.boost)+s.et*Math.max(0,58-V)*.06, shear:-k*1.85*s.tilt,
          dry:-k*1.25*s.dry, eye:s.erc>=0&&s.erc<16?-k*1.5*Math.sin(Math.PI*s.erc/16):0, land:0};
}
function step(s,dt=DT){
  const c=s.c;
  for(const r of s.ramps){
    if(r.done||s.t<r.t0) continue;
    if(r.k==='erc'){ s.erc=0; r.done=1; continue; }
    if(r.from==null) r.from=c[r.k];
    const f=r.t1>r.t0?cl((s.t-r.t0)/(r.t1-r.t0)):1; c[r.k]=r.from+(r.to-r.from)*f; if(f>=1) r.done=1;
  }
  const e=env(s), p=parts(s,e), lag=(to,from,up,dn)=>(to-from)*Math.min(1,dt/(to>from?up:dn));
  s.V=cl(s.V+dt*Object.values(p).reduce((a,b)=>a+b,0),12,185);
  s.tilt+=lag(cl((e.S-8)/34),s.tilt,8+.07*s.V,10);
  s.dry+=lag(e.dryT,s.dry,10,18);
  const wake=c.land?0:cl(4.2*(s.V/100)**1.5*(1.1-c.ohc/100)*Math.exp(-c.speed/6),0,6);
  s.cool+=lag(wake,s.cool,12,12);
  s.et+=lag(e.near>.45&&!c.land?1:0,s.et,30,30);
  if(s.erc>=0){ s.erc+=dt; if(s.erc<16) s.size=Math.min(1.45,s.size+.016*dt); else s.erc=-1; }
  if(c.dryA>0) c.dryD=Math.max(0,c.dryD-(c.speed*1.15+4)*dt);
  if(c.trA>0) c.trD=Math.max(0,c.trD-17*dt);
  s.landT=cl(s.landT+(c.land?1:-1)*dt/8);
  s.t+=dt; return s;
}
const run=(s,to)=>{ while(s.t<to-1e-6) step(s); return s };
const path=(s,to=END)=>{ const o=[[s.t,s.V]], q=clone(s); while(q.t<to-1e-6){ step(q); if(Math.abs(q.t%2)<.01) o.push([q.t,q.V]) } return o };
const CATS=[[0,'Depression','#6cc0ff'],[34,'Tropical storm','#2f9e62'],[64,'Category 1','#ffd23b'],[83,'Category 2','#ff9f1c'],[96,'Category 3','#f26a1b'],[113,'Category 4','#c4121f'],[137,'Category 5','#a3269b']];
const r5=v=>Math.round(v/5)*5, cat=V=>{ let i=0; CATS.forEach((c,j)=>{ if(r5(V)>=[0,35,65,85,100,115,140][j]) i=j }); return i };
const pres=V=>Math.round(1010-23*(V/65)**1.7);
const PRE=[
 {id:'ideal',n:'Perfect setup',V:40,c:{sst:30,shear:4,rh:75,ohc:85,out:60},r:[]},
 {id:'shear',n:'Shear increases',V:80,c:{},r:[{k:'shear',t0:18,t1:42,to:40}]},
 {id:'wrap',n:'Dry air wraps in',V:85,c:{shear:12},r:[{k:'wrap',t0:18,t1:36,to:85}]},
 {id:'ahead',n:'Dry air ahead',V:60,c:{shear:14,dryA:90,dryD:1100},r:[]},
 {id:'trough',n:'Trough approaches',V:70,c:{trA:90,trD:1350},r:[]},
 {id:'combo',n:'Shear + dry air',V:85,c:{rh:55,dryA:80,dryD:800},r:[{k:'shear',t0:18,t1:36,to:30}]},
 {id:'cool',n:'Cooler water',V:90,c:{},r:[{k:'sst',t0:18,t1:60,to:24.5},{k:'ohc',t0:18,t1:60,to:10}]},
 {id:'stall',n:'Storm stalls',V:95,c:{ohc:20},r:[{k:'speed',t0:18,t1:30,to:1}]},
 {id:'eye',n:'New eyewall',V:110,c:{sst:29.5,ohc:80},r:[{k:'erc',t0:18}]},
 {id:'recover',n:'Shear lets up',V:50,c:{shear:32,sst:30,ohc:85},r:[{k:'shear',t0:30,t1:48,to:5}]},
 {id:'land',n:'Landfall',V:110,c:{sst:29.5},r:[{k:'land',t0:30,t1:30,to:1}]}];
return {start,clone,env,parts,step,run,path,mpi,cat,CATS,pres,PRE,END,DT,cl,sm,BASE};
})();
if(typeof module!=='undefined') module.exports=Sim;
