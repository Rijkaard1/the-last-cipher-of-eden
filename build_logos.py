"""Generates 4 logo concepts for The Last Cipher of Eden as SVG files in ./logos
Run:  python build_logos.py
"""
import math
import os

os.makedirs("logos", exist_ok=True)
GOLD = "#c9a24b"
LEAF = "#7fb069"
RED = "#d1495b"


def svg(body, bg):
    return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 512 512" width="512" height="512">\n'
            f'<rect x="0" y="0" width="512" height="512" rx="96" ry="96" fill="{bg}"/>\n{body}\n</svg>\n')


def save(name, content):
    open(os.path.join("logos", name), "w", encoding="utf8").write(content)
    print("written logos/" + name)


# ------------------------------------------------------------ 1. Keyhole Apple
bg = "#0f2e24"
body = f'''
<circle cx="256" cy="256" r="205" fill="none" stroke="{GOLD}" stroke-width="6"/>
<circle cx="256" cy="256" r="190" fill="none" stroke="{GOLD}" stroke-width="2"/>
<path d="M256 178 C230 146 148 156 148 246 C148 336 210 396 256 374 C302 396 364 336 364 246 C364 156 282 146 256 178 Z" fill="{GOLD}"/>
<path d="M256 178 C258 152 268 134 284 122" fill="none" stroke="{GOLD}" stroke-width="9" stroke-linecap="round"/>
<path d="M284 130 C302 100 342 98 354 110 C338 138 302 144 284 130 Z" fill="{LEAF}"/>
<circle cx="256" cy="246" r="27" fill="{bg}"/>
<path d="M243 262 L269 262 L282 326 L230 326 Z" fill="{bg}"/>
'''
save("logo_1_keyhole_apple.svg", svg(body, bg))

# ------------------------------------------------------------ 2. Cipher Wheel
bg = "#14182b"
parts = [f'<circle cx="256" cy="256" r="200" fill="none" stroke="{GOLD}" stroke-width="8"/>',
         f'<circle cx="256" cy="256" r="150" fill="none" stroke="{GOLD}" stroke-width="4"/>',
         f'<circle cx="256" cy="256" r="110" fill="none" stroke="{GOLD}" stroke-width="2"/>']
bits = "101101001110010110100111"
for k in range(24):
    ang = math.radians(k * 15 - 90)
    # divider ticks between the two rings
    a2 = math.radians(k * 15 - 90 + 7.5)
    x1, y1 = 256 + 150 * math.cos(a2), 256 + 150 * math.sin(a2)
    x2, y2 = 256 + 200 * math.cos(a2), 256 + 200 * math.sin(a2)
    parts.append(f'<line x1="{x1:.1f}" y1="{y1:.1f}" x2="{x2:.1f}" y2="{y2:.1f}" stroke="{GOLD}" stroke-width="2"/>')
    # a 0 or 1 in each cell, drawn as shapes so no font is needed
    cx, cy = 256 + 175 * math.cos(ang), 256 + 175 * math.sin(ang)
    rot = k * 15
    if bits[k] == "0":
        parts.append(f'<ellipse cx="{cx:.1f}" cy="{cy:.1f}" rx="7" ry="11" fill="none" stroke="{GOLD}" '
                     f'stroke-width="3.5" transform="rotate({rot} {cx:.1f} {cy:.1f})"/>')
    else:
        parts.append(f'<rect x="{cx - 2:.1f}" y="{cy - 12:.1f}" width="4" height="24" fill="{GOLD}" '
                     f'transform="rotate({rot} {cx:.1f} {cy:.1f})"/>')
# 12 small dots on the inner ring
for k in range(12):
    ang = math.radians(k * 30 - 90)
    parts.append(f'<circle cx="{256 + 130 * math.cos(ang):.1f}" cy="{256 + 130 * math.sin(ang):.1f}" r="4" fill="{GOLD}"/>')
# pointer at the top
parts.append(f'<path d="M256 78 L240 46 L272 46 Z" fill="{RED}"/>')
# serif letter E built from bars
parts.append(f'''<g fill="{GOLD}">
<rect x="212" y="186" width="26" height="140"/>
<rect x="200" y="186" width="96" height="20"/>
<rect x="200" y="306" width="96" height="20"/>
<rect x="212" y="246" width="66" height="18"/>
<rect x="284" y="186" width="12" height="40"/>
<rect x="284" y="286" width="12" height="40"/>
<rect x="268" y="234" width="10" height="42"/>
</g>''')
save("logo_2_cipher_wheel.svg", svg("\n".join(parts), bg))

# ------------------------------------------------------------ 3. Bug in the Cell
bg = "#efe2c4"
DARK = "#2b2118"
BUG = "#6fbf4a"
parts = [f'<rect x="28" y="28" width="456" height="456" rx="72" ry="72" fill="none" stroke="{DARK}" stroke-width="6"/>',
         # stone arch
         f'<path d="M126 410 V236 A130 130 0 0 1 386 236 V410 Z" fill="{DARK}"/>',
         f'<path d="M150 410 V236 A106 106 0 0 1 362 236 V410 Z" fill="#12100d"/>',
         # bug: legs, antennae, body, head, eyes
         f'<g stroke="{BUG}" stroke-width="7" stroke-linecap="round" fill="none">'
         f'<path d="M222 290 L188 272"/><path d="M220 316 L182 316"/><path d="M224 342 L190 362"/>'
         f'<path d="M290 290 L324 272"/><path d="M292 316 L330 316"/><path d="M288 342 L322 362"/>'
         f'<path d="M244 236 L228 208"/><path d="M268 236 L284 208"/></g>',
         f'<ellipse cx="256" cy="318" rx="40" ry="54" fill="{BUG}"/>',
         f'<line x1="256" y1="272" x2="256" y2="370" stroke="#12100d" stroke-width="4"/>',
         f'<circle cx="256" cy="252" r="22" fill="{BUG}"/>',
         f'<circle cx="247" cy="248" r="5" fill="#12100d"/><circle cx="265" cy="248" r="5" fill="#12100d"/>']
# bars, cut to the inside of the arch
for x in (176, 216, 256, 296, 336):
    top = 236 - math.sqrt(106 ** 2 - (x - 256) ** 2)
    parts.append(f'<rect x="{x - 6}" y="{top:.1f}" width="12" height="{410 - top:.1f}" fill="{GOLD}"/>')
parts.append(f'<rect x="150" y="296" width="212" height="12" fill="{GOLD}"/>')
# base and lock
parts.append(f'<rect x="106" y="410" width="300" height="26" rx="6" fill="{DARK}"/>')
parts.append(f'<rect x="236" y="286" width="40" height="34" rx="6" fill="{GOLD}" stroke="{DARK}" stroke-width="3"/>')
parts.append(f'<circle cx="256" cy="299" r="5" fill="{DARK}"/><rect x="253.5" y="300" width="5" height="12" fill="{DARK}"/>')
save("logo_3_bug_in_cell.svg", svg("\n".join(parts), bg))

# ------------------------------------------------------------ 4. Tree of Knowledge in braces
bg = "#3a1420"
nodes = {"root": (256, 316), "l": (196, 238), "r": (316, 238),
         "ll": (164, 160), "lr": (228, 160), "rl": (284, 160), "rr": (348, 160)}
edges = [("root", "l"), ("root", "r"), ("l", "ll"), ("l", "lr"), ("r", "rl"), ("r", "rr")]
parts = [
    # curly braces
    f'<path d="M150 104 C96 104 136 228 84 256 C136 284 96 408 150 408" fill="none" stroke="{GOLD}" '
    f'stroke-width="14" stroke-linecap="round" stroke-linejoin="round"/>',
    f'<path d="M362 104 C416 104 376 228 428 256 C376 284 416 408 362 408" fill="none" stroke="{GOLD}" '
    f'stroke-width="14" stroke-linecap="round" stroke-linejoin="round"/>',
    # trunk and roots
    f'<line x1="256" y1="316" x2="256" y2="400" stroke="{GOLD}" stroke-width="12" stroke-linecap="round"/>',
    f'<path d="M256 396 C240 404 226 406 212 408 M256 396 C272 404 286 406 300 408" fill="none" '
    f'stroke="{GOLD}" stroke-width="7" stroke-linecap="round"/>']
for a, b in edges:
    (x1, y1), (x2, y2) = nodes[a], nodes[b]
    parts.append(f'<line x1="{x1}" y1="{y1}" x2="{x2}" y2="{y2}" stroke="{GOLD}" stroke-width="7" stroke-linecap="round"/>')
for name, (x, y) in nodes.items():
    if name == "rr":   # the forbidden fruit
        parts.append(f'<circle cx="{x}" cy="{y}" r="22" fill="{RED}"/>')
        parts.append(f'<path d="M{x} {y - 22} C{x + 4} {y - 38} {x + 24} {y - 42} {x + 30} {y - 34} '
                     f'C{x + 22} {y - 22} {x + 8} {y - 20} {x} {y - 22} Z" fill="{LEAF}"/>')
    else:
        parts.append(f'<circle cx="{x}" cy="{y}" r="18" fill="{LEAF}" stroke="{GOLD}" stroke-width="4"/>')
save("logo_4_tree_of_knowledge.svg", svg("\n".join(parts), bg))
