"""
Draws the pictures for the endings (victory and defeat), all based on the chosen characters:
the Coder confident and crying, the girl happy, the Overlord injured, the white power ball, the red heart,
a spider web for the corners, and the hug. The open cell is made by cell_options/make_cells.py.

Run from the Characters folder:
    python make_ending_art.py
"""
import base64
import math
import os

HERE = os.path.dirname(os.path.abspath(__file__))


def path(name):
    return os.path.join(HERE, name)


def face_swap(src, marker, new_face):
    """The same character with only the face changed (everything from `marker` to the end is replaced)."""
    s = open(path(src), encoding="utf-8").read()
    return s[:s.index(marker)] + new_face + "</svg>\n"


def write(name, content):
    open(path(name), "w", encoding="utf-8").write(content)
    print("  written " + name)


def uri(name):
    return "data:image/svg+xml;base64," + base64.b64encode(open(path(name), "rb").read()).decode()


BOY_CONFIDENT = '''  <!-- face: confident and determined -->
  <path d="M161 134 L189 143" stroke="#2a1d17" stroke-width="5.5" stroke-linecap="round"/>
  <path d="M211 143 L239 134" stroke="#2a1d17" stroke-width="5.5" stroke-linecap="round"/>
  <ellipse cx="176" cy="161" rx="7" ry="9" fill="#14182b"/>
  <ellipse cx="224" cy="161" rx="7" ry="9" fill="#14182b"/>
  <circle cx="178.5" cy="157" r="2.6" fill="#ffffff"/>
  <circle cx="226.5" cy="157" r="2.6" fill="#ffffff"/>
  <ellipse cx="158" cy="182" rx="11" ry="6" fill="#d1495b" opacity="0.3"/>
  <ellipse cx="242" cy="182" rx="11" ry="6" fill="#d1495b" opacity="0.3"/>
  <path d="M184 190 Q202 198 218 184" stroke="#7a3b2e" stroke-width="4.5" fill="none" stroke-linecap="round"/>
'''

BOY_CRY = '''  <!-- face: crying -->
  <path d="M162 146 Q174 134 188 132" stroke="#2a1d17" stroke-width="5" fill="none" stroke-linecap="round"/>
  <path d="M212 132 Q226 134 238 146" stroke="#2a1d17" stroke-width="5" fill="none" stroke-linecap="round"/>
  <path d="M166 160 Q176 168 186 160" stroke="#14182b" stroke-width="5" fill="none" stroke-linecap="round"/>
  <path d="M214 160 Q224 168 234 160" stroke="#14182b" stroke-width="5" fill="none" stroke-linecap="round"/>
  <path d="M170 166 Q166 190 172 214 Q178 214 180 200 Q178 182 178 166 Z" fill="#a9c7e8" opacity="0.9"/>
  <path d="M230 166 Q234 190 228 214 Q222 214 220 200 Q222 182 222 166 Z" fill="#a9c7e8" opacity="0.9"/>
  <path d="M184 196 Q192 186 200 192 Q208 186 216 196 Q212 210 200 210 Q188 210 184 196 Z" fill="#7a3b2e"/>
  <path d="M190 204 Q200 198 210 204 Q205 210 200 210 Q195 210 190 204 Z" fill="#d1495b"/>
'''

GIRL_HAPPY = '''  <!-- face: happy -->
  <path d="M163 139 Q175 132 187 137" stroke="#4a2c20" stroke-width="3.5" fill="none" stroke-linecap="round"/>
  <path d="M213 137 Q225 132 237 139" stroke="#4a2c20" stroke-width="3.5" fill="none" stroke-linecap="round"/>
  <path d="M166 163 Q176 152 186 163" stroke="#14182b" stroke-width="4.5" fill="none" stroke-linecap="round"/>
  <path d="M214 163 Q224 152 234 163" stroke="#14182b" stroke-width="4.5" fill="none" stroke-linecap="round"/>
  <path d="M166 158 L161 154 M234 158 L239 154" stroke="#14182b" stroke-width="2.5" stroke-linecap="round"/>
  <ellipse cx="158" cy="182" rx="12" ry="7" fill="#d1495b" opacity="0.5"/>
  <ellipse cx="242" cy="182" rx="12" ry="7" fill="#d1495b" opacity="0.5"/>
  <path d="M184 186 Q200 190 216 186 Q214 206 200 207 Q186 206 184 186 Z" fill="#7a3b2e"/>
  <path d="M190 199 Q200 193 210 199 Q205 206 200 206 Q195 206 190 199 Z" fill="#d1495b"/>
'''

BOSS_HURT = '''  <!-- the crown, broken and slipping -->
  <g transform="rotate(-14 200 190)">
    <path d="M140 202 L152 166 L166 192 L178 172 L184 196 L216 196 L222 176 L234 194 L250 160 L260 202 Q200 186 140 202 Z" fill="#a8853a"/>
    <path d="M186 188 L194 200 L188 210" stroke="#3a2d52" stroke-width="3" fill="none"/>
  </g>
  <!-- a crack in the armour -->
  <path d="M250 300 L262 286 L258 276 L272 262" stroke="#14182b" stroke-width="4" fill="none" stroke-linecap="round"/>

  <!-- three dizzy eyes: X marks -->
  <circle cx="200" cy="254" r="34" fill="#e8e2cf"/>
  <path d="M184 238 L216 270 M216 238 L184 270" stroke="#d1495b" stroke-width="7" stroke-linecap="round"/>
  <circle cx="148" cy="250" r="15" fill="#e8e2cf"/>
  <path d="M141 243 L155 257 M155 243 L141 257" stroke="#d1495b" stroke-width="4" stroke-linecap="round"/>
  <circle cx="252" cy="250" r="15" fill="#e8e2cf"/>
  <path d="M245 243 L259 257 M259 243 L245 257" stroke="#d1495b" stroke-width="4" stroke-linecap="round"/>

  <!-- a wobbly open mouth and a broken fang -->
  <path d="M168 302 Q184 292 200 302 Q216 292 232 302 Q216 326 200 320 Q184 326 168 302 Z" fill="#14182b"/>
  <path d="M178 302 L186 320 L194 304 Z" fill="#e8e2cf"/>
  <path d="M208 304 L213 312 L218 304 Z" fill="#e8e2cf"/>

  <!-- dizzy stars around the head -->
  <g fill="#f3d27a">
    <path d="M110 120 L114 130 L124 130 L116 136 L119 146 L110 140 L101 146 L104 136 L96 130 L106 130 Z"/>
    <path d="M300 106 L303 114 L311 114 L305 119 L307 127 L300 122 L293 127 L295 119 L289 114 L297 114 Z"/>
    <path d="M326 170 L328 176 L334 176 L329 180 L331 186 L326 182 L321 186 L323 180 L318 176 L324 176 Z"/>
  </g>
'''

POWER_BALL = '''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 200 200" width="200" height="200">
  <!-- The Coder's white power ball: a glowing white orb with sparkles. -->
  <defs>
    <radialGradient id="glow" cx="50%" cy="50%" r="50%">
      <stop offset="0" stop-color="#ffffff" stop-opacity="1"/>
      <stop offset="0.35" stop-color="#ffffff" stop-opacity="0.95"/>
      <stop offset="0.55" stop-color="#e8f2ff" stop-opacity="0.55"/>
      <stop offset="1" stop-color="#c9e0ff" stop-opacity="0"/>
    </radialGradient>
  </defs>
  <circle cx="100" cy="100" r="98" fill="url(#glow)"/>
  <circle cx="100" cy="100" r="36" fill="#ffffff"/>
  <g stroke="#ffffff" stroke-width="5" stroke-linecap="round">
    <path d="M100 20 L100 44"/><path d="M100 156 L100 180"/><path d="M20 100 L44 100"/><path d="M156 100 L180 100"/>
    <path d="M44 44 L58 58"/><path d="M142 142 L156 156"/><path d="M156 44 L142 58"/><path d="M44 156 L58 142"/>
  </g>
</svg>
'''

HEART = '''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 200 200" width="200" height="200">
  <!-- The small red heart above the Coder and the girl. -->
  <path d="M100 176 C40 132 14 100 14 66 C14 36 38 18 62 18 C80 18 94 28 100 44 C106 28 120 18 138 18
           C162 18 186 36 186 66 C186 100 160 132 100 176 Z" fill="#d1495b"/>
  <path d="M52 50 C42 56 38 68 42 80" stroke="#ffffff" stroke-width="9" fill="none" stroke-linecap="round" opacity="0.55"/>
</svg>
'''


def web():
    """A spider web spreading from the top-left corner."""
    spokes, rings = [], []
    for k in range(7):
        a = math.radians(k * 15)
        spokes.append(f'<path d="M0 0 L{380 * math.cos(a):.0f} {380 * math.sin(a):.0f}"/>')
    for r in (70, 130, 190, 250, 310, 370):
        pts = [(r * (0.94 if k % 2 else 1) * math.cos(math.radians(k * 15)),
                r * (0.94 if k % 2 else 1) * math.sin(math.radians(k * 15))) for k in range(7)]
        d = f"M{pts[0][0]:.0f} {pts[0][1]:.0f} " + " ".join(
            f"Q{(pts[k - 1][0] + pts[k][0]) / 2 * 0.93:.0f} {(pts[k - 1][1] + pts[k][1]) / 2 * 0.93:.0f} "
            f"{pts[k][0]:.0f} {pts[k][1]:.0f}" for k in range(1, 7))
        rings.append(f'<path d="{d}"/>')
    return f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 400 400" width="400" height="400">
  <!-- A spider web for the top-left corner of a defeat screen (turned for the other corners). -->
  <g stroke="#e8e2cf" stroke-width="2.5" fill="none" opacity="0.55" stroke-linecap="round">
    {"".join(spokes)}
    {"".join(rings)}
  </g>
</svg>
'''


def part(name, start, end=None):
    """The drawing between two comments of a character's SVG (end None: up to the closing tag)."""
    s = open(path(name), encoding="utf-8").read()
    i = s.index(start)
    j = s.index(end, i) if end else s.index("</svg>")
    return s[i:j]


def hug():
    """
    The happy Coder and the happy girl in a side hug, laughing, drawn from their own parts (not two whole
    pictures on top of each other), so every arm goes behind the right body:
      - she stands on the left, he on the right; their heads lean together so both faces show
      - his near arm goes behind her neck and his hand rests on her far shoulder
      - her near arm goes behind his back and her hand shows at his far hip
    No laptop, no apple in her hand, one shadow.
    """
    gx, bx = 5, 155            # where each 400-wide character drawing is placed
    tilt = 7                   # degrees each head leans towards the other
    girl_hair = part("girl.svg", "<!-- long wavy hair", "<!-- legs")
    girl_legs = part("girl.svg", "<!-- legs", "<!-- right arm")
    girl_dress = part("girl.svg", "<!-- dress", "<!-- left arm")
    girl_neck = part("girl.svg", "<!-- neck -->", "<!-- head -->")
    girl_head = part("girl.svg", "<!-- head -->", "<!-- face -->") + part("girl_happy.svg", "<!-- face")
    boy_legs = part("boy.svg", "<!-- legs and shoes -->", "<!-- left arm")
    boy_body = part("boy.svg", "<!-- hoodie -->", "<!-- laptop")
    boy_neck = part("boy.svg", "<!-- neck and headphones -->", "<!-- head -->")
    boy_head = (part("boy.svg", "<!-- head -->", "<!-- face -->")
                .replace('<circle cx="129" cy="160" r="14" fill="#e0ad80"/>', "")   # his near ear is against her head
                + part("boy_happy.svg", "<!-- face"))
    skin, sleeve, sleeve_dark = "#e8b88a", "#c9a24b", "#b08a3a"
    return f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 560 560" width="560" height="560">
  <!-- The Coder and the Girl of Eden in a side hug, laughing (victory). Made by make_ending_art.py. -->
  <ellipse cx="283" cy="530" rx="185" ry="13" fill="#000000" opacity="0.28"/>

  <!-- her hair, behind everything of hers -->
  <g transform="translate({gx} 0) rotate({tilt} 200 232)">
  {girl_hair}</g>

  <!-- his near arm: from his shoulder, behind her neck, to her far shoulder -->
  <path d="M{bx + 146} 256 Q{gx + 205} 228 {gx + 150} 246" stroke="{sleeve_dark}" stroke-width="30" stroke-linecap="round" fill="none"/>

  <g transform="translate({gx} 0)">
  {girl_legs}
  {girl_dress}
  {girl_neck}</g>

  <!-- her far arm, hanging down beside her dress (from under the puffed sleeve) -->
  <path d="M{gx + 140} 280 Q{gx + 124} 310 {gx + 128} 350" stroke="{skin}" stroke-width="22" stroke-linecap="round" fill="none"/>
  <circle cx="{gx + 129}" cy="358" r="13" fill="{skin}"/>

  <!-- her near arm: from her shoulder, behind his back -->
  <path d="M{gx + 252} 266 Q{gx + 282} 330 {bx + 262} 382" stroke="{skin}" stroke-width="24" stroke-linecap="round" fill="none"/>

  <g transform="translate({gx} 0) rotate({tilt} 200 232)">
  {girl_head}</g>

  <!-- his hand on her far shoulder, with the end of his gold sleeve -->
  <circle cx="{gx + 158}" cy="246" r="15" fill="{sleeve_dark}"/>
  <circle cx="{gx + 144}" cy="252" r="15" fill="{skin}"/>

  <g transform="translate({bx} 0)">
  {boy_legs}
  {boy_body}</g>

  <!-- her hand at his far hip -->
  <circle cx="{bx + 266}" cy="384" r="13" fill="{skin}"/>

  <!-- his far arm, hanging a little away from his body -->
  <path d="M{bx + 256} 262 Q{bx + 300} 298 {bx + 304} 350" stroke="{sleeve}" stroke-width="36" stroke-linecap="round" fill="none"/>
  <circle cx="{bx + 305}" cy="364" r="15" fill="{skin}"/>

  <g transform="translate({bx} 0)">
  {boy_neck}</g>
  <g transform="translate({bx} 0) rotate({-tilt} 200 232)">
  {boy_head}</g>
</svg>
'''


def main():
    write("boy_confident.svg", face_swap("boy.svg", "  <!-- face -->", BOY_CONFIDENT))
    write("boy_cry.svg", face_swap("boy.svg", "  <!-- face -->", BOY_CRY))
    write("girl_happy.svg", face_swap("girl.svg", "  <!-- face -->", GIRL_HAPPY))
    write("boss_hurt.svg", face_swap("boss.svg", "  <!-- the crown of circuit spikes -->", BOSS_HURT))
    write("power_ball.svg", POWER_BALL)
    write("heart.svg", HEART)
    write("web.svg", web())
    write("hug.svg", hug())


if __name__ == "__main__":
    main()
