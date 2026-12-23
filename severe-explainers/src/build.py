import base64,io,json,glob
from PIL import Image
R=.62; b=lambda d,m:f'data:{m};base64,'+base64.b64encode(d).decode()
def im(n,q=74):
    i=Image.open(f'hi/{n}.webp'); i=i.resize((round(i.width*R),round(i.height*R)),Image.LANCZOS); o=io.BytesIO(); i.save(o,'webp',quality=q,alpha_quality=80,method=6); return b(o.getvalue(),'image/webp')
o=io.BytesIO(); l=Image.open('logo.png').convert('RGBA'); l.resize((411,270),Image.LANCZOS).save(o,'webp',quality=92,method=6)
D={'logo':b(o.getvalue(),'image/webp')}
for n in ('c0','c1','c2','layer'): D[n]=im(n)
for i in range(18): D[f's{i:02d}']=im(f's{2*i:02d}')
for i in range(4): D[f's{18+i:02d}']=im(f's{36+2*i:02d}')
for i in range(20): D[f'm{i:02d}']=im(f'm{2*i:02d}')
for i in range(48): D[f'p{i:02d}']=im(f'p{2*i:02d}')
h=open('page.html').read(); f=lambda n:b(open(n,'rb').read(),'font/woff2')
h=h.replace('/*FONTS*/',''.join('@font-face{font-family:Poppins;font-weight:%d;src:url(%s)}'%(w,f(n)) for w,n in ((700,'pop-Bold.woff2'),(500,'pop-Med.woff2'))))
for k,n in (('CORE','core.js'),('SCENE','slimscene.js'),('PAGE','slimpage.js')): h=h.replace(f'/*{k}*/',open(n).read().replace("'use strict';\n",'',1),1)
h=h.replace('/*RES*/',str(R)).replace('/*IMG*/',json.dumps(D,separators=(',',':')))
open('cwg-slim.html','w').write(h); print(round(len(h)/1e6,2),'MB')
