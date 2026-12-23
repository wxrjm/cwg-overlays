'use strict';
function layout(vw,vh){if(vw/vh>1.15){const W=1920,H=1080;return{W,H,s:Math.min(vw/W,vh/H),head:150,scene:[770,150,1150,930],rows:[0,1,2,3].map(i=>[34,182+i*220,702,206]),ban:[826,936,1038,122],gb:176}}
 const W=1080,H=cl(W*vh/vw,1660,2500),rh=176;const rt=H-4*rh-3*14-26;return{W,H,s:Math.min(vw/W,vh/H),head:176,scene:[0,176,1080,rt-176-160],rows:[0,1,2,3].map(i=>[28,rt+i*(rh+14),1024,rh]),ban:[28,rt-146,1024,128],gb:90,port:1}}
function drawSlim(c,L,s,o={}){c.fillStyle='#e6ebf2';c.fillRect(0,0,L.W,L.H);const[x,y,w,h]=L.scene;c.save();c.beginPath();c.rect(x,y,w,h);c.clip();c.translate(x,y);s.draw(c,w,h,{gb:L.gb});c.restore();
 if(!L.port){const g=c.createLinearGradient(x-26,0,x,0);g.addColorStop(0,'rgba(11,31,77,0)');g.addColorStop(1,'rgba(11,31,77,.22)');c.fillStyle=g;c.fillRect(x-26,y,26,h);c.fillStyle='#fff';c.fillRect(x-3,y,6,h)}
 L.rows.forEach((r,i)=>panelRow(c,i,...r,s,{k:o.rk?o.rk(i):1,port:L.port}));banner(c,...L.ban,s,o.bk??1);
 if(L.port){header(c,L.W,L.head,'');text(c,'SLIM',34,88,82,'#fff');text(c,'SEVERE STORM INGREDIENTS',36,140,40,'#fff','left',700,700)}else header(c,L.W,L.head,'SLIM: SEVERE STORM INGREDIENTS',{k:o.hk??1,size:70})
 if(o.reset){const[bx,by,bw,bh]=L.ban,cx=bx+bw-58,cy=by+bh/2;c.save();c.globalAlpha=o.reset;c.strokeStyle=c.fillStyle='#fff';c.lineWidth=6;c.lineCap='round';c.beginPath();c.arc(cx,cy,21,-.35,-5.2,true);c.stroke();c.translate(cx+21*Math.cos(-5.2),cy+21*Math.sin(-5.2));c.rotate(-5.2-Math.PI/2);c.beginPath();c.moveTo(-3,-15);c.lineTo(20,0);c.lineTo(-3,15);c.fill();c.restore()}}
