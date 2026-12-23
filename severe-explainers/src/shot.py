import sys,base64,io,http.server,threading,functools
from playwright.sync_api import sync_playwright
from PIL import Image
class Q(http.server.SimpleHTTPRequestHandler):
    def log_message(s,*a): pass
def serve():
    h=http.server.ThreadingHTTPServer(('127.0.0.1',0),functools.partial(Q,directory='.')); threading.Thread(target=h.serve_forever,daemon=True).start(); return h.server_port
if __name__=='__main__':
    n=sys.argv[1]; ts=[(a.split('@')[0],float(a.split('@')[1])) for a in sys.argv[2].split(',')]; cols=int(sys.argv[3]) if len(sys.argv)>3 else 2; p=serve()
    with sync_playwright() as pw:
        b=pw.chromium.launch(); g=b.new_page(); g.on('pageerror',lambda e:print('ERR',e)); g.on('console',lambda m:print(m.text) if m.type=='error' and '404' not in m.text else 0)
        g.goto(f'http://127.0.0.1:{p}/film.html'); g.evaluate('init()'); im=[Image.open(io.BytesIO(base64.b64decode(g.evaluate('([n,t])=>grab(n,t)',[q[0],q[1]])))) for q in ts]
    w,h=1920//cols,1080//cols; rows=-(-len(im)//cols); S=Image.new('RGB',(w*cols,h*rows))
    for i,m in enumerate(im): S.paste(m.resize((w,h),Image.LANCZOS),(i%cols*w,i//cols*h))
    S.save(f'chk_{n}.jpg',quality=90)
