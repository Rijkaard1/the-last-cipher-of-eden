"""
The map (the reward after each level) - 4 designs, each drawn for every point of the adventure, and a sheet.

The map has 5 stops: Beginner, Amateur, Professional, Legend and the Boss Bug's lair. After a level:
finished stops light up, the next stop glows, later stops stay dim, and the Coder (../boy.svg) stands on
the stop he has just finished. The Overlord (../boss.svg) waits at the end.

The picture is wide (1400 x 460) to fit the space between the message and the stats on the map screen.

Run from the Characters/map_options folder:
    python make_maps.py
It writes map_<n>_<name>_after_<level>.svg (after Beginner, Amateur, Professional and Legend) and map_options.html.
"""
import base64
import html
import math
import os
import random

HERE = os.path.dirname(os.path.abspath(__file__))
SHOW_BOY = True   # False for the game: there the Coder walks on top of the map (MapWalker)
GOLD, NAVY, RED, CREAM, VIOLET, BLUE, MUTED = "#c9a24b", "#14182b", "#d1495b", "#e8e2cf", "#3a2d52", "#2e3763", "#8a8fa8"
W, H = 1400, 460
NAMES = ["Beginner", "Amateur", "Professional", "Legend", "Boss Bug"]
STOPS = [(150, 318), (440, 176), (730, 318), (1010, 172), (1262, 262)]


def data_uri(path):
    return "data:image/svg+xml;base64," + base64.b64encode(open(path, "rb").read()).decode()


BOY = data_uri(os.path.join(HERE, "..", "boy.svg"))
BOSS = data_uri(os.path.join(HERE, "..", "boss.svg"))


def boy_at(x, y, height=104):
    """The Coder standing with his feet at (x, y)."""
    w = height * 400 / 560
    return f'<image href="{BOY}" x="{x - w / 2:.0f}" y="{y - height:.0f}" width="{w:.0f}" height="{height}"/>'


def boss_at(x, y, size):
    return f'<image href="{BOSS}" x="{x - size / 2:.0f}" y="{y - size / 2:.0f}" width="{size}" height="{size}"/>'


def curve(a, b):
    (x1, y1), (x2, y2) = a, b
    dx = (x2 - x1) / 2
    return f"M{x1} {y1} C{x1 + dx} {y1} {x2 - dx} {y2} {x2} {y2}"


def circuit(a, b):
    (x1, y1), (x2, y2) = a, b
    mid = (x1 + x2) / 2
    return f"M{x1} {y1} H{mid} V{y2} H{x2}"


def state(i, done):
    """'done' (finished), 'next' (the map shows the way there) or 'later'."""
    return "done" if i < done else ("next" if i == done else "later")


def svg(comment, body):
    return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" width="{W}" height="{H}">\n'
            f'  <!-- {comment} -->\n  {body}\n</svg>\n')


def path_layer(done, shape, done_style, next_style, later_style):
    out = []
    for i in range(4):
        st = state(i + 1, done) if i + 1 != done else "next"
        st = "done" if i + 1 < done else ("next" if i + 1 == done else "later")
        style = {"done": done_style, "next": next_style, "later": later_style}[st]
        out.append(f'<path d="{shape(STOPS[i], STOPS[i + 1])}" fill="none" {style}/>')
    return "\n  ".join(out)


# ============================================================ 1. The Treasure Map

def treasure_map(done):
    random.seed(1)
    ink = "#5a3b26"
    stains = "".join(f'<circle cx="{random.randint(80, 1320)}" cy="{random.randint(60, 400)}" r="{random.randint(30, 70)}" '
                     f'fill="#a8853a" opacity="0.07"/>' for _ in range(7))
    marks = [
        # Beginner: a small village house
        '<path d="M-26 0 L-26 -30 L0 -52 L26 -30 L26 0 Z" fill="#e8dcc0" stroke="{i}" stroke-width="4"/>'
        '<rect x="-8" y="-20" width="16" height="20" fill="{i}"/>',
        # Amateur: a forest
        '<path d="M-40 0 L-26 -40 L-12 0 Z M-12 0 L4 -54 L20 0 Z M18 0 L32 -36 L46 0 Z" fill="none" stroke="{i}" stroke-width="4" stroke-linejoin="round"/>',
        # Professional: mountains
        '<path d="M-50 0 L-18 -56 L4 -22 L24 -50 L54 0" fill="none" stroke="{i}" stroke-width="4" stroke-linejoin="round"/>'
        '<path d="M-26 -42 L-18 -56 L-10 -42" fill="none" stroke="{i}" stroke-width="3"/>',
        # Legend: ruins
        '<path d="M-40 0 L-40 -44 M-24 0 L-24 -30 M24 0 L24 -50 M40 0 L40 -38 M-48 0 L48 0 M-46 -44 L-34 -44 M18 -50 L30 -50"'
        ' fill="none" stroke="{i}" stroke-width="5" stroke-linecap="round"/>',
    ]
    body = [f'''<!-- old parchment -->
  <rect x="8" y="8" width="1384" height="444" rx="22" fill="#e8dcc0"/>
  {stains}
  <rect x="8" y="8" width="1384" height="444" rx="22" fill="none" stroke="#a8853a" stroke-width="10"/>
  <rect x="24" y="24" width="1352" height="412" rx="14" fill="none" stroke="{ink}" stroke-width="2" stroke-dasharray="2 8" opacity="0.5"/>
  <text x="60" y="76" font-family="Georgia, serif" font-size="30" font-style="italic" fill="{ink}">The Way to Her Cell</text>
  <!-- compass rose -->
  <g transform="translate(870 96)" fill="{ink}">
    <circle r="40" fill="none" stroke="{ink}" stroke-width="2"/>
    <path d="M0 -50 L9 0 L0 50 L-9 0 Z" fill="{RED}"/><path d="M-50 0 L0 -9 L50 0 L0 9 Z"/>
    <text y="-56" font-family="Georgia, serif" font-size="18" text-anchor="middle">N</text>
  </g>''']
    body.append(path_layer(done, curve,
                           f'stroke="{RED}" stroke-width="7" stroke-linecap="round"',
                           f'stroke="{RED}" stroke-width="6" stroke-dasharray="14 12" stroke-linecap="round"',
                           f'stroke="{ink}" stroke-width="4" stroke-dasharray="4 12" stroke-linecap="round" opacity="0.45"'))
    for i, (x, y) in enumerate(STOPS):
        st = state(i, done)
        dim = ' opacity="0.45"' if st == "later" else ""
        if i < 4:
            body.append(f'<g transform="translate({x} {y - 34})"{dim}>{marks[i].format(i=ink)}</g>')
            r = 18
        else:   # the Boss Bug's lair: a dark tower with the Overlord
            body.append(f'''<g{dim}><path d="M{x - 70} {y + 40} L{x - 70} {y - 80} L{x - 50} {y - 80} L{x - 50} {y - 64} L{x - 30} {y - 64}
              L{x - 30} {y - 80} L{x + 30} {y - 80} L{x + 30} {y - 64} L{x + 50} {y - 64} L{x + 50} {y - 80} L{x + 70} {y - 80}
              L{x + 70} {y + 40} Z" fill="{VIOLET}" stroke="{ink}" stroke-width="4"/>
              {boss_at(x, y - 10, 120)}</g>''')
            r = 0
        if r:
            fill = {"done": RED, "next": "#f6eeda", "later": "#e8dcc0"}[st]
            ring = {"done": RED, "next": RED, "later": ink}[st]
            body.append(f'<circle cx="{x}" cy="{y}" r="{r}" fill="{fill}" stroke="{ring}" stroke-width="4"{dim}/>')
            if st == "done":
                body.append(f'<path d="M{x - 8} {y} L{x - 2} {y + 7} L{x + 10} {y - 7}" stroke="{CREAM}" stroke-width="4" fill="none" stroke-linecap="round"/>')
            if st == "next":
                body.append(f'<circle cx="{x}" cy="{y}" r="{r + 12}" fill="none" stroke="{RED}" stroke-width="3" opacity="0.6"/>')
        if st == "next" and i == 4:
            body.append(f'<circle cx="{x}" cy="{y}" r="92" fill="none" stroke="{RED}" stroke-width="4" stroke-dasharray="10 8"/>')
        label_y = y + (r + 34 if i < 4 else 70)
        weight = "bold" if st != "later" else "normal"
        body.append(f'<text x="{x}" y="{label_y}" font-family="Georgia, serif" font-size="24" font-weight="{weight}" '
                    f'fill="{ink}" text-anchor="middle"{dim}>{NAMES[i]}</text>')
    if done and SHOW_BOY:
        x, y = STOPS[done - 1]
        body.append(boy_at(x + 52, y + 26, 96))
    return svg("Map design 1: The Treasure Map. Old parchment with ink landmarks, a red route and a compass.",
               "\n  ".join(body))


# ============================================================ 2. The Circuit Board

def circuit_board(done):
    grid = "".join(f'<path d="M{x} 20 V440" stroke="#1f2542" stroke-width="2"/>' for x in range(40, 1400, 40))
    grid += "".join(f'<path d="M20 {y} H1380" stroke="#1f2542" stroke-width="2"/>' for y in range(40, 460, 40))
    body = [f'''<!-- a navy circuit board -->
  <rect x="8" y="8" width="1384" height="444" rx="22" fill="{NAVY}"/>
  {grid}
  <rect x="8" y="8" width="1384" height="444" rx="22" fill="none" stroke="{GOLD}" stroke-width="6"/>
  <g fill="{GOLD}"><circle cx="34" cy="34" r="8"/><circle cx="1366" cy="34" r="8"/><circle cx="34" cy="426" r="8"/><circle cx="1366" cy="426" r="8"/></g>
  <text x="60" y="76" font-family="Consolas, monospace" font-size="24" fill="{GOLD}" letter-spacing="3">ROUTE.MAP // TO THE CELL</text>''']
    body.append(path_layer(done, circuit,
                           f'stroke="{GOLD}" stroke-width="8" stroke-linejoin="round"',
                           f'stroke="{CREAM}" stroke-width="6" stroke-dasharray="16 10" stroke-linejoin="round"',
                           f'stroke="{BLUE}" stroke-width="6" stroke-linejoin="round"'))
    for i, (x, y) in enumerate(STOPS):
        st = state(i, done)
        if i < 4:
            s = 70
            fill = {"done": GOLD, "next": "#1b2038", "later": "#1b2038"}[st]
            edge = {"done": GOLD, "next": CREAM, "later": BLUE}[st]
            pins = "".join(f'<rect x="{x - 26 + k * 18}" y="{y - s / 2 - 12}" width="6" height="12" fill="{edge}"/>'
                           f'<rect x="{x - 26 + k * 18}" y="{y + s / 2}" width="6" height="12" fill="{edge}"/>' for k in range(4))
            body.append(pins)
            body.append(f'<rect x="{x - s / 2}" y="{y - s / 2}" width="{s}" height="{s}" rx="8" fill="{fill}" stroke="{edge}" stroke-width="4"/>')
            if st == "done":
                body.append(f'<path d="M{x - 14} {y} L{x - 4} {y + 11} L{x + 16} {y - 12}" stroke="{NAVY}" stroke-width="6" fill="none" stroke-linecap="round"/>')
            else:
                body.append(f'<text x="{x}" y="{y + 9}" font-family="Consolas, monospace" font-size="26" font-weight="bold" '
                            f'fill="{edge}" text-anchor="middle">{i + 1}</text>')
            if st == "next":
                body.append(f'<rect x="{x - s / 2 - 12}" y="{y - s / 2 - 12}" width="{s + 24}" height="{s + 24}" rx="14" fill="none" stroke="{CREAM}" stroke-width="2" opacity="0.6"/>')
            label_y = y + s / 2 + 44
        else:
            s = 150
            edge = {"next": RED, "later": "#6a2f3a", "done": RED}[st]
            body.append(f'<rect x="{x - s / 2}" y="{y - s / 2}" width="{s}" height="{s}" rx="16" fill="#2a1a2a" stroke="{edge}" stroke-width="5"/>')
            body.append(boss_at(x, y, 132) if st != "later" else f'<g opacity="0.45">{boss_at(x, y, 132)}</g>')
            label_y = y + s / 2 + 36
        color = {"done": GOLD, "next": CREAM, "later": MUTED}[st]
        body.append(f'<text x="{x}" y="{label_y}" font-family="Consolas, monospace" font-size="22" font-weight="bold" '
                    f'fill="{color}" text-anchor="middle">{NAMES[i].upper()}</text>')
    if done and SHOW_BOY:
        x, y = STOPS[done - 1]
        body.append(boy_at(x + 70, y + 36, 96))
    return svg("Map design 2: The Circuit Board. Each level is a chip, the route is a gold trace that lights up, "
               "the Boss Bug waits on a big red chip.", "\n  ".join(body))


# ============================================================ 3. The Star Map

def star(x, y, r, color):
    pts = []
    for k in range(8):
        a = math.pi / 4 * k - math.pi / 2
        rr = r if k % 2 == 0 else r * 0.38
        pts.append(f"{x + rr * math.cos(a):.1f},{y + rr * math.sin(a):.1f}")
    return f'<polygon points="{" ".join(pts)}" fill="{color}"/>'


def star_map(done):
    random.seed(7)
    sky = "".join(f'<circle cx="{random.randint(20, 1380)}" cy="{random.randint(20, 440)}" r="{random.choice([1, 1, 1.5, 2])}" '
                  f'fill="{CREAM}" opacity="{random.choice([0.3, 0.5, 0.8])}"/>' for _ in range(170))
    body = [f'''<!-- the night sky -->
  <defs><radialGradient id="sky" cx="50%" cy="40%" r="80%"><stop offset="0" stop-color="#1f2647"/><stop offset="1" stop-color="#0b0e1a"/></radialGradient></defs>
  <rect x="8" y="8" width="1384" height="444" rx="22" fill="url(#sky)"/>
  {sky}
  <rect x="8" y="8" width="1384" height="444" rx="22" fill="none" stroke="{GOLD}" stroke-width="4"/>
  <text x="60" y="76" font-family="Georgia, serif" font-size="28" fill="{GOLD}" letter-spacing="2">Follow the Stars to Her</text>''']
    body.append(path_layer(done, curve,
                           f'stroke="{GOLD}" stroke-width="4"',
                           f'stroke="{CREAM}" stroke-width="3" stroke-dasharray="3 9" stroke-linecap="round"',
                           f'stroke="{MUTED}" stroke-width="2" stroke-dasharray="2 12" stroke-linecap="round" opacity="0.6"'))
    random.seed(3)
    for i, (x, y) in enumerate(STOPS):
        st = state(i, done)
        color = {"done": GOLD, "next": CREAM, "later": MUTED}[st]
        if i < 4:
            # a small constellation around the stop
            pts = [(x + random.randint(-70, 70), y + random.randint(-70, -10)) for _ in range(3)]
            lines = " ".join(f"M{x} {y} L{px} {py}" for px, py in pts)
            body.append(f'<path d="{lines}" stroke="{color}" stroke-width="1.5" opacity="0.6"/>')
            body.extend(star(px, py, 7, color) for px, py in pts)
            if st != "later":
                body.append(f'<circle cx="{x}" cy="{y}" r="34" fill="{color}" opacity="0.15"/>')
            body.append(star(x, y, 26 if st != "later" else 18, color))
            label_y = y + 52
        else:
            # the Boss Bug: a red eclipse
            body.append(f'<circle cx="{x}" cy="{y}" r="86" fill="{RED}" opacity="{0.25 if st != "later" else 0.12}"/>')
            body.append(f'<circle cx="{x}" cy="{y}" r="70" fill="#0b0e1a" stroke="{RED}" stroke-width="4"/>')
            body.append(boss_at(x, y, 124) if st != "later" else f'<g opacity="0.45">{boss_at(x, y, 124)}</g>')
            label_y = y + 112
        body.append(f'<text x="{x}" y="{label_y}" font-family="Georgia, serif" font-size="24" fill="{color}" '
                    f'text-anchor="middle">{NAMES[i]}</text>')
    if done and SHOW_BOY:
        x, y = STOPS[done - 1]
        body.append(boy_at(x + 56, y + 30, 96))
    return svg("Map design 3: The Star Map. Each level is a constellation in the night sky, the route is drawn "
               "in gold star-lines, and the Boss Bug is a red eclipse.", "\n  ".join(body))


# ============================================================ 4. The Floating Islands

def islands(done):
    random.seed(11)
    clouds = "".join(f'<ellipse cx="{random.randint(60, 1340)}" cy="{random.randint(60, 420)}" rx="{random.randint(60, 120)}" '
                     f'ry="{random.randint(14, 24)}" fill="{CREAM}" opacity="0.06"/>' for _ in range(12))
    tops = [
        # Beginner: the apple tree of Eden
        f'<rect x="-5" y="-60" width="10" height="44" fill="#7a5532"/><circle cx="0" cy="-70" r="30" fill="#4f7a4a"/>'
        f'<circle cx="-12" cy="-74" r="6" fill="{RED}"/><circle cx="12" cy="-64" r="6" fill="{RED}"/><circle cx="4" cy="-86" r="6" fill="{RED}"/>',
        # Amateur: a little house
        f'<path d="M-30 -14 L-30 -46 L0 -70 L30 -46 L30 -14 Z" fill="{CREAM}"/><path d="M-36 -44 L0 -74 L36 -44" fill="none" stroke="{RED}" stroke-width="8" stroke-linejoin="round"/>'
        f'<rect x="-8" y="-36" width="16" height="22" fill="{NAVY}"/>',
        # Professional: a tower
        f'<rect x="-18" y="-96" width="36" height="82" fill="{CREAM}"/><path d="M-26 -96 L0 -124 L26 -96 Z" fill="{GOLD}"/>'
        f'<rect x="-6" y="-80" width="12" height="16" rx="6" fill="{NAVY}"/>',
        # Legend: temple ruins
        f'<rect x="-46" y="-22" width="92" height="10" fill="{CREAM}"/><rect x="-40" y="-70" width="12" height="48" fill="{CREAM}"/>'
        f'<rect x="-14" y="-56" width="12" height="34" fill="{CREAM}"/><rect x="26" y="-78" width="12" height="56" fill="{CREAM}"/>'
        f'<rect x="-46" y="-80" width="44" height="10" fill="{CREAM}"/>',
    ]
    body = [f'''<!-- the sky between floating islands -->
  <clipPath id="frame"><rect x="8" y="8" width="1384" height="444" rx="22"/></clipPath>
  <rect x="8" y="8" width="1384" height="444" rx="22" fill="#1b2140"/>
  <g clip-path="url(#frame)">
  {clouds}
  <text x="60" y="76" font-family="Georgia, serif" font-size="28" fill="{GOLD}">The Islands of Eden</text>''']
    # rope bridges between the islands
    for i in range(4):
        st = "done" if i + 1 < done else ("next" if i + 1 == done else "later")
        color = {"done": GOLD, "next": CREAM, "later": MUTED}[st]
        op = {"done": 1, "next": 1, "later": 0.4}[st]
        a, b = STOPS[i], STOPS[i + 1]
        body.append(f'<path d="{curve(a, b)}" fill="none" stroke="{color}" stroke-width="3" opacity="{op}"/>')
        body.append(f'<path d="{curve(a, b)}" fill="none" stroke="{color}" stroke-width="12" stroke-dasharray="4 10" opacity="{op}"/>')
    for i, (x, y) in enumerate(STOPS):
        st = state(i, done)
        op = ' opacity="0.45"' if st == "later" else ""
        if i < 4:
            edge = {"done": GOLD, "next": CREAM, "later": BLUE}[st]
            body.append(f'''<g{op}>
    <path d="M{x - 80} {y} Q{x - 40} {y + 90} {x} {y + 110} Q{x + 40} {y + 90} {x + 80} {y} Z" fill="{BLUE}"/>
    <path d="M{x - 50} {y + 20} Q{x} {y + 70} {x + 50} {y + 20}" fill="none" stroke="#262d52" stroke-width="6"/>
    <ellipse cx="{x}" cy="{y}" rx="82" ry="20" fill="#4f7a4a" stroke="{edge}" stroke-width="4"/>
    <g transform="translate({x} {y + 6})">{tops[i]}</g>
  </g>''')
            label_y = y + 62
        else:
            body.append(f'''<g{op}>
    <path d="M{x - 96} {y + 10} Q{x - 50} {y + 110} {x} {y + 136} Q{x + 50} {y + 110} {x + 96} {y + 10} Z" fill="{VIOLET}"/>
    <ellipse cx="{x}" cy="{y + 10}" rx="98" ry="22" fill="#2a2040" stroke="{RED}" stroke-width="4"/>
    {boss_at(x, y - 40, 130)}
  </g>''')
            label_y = y + 74
        color = {"done": GOLD, "next": CREAM, "later": MUTED}[st]
        body.append(f'<text x="{x}" y="{label_y}" font-family="Georgia, serif" font-size="24" font-weight="bold" '
                    f'fill="{color}" text-anchor="middle">{NAMES[i]}</text>')
    if done and SHOW_BOY:
        x, y = STOPS[done - 1]
        body.append(boy_at(x + 48, y + 14, 92))
    body.append(f'</g><rect x="8" y="8" width="1384" height="444" rx="22" fill="none" stroke="{GOLD}" stroke-width="4"/>')
    return svg("Map design 4: The Floating Islands. Each level is an island in the sky joined by rope bridges, "
               "starting from the apple tree of Eden; the Boss Bug waits on a dark island.", "\n  ".join(body))


DESIGNS = [
    ("treasure", "The Treasure Map", treasure_map,
     "Old parchment with ink landmarks (a village, a forest, mountains, ruins), a red route and a compass. "
     "The Overlord waits in a dark tower."),
    ("circuit", "The Circuit Board", circuit_board,
     "A navy circuit board: each level is a chip, the route is a gold trace that lights up as you go, "
     "and the Overlord waits on a big red chip."),
    ("stars", "The Star Map", star_map,
     "The night sky: each level is a constellation, the route is drawn in gold star-lines, "
     "and the Overlord is a red eclipse at the end."),
    ("islands", "The Floating Islands", islands,
     "Islands floating in the sky, joined by rope bridges, starting from the apple tree of Eden. "
     "The Overlord waits on a dark island."),
]
AFTER = {1: "Beginner", 2: "Amateur", 3: "Professional", 4: "Legend"}


def main():
    cards = []
    for i, (key, name, draw, text) in enumerate(DESIGNS, 1):
        pics = {}
        for done, level in AFTER.items():
            content = draw(done)
            open(os.path.join(HERE, f"map_{i}_{key}_after_{level.lower()}.svg"), "w", encoding="utf-8").write(content)
            pics[done] = "data:image/svg+xml;base64," + base64.b64encode(content.encode()).decode()
        smalls = "".join(f'<figure><img src="{pics[d]}" alt="after {AFTER[d]}"><figcaption>after {AFTER[d]}</figcaption></figure>'
                         for d in (1, 3, 4))
        cards.append(f'''    <div class="card">
      <div class="num">DESIGN {i}</div>
      <h2>{html.escape(name)}</h2>
      <p>{html.escape(text)}</p>
      <img class="big" src="{pics[2]}" alt="{html.escape(name)}, after the Amateur level">
      <div class="cap">After the Amateur level: Beginner and Amateur done, Professional is next.</div>
      <div class="states">{smalls}</div>
    </div>''')
    page = f'''<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Map Designs</title>
<style>
  body {{ margin: 0; padding: 28px 16px 40px; background: #14182b; color: #e8e2cf; font-family: "Segoe UI", system-ui, sans-serif; }}
  main {{ max-width: 1120px; margin: 0 auto; }}
  h1 {{ margin: 0 0 4px; text-align: center; color: #c9a24b; font-size: 28px; }}
  .sub {{ margin: 0 auto 26px; max-width: 780px; text-align: center; color: #8a8fa8; font-size: 15px; line-height: 1.5; }}
  .card {{ background: #1b2038; border: 2px solid #2e3763; border-radius: 16px; padding: 18px; margin-bottom: 22px; }}
  .num {{ font-size: 13px; color: #8a8fa8; letter-spacing: 2px; }}
  h2 {{ margin: 2px 0 4px; color: #c9a24b; font-size: 22px; }}
  p {{ margin: 0 0 12px; font-size: 14px; line-height: 1.5; }}
  .big {{ width: 100%; height: auto; display: block; border-radius: 12px; }}
  .cap {{ margin: 6px 0 12px; font-size: 12px; color: #8a8fa8; }}
  .states {{ display: grid; grid-template-columns: repeat(auto-fit, minmax(220px, 1fr)); gap: 12px;
            padding-top: 12px; border-top: 1px solid #2e3763; }}
  figure {{ margin: 0; }}
  figure img {{ width: 100%; height: auto; border-radius: 8px; }}
  figcaption {{ font-size: 12px; color: #8a8fa8; margin-top: 4px; text-align: center; }}
</style>
</head>
<body>
<main>
  <h1>The Map: 4 Designs</h1>
  <p class="sub">Shown after each level. Finished stops light up, the next one glows, later ones stay dim, and the Coder
     stands where you are. The Overlord waits at the end. Large: after the Amateur level. Small: after Beginner,
     Professional and Legend.</p>
{chr(10).join(cards)}
</main>
</body>
</html>
'''
    open(os.path.join(HERE, "map_options.html"), "w", encoding="utf-8").write(page)
    # the chosen Treasure Map for the game, without the Coder (he walks on top of it there)
    global SHOW_BOY
    SHOW_BOY = False
    for done, level in AFTER.items():
        open(os.path.join(HERE, "..", "map", f"map_route_{level.lower()}.svg"), "w", encoding="utf-8").write(treasure_map(done))
    SHOW_BOY = True
    print(f"written {len(DESIGNS) * len(AFTER)} map pictures and map_options.html")


if __name__ == "__main__":
    main()
