"""
Builds a comparison sheet (one self-contained HTML file) for a character's design options.
Each option is shown large, then at game size next to the chosen boy (boy.svg), so they can be
judged as a pair. The drawings are embedded, so the sheet can be opened or sent anywhere.

Run from the Characters folder:
    python make_sheet.py girl
"""
import base64
import html
import json
import os
import sys


def uri(path):
    return "data:image/svg+xml;base64," + base64.b64encode(open(path, "rb").read()).decode()


def build(name):
    folder = name + "_options"
    info = json.load(open(os.path.join(folder, "options.json"), encoding="utf-8"))
    boy = uri("boy.svg")
    # how tall the option is next to the boy (104 px), for creatures smaller or bigger than him
    pair_height = info.get("pair_height", 104)
    # other chosen characters to stand in the size check too, e.g. {"file": "bug.svg", "height": 52}
    extras = "".join(f'<img src="{uri(e["file"])}" alt="" style="height: {e["height"]}px">'
                     for e in info.get("also", []))
    cards = []
    for i, option in enumerate(info["options"], 1):
        pic = uri(os.path.join(folder, option["file"]))
        cards.append(f'''    <div class="card">
      <div class="num">DESIGN {i}</div>
      <img class="big" src="{pic}" alt="Design {i}, {html.escape(option['name'])}">
      <h2>{html.escape(option['name'])}</h2>
      <p>{html.escape(option['text'])}</p>
      <div class="pair"><img src="{boy}" alt="The Coder">{extras}<img src="{pic}" alt="" style="height: {pair_height}px"><span>{html.escape(info.get("pair_label", "with the Coder,"))}<br>game size</span></div>
    </div>''')
    page = f'''<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{html.escape(info['title'])}</title>
<style>
  :root {{ --night: #14182b; --panel: #1b2038; --gold: #c9a24b; --paper: #e8e2cf; --muted: #8a8fa8; }}
  * {{ box-sizing: border-box; }}
  body {{ margin: 0; padding: 28px 16px 40px; background: var(--night); color: var(--paper);
         font-family: "Segoe UI", system-ui, sans-serif; }}
  h1 {{ margin: 0 0 4px; text-align: center; color: var(--gold); font-size: 28px; letter-spacing: 1px; }}
  .sub {{ margin: 0 0 26px; text-align: center; color: var(--muted); font-size: 15px; }}
  .grid {{ display: grid; grid-template-columns: repeat(auto-fit, minmax(240px, 1fr)); gap: 18px;
          max-width: 1180px; margin: 0 auto; }}
  .card {{ background: var(--panel); border: 2px solid #2e3763; border-radius: 16px; padding: 16px 16px 18px;
          display: flex; flex-direction: column; align-items: center; }}
  .num {{ align-self: flex-start; font-size: 13px; color: var(--muted); letter-spacing: 2px; }}
  .big {{ width: 100%; max-width: 250px; height: auto; margin: 4px 0 8px; }}
  h2 {{ margin: 2px 0 6px; color: var(--gold); font-size: 20px; }}
  p {{ margin: 0 0 12px; font-size: 14px; line-height: 1.45; text-align: center; }}
  .pair {{ display: flex; align-items: flex-end; gap: 2px; width: 100%; justify-content: center;
          padding-top: 12px; border-top: 1px solid #2e3763; }}
  .pair img {{ height: 104px; width: auto; }}
  .pair span {{ font-size: 12px; color: var(--muted); align-self: center; margin-left: 10px; }}
</style>
</head>
<body>
  <h1>{html.escape(info['title'])}</h1>
  <p class="sub">{html.escape(info['subtitle'])}</p>
  <div class="grid">
{chr(10).join(cards)}
  </div>
</body>
</html>
'''
    out = os.path.join(folder, name + "_options.html")
    open(out, "w", encoding="utf-8").write(page)
    print("written " + out)


if __name__ == "__main__":
    build(sys.argv[1] if len(sys.argv) > 1 else "girl")
