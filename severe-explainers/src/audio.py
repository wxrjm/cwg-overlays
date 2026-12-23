# quiet synthetic wind, rain and thunder under each video (no samples, no alert tones)
import numpy as np, wave, sys, json
SR=48000
def band(n,lo,hi,seed):
    x=np.random.default_rng(seed).standard_normal(n); F=np.fft.rfft(x); f=np.fft.rfftfreq(n,1/SR); F*=1/(1+(f/hi)**4)*(1-1/(1+(f/max(lo,1))**4)); y=np.fft.irfft(F,n); return y/y.std()
def mk(name,dur,wind,rain,th,end):
    n=int(dur*SR); t=np.arange(n)/SR; tail=np.interp(t,[0,.6,end,end+1.2,dur-.8,dur],[0,1,1,.35,.35,0]); ch=[]
    for c in range(2):
        g=.65+.35*np.sin(t*1.3+c*.4)*np.sin(t*.47+1); y=.055*np.interp(t,*zip(*wind))*g*band(n,90,420,11+c)+.018*np.interp(t,*zip(*rain))*band(n,1500,7000,1+c)
        for m,o in enumerate(th):
            a=int((o+.35)*SR); L=min(n-a,int(3.6*SR)); u=np.arange(L)/SR; y[a:a+L]+=.07*band(L,35,170,50+m)*(1-np.exp(-u*18))*np.exp(-u*1.15)*(.7+.3*np.sin(u*9+m))
        ch.append(y*tail)
    Y=np.tanh(np.stack(ch,1)); print(name,'peak dB',round(20*np.log10(abs(Y).max()),1))
    with wave.open(name+'.wav','wb') as w: w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes((Y*32767).astype('<i2').tobytes())
F=json.load(open('flash.json'))
mk('slim',49,[(0,.35),(4.5,.35),(6,.9),(24,.8),(30,1),(36,.9),(39,.3),(49,.3)],[(0,0),(27,0),(30,.6),(36,.6),(41,.5),(44,0),(49,0)],[x for x in F if x<44],44.8)
T=np.cumsum([0,5,8,9.5,12,9,8.5,11.5]).tolist()
mk('shear',T[-1],[(0,.7),(5,.6),(8,1),(13,.8),(22,.5),(34,.6),(43,.9),(52,.7),(63,.3)],[(0,.5),(4.8,.5),(5.2,0),(26,0),(28,.55),(34,.5),(35,0),(43,0),(44,.35),(51,.35),(52,0),(64,0)],[1.7,3.4]+[T[3]+x for x in (4.2,6.6,9.4)]+[T[5]+2.3,T[5]+5.2],T[6]+8)
