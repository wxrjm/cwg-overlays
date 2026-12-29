"""python render.py stills 3 9 ... | graphic | film   (stills go to /tmp/inv; needs playwright, Chrome and ffmpeg)"""
import sys, os, subprocess, pathlib, time
from multiprocessing import Pool
from playwright.sync_api import sync_playwright
R = pathlib.Path(__file__).resolve().parent.parent; O = pathlib.Path('/tmp/inv'); O.mkdir(exist_ok=True); FPS, N = 30, 56 * 30
def page(pw, q):
    b = pw.chromium.launch(executable_path='/usr/bin/google-chrome'); g = b.new_page(viewport={'width': 1920, 'height': 1080})
    g.on('pageerror', lambda e: print('ERR', e)); g.goto(f'file://{R}/cwg-explain-inversion.html?{q}'); g.evaluate('window.ready'); return b, g
def part(j):
    i, a, z = j; tmp = O / f'tmp{i}.mp4'
    ff = subprocess.Popen(['ffmpeg', '-y', '-loglevel', 'error', '-f', 'image2pipe', '-c:v', 'mjpeg', '-framerate', str(FPS), '-i', '-', '-vf', 'scale=in_range=pc:out_range=tv:out_color_matrix=bt709,format=yuv420p', '-c:v', 'libx264', '-preset', 'veryfast', '-crf', '19', '-threads', '1', '-g', '60', '-colorspace', 'bt709', '-color_primaries', 'bt709', '-color_trc', 'bt709', '-color_range', 'tv', str(tmp)], stdin=subprocess.PIPE)
    with sync_playwright() as pw:
        b, g = page(pw, 'film')
        for f in range(a, z): g.evaluate('t=>draw(t)', f / FPS); ff.stdin.write(g.screenshot(type='jpeg', quality=92))
        b.close()
    ff.stdin.close(); assert ff.wait() == 0; os.rename(tmp, O / f'part{i}.mp4')
if sys.argv[1] == 'film':
    t0 = time.time(); K = 4; cut = [N * i // K for i in range(K + 1)]
    with Pool(2) as p: p.map(part, [(i, cut[i], cut[i + 1]) for i in range(K)], 1)
    (O / 'l.txt').write_text(''.join(f"file 'part{i}.mp4'\n" for i in range(K)))
    subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-f', 'concat', '-i', str(O / 'l.txt'), '-c', 'copy', '-movflags', '+faststart', str(R / 'cwg-explain-inversion.mp4')], check=True); print('film', round(time.time() - t0), 's')
else:
    with sync_playwright() as pw:
        if sys.argv[1] == 'graphic': b, g = page(pw, 'graphic'); g.screenshot(path=str(R / 'cwg-inversion-graphic.png'))
        else:
            b, g = page(pw, 'film')
            for t in sys.argv[2:]: s = time.time(); g.evaluate('t=>draw(t)', float(t)); g.screenshot(path=str(O / f's{t}.jpg'), type='jpeg', quality=92); print(t, round(time.time() - s, 2))
        b.close()
