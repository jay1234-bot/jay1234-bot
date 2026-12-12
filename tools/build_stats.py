#!/usr/bin/env python3
"""
Builds SELF-HOSTED, animated stat cards from live GitHub data -> assets/stats/*.svg
No third-party widget services are used, so nothing can show up as a broken image.

Runs automatically in GitHub Actions (.github/workflows/stats.yml).
Local test:  GH_USER=jay1234-bot python tools/build_stats.py
Standard library only.
"""
import os, re, sys, json, math, base64, textwrap, datetime as dt
import urllib.request

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from generate_assets import (SANS, MONO, INK, MUTED, LINE, BLUE, VIOLET, CYAN, PINK, AMBER, GREEN,
                             NS, esc, kt, entrance, shadow)

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(ROOT, "assets", "stats")
os.makedirs(OUT, exist_ok=True)

USER = os.environ.get("GH_USER", "jay1234-bot")
TOKEN = os.environ.get("GITHUB_TOKEN", "")
MOCK = os.environ.get("MOCK") == "1"

# Want to choose exactly which repos appear in "Featured repositories"?
# Put up to 4 repo names here, e.g. FEATURED_REPOS = ["my-portfolio", "my-best-project"]
# Leave it empty to auto-pick (most starred, then most recently pushed).
FEATURED_REPOS = []


def put(name, s):
    with open(os.path.join(OUT, name), "w", encoding="utf-8") as f:
        f.write(s)


# ------------------------------------------------------------------ FETCH
def http(url, binary=False, accept=None):
    h = {"User-Agent": "profile-readme-builder"}
    if accept:
        h["Accept"] = accept
    if TOKEN and "api.github.com" in url:
        h["Authorization"] = f"Bearer {TOKEN}"
    req = urllib.request.Request(url, headers=h)
    with urllib.request.urlopen(req, timeout=25) as r:
        data = r.read()
        return (data, r.headers.get("Content-Type", "")) if binary else data.decode("utf-8", "replace")


def api(path):
    try:
        return json.loads(http("https://api.github.com" + path))
    except Exception as e:
        print("  api failed:", path, e)
        return None


def fetch_calendar():
    try:
        html = http(f"https://github.com/users/{USER}/contributions")
    except Exception as e:
        print("  calendar failed:", e)
        return None
    tips = {}
    for m in re.finditer(r'<tool-tip[^>]*for="(contribution-day-component-[\d-]+)"[^>]*>([^<]*)</tool-tip>', html):
        t = m.group(2).strip()
        n = re.match(r"(\d+)\s+contribution", t)
        tips[m.group(1)] = int(n.group(1)) if n else 0
    days = []
    for m in re.finditer(r"<td[^>]*>", html):
        tag = m.group(0)
        d = re.search(r'data-date="([\d-]+)"', tag)
        if not d:
            continue
        i = re.search(r'id="([^"]+)"', tag)
        lv = re.search(r'data-level="(\d)"', tag)
        level = int(lv.group(1)) if lv else 0
        cnt = tips.get(i.group(1)) if i else None
        if cnt is None:
            cnt = level
        days.append({"date": dt.date.fromisoformat(d.group(1)), "level": level, "count": cnt})
    days.sort(key=lambda x: x["date"])
    return days or None


def streaks(days):
    if not days:
        return 0, 0
    best = cur = run = 0
    for d in days:
        run = run + 1 if d["count"] > 0 else 0
        best = max(best, run)
    i = len(days) - 1
    if days[i]["count"] == 0:  # today may not have activity yet
        i -= 1
    while i >= 0 and days[i]["count"] > 0:
        cur += 1
        i -= 1
    return cur, best


def collect():
    data = {"user": None, "repos": None, "langs": None, "days": None, "avatar": None, "prs": None}
    if MOCK:
        import random
        r = random.Random(3)
        data["user"] = {"login": USER, "name": "Krishan", "bio": "Full-stack developer who loves clean code, motion and shipping fast.",
                        "public_repos": 18, "followers": 42, "following": 31, "created_at": "2024-10-07T00:00:00Z"}
        data["repos"] = [
            {"name": "portfolio-site", "description": "My personal portfolio with smooth animations and a clean, responsive layout.", "language": "JavaScript", "stargazers_count": 14, "forks_count": 3, "pushed_at": "2026-12-01T00:00:00Z", "fork": False},
            {"name": "discord-helper-bot", "description": "A friendly Discord bot that automates moderation and fun commands.", "language": "Python", "stargazers_count": 9, "forks_count": 2, "pushed_at": "2026-11-20T00:00:00Z", "fork": False},
            {"name": "ui-kit", "description": "Tiny collection of reusable UI components.", "language": "TypeScript", "stargazers_count": 5, "forks_count": 0, "pushed_at": "2026-10-02T00:00:00Z", "fork": False},
            {"name": "dotfiles", "description": None, "language": "Shell", "stargazers_count": 1, "forks_count": 0, "pushed_at": "2026-09-02T00:00:00Z", "fork": False},
        ]
        data["langs"] = {"JavaScript": 52000, "Python": 31000, "TypeScript": 22000, "HTML": 15000, "CSS": 9000, "Shell": 3000}
        days, d0 = [], dt.date.today() - dt.timedelta(days=364)
        for i in range(365):
            c = max(0, int(r.gauss(2.5, 3))) if r.random() > .35 else 0
            days.append({"date": d0 + dt.timedelta(days=i), "count": c, "level": 0 if c == 0 else min(4, 1 + c // 3)})
        data["days"] = days
        data["prs"] = 21
        return data

    data["days"] = fetch_calendar()
    u = api(f"/users/{USER}")
    data["user"] = u
    repos = api(f"/users/{USER}/repos?per_page=100&sort=pushed&type=owner")
    data["repos"] = repos
    if repos:
        langs = {}
        own = [r for r in repos if not r.get("fork")][:25]
        for r in own:
            L = api(f"/repos/{USER}/{r['name']}/languages")
            for k, v in (L or {}).items():
                langs[k] = langs.get(k, 0) + v
        data["langs"] = langs
    pr = api(f"/search/issues?q=author:{USER}+type:pr&per_page=1")
    data["prs"] = pr.get("total_count") if pr else None
    if u and u.get("avatar_url"):
        try:
            b, ct = http(u["avatar_url"] + ("&" if "?" in u["avatar_url"] else "?") + "s=240", binary=True)
            data["avatar"] = f"data:{ct.split(';')[0] or 'image/png'};base64," + base64.b64encode(b).decode()
        except Exception as e:
            print("  avatar failed:", e)
    return data


# ---------------------------------------------------------------- HELPERS
GOALS = [5, 10, 25, 50, 100, 250, 500, 1000, 2500, 5000, 10000]


def next_goal(v):
    for g in GOALS:
        if v < g:
            return g
    return GOALS[-1]


def fmt(v):
    return "—" if v is None else f"{v:,}"


def head(W, H, title, defs=""):
    return (f'<svg {NS} viewBox="0 0 {W} {H}" width="{W}" height="{H}" role="img" aria-label="{esc(title)}">'
            f"<title>{esc(title)}</title><defs>{shadow('cs', BLUE, '.12', 10, 12)}"
            f'<linearGradient id="g1" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="{BLUE}"/><stop offset="1" stop-color="{VIOLET}"/></linearGradient>'
            f'<linearGradient id="g2" x1="0" x2="1"><stop offset="0" stop-color="{BLUE}"/><stop offset=".5" stop-color="{VIOLET}"/><stop offset="1" stop-color="#06b6d4"/></linearGradient>'
            f"{defs}</defs>"
            f'<rect width="{W}" height="{H}" fill="#fff"/>')


def card(x, y, w, h, r=22):
    return f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="{r}" fill="#fff" stroke="{LINE}" filter="url(#cs)"/>'


# ------------------------------------------------------------ PROFILE CARD
def profile_card(d):
    u = d["user"] or {}
    W, H = 1000, 270
    name = u.get("name") or u.get("login") or USER
    login = u.get("login") or USER
    bio = u.get("bio") or "Building in public — one commit at a time."
    since = ""
    if u.get("created_at"):
        since = dt.datetime.fromisoformat(u["created_at"].replace("Z", "+00:00")).strftime("%b %Y")
    stars = sum(r.get("stargazers_count", 0) for r in d["repos"]) if d["repos"] else None
    chips = [("Repos", u.get("public_repos")), ("Followers", u.get("followers")), ("Following", u.get("following")), ("Stars", stars)]
    cx, cy = 122, 135
    s = [head(W, H, f"{name} GitHub profile",
              f'<clipPath id="av"><circle cx="{cx}" cy="{cy}" r="58"/></clipPath>'
              f'<filter id="bl" x="-50%" y="-50%" width="200%" height="200%"><feGaussianBlur stdDeviation="26"/></filter>'
              f'<clipPath id="cc"><rect x="20" y="20" width="960" height="230" rx="24"/></clipPath>')]
    s.append(card(20, 20, 960, 230, 24))
    s.append('<g clip-path="url(#cc)">'
             f'<circle cx="860" cy="40" r="110" fill="#c7d2fe" opacity=".45" filter="url(#bl)"><animate attributeName="cx" values="860;780;860" dur="9s" repeatCount="indefinite"/></circle>'
             f'<circle cx="150" cy="250" r="90" fill="#bae6fd" opacity=".4" filter="url(#bl)"><animate attributeName="cx" values="150;260;150" dur="11s" repeatCount="indefinite"/></circle>'
             f'<rect x="20" y="20" width="960" height="4" fill="url(#g2)"/></g>')
    # avatar
    s.append(f'<circle cx="{cx}" cy="{cy}" r="70" fill="none" stroke="url(#g2)" stroke-width="3.5" stroke-linecap="round" stroke-dasharray="150 290">'
             f'<animateTransform attributeName="transform" type="rotate" from="0 {cx} {cy}" to="360 {cx} {cy}" dur="6s" repeatCount="indefinite"/></circle>')
    s.append(f'<circle cx="{cx}" cy="{cy}" r="64" fill="none" stroke="{LINE}" stroke-width="1.5"/>')
    if d.get("avatar"):
        s.append(f'<image href="{d["avatar"]}" x="{cx-58}" y="{cy-58}" width="116" height="116" clip-path="url(#av)" preserveAspectRatio="xMidYMid slice"/>')
    else:
        s.append(f'<circle cx="{cx}" cy="{cy}" r="58" fill="url(#g1)"/>'
                 f'<text x="{cx}" y="{cy+20}" text-anchor="middle" font-family="{SANS}" font-size="56" font-weight="800" fill="#fff">{esc(name[:1].upper())}</text>')
    s.append(f'<circle cx="{cx+46}" cy="{cy+46}" r="9" fill="#22c55e" stroke="#fff" stroke-width="3"><animate attributeName="opacity" values="1;.5;1" dur="2.4s" repeatCount="indefinite"/></circle>')
    # text
    sub = f"@{login}" + (f"  ·  Member since {since}" if since else "")
    s.append(f'<g>{entrance(.1, .8, 14)}'
             f'<text x="230" y="92" font-family="{SANS}" font-size="40" font-weight="800" letter-spacing="-1" fill="{INK}">{esc(name)}</text>'
             f'<text x="232" y="120" font-family="{MONO}" font-size="15" fill="{BLUE}">{esc(sub)}</text></g>')
    for i, line in enumerate(textwrap.wrap(bio, 72)[:2]):
        s.append(f'<text x="232" y="{150+i*22}" font-family="{SANS}" font-size="16" fill="{MUTED}">{esc(line)}{entrance(.3, .8, 10)}</text>')
    x = 232
    for i, (lab, v) in enumerate(chips):
        wch = 150
        s.append(f'<g>{entrance(.4+i*.12, .7, 14)}<rect x="{x}" y="188" width="{wch}" height="40" rx="20" fill="#f8fafc" stroke="{LINE}"/>'
                 f'<text x="{x+20}" y="214" font-family="{SANS}" font-size="18" font-weight="800" fill="{INK}">{fmt(v)}</text>'
                 f'<text x="{x+wch-16}" y="213" text-anchor="end" font-family="{SANS}" font-size="12" font-weight="700" letter-spacing="1.4" fill="{MUTED}">{lab.upper()}</text></g>')
        x += wch + 14
    s.append("</svg>")
    put("profile-card.svg", "".join(s))


# ------------------------------------------------------------- STATS TILES
def stats_tiles(d):
    days = d["days"]
    total = sum(x["count"] for x in days) if days else None
    active = sum(1 for x in days if x["count"] > 0) if days else None
    cur, best = streaks(days) if days else (None, None)
    repos = (d["user"] or {}).get("public_repos")
    stars = sum(r.get("stargazers_count", 0) for r in d["repos"]) if d["repos"] else None
    tiles = [("Contributions", total, "last 12 months", BLUE), ("Active days", active, "days with activity", VIOLET),
             ("Current streak", cur, "days in a row", PINK), ("Longest streak", best, "best run this year", AMBER),
             ("Public repos", repos, "projects shared", GREEN), ("Stars earned", stars, "across all repos", CYAN)]
    W, H = 1000, 350
    s = [head(W, H, "GitHub numbers")]
    for i, (lab, v, sub, c) in enumerate(tiles):
        x, y = 20 + (i % 3) * 330, 20 + (i // 3) * 165
        cx, cy, r = x + 62, y + 70, 36
        C = 2 * math.pi * r
        goal = next_goal(v or 0)
        prop = 0 if not v else max(.05, min(1, v / goal))
        dl = i * .15
        s.append(f'<g>{entrance(dl, .8, 20)}{card(x, y, 300, 140)}'
                 f'<circle cx="{cx}" cy="{cy}" r="{r}" fill="none" stroke="#eef2f7" stroke-width="9"/>'
                 f'<circle cx="{cx}" cy="{cy}" r="{r}" fill="none" stroke="{c}" stroke-width="9" stroke-linecap="round" transform="rotate(-90 {cx} {cy})" stroke-dasharray="0 {C:.1f}">'
                 f'<animate attributeName="stroke-dasharray" values="0 {C:.1f};{prop*C:.1f} {C:.1f}" keyTimes="0;1" dur="1.6s" begin="{dl+.3}s" fill="freeze" calcMode="spline" keySplines=".2 .8 .2 1"/></circle>'
                 f'<circle cx="{cx}" cy="{cy}" r="{r-16}" fill="{c}" opacity=".10"><animate attributeName="r" values="{r-16};{r-12};{r-16}" dur="3s" repeatCount="indefinite"/></circle>'
                 f'<text x="{x+118}" y="{y+62}" font-family="{SANS}" font-size="38" font-weight="800" letter-spacing="-1" fill="{INK}">{fmt(v)}</text>'
                 f'<text x="{x+120}" y="{y+88}" font-family="{SANS}" font-size="12.5" font-weight="800" letter-spacing="1.8" fill="{c}">{lab.upper()}</text>'
                 f'<text x="{x+120}" y="{y+108}" font-family="{SANS}" font-size="13" fill="{MUTED}">{sub}</text>'
                 f'<text x="{x+120}" y="{y+126}" font-family="{MONO}" font-size="11.5" fill="#94a3b8">next goal · {goal}</text></g>')
    s.append("</svg>")
    put("stats.svg", "".join(s))


# --------------------------------------------------------------- LANGUAGES
LANG_COLORS = {"JavaScript": "#f1e05a", "TypeScript": "#3178c6", "Python": "#3572a5", "HTML": "#e34c26", "CSS": "#8b5cf6",
               "Java": "#b07219", "C++": "#f34b7d", "C": "#8a8a8a", "Shell": "#89e051", "PHP": "#4f5d95", "Go": "#00add8",
               "Rust": "#dea584", "Kotlin": "#a97bff", "Dart": "#00b4ab", "Ruby": "#cc342d", "Jupyter Notebook": "#da5b0b",
               "Batchfile": "#c1f12e", "SCSS": "#c6538c", "Vue": "#41b883", "Lua": "#000080"}


def languages(d):
    W, H = 1000, 230
    langs = sorted((d["langs"] or {}).items(), key=lambda kv: -kv[1])
    s = [head(W, H, "Most used languages", '<clipPath id="bc"><rect x="50" y="78" width="900" height="22" rx="11"/></clipPath>')]
    s.append(card(20, 20, 960, 190))
    s.append(f'<text x="50" y="62" font-family="{SANS}" font-size="13" font-weight="800" letter-spacing="3.5" fill="{BLUE}">MOST USED LANGUAGES</text>')
    s.append(f'<rect x="50" y="78" width="900" height="22" rx="11" fill="#eef2f7"/>')
    if langs:
        tot = sum(v for _, v in langs)
        top = langs[:6]
        other = tot - sum(v for _, v in top)
        if other > 0:
            top.append(("Other", other))
        x = 50.0
        s.append('<g clip-path="url(#bc)">')
        for i, (n, v) in enumerate(top):
            wd = 900 * v / tot
            c = LANG_COLORS.get(n, "#94a3b8")
            s.append(f'<rect x="{x:.1f}" y="78" width="0" height="22" fill="{c}"><animate attributeName="width" values="0;{wd:.1f}" dur=".9s" begin="{.2+i*.18}s" fill="freeze" calcMode="spline" keySplines=".2 .8 .2 1" keyTimes="0;1"/></rect>')
            x += wd
        s.append(f'<rect x="-200" y="78" width="120" height="22" fill="#fff" opacity=".35" transform="skewX(-20)"><animate attributeName="x" values="-200;1100" dur="3.2s" begin="2s" repeatCount="indefinite"/></rect></g>')
        for i, (n, v) in enumerate(top):
            col, row = i % 4, i // 4
            lx, ly = 50 + col * 225, 140 + row * 34
            c = LANG_COLORS.get(n, "#94a3b8")
            s.append(f'<g>{entrance(.5+i*.1, .6, 8)}<circle cx="{lx+7}" cy="{ly-5}" r="7" fill="{c}"/>'
                     f'<text x="{lx+22}" y="{ly}" font-family="{SANS}" font-size="15" font-weight="700" fill="#1e293b">{esc(n)}</text>'
                     f'<text x="{lx+22+len(n)*8.4+8:.0f}" y="{ly}" font-family="{MONO}" font-size="13" fill="{MUTED}">{100*v/tot:.1f}%</text></g>')
    else:
        s.append(f'<text x="50" y="146" font-family="{SANS}" font-size="15" fill="{MUTED}">Languages will appear here as soon as you push some code.</text>')
    s.append("</svg>")
    put("languages.svg", "".join(s))


# ----------------------------------------------------------------- HEATMAP
LV = ["#edf2f9", "#c7d9fb", "#8fb4f8", "#4f84f0", "#6d3df0"]


def heatmap(d):
    days = d["days"]
    W, H = 1000, 290
    s = [head(W, H, "Contribution heatmap", '<clipPath id="gc"><rect x="52" y="84" width="900" height="124"/></clipPath>'
              '<linearGradient id="sc" x1="0" x2="1"><stop offset="0" stop-color="#6d3df0" stop-opacity="0"/><stop offset=".5" stop-color="#6d3df0" stop-opacity=".28"/><stop offset="1" stop-color="#6d3df0" stop-opacity="0"/></linearGradient>')]
    s.append(card(20, 20, 960, 250))
    total = sum(x["count"] for x in days) if days else None
    s.append(f'<text x="50" y="58" font-family="{SANS}" font-size="13" font-weight="800" letter-spacing="3.5" fill="{BLUE}">CONTRIBUTION HEATMAP</text>')
    s.append(f'<text x="950" y="58" text-anchor="end" font-family="{SANS}" font-size="15" font-weight="700" fill="{INK}">{fmt(total)} contributions in the last year</text>')
    if days:
        first = days[0]["date"]
        origin = first - dt.timedelta(days=(first.weekday() + 1) % 7)  # Sunday on/before first day
        PITCH, CELL = 17, 14
        x0, y0 = 52, 86
        months, lastm = [], None
        s.append('<g clip-path="url(#gc)">')
        for x in days:
            off = (x["date"] - origin).days
            col, row = off // 7, off % 7
            if col > 52:
                continue
            c = LV[x["level"]]
            cx, cy = x0 + col * PITCH, y0 + row * PITCH
            s.append(f'<rect x="{cx}" y="{cy}" width="{CELL}" height="{CELL}" rx="3.5" fill="{c}"><animate attributeName="opacity" values="0;1" dur=".45s" begin="{col*.03:.2f}s" fill="freeze"/></rect>')
            if row == 0 and x["date"].month != lastm:
                months.append((col, x["date"].strftime("%b")))
                lastm = x["date"].month
        s.append(f'<rect x="0" y="80" width="90" height="134" fill="url(#sc)"><animate attributeName="x" values="20;960" dur="5.5s" begin="2s" repeatCount="indefinite"/></rect></g>')
        for col, m in months[1:] if len(months) > 1 else months:
            s.append(f'<text x="{x0+col*PITCH}" y="78" font-family="{SANS}" font-size="12" fill="{MUTED}">{m}</text>')
        for r, lab in ((1, "Mon"), (3, "Wed"), (5, "Fri")):
            s.append(f'<text x="46" y="{y0+r*PITCH+11}" text-anchor="end" font-family="{SANS}" font-size="10.5" fill="#94a3b8">{lab}</text>')
    else:
        s.append(f'<text x="500" y="150" text-anchor="middle" font-family="{SANS}" font-size="15" fill="{MUTED}">Contribution data is loading…</text>')
    lx = 740
    s.append(f'<text x="{lx-8}" y="244" text-anchor="end" font-family="{SANS}" font-size="12" fill="{MUTED}">Less</text>')
    for i, c in enumerate(LV):
        s.append(f'<rect x="{lx+i*20}" y="233" width="14" height="14" rx="3.5" fill="{c}"/>')
    s.append(f'<text x="{lx+106}" y="244" font-family="{SANS}" font-size="12" fill="{MUTED}">More</text>')
    s.append("</svg>")
    put("heatmap.svg", "".join(s))


# ------------------------------------------------------------ ACHIEVEMENTS
TIERS = [("Locked", "#cbd5e1", "#e2e8f0"), ("Bronze", "#b45309", "#fbbf24"), ("Silver", "#64748b", "#cbd5e1"),
         ("Gold", "#ca8a04", "#fde047"), ("Platinum", "#0891b2", "#67e8f9")]


def tier(v, th):
    if v is None:
        return 0
    return sum(1 for t in th if v >= t)


def achievements(d):
    days = d["days"]
    total = sum(x["count"] for x in days) if days else None
    active = sum(1 for x in days if x["count"] > 0) if days else None
    cur, best = streaks(days) if days else (None, None)
    repos = (d["user"] or {}).get("public_repos")
    stars = sum(r.get("stargazers_count", 0) for r in d["repos"]) if d["repos"] else None
    fol = (d["user"] or {}).get("followers")
    items = [("Contributor", total, [10, 100, 500, 1000]), ("Consistent", best, [3, 7, 14, 30]),
             ("Builder", repos, [1, 5, 15, 30]), ("Starred", stars, [1, 10, 50, 100]),
             ("Followed", fol, [1, 10, 50, 100]), ("Active", active, [10, 50, 100, 200])]
    W, H = 1000, 290
    s = [head(W, H, "Achievements")]
    for i, (name, v, th) in enumerate(items):
        x = 20 + i * 162
        t = tier(v, th)
        tname, c1, c2 = TIERS[t]
        nxt = next((g for g in th if (v or 0) < g), None)
        cx, cy = x + 75, 112
        lock_op = '' if t else ' opacity=".7"'
        pts = " ".join(f"{cx+48*math.cos(math.radians(60*k-90)):.1f},{cy+48*math.sin(math.radians(60*k-90)):.1f}" for k in range(6))
        pts2 = " ".join(f"{cx+39*math.cos(math.radians(60*k-90)):.1f},{cy+39*math.sin(math.radians(60*k-90)):.1f}" for k in range(6))
        s.append(f'<g>{entrance(i*.14, .8, 22)}{card(x, 20, 150, 250, 20)}'
                 f'<defs><linearGradient id="hx{i}" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="{c2}"/><stop offset="1" stop-color="{c1}"/></linearGradient></defs>'
                 f'<g><animateTransform attributeName="transform" type="translate" values="0 0;0 -5;0 0" dur="{3+i*.3:.1f}s" repeatCount="indefinite"/>'
                 f'<polygon points="{pts}" fill="url(#hx{i})" {lock_op}/>'
                 f'<polygon points="{pts2}" fill="#fff" opacity="{.92 if t else .8}"/>'
                 f'<text x="{cx}" y="{cy+9}" text-anchor="middle" font-family="{SANS}" font-size="26" font-weight="800" fill="{c1 if t else "#94a3b8"}">{fmt(v)}</text></g>'
                 f'<text x="{cx}" y="{cy+88}" text-anchor="middle" font-family="{SANS}" font-size="17" font-weight="800" fill="{INK}">{name}</text>'
                 f'<rect x="{cx-36}" y="{cy+100}" width="72" height="24" rx="12" fill="{c2}" opacity=".35"/>'
                 f'<text x="{cx}" y="{cy+116}" text-anchor="middle" font-family="{SANS}" font-size="11.5" font-weight="800" letter-spacing="1.4" fill="{c1}">{tname.upper()}</text>'
                 f'<text x="{cx}" y="{cy+142}" text-anchor="middle" font-family="{MONO}" font-size="11" fill="#94a3b8">{"next · "+str(nxt) if nxt else "max tier!"}</text></g>')
    s.append("</svg>")
    put("achievements.svg", "".join(s))


# ------------------------------------------------------------------- REPOS
def repos_svg(d):
    allr = [r for r in (d["repos"] or []) if not r.get("fork")]
    if FEATURED_REPOS:
        by = {r["name"].lower(): r for r in (d["repos"] or [])}
        repos = [by[n.lower()] for n in FEATURED_REPOS if n.lower() in by][:4]
    else:
        allr.sort(key=lambda r: (r.get("stargazers_count", 0), r.get("pushed_at") or ""), reverse=True)
        repos = allr[:4]
    W = 1000
    rows = max(1, math.ceil(len(repos) / 2))
    H = 40 + rows * 170 - 20
    s = [head(W, H, "Featured repositories")]
    if not repos:
        s.append(card(20, 20, 960, 130))
        s.append(f'<text x="500" y="92" text-anchor="middle" font-family="{SANS}" font-size="18" font-weight="700" fill="{INK}">Your projects will be featured here</text>'
                 f'<text x="500" y="118" text-anchor="middle" font-family="{SANS}" font-size="14" fill="{MUTED}">Push a public repository and this card updates automatically.</text></svg>')
        put("repos.svg", "".join(s))
        return
    for i, r in enumerate(repos):
        x, y = 20 + (i % 2) * 490, 20 + (i // 2) * 170
        name = r["name"] if len(r["name"]) <= 30 else r["name"][:29] + "…"
        desc = r.get("description") or "No description yet — but the code speaks for itself."
        lines = textwrap.wrap(desc, 54)
        if len(lines) > 2:
            lines = lines[:2]
            lines[1] = lines[1][:51].rstrip() + "…"
        lang = r.get("language")
        lc = LANG_COLORS.get(lang, "#94a3b8")
        upd = ""
        if r.get("pushed_at"):
            upd = dt.datetime.fromisoformat(r["pushed_at"].replace("Z", "+00:00")).strftime("%b %Y")
        accent = [BLUE, VIOLET, CYAN, PINK][i % 4]
        s.append(f'<g>{entrance(i*.18, .8, 22)}{card(x, y, 470, 150)}'
                 f'<rect x="{x+1}" y="{y+22}" width="5" height="106" rx="2.5" fill="{accent}"><animate attributeName="height" values="30;106;30" dur="5s" repeatCount="indefinite"/></rect>'
                 f'<g transform="translate({x+28} {y+28})" fill="none" stroke="{accent}" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="M2 5a2 2 0 012-2h5l2 3h7a2 2 0 012 2v8a2 2 0 01-2 2H4a2 2 0 01-2-2z"/></g>'
                 f'<text x="{x+62}" y="{y+46}" font-family="{SANS}" font-size="20" font-weight="800" fill="{INK}">{esc(name)}</text>')
        for j, ln in enumerate(lines):
            s.append(f'<text x="{x+30}" y="{y+78+j*21}" font-family="{SANS}" font-size="14" fill="{MUTED}">{esc(ln)}</text>')
        fx = x + 30
        if lang:
            s.append(f'<circle cx="{fx+6}" cy="{y+126}" r="6" fill="{lc}"/><text x="{fx+20}" y="{y+131}" font-family="{SANS}" font-size="13" font-weight="700" fill="#334155">{esc(lang)}</text>')
            fx += 20 + len(lang) * 8 + 22
        s.append(f'<text x="{fx}" y="{y+131}" font-family="{SANS}" font-size="13" fill="{MUTED}">★ {r.get("stargazers_count", 0)}</text>')
        s.append(f'<text x="{fx+52}" y="{y+131}" font-family="{SANS}" font-size="13" fill="{MUTED}">forks {r.get("forks_count", 0)}</text>')
        if upd:
            s.append(f'<text x="{x+446}" y="{y+131}" text-anchor="end" font-family="{MONO}" font-size="11.5" fill="#94a3b8">updated {upd}</text>')
        s.append("</g>")
    s.append("</svg>")
    put("repos.svg", "".join(s))


# -------------------------------------------------------------------- MAIN
if __name__ == "__main__":
    print(f"building stats for {USER} (mock={MOCK})")
    data = collect()
    for fn in (profile_card, stats_tiles, languages, heatmap, achievements, repos_svg):
        try:
            fn(data)
            print("  ok", fn.__name__)
        except Exception as e:
            import traceback
            traceback.print_exc()
            print("  FAILED", fn.__name__, e)
    print("done ->", OUT)
