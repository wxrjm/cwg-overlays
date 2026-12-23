# quiet synthetic sound bed (no samples): wind, engine, tyres on snow, antilock pulse, shovel, exhaust
import numpy as np, wave
SR=48000; D=[('open',5.5),('slide',4.5),('gas',4),('pov',5.5),('top',6.5),('brake',5),('space',7),('bridge',7.5),('stuck',3.5),('tail',7),('end',3.5)]
st={};x=0
for k,d in D: st[k]=x; x+=d
n=int(x*SR); t=np.arange(n)/SR
def band(m,lo,hi,s):
    F=np.fft.rfft(np.random.default_rng(s).standard_normal(m)); f=np.fft.rfftfreq(m,1/SR); F*=1/(1+(f/hi)**4)*(1-1/(1+(f/max(lo,1))**4)); y=np.fft.irfft(F,m); return y/y.std()
def env(p): q=sorted(p); return np.interp(t,[a for a,_ in q],[b for _,b in q])
S=lambda k,o,v:(st[k]+o,v)
wind=env([(0,0),(.5,.5),S('gas',0,.45),S('gas',.1,.12),S('pov',0,.12),S('pov',.1,.3),S('top',0,.35),S('brake',0,.35),S('brake',.1,.12),S('space',0,.12),S('space',.1,.45),S('bridge',0,.5),S('bridge',3,.7),S('stuck',0,.7),S('stuck',.2,1),S('tail',0,.9),S('end',0,.8),S('end',1.2,.25),(x-.1,0)])
roll=env([(0,0),(.5,.8),S('gas',0,.8),S('gas',.1,.45),S('gas',4,.35),S('pov',.1,.6),S('top',0,.55),S('brake',0,.5),S('brake',2,.4),S('brake',5,.05),S('space',.1,.5),S('space',6.9,.5),S('bridge',.1,.6),S('bridge',3,.5),S('bridge',7.3,.3),S('stuck',.1,0)])
slide=env([(0,0),S('slide',1.3,0),S('slide',2.1,1),S('slide',4.4,1),S('gas',.1,.35),S('gas',3.9,.25),S('pov',.1,.7),S('pov',2,.6),S('pov',4,0),S('top',.4,0),S('top',1.3,.6),S('top',3,.5),S('top',5,0),(x,0)])
eng=env([(0,0),(.5,.8),S('slide',4.4,.8),S('gas',.1,1.0),S('gas',1.0,1.0),S('gas',2.4,.4),S('pov',0,.4),S('brake',0,.4),S('space',.2,.5),S('bridge',0,.5),S('bridge',7.3,.35),S('stuck',.1,0),S('tail',3.3,0),S('tail',3.9,.7),S('tail',6.8,.6),S('end',.8,0),(x,0)])
rpm=env([(0,52),S('gas',0,52),S('gas',.3,66),S('gas',1.0,66),S('gas',2.4,36),S('pov',0,38),S('brake',4,30),S('space',0,42),S('bridge',.4,46),S('bridge',2.8,36),S('tail',3.3,24),(x,24)])
ph=2*np.pi*np.cumsum(rpm)/SR; e=sum(np.sin(ph*k+k*k)*a for k,a in((1,.6),(2,1),(3,.45),(4,.35),(6,.15)))*(1+.15*np.sin(ph/2))
ch=[]
for c in range(2):
    g=.65+.35*np.sin(t*1.1+c*.4)*np.sin(t*.43+1)
    y=.055*wind*g*band(n,110,520,11+c)+.012*wind*band(n,1500,6000,5+c)+.022*roll*band(n,180,900,21+c)+.045*slide*band(n,500,2600,31+c)*(.75+.25*np.sin(t*23+np.sin(t*7)))+.020*eng*e
    def hit(k,o,L,lo,hi,a,at,de,s):
        i=int((st[k]+o)*SR); m=min(n-i,int(L*SR)); u=np.arange(m)/SR; y[i:i+m]+=a*band(m,lo,hi,s+c*50)*(1-np.exp(-u*at))*np.exp(-u*de)
    for j in range(3): hit('tail',.50+j,.6,700,4200,.085,25,6,100+j); hit('tail',1.05+j,.5,300,2200,.05,30,9,110+j)
    i=int((st['brake']+1.65)*SR); m=int(2.9*SR); u=np.arange(m)/SR; y[i:i+m]+=.05*band(m,70,420,140+c)*np.clip(np.sin(2*np.pi*9.9*u),0,1)**2*np.minimum(1,u*5)*np.minimum(1,(2.9-u)*4)
    for k in('stuck','tail'):
        for q in np.arange(0,dict(D)[k],1/1.45):
            for o in(0,.52/1.45): hit(k,q+o,.05,1500,5000,.018 if o==0 else .011,900,120,200)
    ch.append(y)
Y=np.stack(ch,1); Y*=np.interp(t,[0,.4,x-.8,x],[0,1,1,0])[:,None]; Y=np.tanh(Y); print('dur',x,'peak dB',round(20*np.log10(abs(Y).max()),1),'rms',round(20*np.log10(Y.std()),1)); [print(k,round(20*np.log10(Y[int(st[k]*SR):int((st[k]+d)*SR)].std()),1)) for k,d in D]
with wave.open('winter.wav','wb') as w: w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes((Y*32767).astype('<i2').tobytes())
