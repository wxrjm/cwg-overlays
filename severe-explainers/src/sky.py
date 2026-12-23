import ctypes,numpy as np,time,os
L=ctypes.CDLL(os.path.dirname(os.path.abspath(__file__))+'/cloud2.so'); L.init(); F=np.ctypeslib.ndpointer(np.float32); f_=ctypes.c_float
L.storm.argtypes=[F,ctypes.c_int,ctypes.c_int,f_,f_,f_,f_,F,ctypes.c_int]; L.setp.argtypes=[F]
SUPER=dict(tilt=.42,ad=1.45,au=.55,rx=.50,spin=1); PLAIN=dict(tilt=.0,ad=.95,au=.95,rx=0,spin=0)
def storm(w,h,unit,hx,hy,t,grow=1,decay=0,rain=1,tilt=.4,ad=1.4,au=.6,rx=.5,spin=1,mode=0):
    p=np.zeros(16,np.float32); p[:9]=[grow,decay,tilt,ad,au,rain,rx,spin,mode]; L.setp(p)
    o=np.zeros((h,w,4),np.float32); L.storm(o,w,h,unit,hx,hy,t,np.zeros(4,np.float32),0)
    c=o[...,:3]; a=np.maximum(o[...,3:],1e-4); c=c/a; c=np.where(c<.75,c,.75+.25*(1-np.exp(-(c-.75)/.25)))
    return (np.clip(np.dstack([c,o[...,3:]]),0,1)*255+.5).astype('u1')
