"""
Exports character SVGs to transparent PNGs for Unity (Assets/Art/Characters), at twice the SVG size so they
stay sharp on large screens. Microsoft Edge (already on Windows) draws the SVG; no extra Python packages needed.

Run from the Characters folder:
    python export_png.py                 # the default list below
    python export_png.py boy.svg bug.svg # only these
"""
import os
import shutil
import struct
import subprocess
import sys
import tempfile
import zlib

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.abspath(os.path.join(HERE, "..", "TheLastCipherOfEden", "Assets", "Art", "Characters"))
DEFAULT = (["boy.svg", "boy_sad.svg", "boy_worried.svg", "boy_happy.svg", "boy_serious.svg", "boy_panic.svg",
            "boy_confident.svg", "boy_cry.svg", "bug.svg", "bug_evil.svg", "bug_icon.svg", "boss_evil.svg",
            "boss_hurt.svg", "hug.svg", "power_ball.svg", "heart.svg", "web.svg", "cell/cell_open.svg",
            "cell/cell_gate.svg", "cell/cell_gate_open.svg", "castle/castle_dungeon.svg"]
           + [f"cell/cell_{n}.svg" for n in range(6)]
           + [f"map/map_route_{level}.svg" for level in ("beginner", "amateur", "professional", "legend")])
SCALE = 2
# The map is already wide (1400 px), about the size it has on screen; twice that would pass Unity's 2048 limit.
# The castle is a whole screen (1920 x 1080) already.
SCALE_FOR_FOLDER = {"map": 1, "castle": 1}
OPAQUE_FOLDERS = {"castle"}   # backgrounds fill the whole picture, so their corners are not transparent

EDGE_PATHS = [r"C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe",
              r"C:\Program Files\Microsoft\Edge\Application\msedge.exe"]


def svg_size(path):
    text = open(path, encoding="utf-8").read(400)
    view = text.split('viewBox="')[1].split('"')[0].split()
    return int(float(view[2])), int(float(view[3]))


def read_png_alpha(path):
    """Returns (width, height, alpha(x, y)) for an 8-bit RGBA or RGB PNG (RGB: fully solid), without any image library."""
    data = open(path, "rb").read()
    pos, idat, width = 8, b"", 0
    while pos < len(data):
        length, kind = struct.unpack(">I4s", data[pos:pos + 8])
        chunk = data[pos + 8:pos + 8 + length]
        if kind == b"IHDR":
            width, height, depth, color = struct.unpack(">IIBB", chunk[:10])
            if (depth, color) == (8, 2):
                return width, height, lambda x, y: 255   # a solid picture with no transparency at all
            if (depth, color) != (8, 6):
                raise ValueError(f"{path}: expected 8-bit RGBA, got depth {depth} colour type {color}")
        elif kind == b"IDAT":
            idat += chunk
        pos += 12 + length
    raw = zlib.decompress(idat)
    stride = width * 4
    rows, prev = [], bytearray(stride)
    for y in range(height):
        f = raw[y * (stride + 1)]
        line = bytearray(raw[y * (stride + 1) + 1:(y + 1) * (stride + 1)])
        for i in range(stride):
            a = line[i - 4] if i >= 4 else 0
            b = prev[i]
            c = prev[i - 4] if i >= 4 else 0
            if f == 1: line[i] = (line[i] + a) & 255
            elif f == 2: line[i] = (line[i] + b) & 255
            elif f == 3: line[i] = (line[i] + (a + b) // 2) & 255
            elif f == 4:
                p = a + b - c
                pa, pb, pc = abs(p - a), abs(p - b), abs(p - c)
                line[i] = (line[i] + (a if pa <= pb and pa <= pc else (b if pb <= pc else c))) & 255
        rows.append(line)
        prev = line
    return width, height, lambda x, y: rows[y][x * 4 + 3]


def export(name, edge, work):
    """name is relative to the Characters folder, e.g. boy.svg or cell/cell_2.svg (saved as cell_2.png)."""
    src = os.path.join(HERE, name)
    base = os.path.basename(name)
    scale = SCALE_FOR_FOLDER.get(os.path.dirname(name).replace("\\", "/"), SCALE)
    w, h = svg_size(src)
    w, h = int(w * scale), int(h * scale)
    page = os.path.join(work, "page.html")
    shutil.copy(src, os.path.join(work, base))
    open(page, "w", encoding="utf-8").write(
        f'<!doctype html><html><body style="margin:0;background:transparent;overflow:hidden">'
        f'<img src="{base}" style="display:block;width:{w}px;height:{h}px"></body></html>')
    out = os.path.join(OUT, base.replace(".svg", ".png"))
    subprocess.run([edge, "--headless=new", "--disable-gpu", "--hide-scrollbars", "--force-device-scale-factor=1",
                    f"--window-size={w},{h}", "--default-background-color=00000000",
                    f"--user-data-dir={os.path.join(work, 'profile')}", f"--screenshot={out}",
                    "file:///" + page.replace("\\", "/")], capture_output=True, timeout=60)
    pw, ph, alpha = read_png_alpha(out)
    corner = alpha(2, 2)
    # the most solid of a few points around the middle (a picture of two characters can have a gap in the centre)
    middle = max(alpha(pw * fx // 8, ph * fy // 8) for fx in (3, 4, 5) for fy in (3, 4, 5))
    folder = os.path.dirname(name).replace("\\", "/")
    ok = (pw, ph) == (w, h) and corner == (255 if folder in OPAQUE_FOLDERS else 0) and middle == 255
    print(f"  {'ok  ' if ok else 'FAIL'} {os.path.basename(out):20} {pw}x{ph}  corner alpha {corner}, middle alpha {middle}")
    return ok


def main():
    edge = next((p for p in EDGE_PATHS if os.path.exists(p)), None)
    if not edge:
        sys.exit("Microsoft Edge was not found.")
    os.makedirs(OUT, exist_ok=True)
    work = tempfile.mkdtemp(prefix="eden_png_")
    try:
        results = [export(n, edge, work) for n in (sys.argv[1:] or DEFAULT)]
    finally:
        shutil.rmtree(work, ignore_errors=True)
    print("ALL PNG FILES OK" if all(results) else "SOME PNG FILES FAILED")
    return 0 if all(results) else 1


if __name__ == "__main__":
    sys.exit(main())
