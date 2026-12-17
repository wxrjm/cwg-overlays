"""Builds calendar.html for the CWG NC King Tides calendar. Edit DATA for a new year."""
import calendar
YEAR = 2027
# month: (king tide days, higher/lower water days, new, full, perigee, super full, super new)
DATA = {
 1: ([], [], [7], [], [], [22], []),
 2: ([], [], [6], [20], [19], [], []),
 3: ([], [], [8], [22], [19], [], []),
 4: ([], [], [6], [20], [13], [], []),
 5: ([], [], [6], [20], [9], [], []),
 6: ([4,5,6], [3,7,8,9], [4], [18], [6], [], []),
 7: ([2,3,4,5,31], [1,6,30], [], [18], [], [], [3]),
 8: ([1,2,3,28,29,30,31], [4,5,6,7,27], [31], [17], [30], [], [2]),
 9: ([1,2,3,4,5,26,27,28,29,30], [6,*range(19,26)], [29], [15], [27], [], []),
 10: ([1,2,3,4], [5,*range(14,23),*range(26,32)], [29], [15], [25], [], []),
 11: ([], [1,2,*range(13,19),*range(25,30)], [27], [13], [18], [], []),
 12: ([], [], [27], [13], [15], [], []),
}
STAR = '<svg class="m" viewBox="-20 -20 40 40"><polygon fill="{}" points="' + " ".join(
    f"{r*__import__('math').cos(i*3.14159265/12):.1f},{r*__import__('math').sin(i*3.14159265/12):.1f}"
    for i in range(24) for r in [19 if i % 2 == 0 else 14.5]) + '"/></svg>'
MARK = {"new": '<i class="m new"></i>', "full": '<i class="m full"></i>', "per": '<i class="m per"></i>',
        "sfull": STAR.format("#ffc928"), "snew": STAR.format("#0b2550")}

def month(n):
    king, hl, new, full, per, sf, sn = DATA[n]
    out = f'<section><h2>{calendar.month_name[n]}</h2><div class="dow">' + "".join(f"<b>{d}</b>" for d in "SMTWTFS") + "</div>"
    for week in calendar.Calendar(firstweekday=6).monthdayscalendar(YEAR, n):
        out += '<div class="wk">'
        for col, days, cls in [(None, king, "king"), (None, hl, "hl")]:
            i = 0
            while i < 7:
                if week[i] and week[i] in days:
                    j = i
                    while j < 6 and week[j+1] and week[j+1] in days: j += 1
                    out += f'<u class="{cls}" style="left:{i*100/7:.3f}%;width:{(j-i+1)*100/7:.3f}%"></u>'
                    i = j + 1
                else: i += 1
        for d in week:
            marks = "".join(MARK[k] for k, l in [("new",new),("full",full),("sfull",sf),("snew",sn),("per",per)] if d in l)
            dark = " w" if d and (d in new or d in sn) else ""
            out += f'<span class="d{dark}">{marks}<em>{d or ""}</em></span>'
        out += "</div>"
    return out + "</section>"

key = lambda icon, text: f'<div class="k">{icon}<span>{text}</span></div>'
legend = "".join([
    key('<u class="sw king"></u>', "King Tide"),
    key('<u class="sw hl"></u>', "Higher &amp; Lower Water Expected"),
    key(f'<span class="ic">{MARK["new"]}</span>', "New Moon"),
    key(f'<span class="ic">{MARK["full"]}</span>', "Full Moon"),
    key(f'<span class="ic">{MARK["per"]}</span>', "Perigee"),
    key(f'<span class="ic">{MARK["snew"]}</span>', "Super New"),
    key(f'<span class="ic">{MARK["sfull"]}</span>', "Super Full"),
])
CSS = """
@font-face{font-family:'SS3';font-weight:600;src:url(../history/assets/ss3-600.woff2)}
@font-face{font-family:'SS3';font-weight:700;src:url(../history/assets/ss3-700.woff2)}
@font-face{font-family:'SS3';font-weight:900;src:url(../history/assets/ss3-900.woff2)}
*{box-sizing:border-box;margin:0;padding:0}
body{width:1920px;height:1080px;overflow:hidden;background:#e6ebf2;font-family:'SS3',Arial,sans-serif;color:#0c1b3d}
header{height:168px;background:radial-gradient(ellipse at 40% 40%,#0f4bb0,#0a2a6b 55%,#061b45);border-bottom:8px solid #1974ff;display:flex;align-items:center;justify-content:space-between;padding:0 40px;color:#fff}
h1{font-size:76px;font-weight:900;text-transform:uppercase;letter-spacing:1px;line-height:1}
h1 small{display:block;font-size:34px;color:#ffd23b;margin-top:8px;letter-spacing:3px}
header img{height:150px}
main{display:grid;grid-template-columns:repeat(4,1fr);grid-template-rows:repeat(3,264px);gap:10px;padding:14px 24px 0}
section{background:#fff;border-radius:10px;overflow:hidden;box-shadow:0 2px 8px #0b255033}
h2{height:40px;line-height:39px;background:#0a3d91;color:#fff;text-align:center;font-size:26px;font-weight:900;text-transform:uppercase;letter-spacing:3px}
.dow,.wk{display:grid;grid-template-columns:repeat(7,1fr);margin:0 8px;text-align:center}
.dow{height:28px;line-height:28px;font-size:18px;font-weight:900;color:#4d6288;border-bottom:2px solid #d5dde9;margin-bottom:3px}
.wk{position:relative;height:31.5px}
u{position:absolute;text-decoration:none}
.wk u{top:1px;bottom:1px;border-radius:9px}
.king{background:#ff9f2e}.hl{background:#b5dbff}
.d{position:relative;display:flex;align-items:center;justify-content:center;font-size:21px;font-weight:700}
em{font-style:normal;position:relative;z-index:2}
.w em{color:#fff}
.m{position:absolute;left:50%;top:50%;width:30px;height:30px;transform:translate(-50%,-50%);border-radius:50%}
svg.m{width:36px;height:36px;border-radius:0}
.new{background:#0b2550}.full{background:#ffc928}
.per{border:4px solid #c4121f;width:33px;height:33px}
footer{position:absolute;left:24px;right:24px;bottom:28px;height:46px;display:flex;align-items:center;justify-content:space-between}
.k{display:flex;align-items:center;gap:9px;font-size:23px;font-weight:700}
.sw{position:static;display:block;width:46px;height:28px;border-radius:8px}
.ic{position:relative;display:block;width:36px;height:36px}
.src{position:absolute;right:26px;bottom:5px;font-size:15px;font-weight:600;color:#4d6288}
"""
open("calendar.html","w").write(f"""<!DOCTYPE html><meta charset="utf-8"><title>CWG {YEAR} NC King Tides</title><style>{CSS}</style>
<header><h1>{YEAR} King Tides Calendar<small>NORTH CAROLINA COAST</small></h1><img src="../history/assets/logo.png" alt="Carolina Weather Group"></header>
<main>{"".join(month(n) for n in range(1,13))}</main><footer>{legend}</footer>
<div class="src">Source: NC King Tides Project</div>""")
