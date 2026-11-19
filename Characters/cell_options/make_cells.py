"""
The cell (her prison) - 4 designs, each drawn with 0 to 5 Bugs, and a comparison sheet.

The cell replaces the 5 plain dots that count the Bugs: every wrong answer, one more Byte Spider
crawls onto the cell. The chosen characters are used inside: the Girl of Eden (../girl.svg) and the
Byte Spider (../bug.svg).

Run from the Characters/cell_options folder:
    python make_cells.py
It writes cell_<n>_<name>_<bugs>.svg (bugs 0 to 5) and cell_options.html.
"""
import base64
import html
import math
import os

HERE = os.path.dirname(os.path.abspath(__file__))
GOLD, NAVY, RED, CREAM, VIOLET, BLUE = "#c9a24b", "#14182b", "#d1495b", "#e8e2cf", "#3a2d52", "#2e3763"
W, H = 400, 440


def data_uri(path):
    return "data:image/svg+xml;base64," + base64.b64encode(open(path, "rb").read()).decode()


GIRL = data_uri(os.path.join(HERE, "..", "girl_sad.svg"))   # she is sad in her cell
BUG = data_uri(os.path.join(HERE, "..", "bug.svg"))


def girl(x, y, height):
    """The Girl of Eden, with her feet at (x, y)."""
    width = height * 400 / 560
    return f'<image href="{GIRL}" x="{x - width / 2:.1f}" y="{y - height:.1f}" width="{width:.1f}" height="{height:.1f}"/>'


def bugs(slots, count, size=108):
    """The first `count` slots get a Byte Spider, with a soft red glow behind it so it stands out as danger.
    A slot is (x, y, angle)."""
    out = []
    for x, y, angle in slots[:count]:
        out.append(f'<circle cx="{x}" cy="{y + 6}" r="{size * 0.4:.0f}" fill="{RED}" opacity="0.28"/>')
        out.append(f'<image href="{BUG}" x="{x - size / 2:.1f}" y="{y - size / 2:.1f}" width="{size}" height="{size}" '
                   f'transform="rotate({angle} {x} {y})"/>')
    return "\n  ".join(out)


def svg(comment, body):
    return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" width="{W}" height="{H}">\n'
            f'  <!-- {comment} -->\n  {body}\n</svg>\n')


# ============================================================ 1. The Cipher Cage

def cipher_cage(n, background="",
                comment="Cell design 1: The Cipher Cage. A gold birdcage with a cipher-wheel lock; Byte Spiders climb the bars."):
    bars = []
    for i in range(9):
        x = 96 + i * 26
        top = 150 - 40 * (1 - abs(x - 200) / 110) ** 0.5
        bars.append(f'<path d="M{x} {top:.0f} L{x} 372" stroke="{GOLD}" stroke-width="6" stroke-linecap="round"/>')
    slots = [(112, 215, -25), (290, 250, 25), (118, 326, -10), (284, 326, 15), (200, 98, 0)]
    body = f'''{background}<ellipse cx="200" cy="420" rx="150" ry="12" fill="#000000" opacity="0.3"/>
  <!-- hanging ring and the dome -->
  <circle cx="200" cy="30" r="16" fill="none" stroke="{GOLD}" stroke-width="6"/>
  <path d="M200 46 L200 70" stroke="{GOLD}" stroke-width="6"/>
  <path d="M84 156 Q84 70 200 70 Q316 70 316 156" fill="{NAVY}" opacity="0.5"/>
  <!-- the girl inside, behind the bars -->
  {girl(200, 372, 250)}
  <!-- bars, dome and base -->
  {"".join(bars)}
  <path d="M84 156 Q84 70 200 70 Q316 70 316 156" fill="none" stroke="{GOLD}" stroke-width="8"/>
  <path d="M84 156 L316 156" stroke="{GOLD}" stroke-width="5"/>
  <rect x="72" y="368" width="256" height="34" rx="10" fill="{GOLD}"/>
  <rect x="84" y="402" width="232" height="12" rx="5" fill="#a8853a"/>
  <!-- the lock with the cipher wheel, on the front of the base -->
  <path d="M186 372 L186 360 Q186 344 200 344 Q214 344 214 360 L214 372" stroke="#a8853a" stroke-width="6" fill="none"/>
  <rect x="174" y="364" width="52" height="44" rx="8" fill="#e0bd66" stroke="#a8853a" stroke-width="3"/>
  <circle cx="200" cy="386" r="13" fill="{NAVY}"/>
  <circle cx="200" cy="386" r="8" fill="none" stroke="{GOLD}" stroke-width="2"/>
  <!-- Bugs -->
  {bugs(slots, n)}'''
    return svg(comment, body)


def code_wall():
    """The Firewall's background (design 4) for the whole picture: a dark wall of glowing 0s and 1s
    in a gold frame, dimmed a little so the cage in front stays easy to read."""
    digits = []
    for i, x in enumerate(range(28, 380, 28)):
        for j, y in enumerate(range(36, 432, 26)):
            d = "10"[(i + j) % 2]
            color = RED if (i * 7 + j * 3) % 5 == 0 else GOLD
            digits.append(f'<text x="{x}" y="{y}" font-family="Consolas, monospace" font-size="19" font-weight="bold" '
                          f'fill="{color}" text-anchor="middle">{d}</text>')
    return f'''<!-- the Firewall's code wall behind the cage -->
  <rect x="6" y="6" width="388" height="428" rx="16" fill="#0b0e1a"/>
  <g opacity="0.5">{"".join(digits)}</g>
  <rect x="6" y="6" width="388" height="428" rx="16" fill="none" stroke="{GOLD}" stroke-width="5"/>
  <rect x="14" y="14" width="372" height="412" rx="12" fill="none" stroke="{GOLD}" stroke-width="1.5" opacity="0.6"/>
  <!-- a darker space inside the cage, so the girl stands out from the code -->
  <path d="M92 372 L92 156 Q92 80 200 78 Q308 80 308 156 L308 372 Z" fill="{NAVY}" opacity="0.6"/>
  '''


GIRL_HAPPY = data_uri(os.path.join(HERE, "..", "girl_happy.svg"))


def cage_open(background=None):
    """The chosen cell when the passcode is entered: the middle bars swing open like a door, the lock is open,
    the Byte Spiders are gone, and the girl is happy. background replaces the square code wall."""
    bars = []
    for i in range(9):
        x = 96 + i * 26
        if 3 <= i <= 5:
            continue   # these three are the door, now swung open
        top = 150 - 40 * (1 - abs(x - 200) / 110) ** 0.5
        bars.append(f'<path d="M{x} {top:.0f} L{x} 372" stroke="{GOLD}" stroke-width="6" stroke-linecap="round"/>')
    width = 900 / 2.2
    happy = f'<image href="{GIRL_HAPPY}" x="{200 - 250 * 400 / 560 / 2:.1f}" y="{372 - 250}" width="{250 * 400 / 560:.1f}" height="250"/>'
    wall = code_wall() if background is None else background
    body = f'''{wall}<ellipse cx="200" cy="420" rx="150" ry="12" fill="#000000" opacity="0.3"/>
  <circle cx="200" cy="30" r="16" fill="none" stroke="{GOLD}" stroke-width="6"/>
  <path d="M200 46 L200 70" stroke="{GOLD}" stroke-width="6"/>
  <path d="M84 156 Q84 70 200 70 Q316 70 316 156" fill="{NAVY}" opacity="0.5"/>
  <!-- a warm light inside, now that she is free -->
  <circle cx="200" cy="260" r="110" fill="#f3d27a" opacity="0.18"/>
  {happy}
  {"".join(bars)}
  <path d="M84 156 Q84 70 200 70 Q316 70 316 156" fill="none" stroke="{GOLD}" stroke-width="8"/>
  <path d="M84 156 L316 156" stroke="{GOLD}" stroke-width="5"/>
  <!-- the door: three bars on a frame, swung open to the right -->
  <g transform="translate(252 0) skewY(-6) scale(0.45 1)">
    <path d="M0 160 L0 368 M26 156 L26 368 M52 160 L52 368 M0 160 L52 160 M0 368 L52 368" stroke="#a8853a"
          stroke-width="9" fill="none" stroke-linecap="round"/>
  </g>
  <rect x="72" y="368" width="256" height="34" rx="10" fill="{GOLD}"/>
  <rect x="84" y="402" width="232" height="12" rx="5" fill="#a8853a"/>
  <!-- the lock, open -->
  <path d="M186 368 L186 346 Q186 330 200 330 Q214 330 214 346 L214 352" stroke="#a8853a" stroke-width="6" fill="none"/>
  <rect x="174" y="364" width="52" height="44" rx="8" fill="#e0bd66" stroke="#a8853a" stroke-width="3"/>
  <circle cx="200" cy="386" r="13" fill="{NAVY}"/>
  <circle cx="200" cy="386" r="8" fill="none" stroke="{GOLD}" stroke-width="2"/>'''
    return svg("The cell, open: the passcode was entered and the Girl of Eden is free.", body)


def cage_firewall(n):
    return cipher_cage(n, background=code_wall(),
                       comment="Cell design 5: The Cipher Cage on the Firewall. Design 1's gold birdcage in front of "
                               "design 4's wall of glowing 0s and 1s; Byte Spiders climb the bars.")


# ============================================================ the cell in the dungeon gate

# The gate is the big outer archway of the Firewall Dungeon (../castle_options, design 3): 720 wide and 760 high,
# a half circle on top. In the 1920 x 1080 background it is at x 600 to 1320 and y 120 to 880.
GATE_W, GATE_H, GATE_R = 720, 760, 353   # 353: just inside the gate's stone edge (radius 360, edge 14 wide)
CAGE_R = 322                             # the cage's dome: the same half circle as the gate, a little inside it
CAGE_FLOOR = 684                         # the top of the cage's base, where she stands


def gate_cage(n, is_open=False):
    """
    The Cipher Cage drawn to fill the gate: its dome follows the arch, gold bars run across the whole width,
    the base spans the gate's floor with the cipher-wheel lock in the middle, and a cipher-wheel crest sits at
    the top. n Byte Spiders climb the bars. Open: the three middle bars swing out as a door, the lock is open,
    the Byte Spiders are gone and she is happy.
    """
    cx, cy, r, floor = GATE_W / 2, GATE_W / 2, CAGE_R, CAGE_FLOOR
    left, right = cx - r, cx + r
    frame = f"M{left} {floor} L{left} {cy} A{r} {r} 0 0 1 {right} {cy} L{right} {floor}"
    bars = []
    # a slightly wider gap in the middle, so her whole face shows between the bars
    offsets = [0] + [s * (64 + 44 * j) for j in range(6) for s in (-1, 1)]   # 0: the middle bar, so it is truly locked
    for off in offsets:
        x = cx + off
        if is_open and abs(off) < 70:
            continue   # the two middle bars are the door, swung open
        top = cy - math.sqrt(r * r - (x - cx) ** 2)
        bars.append(f'<path d="M{x:.0f} {top:.0f} L{x:.0f} {floor}" stroke="{GOLD}" stroke-width="9" stroke-linecap="round"/>')
    if is_open:
        who = f'<circle cx="{cx}" cy="430" r="240" fill="#f3d27a" opacity="0.16"/>' + \
              f'<image href="{GIRL_HAPPY}" x="{cx - 520 * 400 / 560 / 2:.1f}" y="{floor - 520}" width="{520 * 400 / 560:.1f}" height="520"/>'
        door_bars = "".join(f'<path d="M{d} {60 + abs(d - 44) // 2} L{d} {floor - 4}"/>' for d in (0, 44, 88))
        extra = (f'<!-- the door: the three middle bars on a frame, swung open to the right -->\n'
                 f'  <g transform="translate(446 0) skewY(-6) scale(0.62 1)" stroke="#a8853a" stroke-width="12" '
                 f'fill="none" stroke-linecap="round">{door_bars}<path d="M0 {floor - 4} L88 {floor - 4}"/></g>')
        shackle = f'M{cx - 18} {floor + 2} L{cx - 18} {floor - 30} Q{cx - 18} {floor - 54} {cx} {floor - 54} Q{cx + 18} {floor - 54} {cx + 18} {floor - 30} L{cx + 18} {floor - 16}'
    else:
        who = girl(cx, floor, 520)
        extra = ""
        shackle = f'M{cx - 18} {floor + 4} L{cx - 18} {floor - 12} Q{cx - 18} {floor - 34} {cx} {floor - 34} Q{cx + 18} {floor - 34} {cx + 18} {floor - 12} L{cx + 18} {floor + 4}'
    slots = [(cx - 222, 360, -25), (cx + 220, 420, 25), (cx - 212, 580, -10), (cx + 212, 580, 15), (cx, 150, 0)]
    return f'''<!-- a darker space inside the cage, so the girl stands out from the code -->
  <path d="{frame} Z" fill="{NAVY}" opacity="0.55"/>
  <!-- the girl inside, behind the bars -->
  {who}
  <!-- bars, the dome and the band where the dome meets the sides -->
  {"".join(bars)}
  <path d="{frame}" fill="none" stroke="{GOLD}" stroke-width="12"/>
  <path d="M{left} {cy} L{right} {cy}" stroke="{GOLD}" stroke-width="7"/>
  {extra}
  <!-- the cipher-wheel crest at the top of the dome -->
  <circle cx="{cx}" cy="{cy - r}" r="26" fill="{NAVY}" stroke="{GOLD}" stroke-width="6"/>
  <circle cx="{cx}" cy="{cy - r}" r="12" fill="none" stroke="{GOLD}" stroke-width="3"/>
  <!-- the base across the gate's floor, with the lock -->
  <rect x="{left - 20}" y="{floor}" width="{2 * r + 40}" height="46" rx="12" fill="{GOLD}"/>
  <rect x="{left - 4}" y="{floor + 46}" width="{2 * r + 8}" height="18" rx="6" fill="#a8853a"/>
  <path d="{shackle}" stroke="#a8853a" stroke-width="8" fill="none"/>
  <rect x="{cx - 36}" y="{floor - 4}" width="72" height="58" rx="10" fill="#e0bd66" stroke="#a8853a" stroke-width="4"/>
  <circle cx="{cx}" cy="{floor + 25}" r="18" fill="{NAVY}"/>
  <circle cx="{cx}" cy="{floor + 25}" r="11" fill="none" stroke="{GOLD}" stroke-width="2.5"/>
  <!-- Bugs -->
  {"" if is_open else bugs(slots, n, size=150)}'''


def gate_cell(cage):
    """
    A cell picture shaped like the gate: the Firewall's code wall fills the archway (round top, straight sides),
    a gold frame lines the inside of the stone arch, and the cage fills the gate (gate_cage).
    """
    cx = GATE_W / 2
    arch = f"M{cx - GATE_R} {GATE_H} L{cx - GATE_R} {cx} A{GATE_R} {GATE_R} 0 0 1 {cx + GATE_R} {cx} L{cx + GATE_R} {GATE_H}"
    r2 = GATE_R - 8
    arch_in = f"M{cx - r2} {GATE_H} L{cx - r2} {cx} A{r2} {r2} 0 0 1 {cx + r2} {cx} L{cx + r2} {GATE_H}"
    digits = []
    for i, x in enumerate(range(22, GATE_W, 28)):
        for j, y in enumerate(range(30, GATE_H + 20, 26)):
            d = "10"[(i + j) % 2]
            color = RED if (i * 7 + j * 3) % 5 == 0 else GOLD
            digits.append(f'<text x="{x}" y="{y}" font-family="Consolas, monospace" font-size="19" font-weight="bold" '
                          f'fill="{color}" text-anchor="middle">{d}</text>')
    return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {GATE_W} {GATE_H}" width="{GATE_W}" height="{GATE_H}">\n'
            f'  <!-- The cell in the dungeon gate: the code wall of the Firewall in the shape of the archway. -->\n'
            f'  <defs><clipPath id="gate"><path d="{arch} Z"/></clipPath></defs>\n'
            f'  <path d="{arch} Z" fill="#0b0e1a"/>\n'
            f'  <g opacity="0.5" clip-path="url(#gate)">{"".join(digits)}</g>\n'
            f'  <path d="{arch}" fill="none" stroke="{GOLD}" stroke-width="6"/>\n'
            f'  <path d="{arch_in}" fill="none" stroke="{GOLD}" stroke-width="1.5" opacity="0.6"/>\n'
            f'  {cage}\n'
            f'</svg>\n')


def write_gate_cells():
    """The gate cell for 0 to 5 Bugs and open (options only: cell_gate_<n>.svg, cell_gate_open.svg)."""
    for n in range(6):
        open(os.path.join(HERE, f"cell_gate_{n}.svg"), "w", encoding="utf-8").write(gate_cell(gate_cage(n)))
    open(os.path.join(HERE, "cell_gate_open.svg"), "w", encoding="utf-8").write(gate_cell(gate_cage(0, is_open=True)))
    # chosen for the rescue scene: the closed and the open gate cage go into ../cell for the game
    open(os.path.join(HERE, "..", "cell", "cell_gate.svg"), "w", encoding="utf-8").write(gate_cell(gate_cage(0)))
    open(os.path.join(HERE, "..", "cell", "cell_gate_open.svg"), "w", encoding="utf-8").write(
        gate_cell(gate_cage(0, is_open=True)))
    print("written cell_gate_0 to 5 and cell_gate_open")


# ============================================================ 2. The Prison Window

def prison_window(n):
    bricks = []
    for row in range(11):
        y = 40 + row * 34
        offset = 0 if row % 2 == 0 else 34
        for col in range(-1, 6):
            x = 30 + offset + col * 68
            bricks.append(f'<rect x="{x}" y="{y}" width="64" height="30" rx="3" fill="{BLUE}"/>')
    bars = "".join(f'<path d="M{x} 118 L{x} 330" stroke="{GOLD}" stroke-width="7" stroke-linecap="round"/>'
                   for x in (140, 180, 220, 260))
    slots = [(82, 124, -20), (322, 300, 20), (82, 326, 10), (322, 112, 15), (200, 382, 0)]
    body = f'''<ellipse cx="200" cy="428" rx="170" ry="10" fill="#000000" opacity="0.3"/>
  <!-- a stone wall -->
  <clipPath id="wall"><rect x="30" y="40" width="340" height="374" rx="14"/></clipPath>
  <rect x="30" y="40" width="340" height="374" rx="14" fill="#1b2038"/>
  <g clip-path="url(#wall)">{"".join(bricks)}</g>
  <!-- the arched window, with the girl behind the bars -->
  <path d="M110 340 L110 170 Q110 90 200 90 Q290 90 290 170 L290 340 Z" fill="#0b0e1a"/>
  <clipPath id="window"><path d="M110 340 L110 170 Q110 90 200 90 Q290 90 290 170 L290 340 Z"/></clipPath>
  <g clip-path="url(#window)">{girl(200, 400, 270)}</g>
  {bars}
  <path d="M110 340 L110 170 Q110 90 200 90 Q290 90 290 170 L290 340 Z" fill="none" stroke="{GOLD}" stroke-width="8"/>
  <path d="M120 118 L280 118" stroke="{GOLD}" stroke-width="6"/>
  <rect x="96" y="336" width="208" height="16" rx="4" fill="{GOLD}"/>
  <!-- the cipher lock plate -->
  <rect x="300" y="200" width="44" height="60" rx="8" fill="{GOLD}"/>
  <circle cx="322" cy="226" r="12" fill="{NAVY}"/>
  <circle cx="322" cy="226" r="7" fill="none" stroke="{GOLD}" stroke-width="2"/>
  <rect x="319" y="242" width="6" height="12" rx="2" fill="{NAVY}"/>
  <!-- Bugs -->
  {bugs(slots, n)}'''
    return svg("Cell design 2: The Prison Window. A stone wall with a barred arch window; Byte Spiders crawl over the stones.", body)


# ============================================================ 3. The Glass Capsule

def glass_capsule(n):
    level = 330 - n * 44          # the red corruption rises with every Bug
    slots = [(116, 300, -15), (286, 250, 15), (118, 168, -10), (284, 128, 20), (200, 86, 0)]
    corruption = (f'<rect x="108" y="{level}" width="184" height="{330 - level}" fill="{RED}" opacity="0.35"/>'
                  f'<path d="M108 {level} Q154 {level - 10} 200 {level} T292 {level}" stroke="{RED}" stroke-width="3" fill="none"/>'
                  if n else "")
    body = f'''<ellipse cx="200" cy="424" rx="150" ry="12" fill="#000000" opacity="0.3"/>
  <!-- the glass tube, the girl inside, and the red corruption that rises with each Bug -->
  <clipPath id="glass"><rect x="108" y="70" width="184" height="270" rx="80"/></clipPath>
  <rect x="108" y="70" width="184" height="270" rx="80" fill="{CREAM}" opacity="0.08"/>
  <g clip-path="url(#glass)">
    {girl(200, 336, 236)}
    {corruption}
  </g>
  <rect x="108" y="70" width="184" height="270" rx="80" fill="none" stroke="{CREAM}" stroke-width="3" opacity="0.6"/>
  <path d="M130 150 Q132 110 160 92" stroke="#ffffff" stroke-width="7" fill="none" stroke-linecap="round" opacity="0.35"/>
  <!-- gold caps with circuit lines -->
  <path d="M96 76 Q96 30 200 30 Q304 30 304 76 L304 92 L96 92 Z" fill="{GOLD}"/>
  <rect x="88" y="326" width="224" height="62" rx="12" fill="{GOLD}"/>
  <rect x="100" y="388" width="200" height="22" rx="6" fill="#a8853a"/>
  <g stroke="{NAVY}" stroke-width="3" fill="none" stroke-linecap="round">
    <path d="M112 352 L150 352 L160 362 L196 362"/><path d="M288 352 L250 352 L240 362 L204 362"/>
    <path d="M150 56 L180 56 M220 56 L250 56"/>
  </g>
  <circle cx="200" cy="362" r="7" fill="{RED}"/>
  <circle cx="200" cy="52" r="8" fill="{NAVY}"/>
  <!-- Bugs -->
  {bugs(slots, n)}'''
    return svg("Cell design 3: The Glass Capsule. A glass tube with gold caps; Byte Spiders cling to the glass and "
               "a red corruption rises inside with each one.", body)


# ============================================================ 4. The Firewall

def firewall(n):
    columns = []
    for i, x in enumerate(range(98, 310, 30)):
        digits = "".join("10"[(i + j) % 2] for j in range(9))
        for j, d in enumerate(digits):
            color = RED if (i + j) % 3 == 0 else GOLD
            columns.append(f'<text x="{x}" y="{122 + j * 27}" font-family="Consolas, monospace" font-size="20" '
                           f'font-weight="bold" fill="{color}" text-anchor="middle" opacity="0.9">{d}</text>')
    slots = [(90, 200, -15), (310, 250, 15), (96, 326, -5), (306, 140, 20), (200, 380, 0)]
    body = f'''<ellipse cx="200" cy="424" rx="160" ry="12" fill="#000000" opacity="0.3"/>
  <!-- the dark cell with the girl inside -->
  <rect x="78" y="86" width="244" height="268" fill="#0b0e1a"/>
  {girl(200, 352, 250)}
  <!-- bars made of code: columns of 0s and 1s -->
  <rect x="78" y="86" width="244" height="268" fill="#14182b" opacity="0.25"/>
  {"".join(columns)}
  <!-- gold beams top and bottom, with circuit lines and the lock -->
  <rect x="60" y="56" width="280" height="36" rx="8" fill="{GOLD}"/>
  <rect x="60" y="348" width="280" height="40" rx="8" fill="{GOLD}"/>
  <rect x="72" y="388" width="256" height="20" rx="6" fill="#a8853a"/>
  <g stroke="{NAVY}" stroke-width="3" fill="none" stroke-linecap="round">
    <path d="M76 74 L120 74 L130 66 L170 66"/><path d="M324 74 L280 74 L270 66 L230 66"/>
    <path d="M76 368 L130 368"/><path d="M324 368 L270 368"/>
  </g>
  <rect x="176" y="356" width="48" height="26" rx="5" fill="{NAVY}"/>
  <circle cx="200" cy="369" r="7" fill="{RED}"/>
  <text x="200" y="80" font-family="Consolas, monospace" font-size="16" font-weight="bold" fill="{NAVY}"
        text-anchor="middle" letter-spacing="3">FIREWALL</text>
  <!-- Bugs -->
  {bugs(slots, n)}'''
    return svg("Cell design 4: The Firewall. A cell whose bars are glowing columns of 0s and 1s between two gold "
               "beams; Byte Spiders break through.", body)


DESIGNS = [
    ("cipher_cage", "The Cipher Cage", cipher_cage,
     "A gold birdcage with a cipher-wheel lock, the Girl of Eden inside. Each Byte Spider climbs onto the bars."),
    ("prison_window", "The Prison Window", prison_window,
     "A stone wall with a barred arch window and a cipher lock plate. The Byte Spiders crawl over the stones."),
    ("glass_capsule", "The Glass Capsule", glass_capsule,
     "A glass tube with gold caps. Byte Spiders cling to the glass, and a red corruption rises inside with each one: "
     "the danger is easy to see."),
    ("firewall", "The Firewall", firewall,
     "A cell whose bars are glowing columns of 0s and 1s between gold beams. The Byte Spiders break through the code."),
    ("cage_firewall", "The Cipher Cage on the Firewall", cage_firewall,
     "Your mix: design 1's gold birdcage and cipher lock, in front of design 4's wall of glowing 0s and 1s."),
]


def main():
    cards = []
    for i, (key, name, draw, text) in enumerate(DESIGNS, 1):
        states = {}
        for n in range(6):
            content = draw(n)
            path = f"cell_{i}_{key}_{n}.svg"
            open(os.path.join(HERE, path), "w", encoding="utf-8").write(content)
            states[n] = "data:image/svg+xml;base64," + base64.b64encode(content.encode()).decode()
        smalls = "".join(f'<figure><img src="{states[n]}" alt="{n} Bugs"><figcaption>{n} Bug{"s" if n != 1 else ""}'
                         f'{" - game over" if n == 5 else ""}</figcaption></figure>' for n in (0, 2, 5))
        cards.append(f'''    <div class="card">
      <div class="num">DESIGN {i}</div>
      <img class="big" src="{states[2]}" alt="Design {i}, {html.escape(name)}, with 2 Bugs">
      <h2>{html.escape(name)}</h2>
      <p>{html.escape(text)}</p>
      <div class="states">{smalls}</div>
    </div>''')
    page = f'''<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Cell Designs</title>
<style>
  :root {{ --night: #14182b; --panel: #1b2038; --gold: #c9a24b; --paper: #e8e2cf; --muted: #8a8fa8; }}
  * {{ box-sizing: border-box; }}
  body {{ margin: 0; padding: 28px 16px 40px; background: var(--night); color: var(--paper);
         font-family: "Segoe UI", system-ui, sans-serif; }}
  h1 {{ margin: 0 0 4px; text-align: center; color: var(--gold); font-size: 28px; letter-spacing: 1px; }}
  .sub {{ margin: 0 auto 26px; max-width: 760px; text-align: center; color: var(--muted); font-size: 15px; }}
  .grid {{ display: grid; grid-template-columns: repeat(auto-fit, minmax(250px, 1fr)); gap: 18px;
          max-width: 1180px; margin: 0 auto; }}
  .card {{ background: var(--panel); border: 2px solid #2e3763; border-radius: 16px; padding: 16px 16px 18px;
          display: flex; flex-direction: column; align-items: center; }}
  .num {{ align-self: flex-start; font-size: 13px; color: var(--muted); letter-spacing: 2px; }}
  .big {{ width: 100%; max-width: 260px; height: auto; margin: 4px 0 8px; }}
  h2 {{ margin: 2px 0 6px; color: var(--gold); font-size: 20px; }}
  p {{ margin: 0 0 12px; font-size: 14px; line-height: 1.45; text-align: center; }}
  .states {{ display: flex; gap: 8px; width: 100%; justify-content: center; padding-top: 12px;
            border-top: 1px solid #2e3763; }}
  figure {{ margin: 0; display: flex; flex-direction: column; align-items: center; }}
  figure img {{ height: 92px; width: auto; }}
  figcaption {{ font-size: 11px; color: var(--muted); margin-top: 4px; text-align: center; }}
</style>
</head>
<body>
  <h1>The Cell: 4 Designs</h1>
  <p class="sub">Her prison replaces the 5 plain dots: each wrong answer, one more Byte Spider crawls onto the cell.
     Large with 2 Bugs; below, the same cell with 0, 2 and 5 Bugs at about the size it would have on screen.</p>
  <div class="grid">
{chr(10).join(cards)}
  </div>
</body>
</html>
'''
    open(os.path.join(HERE, "cell_options.html"), "w", encoding="utf-8").write(page)
    mix_sheet(states)   # the last design is the mix
    open(os.path.join(HERE, "..", "cell", "cell_open.svg"), "w", encoding="utf-8").write(cage_open())
    print(f"written {len(DESIGNS) * 6} cell pictures, cell_options.html and cell_mix.html")


def mix_sheet(states):
    """A sheet for the mixed design only: the cage on the Firewall with every number of Bugs, 0 to 5."""
    notes = {0: "start of the adventure", 1: "", 2: "", 3: "", 4: "one more and it is over", 5: "game over"}
    figs = "".join(f'<figure><img src="{states[n]}" alt="{n} Bugs"><figcaption><b>{n} Bug{"s" if n != 1 else ""}</b>'
                   f'{"<br>" + notes[n] if notes[n] else ""}</figcaption></figure>' for n in range(6))
    page = f'''<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Cage on the Firewall</title>
<style>
  body {{ margin: 0; padding: 28px 16px 40px; background: #14182b; color: #e8e2cf;
         font-family: "Segoe UI", system-ui, sans-serif; }}
  h1 {{ margin: 0 0 4px; text-align: center; color: #c9a24b; font-size: 28px; }}
  .sub {{ margin: 0 auto 24px; max-width: 760px; text-align: center; color: #8a8fa8; font-size: 15px; }}
  .big {{ display: block; margin: 0 auto 26px; width: min(340px, 90vw); height: auto; }}
  .row {{ display: grid; grid-template-columns: repeat(auto-fit, minmax(130px, 1fr)); gap: 14px;
         max-width: 1000px; margin: 0 auto; }}
  figure {{ margin: 0; background: #1b2038; border: 2px solid #2e3763; border-radius: 12px; padding: 10px;
           display: flex; flex-direction: column; align-items: center; }}
  figure img {{ width: 100%; max-width: 140px; height: auto; }}
  figcaption {{ margin-top: 6px; font-size: 12px; color: #8a8fa8; text-align: center; line-height: 1.4; }}
  figcaption b {{ color: #c9a24b; font-size: 13px; }}
</style>
</head>
<body>
  <h1>The Cipher Cage on the Firewall</h1>
  <p class="sub">Design 1's gold cage and cipher lock, in front of design 4's wall of glowing 0s and 1s.
     Large with 2 Bugs; below, every number of Bugs from 0 to 5.</p>
  <img class="big" src="{states[2]}" alt="The mixed cell with 2 Bugs">
  <div class="row">{figs}</div>
</body>
</html>
'''
    open(os.path.join(HERE, "cell_mix.html"), "w", encoding="utf-8").write(page)


if __name__ == "__main__":
    main()
