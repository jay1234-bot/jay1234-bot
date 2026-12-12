#!/usr/bin/env python3
"""
Generates every animated SVG used by the profile README.
Run:  python tools/generate_assets.py     (from the repo root)
Edit the lists / text below, re-run, commit the new assets/*.svg files.
"""
import os, random

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
A = os.path.join(ROOT, "assets")
os.makedirs(A, exist_ok=True)

# ----------------------------------------------------------------- CONFIG
NAME = "Krishan"
GITHUB = "jay1234-bot"
INSTAGRAM = "wtf.coder_"
X_HANDLE = "krishancode"
DISCORD = "krishan_1919"

ROLES = ["Full-Stack Developer", "UI & Motion Craftsman", "Open-Source Builder",
         "Automation Tinkerer", "Creative Coder"]

STACK_ROWS = [
    ["JavaScript", "TypeScript", "React", "Next.js", "Node.js", "Express", "Tailwind CSS", "HTML5", "CSS3", "REST APIs", "GraphQL"],
    ["Python", "Git", "GitHub Actions", "Docker", "Linux", "Bash", "Automation", "Web Scraping", "Bots", "CI/CD"],
    ["MongoDB", "PostgreSQL", "Firebase", "Figma", "UI Design", "Motion Design", "Clean Code", "Open Source", "Problem Solving", "Responsive"],
]

# ----------------------------------------------------------------- HELPERS
SANS = "'Segoe UI',system-ui,-apple-system,'Helvetica Neue',Arial,sans-serif"
MONO = "ui-monospace,SFMono-Regular,'SF Mono',Menlo,Consolas,'Liberation Mono',monospace"
INK, MUTED, LINE = "#0b1220", "#64748b", "#e2e8f0"
BLUE, VIOLET, CYAN, PINK, AMBER, GREEN = "#2563eb", "#7c3aed", "#0891b2", "#ec4899", "#f59e0b", "#059669"
NS = 'xmlns="http://www.w3.org/2000/svg"'


def write(name, content):
    with open(os.path.join(A, name), "w", encoding="utf-8") as f:
        f.write(content)


def esc(t):
    return t.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")


def kt(points):
    """points: list of (t in 0..1, value) -> (keyTimes, values) strings."""
    pts = []
    for t, v in points:
        t = max(0.0, min(1.0, t))
        if pts and abs(pts[-1][0] - t) < 1e-6:
            pts[-1] = (t, v)
        else:
            pts.append((t, v))
    if pts[0][0] > 0:
        pts.insert(0, (0.0, pts[0][1]))
    if pts[-1][0] < 1:
        pts.append((1.0, pts[-1][1]))
    return ";".join(f"{t:.5f}" for t, _ in pts), ";".join(str(v) for _, v in pts)


def entrance(delay, dur=1.0, dy=22):
    """fade + rise once, with a delay (base state stays visible as fallback)."""
    total = delay + dur
    k = max(delay / total, 0.001)
    sp = 'calcMode="spline" keySplines="0 0 1 1;.16 1 .3 1"'
    return (f'<animate attributeName="opacity" values="0;0;1" keyTimes="0;{k:.4f};1" dur="{total}s" fill="freeze" {sp}/>'
            f'<animateTransform attributeName="transform" type="translate" values="0 {dy};0 {dy};0 0" '
            f'keyTimes="0;{k:.4f};1" dur="{total}s" fill="freeze" {sp}/>')


def shadow(fid, color=BLUE, op=".14", dy=8, sd=10):
    return (f'<filter id="{fid}" x="-30%" y="-30%" width="160%" height="170%">'
            f'<feDropShadow dx="0" dy="{dy}" stdDeviation="{sd}" flood-color="{color}" flood-opacity="{op}"/></filter>')


# ----------------------------------------------------------------- HEADER
def header():
    W, H = 1200, 440
    r = random.Random(11)
    cols = [BLUE, VIOLET, "#06b6d4", PINK, AMBER]
    s = [f'<svg {NS} viewBox="0 0 {W} {H}" width="{W}" height="{H}" role="img" aria-label="Hi there, I’m {NAME}">',
         f"<title>Hi there, I’m {NAME}</title>"]
    s.append(f'''<defs>
<linearGradient id="nameGrad" gradientUnits="userSpaceOnUse" x1="80" y1="0" x2="640" y2="0" spreadMethod="reflect">
<stop offset="0" stop-color="{BLUE}"/><stop offset=".5" stop-color="{VIOLET}"/><stop offset="1" stop-color="#06b6d4"/>
<animate attributeName="x1" values="80;640;80" dur="9s" repeatCount="indefinite"/>
<animate attributeName="x2" values="640;1200;640" dur="9s" repeatCount="indefinite"/>
</linearGradient>
<linearGradient id="core" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="{BLUE}"/><stop offset="1" stop-color="{VIOLET}"/></linearGradient>
<linearGradient id="bar" gradientUnits="userSpaceOnUse" x1="0" y1="0" x2="600" y2="0" spreadMethod="repeat">
<stop offset="0" stop-color="{BLUE}"/><stop offset=".33" stop-color="{VIOLET}"/><stop offset=".66" stop-color="#06b6d4"/><stop offset="1" stop-color="{BLUE}"/>
<animate attributeName="x1" values="0;600" dur="4s" repeatCount="indefinite"/>
<animate attributeName="x2" values="600;1200" dur="4s" repeatCount="indefinite"/>
</linearGradient>
<radialGradient id="fadeG" cx=".5" cy=".5" r=".72"><stop offset="0" stop-color="#fff"/><stop offset="1" stop-color="#000"/></radialGradient>
<mask id="fadeM"><rect width="{W}" height="{H}" fill="url(#fadeG)"/></mask>
<pattern id="dots" width="28" height="28" patternUnits="userSpaceOnUse"><circle cx="2" cy="2" r="1.3" fill="#cbd5e1"/></pattern>
<filter id="blur" x="-40%" y="-40%" width="180%" height="180%"><feGaussianBlur stdDeviation="55"/></filter>
{shadow("sh", BLUE, ".18", 5, 6)}
</defs>
<rect width="{W}" height="{H}" fill="#ffffff"/>''')

    # drifting colour blobs
    s.append('<g filter="url(#blur)" opacity=".55">')
    blobs = [(220, 130, 150, "#93c5fd", 14, 11), (900, 340, 170, "#c4b5fd", 17, 13),
             (700, 60, 120, "#67e8f9", 12, 15), (1080, 110, 110, "#fbcfe8", 16, 12),
             (120, 400, 110, "#bae6fd", 15, 10)]
    for x, y, rad, c, dx, dy in blobs:
        s.append(f'<circle cx="{x}" cy="{y}" r="{rad}" fill="{c}">'
                 f'<animate attributeName="cx" values="{x};{x+130};{x}" dur="{dx}s" repeatCount="indefinite"/>'
                 f'<animate attributeName="cy" values="{y};{y+70};{y}" dur="{dy}s" repeatCount="indefinite"/></circle>')
    s.append("</g>")
    s.append(f'<rect width="{W}" height="{H}" fill="url(#dots)" mask="url(#fadeM)" opacity=".9"/>')

    # floating particles
    for _ in range(22):
        x, y = r.randint(20, W - 20), r.randint(50, H - 30)
        rad = round(r.uniform(1.6, 4.2), 1)
        c = r.choice(cols)
        d = r.uniform(5, 10)
        s.append(f'<circle cx="{x}" cy="{y}" r="{rad}" fill="{c}" opacity=".5">'
                 f'<animate attributeName="cy" values="{y};{y-34};{y}" dur="{d:.1f}s" begin="-{r.uniform(0,8):.1f}s" repeatCount="indefinite"/>'
                 f'<animate attributeName="opacity" values=".15;.7;.15" dur="{d:.1f}s" begin="-{r.uniform(0,8):.1f}s" repeatCount="indefinite"/></circle>')

    # ---------- orbit system (right)
    cx, cy = 944, 222
    s.append(f'<circle cx="{cx}" cy="{cy}" r="236" fill="none" stroke="{LINE}" stroke-width="1.2" stroke-dasharray="3 9"/>')
    s.append(f'<circle cx="{cx}" cy="{cy}" r="178" fill="none" stroke="#dbe4f0" stroke-width="1.2">'
             f'</circle>')
    s.append(f'<circle cx="{cx}" cy="{cy}" r="128" fill="none" stroke="#dbe4f0" stroke-width="1.2" stroke-dasharray="5 7">'
             f'<animateTransform attributeName="transform" type="rotate" from="0 {cx} {cy}" to="-360 {cx} {cy}" dur="40s" repeatCount="indefinite"/></circle>')
    s.append(f'<circle cx="{cx}" cy="{cy}" r="90" fill="none" stroke="#dbe4f0" stroke-width="1.2"/>')

    def chip(x, y, label, color, dur):
        return (f'<g><animateTransform attributeName="transform" type="rotate" from="0 {x} {y}" to="-360 {x} {y}" dur="{dur}s" repeatCount="indefinite"/>'
                f'<rect x="{x-26}" y="{y-16}" width="52" height="32" rx="16" fill="#fff" stroke="{LINE}" filter="url(#sh)"/>'
                f'<text x="{x}" y="{y+5}" text-anchor="middle" font-family="{MONO}" font-size="14" font-weight="700" fill="{color}">{label}</text></g>')

    # outer ring chips
    s.append(f'<g><animateTransform attributeName="transform" type="rotate" from="0 {cx} {cy}" to="360 {cx} {cy}" dur="32s" repeatCount="indefinite"/>')
    import math
    for i, (lab, col) in enumerate([("JS", AMBER), ("TS", BLUE), ("PY", GREEN), ("UI", PINK)]):
        a = math.radians(i * 90 + 20)
        s.append(chip(round(cx + 178 * math.cos(a)), round(cy + 178 * math.sin(a)), lab, col, 32))
    s.append("</g>")
    # middle ring dots (reverse)
    s.append(f'<g><animateTransform attributeName="transform" type="rotate" from="360 {cx} {cy}" to="0 {cx} {cy}" dur="22s" repeatCount="indefinite"/>')
    for i, c in enumerate([BLUE, VIOLET, "#06b6d4"]):
        a = math.radians(i * 120 + 60)
        s.append(f'<circle cx="{cx + 128*math.cos(a):.1f}" cy="{cy + 128*math.sin(a):.1f}" r="7" fill="{c}" filter="url(#sh)"/>')
    s.append("</g>")
    # inner ring dots
    s.append(f'<g><animateTransform attributeName="transform" type="rotate" from="0 {cx} {cy}" to="360 {cx} {cy}" dur="14s" repeatCount="indefinite"/>')
    for i, c in enumerate([PINK, AMBER]):
        a = math.radians(i * 180 + 10)
        s.append(f'<circle cx="{cx + 90*math.cos(a):.1f}" cy="{cy + 90*math.sin(a):.1f}" r="5" fill="{c}"/>')
    s.append("</g>")
    # halos + core
    for b in ("0s", "-1.6s"):
        s.append(f'<circle cx="{cx}" cy="{cy}" r="52" fill="none" stroke="{BLUE}" stroke-width="2" opacity=".4">'
                 f'<animate attributeName="r" values="52;110" dur="3.2s" begin="{b}" repeatCount="indefinite"/>'
                 f'<animate attributeName="opacity" values=".45;0" dur="3.2s" begin="{b}" repeatCount="indefinite"/></circle>')
    s.append(f'<circle cx="{cx}" cy="{cy}" r="52" fill="url(#core)" filter="url(#sh)"/>')
    s.append(f'<text x="{cx}" y="{cy+11}" text-anchor="middle" font-family="{MONO}" font-size="30" font-weight="800" fill="#fff">&lt;/&gt;'
             f'<animate attributeName="opacity" values="1;.75;1" dur="3s" repeatCount="indefinite"/></text>')

    # ---------- left copy
    s.append(f'<g>{entrance(0.1, .9, 14)}'
             f'<rect x="80" y="62" width="362" height="36" rx="18" fill="#fff" stroke="{LINE}"/>'
             f'<circle cx="102" cy="80" r="5" fill="#22c55e"/>'
             f'<circle cx="102" cy="80" r="5" fill="#22c55e" opacity=".5"><animate attributeName="r" values="5;14" dur="2s" repeatCount="indefinite"/>'
             f'<animate attributeName="opacity" values=".5;0" dur="2s" repeatCount="indefinite"/></circle>'
             f'<text x="122" y="85" font-family="{SANS}" font-size="12.5" font-weight="700" letter-spacing="2.2" fill="#475569">WELCOME TO MY CORNER OF GITHUB</text></g>')
    s.append(f'<text x="82" y="178" font-family="{SANS}" font-size="32" font-weight="500" fill="{MUTED}">{entrance(0.3,.9,18)}Hi there, I’m</text>')
    s.append(f'<text x="74" y="290" font-family="{SANS}" font-size="124" font-weight="800" letter-spacing="-4" fill="url(#nameGrad)">{entrance(0.5,1.1,30)}{NAME}</text>')

    # rotating roles
    n = len(ROLES)
    for i, role in enumerate(ROLES):
        st = i / n
        pts = [(0, 0)] if i else [(0, 0)]
        pts += [(st, 0), (st + .025, 1), (st + 1 / n - .035, 1), (st + 1 / n - .01, 0)]
        k, v = kt(pts)
        k2, v2 = kt([(0, 10), (st, 10), (st + .025, 0), (st + 1 / n - .035, 0), (st + 1 / n - .01, -10)])
        tv = ";".join(f"0 {y}" for y in v2.split(";"))
        s.append(f'<text x="82" y="356" font-family="{MONO}" font-size="26" font-weight="600" fill="{BLUE}" opacity="{1 if i == 0 else 0}">'
                 f'<tspan fill="#94a3b8">// </tspan>{esc(role)}'
                 f'<animate attributeName="opacity" values="{v}" keyTimes="{k}" dur="{n*3.2}s" repeatCount="indefinite"/>'
                 f'<animateTransform attributeName="transform" type="translate" values="{tv}" keyTimes="{k2}" dur="{n*3.2}s" repeatCount="indefinite"/></text>')
    s.append(f'<text x="82" y="398" font-family="{SANS}" font-size="19" fill="{MUTED}">I turn ideas into clean, fast and beautiful experiences.{entrance(1.1,1,12)}</text>')
    s.append(f'<rect x="0" y="434" width="{W}" height="6" fill="url(#bar)"/>')
    s.append("</svg>")
    write("header.svg", "\n".join(s))


# ------------------------------------------------------- SECTION TITLES
def section(fname, label, title):
    W, H = 1000, 140
    half = len(label) * 8.4 / 2 + 26
    svg = f'''<svg {NS} viewBox="0 0 {W} {H}" width="{W}" height="{H}" role="img" aria-label="{esc(title)}">
<title>{esc(title)}</title>
<defs>
<linearGradient id="ug" x1="0" x2="1"><stop offset="0" stop-color="{BLUE}"/><stop offset=".5" stop-color="{VIOLET}"/><stop offset="1" stop-color="#06b6d4"/></linearGradient>
<linearGradient id="fl" x1="0" x2="1"><stop offset="0" stop-color="{BLUE}" stop-opacity="0"/><stop offset="1" stop-color="{BLUE}"/></linearGradient>
<linearGradient id="fr" x1="0" x2="1"><stop offset="0" stop-color="{BLUE}"/><stop offset="1" stop-color="{BLUE}" stop-opacity="0"/></linearGradient>
</defs>
<rect width="{W}" height="{H}" fill="#fff"/>
<g>{entrance(0,.8,10)}
<rect x="{500-half-110}" y="34" width="110" height="1.6" fill="url(#fl)"/>
<rect x="{500+half}" y="34" width="110" height="1.6" fill="url(#fr)"/>
<text x="500" y="40" text-anchor="middle" font-family="{SANS}" font-size="13" font-weight="800" letter-spacing="5" fill="{BLUE}">{esc(label)}</text>
</g>
<text x="500" y="96" text-anchor="middle" font-family="{SANS}" font-size="46" font-weight="800" letter-spacing="-1.2" fill="{INK}">{entrance(.15,.9,18)}{esc(title)}</text>
<rect x="460" y="116" width="80" height="4.5" rx="2.2" fill="url(#ug)">
<animate attributeName="width" values="40;140;40" dur="3.4s" repeatCount="indefinite"/>
<animate attributeName="x" values="480;430;480" dur="3.4s" repeatCount="indefinite"/></rect>
<circle cx="410" cy="118" r="3" fill="{VIOLET}"><animate attributeName="cx" values="410;380;410" dur="3.4s" repeatCount="indefinite"/><animate attributeName="opacity" values="1;.2;1" dur="3.4s" repeatCount="indefinite"/></circle>
<circle cx="590" cy="118" r="3" fill="#06b6d4"><animate attributeName="cx" values="590;620;590" dur="3.4s" repeatCount="indefinite"/><animate attributeName="opacity" values="1;.2;1" dur="3.4s" repeatCount="indefinite"/></circle>
</svg>'''
    write(fname, svg)


def divider():
    W, H = 1000, 40
    svg = f'''<svg {NS} viewBox="0 0 {W} {H}" width="{W}" height="{H}" role="presentation">
<defs><linearGradient id="gl" x1="0" x2="1"><stop offset="0" stop-color="{BLUE}" stop-opacity="0"/><stop offset=".5" stop-color="{VIOLET}"/><stop offset="1" stop-color="#06b6d4" stop-opacity="0"/></linearGradient>
<filter id="gb" x="-20%" y="-300%" width="140%" height="700%"><feGaussianBlur stdDeviation="3"/></filter></defs>
<rect width="{W}" height="{H}" fill="#fff"/>
<rect x="40" y="19" width="920" height="2" rx="1" fill="{LINE}"/>
<rect x="-240" y="19" width="240" height="2" fill="url(#gl)" filter="url(#gb)"><animate attributeName="x" from="-240" to="1000" dur="4.5s" repeatCount="indefinite"/></rect>
<rect x="-240" y="19" width="240" height="2" fill="url(#gl)"><animate attributeName="x" from="-240" to="1000" dur="4.5s" repeatCount="indefinite"/></rect>
<g transform="translate(500 20)"><g><animateTransform attributeName="transform" type="rotate" from="45" to="405" dur="9s" repeatCount="indefinite"/>
<rect x="-7" y="-7" width="14" height="14" rx="3" fill="#fff" stroke="{BLUE}" stroke-width="1.6"/></g>
<circle r="2.6" fill="{VIOLET}"><animate attributeName="r" values="2;3.4;2" dur="2s" repeatCount="indefinite"/></circle></g>
</svg>'''
    write("divider.svg", svg)


# --------------------------------------------------------------- TERMINAL
def terminal():
    W, H = 1000, 456
    CW, X0, Y0, LH = 12.04, 56, 128, 38
    L = [
        ([("$ ", BLUE), ("whoami", INK)], "cmd"),
        ([(NAME.lower(), VIOLET), (" — developer · designer · builder", "#475569")], "out"),
        ([("$ ", BLUE), ("cat stack.txt", INK)], "cmd"),
        ([("JavaScript", BLUE), (" · ", "#94a3b8"), ("TypeScript", VIOLET), (" · ", "#94a3b8"), ("React", CYAN),
          (" · ", "#94a3b8"), ("Node.js", GREEN), (" · ", "#94a3b8"), ("Python", "#d97706")], "out"),
        ([("$ ", BLUE), ("ls ./passions", INK)], "cmd"),
        ([("clean-code/", BLUE), ("   ", "#475569"), ("open-source/", BLUE), ("   ", "#475569"),
          ("ui-design/", BLUE), ("   ", "#475569"), ("automation/", BLUE)], "out"),
        ([("$ ", BLUE), ("echo $MOTTO", INK)], "cmd"),
        ([('"Build things that feel as good as they look."', GREEN)], "out"),
    ]
    t = 1.0
    starts, dts, ns = [], [], []
    for segs, kind in L:
        n = len("".join(x for x, _ in segs))
        dt = 0.07 if kind == "cmd" else 0.018
        t += 0.45 if kind == "cmd" else 0.25
        starts.append(t); dts.append(dt); ns.append(n)
        t += n * dt + (0.5 if kind == "cmd" else 0.2)
    reset = t + 4.2
    T = reset + 0.9

    s = [f'<svg {NS} viewBox="0 0 {W} {H}" width="{W}" height="{H}" role="img" aria-label="Animated terminal introducing {NAME}">',
         f"<title>{NAME} — terminal</title>",
         f'<defs>{shadow("ws", BLUE, ".16", 14, 18)}']
    for i in range(len(L)):
        y = Y0 + i * LH
        pts = [(0, 0)]
        for k in range(1, ns[i] + 1):
            pts.append(((starts[i] + k * dts[i]) / T, f"{k*CW+3:.1f}"))
        pts.append((reset / T, 0))
        keys, vals = kt(pts)
        s.append(f'<clipPath id="c{i}"><rect x="{X0-2}" y="{y-26}" width="{ns[i]*CW+6:.1f}" height="36">'
                 f'<animate attributeName="width" calcMode="discrete" keyTimes="{keys}" values="{vals}" dur="{T:.2f}s" repeatCount="indefinite"/></rect></clipPath>')
    s.append("</defs>")
    s.append(f'<rect width="{W}" height="{H}" fill="#fff"/>')
    s.append(f'<rect x="20" y="20" width="960" height="416" rx="18" fill="#fff" stroke="{LINE}" filter="url(#ws)"/>')
    s.append(f'<rect x="20" y="20" width="960" height="54" rx="18" fill="#f8fafc"/><rect x="20" y="52" width="960" height="22" fill="#f8fafc"/>'
             f'<rect x="20" y="74" width="960" height="1.2" fill="{LINE}"/>')
    for i, c in enumerate(["#ff5f57", "#febc2e", "#28c840"]):
        s.append(f'<circle cx="{52+i*26}" cy="47" r="7" fill="{c}"><animate attributeName="opacity" values="1;.55;1" dur="3s" begin="{i*.4}s" repeatCount="indefinite"/></circle>')
    s.append(f'<text x="500" y="52" text-anchor="middle" font-family="{MONO}" font-size="14" fill="#94a3b8">{NAME.lower()}@{GITHUB} — zsh — 96×24</text>')
    for i, (segs, kind) in enumerate(L):
        y = Y0 + i * LH
        tsp = "".join('<tspan fill="%s">%s</tspan>' % (c, esc(tx)) for tx, c in segs)
        s.append(f'<text x="{X0}" y="{y}" font-family="{MONO}" font-size="20" xml:space="preserve" style="white-space:pre" clip-path="url(#c{i})">{tsp}</text>')
    # caret
    ev = [(0.0, X0, Y0 - 20)]
    for i in range(len(L)):
        y = Y0 + i * LH - 20
        ev.append(((starts[i] - 0.2), X0, y))
        for k in range(1, ns[i] + 1):
            ev.append((starts[i] + k * dts[i], round(X0 + k * CW + 1, 1), y))
    ev.append((reset, X0, Y0 - 20))
    kx, vx = kt([(a / T, x) for a, x, _ in ev])
    ky, vy = kt([(a / T, y) for a, _, y in ev])
    s.append(f'<rect x="{X0}" y="{Y0-20}" width="10" height="25" rx="2" fill="{BLUE}">'
             f'<animate attributeName="x" calcMode="discrete" keyTimes="{kx}" values="{vx}" dur="{T:.2f}s" repeatCount="indefinite"/>'
             f'<animate attributeName="y" calcMode="discrete" keyTimes="{ky}" values="{vy}" dur="{T:.2f}s" repeatCount="indefinite"/>'
             f'<animate attributeName="opacity" calcMode="discrete" keyTimes="0;.5;1" values="1;.15;1" dur="1s" repeatCount="indefinite"/></rect>')
    s.append("</svg>")
    write("terminal.svg", "\n".join(s))


# -------------------------------------------------------------- CODE CARD
def codecard():
    W, H = 1000, 584
    KW, VAR, KEY, STR, PN, CM, BOOL = VIOLET, BLUE, "#0369a1", GREEN, "#64748b", "#94a3b8", "#d97706"
    L = [
        [("// hey there — you found my corner of GitHub", CM)],
        [("const ", KW), (NAME.lower(), VAR), (" = {", PN)],
        [("  name", KEY), (": ", PN), (f'"{NAME}"', STR), (",", PN)],
        [("  github", KEY), (": ", PN), (f'"{GITHUB}"', STR), (",", PN)],
        [("  role", KEY), (": ", PN), ('"Full-Stack Developer"', STR), (",", PN)],
        [("  focus", KEY), (": [", PN), ('"Web"', STR), (", ", PN), ('"UI/UX"', STR), (", ", PN), ('"Automation"', STR), ("],", PN)],
        [("  traits", KEY), (": [", PN), ('"curious"', STR), (", ", PN), ('"consistent"', STR), (", ", PN), ('"creative"', STR), ("],", PN)],
        [("  socials", KEY), (": {", PN)],
        [("    instagram", KEY), (": ", PN), (f'"{INSTAGRAM}"', STR), (",", PN)],
        [("    x", KEY), (": ", PN), (f'"@{X_HANDLE}"', STR), (",", PN)],
        [("    discord", KEY), (": ", PN), (f'"{DISCORD}"', STR), (",", PN)],
        [("  },", PN)],
        [("  funFact", KEY), (": ", PN), ('"Debugging is my cardio."', STR), (",", PN)],
        [("  openToCollab", KEY), (": ", PN), ("true", BOOL), (",", PN)],
        [("};", PN)],
        [(NAME.lower(), VAR), (".say(", PN), ('"Let’s build something great."', STR), (");", PN)],
    ]
    X0, Y0, LH = 96, 126, 27
    T = 19.0
    s = [f'<svg {NS} viewBox="0 0 {W} {H}" width="{W}" height="{H}" role="img" aria-label="{NAME} profile as code">',
         f"<title>{NAME}.js</title>",
         f'<defs>{shadow("ws", VIOLET, ".14", 14, 18)}'
         f'<linearGradient id="bd" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="{BLUE}"/><stop offset=".5" stop-color="{VIOLET}"/><stop offset="1" stop-color="#06b6d4"/></linearGradient>'
         f'<clipPath id="cw"><rect x="20" y="20" width="960" height="540" rx="18"/></clipPath></defs>',
         f'<rect width="{W}" height="{H}" fill="#fff"/>',
         f'<rect x="20" y="20" width="960" height="540" rx="18" fill="#fff" stroke="{LINE}" filter="url(#ws)"/>',
         f'<g clip-path="url(#cw)">',
         f'<rect x="20" y="20" width="960" height="56" fill="#f8fafc"/><rect x="20" y="76" width="960" height="1.2" fill="{LINE}"/>',
         # gradient top edge
         f'<rect x="20" y="20" width="960" height="3" fill="url(#bd)"/>']
    for i, c in enumerate(["#ff5f57", "#febc2e", "#28c840"]):
        s.append(f'<circle cx="{52+i*26}" cy="48" r="7" fill="{c}"/>')
    s.append(f'<rect x="150" y="34" width="150" height="42" rx="10" fill="#fff"/><rect x="150" y="74" width="150" height="2.4" fill="{BLUE}"/>'
             f'<circle cx="172" cy="55" r="5" fill="{AMBER}"/>'
             f'<text x="188" y="60" font-family="{MONO}" font-size="14" fill="{INK}">{NAME.lower()}.js</text>')
    # gutter
    s.append(f'<rect x="20" y="77" width="64" height="483" fill="#fbfcfe"/><rect x="84" y="77" width="1" height="483" fill="#eef2f7"/>')
    # active line highlight
    st = [0.8 + i * 0.32 for i in range(len(L))]
    last = st[-1] + 0.6
    fade = last + 6.2
    pts_y = [(0, Y0 - 20)] + [(a / T, Y0 + i * LH - 20) for i, a in enumerate(st)]
    ky, vy = kt(pts_y)
    ko, vo = kt([(0, 0), (st[0] / T, 0), ((st[0] + .2) / T, 1), (last / T, 1), ((last + .6) / T, 0), (1, 0)])
    s.append(f'<rect x="85" y="{Y0-20}" width="894" height="27" fill="#eff6ff" opacity="0">'
             f'<animate attributeName="y" calcMode="discrete" keyTimes="{ky}" values="{vy}" dur="{T}s" repeatCount="indefinite"/>'
             f'<animate attributeName="opacity" keyTimes="{ko}" values="{vo}" dur="{T}s" repeatCount="indefinite"/></rect>')
    for i, segs in enumerate(L):
        y = Y0 + i * LH
        a = st[i]
        ko, vo = kt([(0, 0), (a / T, 0), ((a + .35) / T, 1), (fade / T, 1), ((fade + .7) / T, 0), (1, 0)])
        kx, vx = kt([(0, -16), (a / T, -16), ((a + .35) / T, 0), (fade / T, 0), (1, 0)])
        tsp = "".join('<tspan fill="%s"%s>%s</tspan>' % (c, ' font-style="italic"' if c == CM else "", esc(tx)) for tx, c in segs)
        s.append(f'<g>'
                 f'<text x="70" y="{y}" text-anchor="end" font-family="{MONO}" font-size="15" fill="#b6c0cf">{i+1}</text>'
                 f'<text x="{X0}" y="{y}" font-family="{MONO}" font-size="18" xml:space="preserve" style="white-space:pre">{tsp}</text>'
                 f'<animate attributeName="opacity" keyTimes="{ko}" values="{vo}" dur="{T}s" repeatCount="indefinite"/>'
                 f'<animateTransform attributeName="transform" type="translate" keyTimes="{kx}" values="{";".join(f"{v} 0" for v in vx.split(";"))}" dur="{T}s" repeatCount="indefinite"/></g>')
    s.append("</g></svg>")
    write("code-card.svg", "\n".join(s))


# ------------------------------------------------------------ FOCUS CARDS
def focus():
    W, H = 1000, 340
    cards = [
        ("Frontend Craft", ["Pixel-perfect, responsive interfaces", "with smooth, purposeful motion."], ["UI", "Motion", "Responsive"],
         BLUE, "#eff6ff", "#60a5fa"),
        ("Backend Logic", ["Fast APIs, clean architecture and", "data that stays beautifully organised."], ["APIs", "Databases", "Auth"],
         VIOLET, "#f5f3ff", "#c084fc"),
        ("Automation & Tools", ["Scripts, bots and workflows that", "save hours every single week."], ["Bots", "CLI", "CI/CD"],
         CYAN, "#ecfeff", "#67e8f9"),
    ]

    def icon(k, c):
        st = f'fill="none" stroke="{c}" stroke-width="2.2" stroke-linecap="round" stroke-linejoin="round"'
        if k == 0:
            return (f'<rect x="3" y="5" width="26" height="22" rx="3.5" {st}/><path d="M3 12h26" {st}/>'
                    f'<circle cx="7" cy="8.5" r="1" fill="{c}"/><circle cx="11" cy="8.5" r="1" fill="{c}"/>'
                    f'<path d="M13 16l-4 3.5 4 3.5M19 16l4 3.5-4 3.5" {st}/>')
        if k == 1:
            return (f'<rect x="4" y="4" width="24" height="7.5" rx="2.5" {st}/><rect x="4" y="12.5" width="24" height="7.5" rx="2.5" {st}/>'
                    f'<rect x="4" y="21" width="24" height="7.5" rx="2.5" {st}/>'
                    f'<circle cx="9" cy="7.7" r="1.2" fill="{c}"/><circle cx="9" cy="16.2" r="1.2" fill="{c}"/><circle cx="9" cy="24.7" r="1.2" fill="{c}"/>')
        return f'<path d="M18 3L6 18h9l-2 11 13-16h-9z" {st}/>'

    s = [f'<svg {NS} viewBox="0 0 {W} {H}" width="{W}" height="{H}" role="img" aria-label="Focus areas">',
         "<title>What I do</title>", f'<defs>{shadow("cs", BLUE, ".12", 10, 12)}']
    for k in range(3):
        x = 20 + k * 330
        _, _, _, ac, pas, lt = cards[k]
        s.append(f'<clipPath id="cl{k}"><rect x="{x}" y="20" width="300" height="300" rx="24"/></clipPath>'
                 f'<linearGradient id="tb{k}" x1="0" x2="1"><stop offset="0" stop-color="{ac}"/><stop offset="1" stop-color="{lt}"/></linearGradient>'
                 f'<linearGradient id="sw{k}" x1="0" x2="1"><stop offset="0" stop-color="{ac}" stop-opacity="0"/><stop offset=".5" stop-color="{ac}" stop-opacity=".12"/><stop offset="1" stop-color="{ac}" stop-opacity="0"/></linearGradient>')
    s.append('<filter id="bl" x="-50%" y="-50%" width="200%" height="200%"><feGaussianBlur stdDeviation="22"/></filter></defs>')
    s.append(f'<rect width="{W}" height="{H}" fill="#fff"/>')
    for k, (title, desc, chips, ac, pas, lt) in enumerate(cards):
        x = 20 + k * 330
        cx = x + 150
        s.append(f'<g>{entrance(k*.25, .9, 26)}')
        s.append(f'<rect x="{x}" y="20" width="300" height="300" rx="24" fill="#fff" stroke="{LINE}" filter="url(#cs)"/>')
        s.append(f'<g clip-path="url(#cl{k})">')
        s.append(f'<rect x="{x}" y="20" width="300" height="5" fill="url(#tb{k})"/>')
        s.append(f'<circle cx="{x+250}" cy="50" r="70" fill="{lt}" opacity=".35" filter="url(#bl)">'
                 f'<animate attributeName="cx" values="{x+250};{x+210};{x+250}" dur="{6+k}s" repeatCount="indefinite"/>'
                 f'<animate attributeName="cy" values="50;90;50" dur="{7+k}s" repeatCount="indefinite"/></circle>')
        kk, vv = kt([(0, x - 160), (.35, x - 160), (1, x + 460)])
        s.append(f'<rect x="{x-160}" y="0" width="90" height="360" fill="url(#sw{k})" transform="skewX(-14)">'
                 f'<animate attributeName="x" keyTimes="{kk}" values="{vv}" dur="6s" begin="{k*1.3}s" repeatCount="indefinite"/></rect>')
        s.append("</g>")
        # icon
        s.append(f'<circle cx="{cx}" cy="98" r="48" fill="none" stroke="{lt}" stroke-width="1.6" stroke-dasharray="3 8">'
                 f'<animateTransform attributeName="transform" type="rotate" from="0 {cx} 98" to="360 {cx} 98" dur="{16+k*3}s" repeatCount="indefinite"/></circle>')
        s.append(f'<circle cx="{cx}" cy="98" r="37" fill="{pas}"/>')
        s.append(f'<g><animateTransform attributeName="transform" type="translate" values="0 0;0 -6;0 0" dur="3.6s" begin="{k*.5}s" repeatCount="indefinite"/>'
                 f'<g transform="translate({cx-21} 77) scale(1.3)">{icon(k, ac)}</g></g>')
        s.append(f'<text x="{cx}" y="186" text-anchor="middle" font-family="{SANS}" font-size="24" font-weight="800" fill="{INK}">{esc(title)}</text>')
        for j, line in enumerate(desc):
            s.append(f'<text x="{cx}" y="{216+j*24}" text-anchor="middle" font-family="{SANS}" font-size="14.5" fill="{MUTED}">{esc(line)}</text>')
        widths = [len(c) * 7.4 + 26 for c in chips]
        total = sum(widths) + 10 * (len(chips) - 1)
        px = cx - total / 2
        for c, wd in zip(chips, widths):
            s.append(f'<rect x="{px:.1f}" y="268" width="{wd:.1f}" height="28" rx="14" fill="{pas}"/>'
                     f'<text x="{px+wd/2:.1f}" y="286.5" text-anchor="middle" font-family="{SANS}" font-size="12" font-weight="700" fill="{ac}">{esc(c)}</text>')
            px += wd + 10
        s.append("</g>")
    s.append("</svg>")
    write("focus.svg", "\n".join(s))


# ------------------------------------------------------------ SKILL MARQUEE
def marquee():
    W = 1000
    rowH, pad = 58, 18
    H = pad * 2 + rowH * len(STACK_ROWS)
    dots = [BLUE, VIOLET, "#06b6d4", PINK, AMBER, "#22c55e"]
    s = [f'<svg {NS} viewBox="0 0 {W} {H}" width="{W}" height="{H}" role="img" aria-label="Tech stack">',
         "<title>Tech stack</title>",
         f'<defs><linearGradient id="mg" x1="0" x2="1"><stop offset="0" stop-color="#000"/><stop offset=".1" stop-color="#fff"/><stop offset=".9" stop-color="#fff"/><stop offset="1" stop-color="#000"/></linearGradient>'
         f'<mask id="mk"><rect width="{W}" height="{H}" fill="url(#mg)"/></mask>{shadow("ps", BLUE, ".10", 4, 5)}</defs>',
         f'<rect width="{W}" height="{H}" fill="#fff"/><g mask="url(#mk)">']
    for ri, row in enumerate(STACK_ROWS):
        items = list(row)
        while sum(len(t) * 9.2 + 72 for t in items) < W + 300:
            items += row
        widths = [len(t) * 9.2 + 58 for t in items]
        gap = 14
        rowW = sum(widths) + gap * len(items)
        y = pad + ri * rowH
        direction = -1 if ri % 2 == 0 else 1
        fr, to = (0, -rowW) if direction < 0 else (-rowW, 0)
        dur = 46 + ri * 8
        s.append(f'<g><animateTransform attributeName="transform" type="translate" from="{fr} 0" to="{to} 0" dur="{dur}s" repeatCount="indefinite"/>')
        for copy in range(2):
            x = copy * rowW
            for i, (t, wd) in enumerate(zip(items, widths)):
                c = dots[(i + ri) % len(dots)]
                s.append(f'<g><rect x="{x:.1f}" y="{y}" width="{wd:.1f}" height="44" rx="22" fill="#fff" stroke="{LINE}"/>'
                         f'<circle cx="{x+24:.1f}" cy="{y+22}" r="5" fill="{c}"/>'
                         f'<text x="{x+40:.1f}" y="{y+27.5}" font-family="{SANS}" font-size="16" font-weight="600" fill="#1e293b">{esc(t)}</text></g>')
                x += wd + gap
        s.append("</g>")
    s.append("</g></svg>")
    write("stack.svg", "\n".join(s))


# --------------------------------------------------------------- WORKFLOW
def workflow():
    W, H = 1000, 250
    steps = [("Imagine", "Spark the idea", BLUE), ("Design", "Sketch the experience", VIOLET), ("Build", "Write clean code", "#0891b2"),
             ("Ship", "Launch & share", GREEN), ("Improve", "Iterate relentlessly", PINK)]
    xs = [100 + i * 200 for i in range(5)]
    cy = 104
    T = 12.0
    arr = [0.05 + i * 0.17 for i in range(5)]
    hold = .05
    s = [f'<svg {NS} viewBox="0 0 {W} {H}" width="{W}" height="{H}" role="img" aria-label="My workflow">',
         "<title>How I build</title>",
         f'<defs><linearGradient id="pg" gradientUnits="userSpaceOnUse" x1="100" x2="900"><stop offset="0" stop-color="{BLUE}"/><stop offset=".5" stop-color="{VIOLET}"/><stop offset="1" stop-color="{PINK}"/></linearGradient>{shadow("ns", BLUE, ".16", 6, 8)}</defs>',
         f'<rect width="{W}" height="{H}" fill="#fff"/>',
         f'<rect x="100" y="{cy-2}" width="800" height="4" rx="2" fill="{LINE}"/>']
    pts = []
    for i, a in enumerate(arr):
        pts += [(a, xs[i]), (a + hold, xs[i])]
    pts = [(0, xs[0])] + pts + [(0.94, xs[-1]), (0.97, xs[0])]
    k, v = kt(pts)
    s.append(f'<rect x="100" y="{cy-2}" width="0" height="4" rx="2" fill="url(#pg)">'
             f'<animate attributeName="width" keyTimes="{k}" values="{";".join(str(int(float(a))-100) for a in v.split(";"))}" dur="{T}s" repeatCount="indefinite"/></rect>')
    ko, vo = kt([(0, 1), (.88, 1), (.93, 0), (1, 0)])
    s.append(f'<circle cx="100" cy="{cy}" r="7" fill="{PINK}" filter="url(#ns)">'
             f'<animate attributeName="cx" keyTimes="{k}" values="{v}" dur="{T}s" repeatCount="indefinite"/>'
             f'<animate attributeName="opacity" keyTimes="{ko}" values="{vo}" dur="{T}s" repeatCount="indefinite"/></circle>')
    for i, (t, sub, c) in enumerate(steps):
        x = xs[i]
        a = arr[i]
        kf, vf = kt([(0, "#ffffff"), (a, "#ffffff"), (a + .02, c), (.9, c), (.95, "#ffffff"), (1, "#ffffff")])
        kn, vn = kt([(0, c), (a, c), (a + .02, "#ffffff"), (.9, "#ffffff"), (.95, c), (1, c)])
        kr, vr = kt([(0, 1), (a, 1), (a + .03, 1.14), (a + .08, 1), (1, 1)])
        s.append(f'<g>{entrance(i*.2, .8, 18)}')
        s.append(f'<circle cx="{x}" cy="{cy}" r="44" fill="none" stroke="{c}" stroke-width="1.6" opacity=".35">'
                 f'<animate attributeName="r" values="40;54" dur="2.8s" begin="{i*.5}s" repeatCount="indefinite"/>'
                 f'<animate attributeName="opacity" values=".4;0" dur="2.8s" begin="{i*.5}s" repeatCount="indefinite"/></circle>')
        s.append(f'<g transform="translate({x} {cy})"><g><animateTransform attributeName="transform" type="scale" keyTimes="{kr}" values="{vr}" dur="{T}s" repeatCount="indefinite"/>'
                 f'<circle r="35" fill="#fff" stroke="{c}" stroke-width="2.6" filter="url(#ns)">'
                 f'<animate attributeName="fill" keyTimes="{kf}" values="{vf}" dur="{T}s" repeatCount="indefinite"/></circle>'
                 f'<text y="7" text-anchor="middle" font-family="{MONO}" font-size="20" font-weight="800" fill="{c}">0{i+1}'
                 f'<animate attributeName="fill" keyTimes="{kn}" values="{vn}" dur="{T}s" repeatCount="indefinite"/></text></g></g>')
        s.append(f'<text x="{x}" y="188" text-anchor="middle" font-family="{SANS}" font-size="20" font-weight="800" fill="{INK}">{t}</text>')
        s.append(f'<text x="{x}" y="212" text-anchor="middle" font-family="{SANS}" font-size="14" fill="{MUTED}">{esc(sub)}</text>')
        s.append("</g>")
    s.append("</svg>")
    write("workflow.svg", "\n".join(s))


# ------------------------------------------------------------ SOCIAL CARDS
ICON_IG = ('<rect x="3.6" y="3.6" width="16.8" height="16.8" rx="5" fill="none" stroke="#fff" stroke-width="1.9"/>'
           '<circle cx="12" cy="12" r="4" fill="none" stroke="#fff" stroke-width="1.9"/><circle cx="17.1" cy="6.9" r="1.2" fill="#fff"/>')
ICON_X = ('<path d="M3.6 3.6h4.7l12.1 16.8h-4.7z" fill="#fff"/>'
          '<path d="M20 3.6L4.2 20.4" fill="none" stroke="#fff" stroke-width="1.7" stroke-linecap="round"/>')
ICON_DC = ('<path fill="#fff" d="M20.317 4.3698a19.7913 19.7913 0 00-4.8851-1.5152.0741.0741 0 00-.0785.0371c-.211.3753-.4447.8648-.6083 1.2495-1.8447-.2762-3.68-.2762-5.4868 0-.1636-.3933-.4058-.8742-.6177-1.2495a.077.077 0 00-.0785-.037 19.7363 19.7363 0 00-4.8852 1.515.0699.0699 0 00-.0321.0277C.5334 9.0458-.319 13.5799.0992 18.0578a.0824.0824 0 00.0312.0561c2.0528 1.5076 4.0413 2.4228 5.9929 3.0294a.0777.0777 0 00.0842-.0276c.4616-.6304.8731-1.2952 1.226-1.9942a.076.076 0 00-.0416-.1057c-.6528-.2476-1.2743-.5495-1.8722-.8923a.077.077 0 01-.0076-.1277c.1258-.0943.2517-.1923.3718-.2914a.0743.0743 0 01.0776-.0105c3.9278 1.7933 8.18 1.7933 12.0614 0a.0739.0739 0 01.0785.0095c.1202.099.246.1981.3728.2924a.077.077 0 01-.0066.1276 12.2986 12.2986 0 01-1.873.8914.0766.0766 0 00-.0407.1067c.3604.698.7719 1.3628 1.225 1.9932a.076.076 0 00.0842.0286c1.961-.6067 3.9495-1.5219 6.0023-3.0294a.077.077 0 00.0313-.0552c.5004-5.177-.8382-9.6739-3.5485-13.6604a.061.061 0 00-.0312-.0286zM8.02 15.3312c-1.1825 0-2.1569-1.0857-2.1569-2.419 0-1.3332.9555-2.4189 2.157-2.4189 1.2108 0 2.1757 1.0952 2.1568 2.419 0 1.3332-.9555 2.4189-2.1569 2.4189zm7.9748 0c-1.1825 0-2.1569-1.0857-2.1569-2.419 0-1.3332.9554-2.4189 2.1569-2.4189 1.2108 0 2.1757 1.0952 2.1568 2.419 0 1.3332-.946 2.4189-2.1568 2.4189Z"/>')


def social(fname, label, handle, sub, c1, c2, icon):
    W, H = 330, 124
    s = f'''<svg {NS} viewBox="0 0 {W} {H}" width="{W}" height="{H}" role="img" aria-label="{esc(label)} {esc(handle)}">
<title>{esc(label)} — {esc(handle)}</title>
<defs>
<linearGradient id="g" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="{c1}"/><stop offset="1" stop-color="{c2}"/></linearGradient>
<clipPath id="cp"><rect x="4" y="4" width="322" height="116" rx="24"/></clipPath>
<filter id="bl" x="-50%" y="-50%" width="200%" height="200%"><feGaussianBlur stdDeviation="20"/></filter>
{shadow("sh", c1, ".22", 6, 7)}
</defs>
<rect width="{W}" height="{H}" fill="#fff"/>
<rect x="4" y="4" width="322" height="116" rx="24" fill="#fff" stroke="{LINE}" filter="url(#sh)"/>
<g clip-path="url(#cp)">
<circle cx="270" cy="30" r="64" fill="{c1}" opacity=".16" filter="url(#bl)"><animate attributeName="cx" values="270;230;270" dur="5s" repeatCount="indefinite"/><animate attributeName="cy" values="30;90;30" dur="6s" repeatCount="indefinite"/></circle>
<circle cx="60" cy="110" r="50" fill="{c2}" opacity=".12" filter="url(#bl)"><animate attributeName="cx" values="60;120;60" dur="7s" repeatCount="indefinite"/></circle>
</g>
<rect x="4" y="4" width="322" height="116" rx="24" fill="none" stroke="url(#g)" stroke-width="2.6" stroke-linecap="round" stroke-dasharray="130 705">
<animate attributeName="stroke-dashoffset" from="0" to="-835" dur="4.5s" repeatCount="indefinite"/></rect>
<circle cx="62" cy="62" r="40" fill="none" stroke="{c1}" stroke-width="1.4" opacity=".3"><animate attributeName="r" values="31;44" dur="2.6s" repeatCount="indefinite"/><animate attributeName="opacity" values=".4;0" dur="2.6s" repeatCount="indefinite"/></circle>
<circle cx="62" cy="62" r="29" fill="url(#g)"/>
<g><animateTransform attributeName="transform" type="translate" values="0 0;0 -2.5;0 0" dur="3s" repeatCount="indefinite"/><g transform="translate(46.4 46.4) scale(1.3)">{icon}</g></g>
<text x="108" y="44" font-family="{SANS}" font-size="11" font-weight="800" letter-spacing="3.2" fill="{c1}">{esc(label.upper())}</text>
<text x="108" y="74" font-family="{SANS}" font-size="22" font-weight="800" fill="{INK}">{esc(handle)}</text>
<text x="108" y="97" font-family="{SANS}" font-size="12.5" fill="{MUTED}">{esc(sub)}</text>
<g transform="translate(298 62)"><g><animateTransform attributeName="transform" type="translate" values="0 0;3 -3;0 0" dur="1.8s" repeatCount="indefinite"/>
<path d="M-6 6L6 -6M-3 -6H6V3" fill="none" stroke="{c1}" stroke-width="2.4" stroke-linecap="round" stroke-linejoin="round"/></g></g>
</svg>'''
    write(fname, s)



# -------------------------------------------------------------------- CTA
def cta():
    W, H = 1000, 250
    svg = f'''<svg {NS} viewBox="0 0 {W} {H}" width="{W}" height="{H}" role="img" aria-label="Let’s build something together">
<title>Let’s build something together</title>
<defs>
<linearGradient id="g" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="{BLUE}"/><stop offset=".55" stop-color="{VIOLET}"/><stop offset="1" stop-color="#06b6d4"/></linearGradient>
<clipPath id="cp"><rect x="20" y="20" width="960" height="210" rx="28"/></clipPath>
<filter id="bl" x="-50%" y="-50%" width="200%" height="200%"><feGaussianBlur stdDeviation="30"/></filter>
{shadow("sh", VIOLET, ".25", 14, 16)}
</defs>
<rect width="{W}" height="{H}" fill="#fff"/>
<rect x="20" y="20" width="960" height="210" rx="28" fill="url(#g)" filter="url(#sh)"/>
<g clip-path="url(#cp)">
<circle cx="820" cy="40" r="120" fill="#fff" opacity=".18" filter="url(#bl)"><animate attributeName="cx" values="820;700;820" dur="8s" repeatCount="indefinite"/></circle>
<circle cx="140" cy="220" r="110" fill="#fff" opacity=".14" filter="url(#bl)"><animate attributeName="cx" values="140;300;140" dur="10s" repeatCount="indefinite"/></circle>
<g fill="none" stroke="#fff" stroke-opacity=".28" stroke-width="1.5">
<circle cx="880" cy="125" r="70"><animate attributeName="r" values="70;150" dur="4s" repeatCount="indefinite"/><animate attributeName="stroke-opacity" values=".35;0" dur="4s" repeatCount="indefinite"/></circle>
<circle cx="880" cy="125" r="70"><animate attributeName="r" values="70;150" dur="4s" begin="-2s" repeatCount="indefinite"/><animate attributeName="stroke-opacity" values=".35;0" dur="4s" begin="-2s" repeatCount="indefinite"/></circle>
</g>
<rect x="-160" y="0" width="90" height="260" fill="#fff" opacity=".16" transform="skewX(-18)"><animate attributeName="x" values="-160;1100" dur="5s" repeatCount="indefinite"/></rect>
</g>
<text x="70" y="92" font-family="{SANS}" font-size="13" font-weight="800" letter-spacing="4" fill="#fff" opacity=".85">OPEN FOR COLLABORATION</text>
<text x="70" y="148" font-family="{SANS}" font-size="44" font-weight="800" letter-spacing="-1" fill="#fff">Got an idea? Let’s build it.{entrance(0,1,16)}</text>
<text x="72" y="182" font-family="{SANS}" font-size="17" fill="#fff" opacity=".9">My DMs are open on X and Instagram — say hello anytime.</text>
<g transform="translate(790 125)"><g><animateTransform attributeName="transform" type="translate" values="0 0;0 -4;0 0" dur="2.4s" repeatCount="indefinite"/>
<rect x="-90" y="-26" width="180" height="52" rx="26" fill="#fff"/>
<text x="-14" y="6" text-anchor="middle" font-family="{SANS}" font-size="17" font-weight="800" fill="{VIOLET}">Say hello</text>
<path d="M36 0h22M50 -7l8 7-8 7" fill="none" stroke="{VIOLET}" stroke-width="2.4" stroke-linecap="round" stroke-linejoin="round"><animateTransform attributeName="transform" type="translate" values="0 0;5 0;0 0" dur="1.4s" repeatCount="indefinite"/></path></g></g>
</svg>'''
    write("cta.svg", svg)

# ----------------------------------------------------------------- FOOTER
def footer():
    W, H = 1000, 320
    import math

    def wave(y, amp, period, fill, dur, direction, op):
        half = period / 2
        d = f"M0,{y} Q{half/2},{y-amp} {half},{y}"
        x = half
        while x < W + period * 2:
            x += half
            d += f" T{x},{y}"
        d += f" L{x},{H} L0,{H} Z"
        fr, to = (0, -period) if direction < 0 else (-period, 0)
        return (f'<path d="{d}" fill="{fill}" opacity="{op}"><animateTransform attributeName="transform" type="translate" '
                f'from="{fr} 0" to="{to} 0" dur="{dur}s" repeatCount="indefinite"/></path>')

    s = [f'<svg {NS} viewBox="0 0 {W} {H}" width="{W}" height="{H}" role="img" aria-label="Thanks for stopping by">',
         "<title>Thanks for stopping by</title>",
         f'<defs><linearGradient id="w1" x1="0" y1="0" x2="1" y2="0"><stop offset="0" stop-color="#bfdbfe"/><stop offset="1" stop-color="#ddd6fe"/></linearGradient>'
         f'<linearGradient id="w2" x1="0" y1="0" x2="1" y2="0"><stop offset="0" stop-color="#93c5fd"/><stop offset="1" stop-color="#c4b5fd"/></linearGradient>'
         f'<linearGradient id="w3" x1="0" y1="0" x2="1" y2="0"><stop offset="0" stop-color="{BLUE}"/><stop offset="1" stop-color="{VIOLET}"/></linearGradient>'
         f'<linearGradient id="tg" gradientUnits="userSpaceOnUse" x1="250" x2="750" spreadMethod="reflect"><stop offset="0" stop-color="{BLUE}"/><stop offset=".5" stop-color="{VIOLET}"/><stop offset="1" stop-color="#06b6d4"/>'
         f'<animate attributeName="x1" values="250;500;250" dur="6s" repeatCount="indefinite"/><animate attributeName="x2" values="750;1000;750" dur="6s" repeatCount="indefinite"/></linearGradient></defs>',
         f'<rect width="{W}" height="{H}" fill="#fff"/>']
    r = random.Random(5)
    for _ in range(16):
        x, y = r.randint(60, 940), r.randint(20, 150)
        c = r.choice([BLUE, VIOLET, "#06b6d4", PINK, AMBER])
        d = r.uniform(2, 4)
        s.append(f'<g transform="translate({x} {y})"><path d="M0 -6L1.6 -1.6L6 0L1.6 1.6L0 6L-1.6 1.6L-6 0L-1.6 -1.6Z" fill="{c}" opacity=".6">'
                 f'<animateTransform attributeName="transform" type="scale" values="0.3;1;0.3" dur="{d:.1f}s" begin="-{r.uniform(0,3):.1f}s" repeatCount="indefinite"/>'
                 f'<animate attributeName="opacity" values=".1;.8;.1" dur="{d:.1f}s" begin="-{r.uniform(0,3):.1f}s" repeatCount="indefinite"/></path></g>')
    s.append(f'<text x="500" y="76" text-anchor="middle" font-family="{SANS}" font-size="42" font-weight="800" letter-spacing="-1" fill="url(#tg)">Thanks for stopping by{entrance(0,1,16)}</text>')
    s.append(f'<text x="500" y="112" text-anchor="middle" font-family="{SANS}" font-size="17" fill="{MUTED}">Crafted with care by {NAME} · @{GITHUB}{entrance(.2,1,12)}</text>')
    s.append(f'<g transform="translate(500 146)"><g><animateTransform attributeName="transform" type="scale" values="1;1.25;1;1.18;1" keyTimes="0;.15;.3;.45;1" dur="1.6s" repeatCount="indefinite"/>'
             f'<path d="M0,-5 C-9,-16 -24,-3 0,13 C24,-3 9,-16 0,-5Z" fill="{PINK}"/></g></g>')
    s.append(f'<text x="500" y="186" text-anchor="middle" font-family="{MONO}" font-size="13.5" fill="#94a3b8">instagram {INSTAGRAM}  ·  x @{X_HANDLE}  ·  discord {DISCORD}</text>')
    s.append(wave(214, 22, 500, "url(#w1)", 11, -1, ".75"))
    s.append(wave(234, 26, 700, "url(#w2)", 15, 1, ".7"))
    s.append(wave(262, 20, 420, "url(#w3)", 8, -1, ".9"))
    s.append("</svg>")
    write("footer.svg", "\n".join(s))


# ------------------------------------------------------------------- MAIN
if __name__ == "__main__":
    header()
    for fname, label, title in [
        ("section-about.svg", "ABOUT", "A little about me"),
        ("section-focus.svg", "WHAT I DO", "Focus areas"),
        ("section-workflow.svg", "PROCESS", "How I build"),
        ("section-stack.svg", "TECH STACK", "Tools I work with"),
        ("section-stats.svg", "LIVE ANALYTICS", "GitHub in numbers"),
        ("section-achievements.svg", "ACHIEVEMENTS", "Badges I’m unlocking"),
        ("section-repos.svg", "PROJECTS", "Featured repositories"),
        ("section-activity.svg", "ACTIVITY", "A year of contributions"),
        ("section-snake.svg", "BONUS", "The contribution snake"),
    ]:
        section(fname, label, title)
    divider()
    terminal()
    codecard()
    focus()
    marquee()
    workflow()
    social("card-instagram.svg", "Instagram", f"@{INSTAGRAM}", "Follow along the journey", "#dd2a7b", "#8134af", ICON_IG)
    social("card-x.svg", "X / Twitter", f"@{X_HANDLE}", "Thoughts, updates & dev talk", "#0f172a", "#475569", ICON_X)
    social("card-discord.svg", "Discord", DISCORD, "Say hi, let’s talk code", "#5865f2", "#7c3aed", ICON_DC)
    cta()
    footer()
    print("assets written to", A)
