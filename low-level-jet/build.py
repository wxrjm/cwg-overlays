"""Makes ../cwg-explain-low-level-jet-animated.html from the still graphic's cards, banner, fonts and logo plus src/scene.js."""
import re, pathlib
R = pathlib.Path(__file__).resolve().parent.parent
s = (R / 'cwg-explain-low-level-jet.html').read_text()
def r(a, b):
    global s
    assert s.count(a) == 1, (s.count(a), a[:90]); s = s.replace(a, b)
a = s.index('<svg width="1160"'); b = s.index('<div style="position: absolute; left: 28px; top: 28px;')
V = '<svg width="1160" height="930" viewBox="0 0 1160 930" aria-hidden="true" style="position: absolute; left: 0; top: 0">'
SCENE = V + '''
<defs><g id="defsPaths"></g><clipPath id="base"><rect x="0" y="-400" width="1400" height="812"/></clipPath><clipPath id="under"><rect x="650" y="405" width="510" height="425"/></clipPath><clipPath id="lc"><path id="lidclip"/></clipPath></defs>
<rect id="sky" width="1160" height="930"/><g id="stars"></g>
<path id="moon" d="M612,40A58,58 0 1 0 652,130A50,50 0 0 1 612,40Z" fill="#ffd23b"/>
<g id="sun"><g id="rays" stroke="#ffb01f" stroke-width="9" stroke-linecap="round"><path d="M0,-66V-82M0,66V82M66,0H82M-66,0H-82M47,-47L58,-58M-47,47L-58,58M47,47L58,58M-47,-47L-58,-58"/></g><circle r="50" fill="#ffb01f"/></g>
<path id="layer" fill="#7fb0ec"/>
<g clip-path="url(#lc)"><g id="breeze" stroke="#fff" stroke-width="7" stroke-linecap="round" stroke-dasharray="70 290"><path d="M0,690H1240"/><path d="M0,716H1240"/></g></g><path id="lid" fill="none" stroke="#1565e6" stroke-width="10"/>
<g id="storm"><rect id="rainbg" x="650" y="400" width="700" height="430" fill="#a4b8d4"/><g clip-path="url(#under)"><g id="rain"></g></g><g clip-path="url(#base)"><g id="cloud"></g></g></g>
<path id="grass" d="M0,830H1160V930H0Z"/><path id="edge" d="M0,830H1160V842H0Z"/>
<g id="mid"></g><g id="jw"></g><g id="jo"></g><g id="flow"></g>
<g id="trees"></g>
<path d="M250,790H400V880H250Z" fill="#fff"/><path d="M232,794L325,722L418,794Z" fill="#0a3d91"/><path d="M308,826H342V880H308Z" fill="#0c1b3d"/><path id="win" d="M266,814H292V842H266ZM358,814H384V842H358Z"/>
<path d="M486,716V880" stroke="#0c1b3d" stroke-width="8" stroke-linecap="round"/><path id="flag" fill="#c4121f"/><g id="leaves"></g>
</svg>

'''
s = s[:a] + SCENE + s[b:]
r('<title>CWG Low-Level Jet</title>', '<title>CWG Low-Level Jet, animated</title>')
r('<body>\n<div style="position: relative; ', '<body style="margin:0;overflow:hidden;background:#0a3d91">\n<div id="stage" style="transform-origin: 0 0; position: absolute; left: 0; top: 0; ')
r('<div style="position: absolute; left: 28px; top: 28px;', '<div id="aloft" style="position: absolute; left: 28px; top: 28px;')
r('<div style="position: absolute; right: 28px; top: 28px;', '<div id="down" style="position: absolute; right: 28px; top: 28px;')
m = re.search(r'<div style="[^"]*">COOL, STABLE AIR</div>\n<div style="[^"]*">Acts like a lid</div>', s); r(m[0], '<div id="stable">' + m[0] + '</div>')
r('<div style="position: absolute; left: 356px;', '<div id="ten" style="position: absolute; left: 356px;')
r('<div style="position: absolute; left: 916px;', '<div id="gust" style="min-width: 176px; text-align: center; position: absolute; left: 916px;')
# cards follow the story: stable air, storms, sunshine
c = s.index('gap: 18px">') + len('gap: 18px">\n\n'); red = s.index('<div style="flex: 1; background: #c4121f')
cards = [x.strip() for x in re.split(r'(?=<div style="height: 208px)', s[c:red]) if x.strip()]; assert len(cards) == 3
o = [next(x for x in cards if n in x) for n in ('>STABLE AIR<', '>STORMS<', '>SUNSHINE<')]
s = s[:c] + '\n\n'.join(x.replace('<div style="height', f'<div id="c{i}" style="height', 1) for i, x in enumerate(o)) + '\n\n' + s[red:]
r('<div style="flex: 1; background: #c4121f', '<div id="call" style="flex: 1; background: #c4121f')
r('</body></html>', '<script>\n' + (R / 'low-level-jet/src/scene.js').read_text() + '</script>\n</body></html>')
(R / 'cwg-explain-low-level-jet-animated.html').write_text(s)
