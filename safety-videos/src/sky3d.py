import ctypes,numpy as np,time,sys
from PIL import Image
L=ctypes.CDLL('./cloud.so'); L.init(); F=np.ctypeslib.ndpointer(np.float32); f_=ctypes.c_float
L.storm.argtypes=[F,ctypes.c_int,ctypes.c_int,f_,f_,f_,f_,F,ctypes.c_int]; L.ceiling.argtypes=[F,ctypes.c_int,ctypes.c_int,f_,f_,f_]
def storm(w,h,unit,hx,hy,t,fl):
    o=np.zeros((h,w,4),np.float32); a=np.array(fl,np.float32).reshape(-1,4); L.storm(o,w,h,unit,hx,hy,t,np.ascontiguousarray(a),len(a)); return o
def ceiling(w,h,f,hz,t): o=np.zeros((h,w,3),np.float32); L.ceiling(o,w,h,f,hz,t); return o
if __name__=='__main__':
    w,h=960,375; g=np.linspace(0,1,h)[:,None,None]; sky=np.array([.10,.17,.34])*(1-g)+np.array([.86,.62,.44])*g; ims=[]
    for t,fl in ((3,[[0,.5,0,0]]),(3.3,[[.05,.55,-.05,1.]])):
        a=time.time(); o=storm(w,h,292,450,h-4,t,fl); print('storm',round(time.time()-a,2)); ims.append(sky*(1-o[...,3:])+o[...,:3])
    a=time.time(); c=ceiling(w,h,520,h+10,2.); print('ceil',round(time.time()-a,2)); ims.append(c)
    Image.fromarray((np.clip(np.concatenate(ims),0,1)*255).astype('u1')).save('sky.jpg',quality=92)
