"""Render the profile's SVG panels from data/github.json. Standard library only.

Every panel is self-contained: it carries its own background, so it reads the
same on GitHub's light and dark themes. In the form tested here GitHub stripped
<picture><source>, so theme switching is not used. Animation is CSS inside the SVG, which survives
because the file is served as an image, and every animation is disabled under
prefers-reduced-motion with the finished state as the default.
"""
import json, os, datetime

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
OUT = os.path.join(ROOT, "assets")

INK = "#0A0E14"       # panel
EDGE = "#1B2430"      # hairline
TEXT = "#E8EDF2"
MUTED = "#8795A4"
DIM = "#59646F"
ACCENT = "#E8A33D"    # single signal colour
ACCENT_DIM = "#8A6424"
SCALE = ["#141A22", "#3A2D16", "#6E5320", "#AD7D2A", "#E8A33D"]
MONO = "ui-monospace,SFMono-Regular,SF Mono,Menlo,Consolas,Liberation Mono,monospace"

BASE_CSS = """
  text{font-family:%s;}
  .t{fill:%s} .m{fill:%s} .a{fill:%s} .d{fill:%s}
  .lbl{font-size:11.5px;letter-spacing:1.8px;fill:%s}
  @media (prefers-reduced-motion: reduce){
    *{animation:none !important}
  }
""" % (MONO, TEXT, MUTED, ACCENT, DIM, DIM)


def esc(s):
    return (str(s).replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;"))


def panel(w, h, title=None):
    """Window chrome shared by every panel."""
    s = [f'<rect width="{w}" height="{h}" rx="10" fill="{INK}"/>',
         f'<rect x=".5" y=".5" width="{w-1}" height="{h-1}" rx="9.5" fill="none" stroke="{EDGE}"/>']
    if title:
        s.append(f'<line x1="0" y1="34" x2="{w}" y2="34" stroke="{EDGE}"/>')
        for i, c in enumerate([DIM, DIM, ACCENT_DIM]):
            s.append(f'<circle cx="{20+i*15}" cy="17" r="3.5" fill="{c}"/>')
        s.append(f'<text x="74" y="21" class="lbl">{esc(title)}</text>')
    return "".join(s)


def svg(w, h, css, body):
    return (f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" '
            f'viewBox="0 0 {w} {h}" role="img">'
            f'<style>{BASE_CSS}{css}</style>{body}</svg>')


# ---------------------------------------------------------------- hero
def hero(d):
    w, h = 880, 252
    t = d["totals"]
    line = "building products that go to real customers"
    chars = len(line)
    css = """
  .nm{font-size:48px;font-weight:700;letter-spacing:-1px}
  .rl{font-size:17px}
  .ty{font-size:16.5px}
  .num{font-size:27px;font-weight:700}
  .cap{font-size:11px;letter-spacing:1.5px}
  .capS{font-size:20px;letter-spacing:1.5px;display:none}
  @media (max-width:480px){
    .lbl{font-size:22px}
    .nm{font-size:72px} .rl{font-size:30px} .tail{display:none}
    .ty,.car{display:none} .num{font-size:46px}
    .cap{display:none} .capS{display:block}
  }
  .rise{animation:rise .7s cubic-bezier(.2,.7,.3,1) backwards}
  @keyframes rise{from{opacity:0;transform:translateY(8px)}}
  #clip rect{animation:type 2.6s steps(%d) .5s backwards}
  @keyframes type{from{width:0}}
  .car{animation:car 2.6s steps(%d) .5s backwards, blink 1.06s step-end 3.1s infinite}
  @keyframes car{from{transform:translateX(-%dpx)}}
  @keyframes blink{50%%{opacity:0}}
  .sweep{animation:sweep 5.5s ease-in-out infinite}
  @keyframes sweep{0%%,100%%{opacity:0}45%%{opacity:.5}}
""" % (chars, chars, chars * 9.92)

    b = [panel(w, h, "nayanvjha ~ profile")]
    # faint vertical rule grid, decorative
    for x in range(60, w - 40, 58):
        b.append(f'<line x1="{x}" y1="52" x2="{x}" y2="{h-20}" stroke="{EDGE}" stroke-opacity=".5"/>')
    b.append(f'<rect class="sweep" x="0" y="35" width="{w}" height="{h-35}" '
             f'fill="url(#g1)"/>')
    b.append(f'<defs><linearGradient id="g1" x1="0" x2="1"><stop offset="0" stop-color="{ACCENT}" stop-opacity="0"/>'
             f'<stop offset=".5" stop-color="{ACCENT}" stop-opacity=".07"/>'
             f'<stop offset="1" stop-color="{ACCENT}" stop-opacity="0"/></linearGradient>'
             f'<clipPath id="clip"><rect x="34" y="158" width="{chars*9.92}" height="18"/></clipPath></defs>')

    b.append(f'<text x="34" y="98" class="nm t rise">Nayan Kumar</text>')
    b.append(f'<text x="34" y="130" class="rl m rise" style="animation-delay:.12s">'
             f'CTO <tspan class="d">/</tspan> product engineer'
             f'<tspan class="tail"> <tspan class="d">/</tspan> security by training '
             f'<tspan class="d">/</tspan> Gurugram</tspan></text>')
    b.append(f'<g clip-path="url(#clip)"><text x="34" y="172" class="ty a">'
             f'<tspan class="d">$ </tspan>{esc(line)}</text></g>')
    b.append(f'<rect class="car" x="{34+chars*9.92}" y="159" width="9" height="17" fill="{ACCENT}" opacity=".85"/>')

    stats = [(f'{t["contributions"]:,}', "CONTRIBUTIONS, 1Y", "1Y"),
             (f'{t["commits"]:,}', "COMMITS", "COMMITS"),
             (f'{t["mergedPrs"]:,}', "PRS MERGED", "PRS"),
             (f'{t["activeDays"]}', "ACTIVE DAYS", "DAYS")]
    x = 34
    b.append(f'<line x1="34" y1="196" x2="{w-34}" y2="196" stroke="{EDGE}"/>')
    for i, (n, c, short) in enumerate(stats):
        b.append(f'<g class="rise" style="animation-delay:{.8+i*.1:.2f}s">'
                 f'<text x="{x}" y="224" class="num a">{n}</text>'
                 f'<text x="{x}" y="240" class="cap d">{c}</text>'
                 f'<text x="{x}" y="244" class="capS d">{short}</text></g>')
        x += 200
    return svg(w, h, css, "".join(b))


# -------------------------------------------------------- contributions
def contributions(d):
    weeks, t = d["weeks"], d["totals"]
    cell, gap = 11, 3
    left, top = 40, 74
    w, h = 880, top + 7 * (cell + gap) + 100
    peak = t["peak"]

    def lvl(v):
        if v == 0:
            return 0
        r = v / peak
        return 1 if r <= .08 else 2 if r <= .22 else 3 if r <= .5 else 4

    css = """
  .c{animation:in .5s ease-out backwards}
  @keyframes in{from{opacity:0;transform:scale(.4)}}
  .pk{animation:pulse 2.4s ease-in-out infinite}
  @keyframes pulse{0%,100%{opacity:.25;r:9}50%{opacity:.75;r:13}}
  .cap{font-size:11px;letter-spacing:1.5px}
  .mon{font-size:11.5px}
  .ann{font-size:14px}
  .annS{font-size:28px;display:none}
  .statS{font-size:22px;letter-spacing:1.5px;display:none}
  @media (max-width:480px){
    .lbl{font-size:22px}
    .mon,.rowlab,.legend,.annL,.busy,.statL{display:none}
    .annS,.statS{display:block}
  }
"""
    b = [panel(w, h, f"contribution calendar / {t['contributions']:,} in the last year")]
    peak_xy = None
    months = {}
    for wi, week in enumerate(weeks):
        x = left + wi * (cell + gap)
        ws = d["weekStart"][wi]
        m = ws[:7]
        if m not in months:
            months[m] = x
        for di, v in enumerate(week):
            y = top + di * (cell + gap)
            l = lvl(v)
            delay = (wi * 7 + di) * 0.0022
            b.append(f'<rect class="c" x="{x}" y="{y}" width="{cell}" height="{cell}" rx="2.5" '
                     f'fill="{SCALE[l]}" style="animation-delay:{delay:.3f}s"/>')
            if v == peak and peak_xy is None:
                peak_xy = (x + cell / 2, y + cell / 2)

    for m, x in list(months.items())[::2]:
        lab = datetime.date(int(m[:4]), int(m[5:7]), 1).strftime("%b").upper()
        b.append(f'<text x="{x}" y="{top-9}" class="mon d">{lab}</text>')
    for di, lab in ((1, "MON"), (3, "WED"), (5, "FRI")):
        b.append(f'<text x="8" y="{top+di*(cell+gap)+9}" class="cap d rowlab">{lab}</text>')

    if peak_xy:
        px, py = peak_xy
        b.append(f'<circle class="pk" cx="{px}" cy="{py}" r="9" fill="none" stroke="{ACCENT}" stroke-width="1.5"/>')
        ty = h - 62
        b.append(f'<line x1="{px}" y1="{py+12}" x2="{px}" y2="{ty-12}" stroke="{ACCENT_DIM}" stroke-dasharray="2 3"/>')
        date = datetime.date.fromisoformat(t["peakDate"]).strftime("%d %b %Y")
        label = f"{peak} contributions on {date}"
        caption = "BUSIEST DAY OF THE YEAR"
        # Monospace advance is about 0.6em, so the widest of the two lines is
        # known before it is drawn. Choose the side that fits; park it at the
        # right edge when neither does, rather than letting it run off the panel.
        wide = max(len(label) * 8.4, len(caption) * 6.6)
        if px + 8 + wide <= w - 40:
            anchor, tx = "start", px + 8
        elif px - 8 - wide >= 40:
            anchor, tx = "end", px - 8
        else:
            anchor, tx = "end", w - 40
        b.append(f'<text x="{tx}" y="{ty-2}" class="ann a annL" text-anchor="{anchor}">{label}</text>')
        b.append(f'<text x="{tx}" y="{ty+12}" class="cap d busy" text-anchor="{anchor}">{caption}</text>')
        # Phone-sized variant: short enough to stay inside the panel wherever
        # the peak falls, so it is always anchored to the right edge.
        shortd = datetime.date.fromisoformat(t["peakDate"]).strftime("%d %b")
        b.append(f'<text x="{w-40}" y="{ty+6}" class="ann a annS" text-anchor="end">'
                 f'{peak} on {shortd}</text>')

    lx = w - 150
    b.append(f'<text x="{lx-8}" y="{h-21}" class="cap d legend" text-anchor="end">LESS</text>')
    for i, c in enumerate(SCALE):
        b.append(f'<rect class="legend" x="{lx+i*15}" y="{h-30}" width="11" height="11" rx="2.5" fill="{c}"/>')
    b.append(f'<text x="{lx+78}" y="{h-21}" class="cap d legend">MORE</text>')
    b.append(f'<text x="40" y="{h-21}" class="cap d statL">'
             f'{t["activeDays"]} ACTIVE DAYS &#183; LONGEST RUN {t["longestStreak"]} DAYS &#183; '
             f'{t["reposWithCommits"]} REPOSITORIES</text>')
    b.append(f'<text x="40" y="{h-18}" class="d statS">'
             f'{t["activeDays"]} ACTIVE DAYS &#183; {t["longestStreak"]} DAY RUN</text>')
    return svg(w, h, css, "".join(b))


# ------------------------------------------------------------- timeline
ROLES = [
    ("2024", "C-DAC Noida", "Security engineer, intern", False),
    ("2025", "EY", "Technology and GRC, intern", False),
    ("2025", "Bosch Global", "EV infrastructure, intern", False),
    ("2026", "KPMG India", "Digital transformation, intern", False),
    ("2026", "Rapidry", "CTO, live in Gurgaon", True),
    ("2026", "Tatva Environment", "Co-founder and CTO", True),
]


def timeline():
    w, h = 880, 212
    css = """
  .rail{stroke-dasharray:820;animation:draw 1.8s ease-out backwards}
  @keyframes draw{from{stroke-dashoffset:820}}
  .mk{animation:in .5s ease-out backwards}
  @keyframes in{from{opacity:0;transform:translateY(6px)}}
  .yr{font-size:11px;letter-spacing:1.4px}
  .org{font-size:16px;font-weight:700}
  .rol{font-size:12.5px}
  @media (max-width:480px){
    .lbl{font-size:22px} .yr,.rol{display:none} .org{font-size:22px}
  }
"""
    b = [panel(w, h, "engineering timeline")]
    y = 110
    b.append(f'<line class="rail" x1="40" y1="{y}" x2="{w-40}" y2="{y}" stroke="{EDGE}" stroke-width="2"/>')
    step = (w - 120) / (len(ROLES) - 1)
    for i, (yr, org, role, now) in enumerate(ROLES):
        x = 60 + i * step
        col = ACCENT if now else DIM
        up = i % 2 == 0
        b.append(f'<g class="mk" style="animation-delay:{.25+i*.12:.2f}s">')
        b.append(f'<circle cx="{x}" cy="{y}" r="{5 if now else 3.5}" fill="{col}"/>')
        if now:
            b.append(f'<circle cx="{x}" cy="{y}" r="9" fill="none" stroke="{ACCENT}" stroke-opacity=".3"/>')
        ty = y - 30 if up else y + 40
        b.append(f'<line x1="{x}" y1="{y + (-9 if up else 9)}" x2="{x}" y2="{ty + (10 if up else -14)}" '
                 f'stroke="{EDGE}"/>')
        # Clamp the end markers so their labels cannot overflow the panel.
        if i == 0:
            anchor, lx = "start", 22
        elif i == len(ROLES) - 1:
            anchor, lx = "end", w - 22
        else:
            anchor, lx = "middle", x
        b.append(f'<text x="{lx}" y="{ty-16}" class="yr d" text-anchor="{anchor}">{yr}</text>')
        b.append(f'<text x="{lx}" y="{ty}" class="org t" text-anchor="{anchor}">{esc(org)}</text>')
        b.append(f'<text x="{lx}" y="{ty+14}" class="rol m" text-anchor="{anchor}">{esc(role)}</text>')
        b.append('</g>')
    return svg(w, h, css, "".join(b))


# --------------------------------------------------------------- terrain
# An isometric reading of the same year: every day is a column whose height is
# that day's contributions, so the shape of the year is legible as relief
# rather than as shading. Drawn from data/github.json, not decoration.
def terrain(d):
    weeks, t = d["weeks"], d["totals"]
    w, h = 880, 420
    a, b = 12.6, 4.6          # isometric half-width and half-depth
    # Height follows the square root of the day's count. A linear scale with a
    # cap flattened 28 percent of the active days, which would have made the
    # caption untrue; a square root keeps every day distinct from 1 to 208.
    unit = 3.2
    x0, y0 = 7 * a + 34, 92
    css = """
  .col{animation:grow .55s cubic-bezier(.2,.8,.3,1) backwards}
  @keyframes grow{from{opacity:0;transform:translateY(10px)}}
  .cap2{font-size:11px;letter-spacing:1.5px}
  .peak{animation:beat 2.6s ease-in-out infinite}
  @keyframes beat{0%,100%{opacity:.35}50%{opacity:1}}
  .axisS{display:none}
  @media (max-width:480px){
    .lbl{font-size:22px} .cap2{font-size:22px}
    .axis{display:none} .axisS{display:block}
  }
"""
    # Face colours: top is the usual scale, the two sides are fixed shades of it.
    side_l = ["#0E131A", "#241C0E", "#463415", "#6E501B", "#956824"]
    side_r = ["#0B0F15", "#1A140A", "#332610", "#523C14", "#6E4D1B"]
    b_ = [panel(w, h, "the year as relief")]
    peak = t["peak"]
    cells = []
    for wi, week in enumerate(weeks):
        for di, v in enumerate(week):
            cells.append((wi, di, v))
    # Painter's algorithm: far columns first, so near ones overlap them.
    cells.sort(key=lambda c: (c[0] + c[1]))
    peak_pt = None
    # One animated group per isometric diagonal rather than one per day: the
    # wave reads the same and it saves about a thousand attributes.
    r = lambda n: f"{n:.1f}".rstrip("0").rstrip(".")
    diagonals = {}
    for wi, di, v in cells:
        cx = x0 + (wi - di) * a
        cy = y0 + (wi + di) * b
        lv = 0 if v == 0 else min(4, 1 + (v * 4 - 1) // max(peak, 1))
        hgt = (v ** 0.5) * unit
        L, R, T = r(cx - a), r(cx + a), r(cx)
        yT, yM, yB = r(cy - hgt), r(cy + b - hgt), r(cy + 2 * b - hgt)
        parts = []
        if hgt > 0:
            parts.append(f'<polygon points="{L},{yM} {T},{yB} {T},{r(cy+2*b)} {L},{r(cy+b)}" '
                         f'fill="{side_l[lv]}"/>')
            parts.append(f'<polygon points="{T},{yB} {R},{yM} {R},{r(cy+b)} {T},{r(cy+2*b)}" '
                         f'fill="{side_r[lv]}"/>')
        parts.append(f'<polygon points="{T},{yT} {R},{yM} {T},{yB} {L},{yM}" fill="{SCALE[lv]}"/>')
        diagonals.setdefault(wi + di, []).append("".join(parts))
        if v == peak and peak_pt is None:
            peak_pt = (cx, cy - hgt)
    for k in sorted(diagonals):
        b_.append(f'<g class="col" style="animation-delay:{0.15 + k * 0.012:.2f}s">'
                  + "".join(diagonals[k]) + '</g>')
    if peak_pt:
        px, py = peak_pt
        b_.append(f'<circle class="peak" cx="{px:.1f}" cy="{py+b:.1f}" r="11" fill="none" '
                  f'stroke="{ACCENT}" stroke-width="1.5"/>')
    b_.append(f'<text x="40" y="{h-22}" class="cap2 d axis">'
              f'EACH COLUMN IS ONE DAY &#183; HEIGHT FOLLOWS THE SQUARE ROOT OF '
              f'THAT DAY&#8217;S COUNT &#183; TALLEST DAY {peak}</text>')
    b_.append(f'<text x="40" y="{h-22}" class="cap2 d axisS">'
              f'ONE COLUMN PER DAY &#183; TALLEST {peak}</text>')
    return svg(w, h, css, "".join(b_))


# ---------------------------------------------------------------- stack
# Each entry is (full label, phone label). The phone label is at most 16
# characters so it fits a 200-unit column at the larger phone type size.
DOMAINS = [
    ("PRODUCT", [("React and Next.js", "React, Next.js"), ("React Native, Expo", "React Native"),
                 ("Node.js, NestJS", "Node.js, NestJS"), ("PostgreSQL, Redis", "PostgreSQL")]),
    ("INTELLIGENCE", [("LLM workflows", "LLM workflows"), ("Retrieval, Neo4j", "Retrieval, Neo4j"),
                      ("Vector search", "Vector search"), ("scikit-learn, PyTorch", "scikit-learn")]),
    ("SECURITY", [("OWASP, app security", "App security"), ("TLS and PKI", "TLS and PKI"),
                  ("Anomaly detection", "Anomaly detect."), ("Deception systems", "Deception")]),
    ("PLATFORM", [("Docker, Linux", "Docker, Linux"), ("CI and continuous deploy", "CI and deploy"),
                  ("Railway, Vercel, AWS", "Railway, Vercel"), ("WebSockets, realtime", "WebSockets")]),
]


def stack():
    w, h = 880, 268
    css = """
  .col{animation:in .6s ease-out backwards}
  @keyframes in{from{opacity:0;transform:translateY(10px)}}
  .hd{font-size:12px;letter-spacing:1.8px}
  .it{font-size:14px}
  .itS{font-size:18px;display:none}
  @media (max-width:480px){
    .lbl{font-size:22px} .hd{font-size:20px} .it{display:none} .itS{display:block}
  }
  .flow{stroke-dasharray:4 4;animation:flow 2.4s linear infinite}
  @keyframes flow{to{stroke-dashoffset:-16}}
"""
    b = [panel(w, h, "what i actually build with")]
    cw = (w - 80) / 4
    b.append(f'<line class="flow" x1="40" y1="64" x2="{w-40}" y2="64" stroke="{ACCENT_DIM}" stroke-opacity=".6"/>')
    for i, (name, items) in enumerate(DOMAINS):
        x = 40 + i * cw
        b.append(f'<g class="col" style="animation-delay:{.15+i*.1:.2f}s">')
        b.append(f'<circle cx="{x+6}" cy="64" r="4" fill="{ACCENT}"/>')
        b.append(f'<text x="{x+20}" y="68" class="hd a">{name}</text>')
        for j, (full, short) in enumerate(items):
            b.append(f'<text x="{x+20}" y="{100+j*26}" class="it m">{esc(full)}</text>')
            b.append(f'<text x="{x+20}" y="{104+j*26}" class="itS m">{esc(short)}</text>')
            b.append(f'<line x1="{x+6}" y1="{95+j*26}" x2="{x+12}" y2="{95+j*26}" stroke="{EDGE}"/>')
        if i < 3:
            b.append(f'<line x1="{x+cw-16}" y1="80" x2="{x+cw-16}" y2="{h-30}" stroke="{EDGE}" stroke-opacity=".6"/>')
        b.append('</g>')
    return svg(w, h, css, "".join(b))


def main():
    with open(os.path.join(ROOT, "data", "github.json")) as f:
        d = json.load(f)
    os.makedirs(OUT, exist_ok=True)
    files = {"hero.svg": hero(d), "contributions.svg": contributions(d),
             "timeline.svg": timeline(), "stack.svg": stack(),
             "terrain.svg": terrain(d)}
    # The companion page reads the same data file; keep its copy in step.
    docs = os.path.join(ROOT, "docs")
    if os.path.isdir(docs):
        import shutil
        shutil.copyfile(os.path.join(ROOT, "data", "github.json"),
                        os.path.join(docs, "github.json"))
    for name, content in files.items():
        with open(os.path.join(OUT, name), "w") as f:
            f.write(content)
        print(f"{name:20} {len(content)/1024:6.1f} KB")


if __name__ == "__main__":
    main()
