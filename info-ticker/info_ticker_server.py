"""CWG Info Ticker server. Created by Ricky Matthews (@wxrjm)

    python info_ticker_server.py
    Editor:      http://127.0.0.1:8790/
    OBS source:  http://127.0.0.1:8790/ticker
    Restream:    https://wxrjm.github.io/cwg-overlays/cwg-info-ticker.html
                 (updated with the editor's "Send to Restream" button)

Standard library only. News search uses the GDELT Project (gdeltproject.org), no API key.
"""
import hashlib, html, json, os, re, subprocess, sys, threading, time, webbrowser
import urllib.parse, urllib.request
from datetime import datetime, timezone
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

HERE = os.path.dirname(os.path.abspath(__file__))
PORT = int(sys.argv[1]) if len(sys.argv) > 1 else 8790
STATE_FILE = os.path.join(HERE, "info_ticker.json")
LOGOS = [os.path.join(HERE, "cwg_logo.png"), os.path.join(HERE, "..", "Graphics", "cwg_logo.png")]

NEWS_EVERY = 600      # seconds between automatic searches
MAX_AGE = 24 * 3600   # ignore stories older than this
MAX_HEADLINES = 25

GDELT = "https://api.gdeltproject.org/api/v2/doc/doc"
QUERY = ('("North Carolina" OR "South Carolina") (storm OR flooding OR tornado OR hurricane OR snow OR '
         'sleet OR "winter weather" OR "power outages" OR "severe weather") sourcelang:english sourcecountry:US')

WEATHER = re.compile(r"\b(weather|storms?|stormy|thunderstorms?|tornado(es)?|flood(s|ed|ing)?|rain(s|fall)?|snow(fall)?|"
    r"sleet|freezing|ice storm|icy|winter storm|hurricane|tropical (storm|depression)|wind(s|y)? (damage|gusts?|advisory)|"
    r"high winds?|damaging winds?|hail|lightning|power outages?|without power|drought|heat (wave|advisory|index)|"
    r"wildfires?|rip currents?|storm surge|coastal flooding|frost|freeze)\b", re.I)
NOT_WEATHER = re.compile(r"\b(Carolina Hurricanes|Canes|NHL|NBA|WNBA|NFL|hockey|football|basketball|baseball|Seattle Storm|"
    r"Gamecocks|Tar Heels|Wolfpack|Tigers|playoffs?|goalie|touchdown|recruit(ing)?|brainstorm|storms? back|"
    r"by storm|lottery|obituary)\b|Hurricanes (beat|fall|win|lose|sign|trade|edge|rally|top|host|visit)", re.I)
NC_WORDS = r"North Carolina|N\.C\.|\bNC\b|Charlotte|Raleigh|Durham|Greensboro|Winston-Salem|Fayetteville|Wilmington|Asheville|Outer Banks|Hatteras|Greenville, NC|New Bern|Triangle|Triad|Piedmont Triad"
SC_WORDS = r"South Carolina|S\.C\.|\bSC\b|Charleston|Columbia|Myrtle Beach|Spartanburg|Rock Hill|Hilton Head|Florence|Lowcountry|Midlands|Upstate|Pee Dee|Grand Strand|Horry"
# local outlets, by web domain
NC_SRC = r"^(wral|wbtv|wcnc|wsoctv|wect|witn|wnct|wcti12|wxii12|wfmynews2|myfox8|abc11|wlos|charlotteobserver|newsobserver|starnewsonline|citizen-times|qcnews|cbs17|portcitydaily|wunc|wccbcharlotte)\."
SC_SRC = r"^(wyff4|wspa|wistv|wltx|live5news|counton2|wbtw|wmbfnews|wpde|postandcourier|thestate|myrtlebeachonline|greenvilleonline|goupstate|islandpacket|foxcarolina|abcnews4|scdailygazette)\."

lock = threading.RLock()
status = {"news_time": 0, "news_error": ""}
DEFAULTS = {"label": "WEATHER INFO", "mode": "text", "auto_air": False, "show_source": True,
            "speed": 140, "size": 142, "items": [], "news": [],
            "show_socials": True, "socials": ["YouTube: youtube.com/@CarolinaWeatherGroup", "Facebook: facebook.com/CarolinaWeatherGroup", "X: @CarolinaWxGroup", "Instagram: @CarolinaWxGroup", "Patreon: patreon.com/cw/carolinaweathergroup"]}

def load():
    state = json.loads(json.dumps(DEFAULTS))
    try:
        with open(STATE_FILE, encoding="utf-8") as f:
            state.update(json.load(f))
    except FileNotFoundError:
        pass
    except Exception as e:
        print("Could not read", STATE_FILE, "-", e)
    if state["items"] == ["Paste your own information in the editor"]:
        state["items"] = []
    state["socials"] = ["Patreon: patreon.com/cw/carolinaweathergroup" if t == "Web: CarolinaWeatherGroup.com" else t for t in state["socials"]]
    return state

state = load()

def save():
    tmp = STATE_FILE + ".tmp"
    with open(tmp, "w", encoding="utf-8") as f:
        json.dump(state, f, indent=2)
    os.replace(tmp, STATE_FILE)

def headline(title, source):
    """Turn a news page title into a ticker headline."""
    t = html.unescape(title or "").strip()
    t = re.sub(r"\b([NS]) ?\. ?C ?\.", r"\1.C.", t)
    t = re.sub(r"(\d) ([.,]) (\d)", r"\1\2\3", t)
    t = re.sub(r" ([,.;:!?%])", r"\1", t)
    t = re.sub(r" ?([\u2019']) ?(s|t|re|ll|ve)\b", r"\1\2", t)
    if source and t.endswith(" - " + source):
        t = t[: -len(source) - 3]
    t = re.sub(r"^\s*(WATCH|VIDEO|PHOTOS?|LIVE( UPDATES| BLOG)?|BREAKING( NEWS)?|UPDATE|GALLERY|FIRST ALERT( WEATHER)?( DAY)?)\s*[:|\-]\s*", "", t, flags=re.I)
    t = re.split(r"\s+\|\s+", t)[0]
    t = re.sub(r"\s+", " ", t).strip(" -|:")
    t = re.sub(r"(?<![NS]\.C)\.$", "", t)
    if len(t) > 140:
        t = t[:140].rsplit(" ", 1)[0].rstrip(",;:") + "..."
    return t

def state_of(title, source):
    nc, sc = bool(re.search(NC_WORDS, title)), bool(re.search(SC_WORDS, title))
    if not (nc or sc):
        nc, sc = bool(re.search(NC_SRC, source, re.I)), bool(re.search(SC_SRC, source, re.I))
    return "NC/SC" if nc and sc else "NC" if nc else "SC" if sc else ""

def parse_articles(articles, now):
    out = []
    for art in articles:
        source = re.sub(r"^www\.", "", art.get("domain") or "")
        text = headline(art.get("title"), source)
        try:
            when = datetime.strptime(art.get("seendate", ""), "%Y%m%dT%H%M%SZ").replace(tzinfo=timezone.utc).timestamp()
        except ValueError:
            continue
        st = state_of(text, source)
        if now - when > MAX_AGE or not st or not WEATHER.search(text) or NOT_WEATHER.search(text):
            continue
        out.append({"text": text, "source": source, "state": st, "time": int(when), "link": art.get("url") or ""})
    return out

def words(s):
    return set(re.findall(r"[a-z]{4,}", s.lower()))

def search_news():
    now = time.time()
    url = GDELT + "?" + urllib.parse.urlencode({"query": QUERY, "mode": "artlist", "format": "json",
                                              "timespan": "24h", "maxrecords": 200, "sort": "datedesc"})
    try:
        req = urllib.request.Request(url, headers={"User-Agent": "CWG-InfoTicker"})
        with urllib.request.urlopen(req, timeout=30) as r:
            body = r.read().decode("utf-8", "replace")
        try:
            found = parse_articles(json.loads(body, strict=False).get("articles", []), now)
        except json.JSONDecodeError:
            raise RuntimeError(body.strip()[:120] or "empty reply")
    except Exception as e:
        status["news_error"] = str(e)
        expire()
        return
    found.sort(key=lambda h: -h["time"])
    picked = []
    for h in found:   # drop the same story told by several outlets
        w = words(h["text"])
        if any(len(w & words(p["text"])) >= 0.6 * max(1, min(len(w), len(words(p["text"])))) for p in picked):
            continue
        picked.append(h)
        if len(picked) >= MAX_HEADLINES:
            break
    with lock:
        status["news_error"] = ""
        old = {n["id"]: n for n in state["news"]}
        fresh = []
        for h in picked:
            h["id"] = hashlib.sha1((h["link"] or h["text"]).encode()).hexdigest()[:12]
            prev = old.get(h["id"])
            h["on"] = prev["on"] if prev else state["auto_air"]
            if prev:
                h["text"] = prev["text"]   # keep your wording
            fresh.append(h)
        # headlines you put on air stay until they age out
        ids = {h["id"] for h in fresh}
        fresh += [n for n in state["news"] if n["on"] and n["id"] not in ids and now - n["time"] <= MAX_AGE]
        state["news"] = fresh
        status["news_time"] = int(now)
        save()

def expire():
    with lock:
        keep = [n for n in state["news"] if time.time() - n["time"] <= MAX_AGE]
        if len(keep) != len(state["news"]):
            state["news"] = keep
            save()

def news_loop():
    last_try = 0
    while True:
        expire()
        if state["mode"] != "text" and time.time() - last_try >= NEWS_EVERY:
            last_try = time.time()
            try:
                search_news()
            except Exception as e:
                status["news_error"] = str(e)
        time.sleep(5)

def clean_update(d):
    """Accept only known settings with sane values."""
    with lock:
        if "label" in d: state["label"] = str(d["label"])[:40]
        if d.get("mode") in ("text", "news", "both"): state["mode"] = d["mode"]
        for k in ("auto_air", "show_source", "show_socials"):
            if k in d: state[k] = bool(d[k])
        if "speed" in d: state["speed"] = max(40, min(400, int(d["speed"])))
        if d.get("size") in (116, 142, 162): state["size"] = d["size"]
        if "items" in d:
            state["items"] = [str(s).strip()[:300] for s in d["items"] if str(s).strip()][:100]
        if "socials" in d:
            state["socials"] = [str(s).strip()[:300] for s in d["socials"] if str(s).strip()][:20]
        if "news" in d:   # edits/checks by id, so a search running meanwhile is not overwritten
            edits = {str(n.get("id")): n for n in d["news"]}
            for n in state["news"]:
                e = edits.get(n["id"])
                if e:
                    n["on"] = bool(e.get("on"))
                    n["text"] = str(e.get("text") or n["text"])[:300]
        save()

REPO = "https://github.com/wxrjm/cwg-overlays"
CLONE = os.path.join(HERE, "publish")
PUBLIC_FILE = "cwg-info-ticker.json"
publish_lock = threading.Lock()

def git(*args, cwd=CLONE):
    try:
        r = subprocess.run(["git"] + list(args), cwd=cwd, capture_output=True, text=True, timeout=180)
    except FileNotFoundError:
        raise RuntimeError("Git is not installed (git-scm.com)")
    if r.returncode:
        raise RuntimeError((r.stderr or r.stdout).strip()[-300:])
    return r.stdout

def public_content():
    """What is on air right now, and nothing else."""
    with lock:
        items = [] if state["mode"] == "news" else [{"text": t} for t in state["items"]]
        if state["mode"] != "text":
            items += [{"text": n["text"], "st": n["state"], "src": n["source"], "time": n["time"]}
                      for n in state["news"] if n["on"]]
        if state["show_socials"]:
            items += [{"text": t} for t in state["socials"]]
        return {k: state[k] for k in ("label", "size", "speed", "show_source")} | {"items": items}

def publish():
    """Send the on-air content to GitHub so the Restream widget picks it up."""
    with publish_lock:
        if not os.path.isdir(os.path.join(CLONE, ".git")):
            git("clone", "--depth", "1", REPO, CLONE, cwd=HERE)
        git("pull", "--ff-only")
        with open(os.path.join(CLONE, PUBLIC_FILE), "w", encoding="utf-8") as f:
            json.dump(public_content(), f, indent=2)
        git("add", PUBLIC_FILE)
        if git("status", "--porcelain", PUBLIC_FILE).strip():
            git("commit", "-m", "Update info ticker", "--", PUBLIC_FILE)
        git("push")

class Handler(BaseHTTPRequestHandler):
    def log_message(self, *a):
        pass

    def local(self):
        return self.headers.get("Host", "").split(":")[0] in ("127.0.0.1", "localhost")

    def send(self, code, body, kind="application/json"):
        if not isinstance(body, bytes):
            body = json.dumps(body).encode()
        self.send_response(code)
        self.send_header("Content-Type", kind)
        self.send_header("Content-Length", str(len(body)))
        self.send_header("Cache-Control", "no-store")
        self.end_headers()
        self.wfile.write(body)

    def file(self, path, kind):
        try:
            with open(path, "rb") as f:
                self.send(200, f.read(), kind)
        except OSError:
            self.send(404, {"error": "not found"})

    def do_GET(self):
        if not self.local():
            return self.send(403, {})
        p = self.path.split("?")[0]
        if p in ("/", "/editor"):
            self.file(os.path.join(HERE, "editor.html"), "text/html; charset=utf-8")
        elif p == "/ticker":
            self.file(os.path.join(HERE, "ticker.html"), "text/html; charset=utf-8")
        elif p == "/logo":
            self.file(next((x for x in LOGOS if os.path.exists(x)), LOGOS[0]), "image/png")
        elif p == "/api/state":
            with lock:
                self.send(200, dict(state, **status))
        else:
            self.send(404, {"error": "not found"})

    def do_POST(self):
        # JSON-only + local Host: other websites in your browser cannot change what is on air
        if not self.local() or self.headers.get("Content-Type", "").split(";")[0] != "application/json":
            return self.send(403, {})
        try:
            data = json.loads(self.rfile.read(min(int(self.headers.get("Content-Length", 0)), 500000)) or b"{}")
            if self.path == "/api/save":
                clean_update(data)
            elif self.path == "/api/publish":
                publish()
            elif self.path == "/api/search":
                search_news()
            else:
                return self.send(404, {})
        except Exception as e:
            return self.send(400, {"error": str(e)})
        with lock:
            self.send(200, dict(state, **status))

if __name__ == "__main__":
    server = ThreadingHTTPServer(("127.0.0.1", PORT), Handler)
    threading.Thread(target=news_loop, daemon=True).start()
    url = f"http://127.0.0.1:{PORT}/"
    print(f"Editor:     {url}\nOBS source: {url}ticker\nLeave this window open.")
    if "--no-browser" not in sys.argv:
        webbrowser.open(url)
    server.serve_forever()
