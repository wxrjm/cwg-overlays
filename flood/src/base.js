/* Created by Ricky Matthews (@wxrjm) for the Carolina Weather Group */
const $=id=>document.getElementById(id), Q=new URLSearchParams(location.search), TZ='America/New_York';
const fmt=(d,o)=>new Intl.DateTimeFormat('en-US',{timeZone:TZ,...o}).format(d);
const clock=d=>fmt(d,{hour:'numeric',minute:'2-digit'}), when=d=>fmt(d,{weekday:'short',hour:'numeric',minute:'2-digit'});
const esc=s=>String(s==null?'':s).replace(/[&<>"]/g,m=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;'}[m]));
const sleep=ms=>new Promise(r=>setTimeout(r,ms));
async function getJSON(u,opt={},tries=2){
  for(let i=1;;i++){
    try{
      const r=await fetch(u,{cache:'no-store',signal:AbortSignal.timeout(45000),...opt});
      if(!r.ok) throw new Error('HTTP '+r.status);
      const j=await r.json(); if(j.error) throw new Error(j.error.message); return j;
    }catch(e){ if(i>=tries) throw e; await sleep(2000); }
  }
}
async function pool(items,n,fn){let i=0;await Promise.all(Array.from({length:n},async()=>{while(i<items.length){await fn(items[i++]);}}));}
function fit(){const d=document.documentElement,w=d.clientWidth,h=d.clientHeight,s=Math.min(w/1920,h/1080);$('stage').style.transform=`translate(${(w-1920*s)/2}px,${(h-1080*s)/2}px) scale(${s})`;}
