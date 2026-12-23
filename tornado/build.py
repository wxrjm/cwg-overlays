"""Builds ../cwg-explain-tornado.html from src/. Run: python3 tornado/build.py"""
import base64,glob,os
H=os.path.dirname(os.path.abspath(__file__));R=os.path.dirname(H)
rd=lambda p:open(p,encoding='utf-8').read()
b64=lambda p,m:f'data:{m};base64,'+base64.b64encode(open(p,'rb').read()).decode()
h=rd(H+'/src/page.html')
h=h.replace('/*FONTS*/',rd(R+'/hurricane-3d/fonts.css')).replace('/*GLSL*/',rd(H+'/src/storm.glsl')).replace('{{LOGO}}',b64(R+'/hurricane-3d/cwg-logo.png','image/png'))
h=h.replace('/*STILLS*/',','.join("'"+b64(p,'image/jpeg')+"'" for p in sorted(glob.glob(H+'/src/still-*.jpg'))))
open(R+'/cwg-explain-tornado.html','w',encoding='utf-8').write(h);print(len(h)//1024,'KB')
