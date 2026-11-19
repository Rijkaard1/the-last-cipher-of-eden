"""
The castle background for the rescue scene (her cell, the passcode, the hug) - 4 designs and a sheet.

Each background is a full screen (1920 x 1080), dark enough for the speech bubbles and in the logo's colours
(navy, gold, cream, red). On the sheet each one is shown with the Coder (../boy_happy.svg) on the left and her
cell (../cell/cell_0.svg) on the right, where they stand in the game.

Run from the Characters/castle_options folder:
    python make_castles.py
It writes castle_<n>_<name>.svg, castle_options.html and castle_options.png (the sheet as a picture).
"""
import base64
import math
import os
import random
import shutil
import subprocess
import tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
W, H = 1920, 1080
GOLD, NAVY, RED, CREAM = "#c9a24b", "#14182b", "#d1495b", "#e8e2cf"
EDGE = [r"C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe",
        r"C:\Program Files\Microsoft\Edge\Application\msedge.exe"]


def svg(comment, defs, body):
    return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" width="{W}" height="{H}">\n'
            f'  <!-- {comment} -->\n  <defs>{defs}\n'
            f'    <radialGradient id="vignette" cx="50%" cy="45%" r="75%">'
            f'<stop offset="0.55" stop-color="#000" stop-opacity="0"/><stop offset="1" stop-color="#000" stop-opacity="0.55"/>'
            f'</radialGradient>\n'
            f'    <radialGradient id="torchGlow"><stop offset="0" stop-color="#f3b54a" stop-opacity="0.45"/>'
            f'<stop offset="1" stop-color="#f3b54a" stop-opacity="0"/></radialGradient>\n  </defs>\n'
            f'{body}\n  <rect width="{W}" height="{H}" fill="url(#vignette)"/>\n</svg>\n')


def torch(x, y):
    """A wall torch with a flame and a warm glow."""
    return (f'<circle cx="{x}" cy="{y - 40}" r="170" fill="url(#torchGlow)"/>'
            f'<path d="M{x - 16} {y} L{x + 16} {y} L{x + 8} {y + 46} L{x - 8} {y + 46} Z" fill="#5a3b26"/>'
            f'<rect x="{x - 22}" y="{y - 8}" width="44" height="12" rx="4" fill="{GOLD}"/>'
            f'<path d="M{x} {y - 74} Q{x + 26} {y - 34} {x + 14} {y - 10} Q{x} {y} {x - 14} {y - 10} '
            f'Q{x - 26} {y - 34} {x} {y - 74} Z" fill="#f08a3c"/>'
            f'<path d="M{x} {y - 50} Q{x + 12} {y - 26} {x + 6} {y - 12} Q{x} {y - 6} {x - 6} {y - 12} '
            f'Q{x - 12} {y - 26} {x} {y - 50} Z" fill="#f7d26a"/>')


def bricks(x0, y0, x1, y1, bw, bh, line, rnd, shade=None):
    """Lines of a stone wall, every second row shifted by half a block; a few blocks a little lighter."""
    out = []
    y = y0
    row = 0
    while y < y1:
        out.append(f'<path d="M{x0} {y} L{x1} {y}" stroke="{line}" stroke-width="3"/>')
        x = x0 - (bw // 2 if row % 2 else 0)
        while x < x1:
            if x > x0:
                out.append(f'<path d="M{x} {y} L{x} {min(y + bh, y1)}" stroke="{line}" stroke-width="3"/>')
            if shade and rnd.random() < 0.18:
                out.append(f'<rect x="{max(x, x0) + 2}" y="{y + 2}" width="{bw - 4}" height="{bh - 4}" fill="{shade}"/>')
            x += bw
        y += bh
        row += 1
    return "".join(out)


def cipher_wheel(x, y, r, color, opacity=1.0):
    """The logo's cipher wheel, as an emblem."""
    marks = "".join(
        f'<path d="M{x + r * 0.78 * math.cos(math.radians(a)):.0f} {y + r * 0.78 * math.sin(math.radians(a)):.0f} '
        f'L{x + r * 0.95 * math.cos(math.radians(a)):.0f} {y + r * 0.95 * math.sin(math.radians(a)):.0f}"/>'
        for a in range(0, 360, 30))
    return (f'<g opacity="{opacity}" stroke="{color}" fill="none" stroke-width="{max(2, r / 14):.0f}">'
            f'<circle cx="{x}" cy="{y}" r="{r}"/><circle cx="{x}" cy="{y}" r="{r * 0.62:.0f}"/>{marks}'
            f'<text x="{x}" y="{y + r * 0.22:.0f}" font-family="Georgia, serif" font-size="{r * 0.62:.0f}" '
            f'font-weight="bold" fill="{color}" stroke="none" text-anchor="middle">E</text></g>')


# ============================================================ 1. the Great Hall

def great_hall():
    rnd = random.Random(1)
    windows = []
    for cx in (560, 1000, 1440):
        top, bottom, half = 150, 640, 95
        arch = (f"M{cx - half} {bottom} L{cx - half} {top + half} A{half} {half} 0 0 1 {cx + half} {top + half} "
                f"L{cx + half} {bottom} Z")
        windows.append(f'<path d="{arch}" fill="url(#moonWindow)" stroke="{GOLD}" stroke-width="8" stroke-opacity="0.7"/>'
                       f'<path d="M{cx} {top} L{cx} {bottom} M{cx - half} {top + 260} L{cx + half} {top + 260}" '
                       f'stroke="#2a3150" stroke-width="10"/>'
                       f'<rect x="{cx - half - 22}" y="{bottom}" width="{2 * half + 44}" height="22" rx="4" fill="#2a3150"/>'
                       f'<path d="M{cx - half} {bottom + 22} L{cx - half - 120} 1080 L{cx + half + 120} 1080 '
                       f'L{cx + half} {bottom + 22} Z" fill="#9fb4e8" opacity="0.05"/>')
    banners = []
    for cx in (780, 1220):
        banners.append(f'<rect x="{cx - 8}" y="110" width="16" height="16" rx="4" fill="{GOLD}"/>'
                       f'<rect x="{cx - 70}" y="120" width="140" height="10" rx="5" fill="{GOLD}"/>'
                       f'<path d="M{cx - 60} 130 L{cx + 60} 130 L{cx + 60} 470 L{cx} 430 L{cx - 60} 470 Z" fill="#8e2f3d"/>'
                       f'<path d="M{cx - 60} 130 L{cx - 46} 130 L{cx - 46} 457 L{cx - 60} 470 Z" fill="#6f2330"/>'
                       + cipher_wheel(cx, 260, 40, GOLD, 0.9))
    floor = ['<rect x="0" y="860" width="1920" height="220" fill="#0e111f"/>']
    for k in range(-8, 9):
        floor.append(f'<path d="M{960 + k * 130} 860 L{960 + k * 300} 1080" stroke="#1d2340" stroke-width="3"/>')
    for y in (900, 950, 1010):
        floor.append(f'<path d="M0 {y} L1920 {y}" stroke="#1d2340" stroke-width="3"/>')
    floor.append('<path d="M640 860 L520 1080 L1400 1080 L1280 860 Z" fill="#6f2330" opacity="0.55"/>')   # a red carpet
    floor.append(f'<path d="M640 860 L520 1080 M1280 860 L1400 1080" stroke="{GOLD}" stroke-width="5" opacity="0.6"/>')
    defs = ('<linearGradient id="moonWindow" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#3a4f8a"/>'
            '<stop offset="1" stop-color="#18203f"/></linearGradient>')
    body = (f'  <rect width="{W}" height="{H}" fill="#171c33"/>\n'
            f'  {bricks(0, 0, W, 860, 120, 60, "#11152a", rnd, "#1b2140")}\n'
            f'  <rect x="0" y="830" width="1920" height="30" fill="#232a48"/>\n'
            f'  {"".join(windows)}\n  {"".join(banners)}\n'
            f'  {torch(150, 420)}{torch(1780, 420)}\n  {"".join(floor)}')
    return svg("Castle design 1: The Great Hall. Stone walls, three tall moonlit windows, red banners with the "
               "cipher wheel, wall torches and a red carpet.", defs, body)


# ============================================================ 2. the battlements at night

def battlements():
    rnd = random.Random(2)
    stars = "".join(f'<circle cx="{rnd.randint(0, W)}" cy="{rnd.randint(0, 520)}" r="{rnd.choice((1.5, 2, 2.5, 3))}" '
                    f'fill="{CREAM}" opacity="{rnd.uniform(0.3, 0.9):.2f}"/>' for _ in range(140))

    def tower(x, w, top, color, windows=True, flag=False):
        merlons = "".join(f'<rect x="{x + i * w / 5:.0f}" y="{top - 30}" width="{w / 10:.0f}" height="30" fill="{color}"/>'
                          for i in range(5)) + f'<rect x="{x + w - w / 10:.0f}" y="{top - 30}" width="{w / 10:.0f}" height="30" fill="{color}"/>'
        out = f'<rect x="{x}" y="{top}" width="{w}" height="{700 - top}" fill="{color}"/>' + merlons
        if windows:
            for wy in range(top + 50, 640, 110):
                if rnd.random() < 0.6:
                    out += (f'<rect x="{x + w / 2 - 9:.0f}" y="{wy}" width="18" height="34" rx="9" fill="#f3c25a" '
                            f'opacity="{rnd.uniform(0.5, 0.9):.2f}"/>')
        if flag:
            out += (f'<path d="M{x + w / 2:.0f} {top - 30} L{x + w / 2:.0f} {top - 130}" stroke="{GOLD}" stroke-width="5"/>'
                    f'<path d="M{x + w / 2:.0f} {top - 130} L{x + w / 2 + 70:.0f} {top - 112} L{x + w / 2:.0f} {top - 92} Z" fill="{RED}"/>')
        return out

    far = "".join(tower(x, w, top, "#151a31") for x, w, top in
                  ((60, 120, 360), (300, 90, 420), (760, 150, 300), (1080, 100, 400), (1640, 140, 340)))
    near = tower(480, 180, 230, "#10142a", flag=True) + tower(1250, 200, 260, "#10142a", flag=True)
    parapet = [f'<rect x="0" y="700" width="{W}" height="160" fill="#1d2340"/>']
    for x in range(0, W, 160):
        parapet.append(f'<rect x="{x}" y="620" width="96" height="90" fill="#1d2340"/>'
                       f'<rect x="{x}" y="620" width="96" height="10" fill="#2a3256"/>')
    parapet.append(bricks(0, 700, W, 860, 160, 40, "#151a31", rnd))
    parapet.append(f'<rect x="0" y="860" width="{W}" height="220" fill="#0f1222"/>'
                   f'<path d="M0 860 L1920 860" stroke="{GOLD}" stroke-width="4" opacity="0.35"/>')
    defs = ('<linearGradient id="nightSky" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#0b0e1c"/>'
            '<stop offset="1" stop-color="#26315c"/></linearGradient>'
            '<radialGradient id="moonHalo"><stop offset="0.3" stop-color="#e8e2cf" stop-opacity="0.35"/>'
            '<stop offset="1" stop-color="#e8e2cf" stop-opacity="0"/></radialGradient>')
    body = (f'  <rect width="{W}" height="{H}" fill="url(#nightSky)"/>\n  {stars}\n'
            f'  <circle cx="1000" cy="170" r="190" fill="url(#moonHalo)"/>'
            f'<circle cx="1000" cy="170" r="78" fill="{CREAM}"/>'
            f'<circle cx="975" cy="150" r="14" fill="#d6cfb8"/><circle cx="1025" cy="195" r="10" fill="#d6cfb8"/>\n'
            f'  {far}\n  {near}\n  {"".join(parapet)}\n  {torch(140, 560)}{torch(1780, 560)}')
    return svg("Castle design 2: The Battlements at Night. A walkway on the castle wall under a full moon and "
               "the stars, with towers, lit windows and red flags behind.", defs, body)


# ============================================================ 3. the Firewall dungeon

def dungeon():
    rnd = random.Random(3)
    arches = []
    for cx, half, top, shade in ((960, 360, 120, "#0f1324"), (960, 250, 230, "#0b0e1c"), (960, 160, 320, "#080a15")):
        arches.append(f'<path d="M{cx - half} 880 L{cx - half} {top + half} A{half} {half} 0 0 1 {cx + half} {top + half} '
                      f'L{cx + half} 880 Z" fill="{shade}" stroke="#262d4d" stroke-width="14"/>')
    binary = []
    for _ in range(60):
        x, y = rnd.randint(40, W - 40), rnd.randint(60, 820)
        if 560 < x < 1360:
            continue
        colour = rnd.choice((GOLD, GOLD, RED))
        binary.append(f'<text x="{x}" y="{y}" font-family="Consolas, monospace" font-size="{rnd.choice((22, 28, 34))}" '
                      f'fill="{colour}" opacity="{rnd.uniform(0.12, 0.35):.2f}">{rnd.choice(("0", "1", "01", "10", "101"))}</text>')
    chains = []
    for x, length in ((420, 300), (1500, 240), (260, 180)):
        links = "".join(f'<ellipse cx="{x}" cy="{14 + i * 26}" rx="{9 if i % 2 else 5}" ry="14" fill="none" '
                        f'stroke="#5a6080" stroke-width="5"/>' for i in range(length // 26))
        chains.append(links)
    floor = [f'<rect x="0" y="880" width="{W}" height="200" fill="#0b0d19"/>']
    floor.append(bricks(0, 880, W, 1080, 220, 50, "#161b33", rnd, "#10142a"))
    floor.append('<ellipse cx="420" cy="990" rx="140" ry="18" fill="#3a4f8a" opacity="0.18"/>'
                 '<ellipse cx="1560" cy="1030" rx="110" ry="14" fill="#3a4f8a" opacity="0.15"/>')
    body = (f'  <rect width="{W}" height="{H}" fill="#121628"/>\n'
            f'  {bricks(0, 0, W, 880, 200, 100, "#0a0d1a", rnd, "#171c33")}\n'
            f'  {"".join(arches)}\n  {"".join(binary)}\n  {"".join(chains)}\n'
            f'  {torch(510, 470)}{torch(1410, 470)}\n  {"".join(floor)}')
    return svg("Castle design 3: The Firewall Dungeon. Heavy stone blocks, arches leading into the dark, hanging "
               "chains, torches and glowing ones and zeros on the walls (the Overlord's code).", "", body)


# ============================================================ 4. the Cipher Castle (digital)

def cipher_castle():
    rnd = random.Random(4)
    rain = []
    for x in range(30, W, 60):
        y = rnd.randint(-200, 400)
        for k in range(rnd.randint(5, 12)):
            rain.append(f'<text x="{x}" y="{y + k * 34}" font-family="Consolas, monospace" font-size="24" fill="{GOLD}" '
                        f'opacity="{0.05 + 0.25 * k / 12:.2f}">{rnd.choice("01")}</text>')
    # the castle outline, drawn as glowing gold circuit lines
    castle = ("M560 820 L560 470 L520 470 L520 420 L560 420 L560 380 L600 380 L600 420 L640 420 L640 380 L680 380 "
              "L680 470 L760 470 L760 300 L720 300 L720 250 L760 250 L760 210 L800 210 L800 250 L840 250 L840 210 "
              "L880 210 L880 250 L920 250 L920 160 L960 110 L1000 160 L1000 250 L1040 250 L1040 210 L1080 210 "
              "L1080 250 L1120 250 L1120 210 L1160 210 L1160 250 L1200 250 L1200 300 L1160 300 L1160 470 L1240 470 "
              "L1240 380 L1280 380 L1280 420 L1320 420 L1320 380 L1360 380 L1360 420 L1400 420 L1400 470 L1360 470 "
              "L1360 820 Z")
    windows = "".join(f'<rect x="{x}" y="{y}" width="24" height="40" rx="12" fill="#f3c25a" opacity="0.8"/>'
                      for x, y in ((608, 520), (948, 300), (908, 420), (988, 420), (1288, 520), (948, 560)))
    gate = '<path d="M900 820 L900 700 A60 60 0 0 1 1020 700 L1020 820 Z" fill="#0b0e1c" stroke="#c9a24b" stroke-width="4"/>'
    traces = []
    for k in range(10):
        y = 860 + k * k * 2.6
        traces.append(f'<path d="M0 {y:.0f} L{W} {y:.0f}" stroke="{GOLD}" stroke-width="2" opacity="{0.1 + k * 0.02:.2f}"/>')
    for k in range(-12, 13):
        traces.append(f'<path d="M{960 + k * 60} 860 L{960 + k * 260} 1080" stroke="{GOLD}" stroke-width="2" opacity="0.18"/>')
    defs = ('<linearGradient id="digitalSky" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#0b0e1c"/>'
            '<stop offset="0.8" stop-color="#1c2448"/></linearGradient>'
            '<filter id="glow" x="-10%" y="-10%" width="120%" height="120%"><feGaussianBlur stdDeviation="6" result="b"/>'
            '<feMerge><feMergeNode in="b"/><feMergeNode in="SourceGraphic"/></feMerge></filter>')
    body = (f'  <rect width="{W}" height="{H}" fill="url(#digitalSky)"/>\n  {"".join(rain)}\n'
            f'  {cipher_wheel(1560, 200, 90, GOLD, 0.45)}\n'
            f'  <path d="{castle}" fill="#10142a" stroke="{GOLD}" stroke-width="5" stroke-linejoin="round" '
            f'filter="url(#glow)" opacity="0.95"/>\n  {windows}{gate}\n'
            f'  <rect x="0" y="860" width="{W}" height="220" fill="#0b0e1c" opacity="0.85"/>\n  {"".join(traces)}')
    return svg("Castle design 4: The Cipher Castle. A castle drawn in glowing gold lines like a circuit, falling "
               "ones and zeros, the cipher wheel as the moon and a floor of gold traces.", defs, body)


DESIGNS = [
    ("1_great_hall", "1. The Great Hall", great_hall,
     "Stone walls, three tall moonlit windows, red banners with the cipher wheel, torches and a red carpet."),
    ("2_battlements", "2. The Battlements at Night", battlements,
     "On top of the castle wall: a full moon, stars, towers with lit windows and red flags."),
    ("3_firewall_dungeon", "3. The Firewall Dungeon", dungeon,
     "Heavy stone, arches into the dark, chains, torches and the Overlord's ones and zeros glowing on the walls."),
    ("4_cipher_castle", "4. The Cipher Castle", cipher_castle,
     "A castle drawn in glowing gold circuit lines, falling ones and zeros and the cipher wheel as the moon."),
]


def data_uri(path):
    return "data:image/svg+xml;base64," + base64.b64encode(open(path, "rb").read()).decode()


def main():
    boy = data_uri(os.path.join(HERE, "..", "boy_happy.svg"))
    cell = data_uri(os.path.join(HERE, "..", "cell", "cell_0.svg"))
    cards = []
    for key, title, make, note in DESIGNS:
        name = f"castle_{key}.svg"
        open(os.path.join(HERE, name), "w", encoding="utf-8").write(make())
        print("  written " + name)
    # chosen: design 3 is the background of the rescue scene in the game (../castle/castle_dungeon.svg)
    os.makedirs(os.path.join(HERE, "..", "castle"), exist_ok=True)
    open(os.path.join(HERE, "..", "castle", "castle_dungeon.svg"), "w", encoding="utf-8").write(dungeon())
    print("  written ../castle/castle_dungeon.svg")
    for key, title, make, note in DESIGNS:
        name = f"castle_{key}.svg"
        # the scene as in the game: the Coder on the left, her cell on the right (the cell picture is 600 x 600)
        cards.append(f'''<figure><div class="scene"><img class="bg" src="{name}">
  <img class="boy" src="{boy}"><img class="cell" src="{cell}"></div>
  <figcaption><b>{title}</b><br>{note}</figcaption></figure>''')
    page = f'''<!doctype html><html><head><meta charset="utf-8"><title>Castle Backgrounds</title><style>
body {{ margin: 0; padding: 28px; background: #0c0f1d; color: #e8e2cf; font: 18px "Segoe UI", sans-serif; width: 1904px; }}
h1 {{ margin: 0 0 18px; color: #c9a24b; font-size: 30px; }}
.grid {{ display: grid; grid-template-columns: 1fr 1fr; gap: 26px; }}
figure {{ margin: 0; }}
.scene {{ position: relative; width: 939px; height: 528px; overflow: hidden; border: 3px solid #c9a24b; border-radius: 14px; }}
.bg {{ position: absolute; inset: 0; width: 100%; height: 100%; }}
.boy {{ position: absolute; left: 90px; bottom: 50px; height: 300px; }}
.cell {{ position: absolute; right: 120px; top: 120px; width: 280px; }}
figcaption {{ margin-top: 10px; line-height: 1.4; }}
b {{ color: #c9a24b; }}
</style></head><body><h1>The castle behind her cell - choose one</h1><div class="grid">
{"".join(cards)}
</div></body></html>'''
    sheet = os.path.join(HERE, "castle_options.html")
    open(sheet, "w", encoding="utf-8").write(page)
    print("  written castle_options.html")

    edge = next((p for p in EDGE if os.path.exists(p)), None)
    if edge:
        work = tempfile.mkdtemp(prefix="eden_castle_")
        try:
            subprocess.run([edge, "--headless=new", "--disable-gpu", "--hide-scrollbars", "--force-device-scale-factor=1",
                            "--window-size=1960,1340", f"--user-data-dir={os.path.join(work, 'profile')}",
                            f"--screenshot={os.path.join(HERE, 'castle_options.png')}",
                            "file:///" + sheet.replace("\\", "/")], capture_output=True, timeout=90)
        finally:
            shutil.rmtree(work, ignore_errors=True)
        print("  written castle_options.png")


def chosen_preview(edge):
    """
    The chosen design (3, the Firewall Dungeon) with her cell filling the middle archway, at 1280 x 720.
    The cell is the gate-shaped one (../cell_options/cell_gate_0.svg): 720 x 760, exactly over the gate,
    which is at x 600 to 1320 and y 120 to 880 in the 1920 x 1080 background (the big outer archway).
    """
    boy = data_uri(os.path.join(HERE, "..", "boy_happy.svg"))
    cell = data_uri(os.path.join(HERE, "..", "cell_options", "cell_gate_0.svg"))
    k = 1280 / 1920
    page = f'''<!doctype html><html><head><meta charset="utf-8"><style>
body {{ margin: 0; background: #0c0f1d; }}
.scene {{ position: relative; width: 1280px; height: 720px; overflow: hidden; }}
.scene img {{ position: absolute; }}
</style></head><body><div class="scene">
<img src="castle_3_firewall_dungeon.svg" style="left:0;top:0;width:1280px;height:720px">
<img src="{boy}" style="left:123px;bottom:68px;height:409px">
<img src="{cell}" style="left:{600 * k:.2f}px;top:{120 * k:.2f}px;width:{720 * k:.2f}px;height:{760 * k:.2f}px">
</div></body></html>'''
    sheet = os.path.join(HERE, "castle_3_preview.html")
    open(sheet, "w", encoding="utf-8").write(page)
    work = tempfile.mkdtemp(prefix="eden_castle_")
    try:
        subprocess.run([edge, "--headless=new", "--disable-gpu", "--hide-scrollbars", "--force-device-scale-factor=1",
                        "--window-size=1280,720", f"--user-data-dir={os.path.join(work, 'profile')}",
                        f"--screenshot={os.path.join(HERE, 'castle_3_preview.png')}",
                        "file:///" + sheet.replace("\\", "/")], capture_output=True, timeout=90)
    finally:
        shutil.rmtree(work, ignore_errors=True)
    print("  written castle_3_preview.png")


if __name__ == "__main__":
    main()
    chosen_preview(next(p for p in EDGE if os.path.exists(p)))
