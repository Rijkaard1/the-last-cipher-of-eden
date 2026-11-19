"""
Builds Eden_Characters.html: the final characters of The Last Cipher of Eden on one page
(the chosen designs, their names and descriptions, a line-up at game size, the cell with 0 to 5 Bugs, the map,
and the rescue: the Firewall Dungeon with her cage in its gate, the cage locked and open, and the hug).
Every picture is embedded, so the page opens anywhere and can be put in the report.

Run from the Characters folder:
    python make_character_sheet.py
"""
import base64
import html
import os

HERE = os.path.dirname(os.path.abspath(__file__))


def uri(path):
    return "data:image/svg+xml;base64," + base64.b64encode(open(os.path.join(HERE, path), "rb").read()).decode()


CHARACTERS = [
    ("boy.svg", "The Boy", "The Coder", "The hero",
     "A friendly student programmer in a gold hoodie with the logo's cipher-wheel emblem, with headphones round "
     "his neck and a laptop under his arm. He answers the questions to save her."),
    ("girl.svg", "The Girlfriend", "The Girl of Eden", "Held in the cell",
     "Long wavy hair with a gold headband, a cream dress with a gold belt and a red hem, holding a red apple: "
     "a nod to the name Eden. She waits in the cell until the passcode opens it."),
    ("bug.svg", "The Bugs", "The Byte Spider", "One crawls in for each wrong answer",
     "A round dark-violet body with gold circuit lines, one big red eye like a warning light, eight thin legs "
     "with gold joints and two small fangs. Five of them in the cell and the adventure is lost."),
    ("boss.svg", "The Boss Bug", "The Overlord", "The final challenge",
     "A giant Byte Spider in gold armour: a crown of circuit spikes, three red eyes, a striped back, thick legs "
     "with spiked gold tips and big fangs. It has broken the program that prints the passcode."),
]

# heights in the line-up, in pixels: people at full height, a Bug knee-high, the Boss the biggest
LINEUP = [("boy.svg", 180, "The Coder"), ("girl.svg", 172, "The Girl of Eden"),
          ("bug.svg", 78, "Byte Spider"), ("boss.svg", 250, "The Overlord")]

PALETTE = [("#14182b", "Night (background)"), ("#2e3763", "Button blue"), ("#c9a24b", "Gold"),
           ("#d1495b", "Red"), ("#e8e2cf", "Cream"), ("#3a2d52", "Bug violet"), ("#e8b88a", "Skin")]


def main():
    cards = "\n".join(f'''      <article class="card">
        <img src="{uri(f)}" alt="{html.escape(design)}">
        <div class="role">{html.escape(role)}</div>
        <h3>{html.escape(design)}</h3>
        <div class="tag">{html.escape(tag)}</div>
        <p>{html.escape(text)}</p>
        <code>Characters/{f}</code>
      </article>''' for f, role, design, tag, text in CHARACTERS)

    lineup = "".join(f'<figure><img src="{uri(f)}" alt="{html.escape(name)}" style="height:{h}px">'
                     f'<figcaption>{html.escape(name)}</figcaption></figure>' for f, h, name in LINEUP)

    notes = {0: "start", 4: "one more and it is over", 5: "game over"}
    cells = "".join(f'<figure class="cell"><img src="{uri(f"cell/cell_{n}.svg")}" alt="{n} Bugs">'
                    f'<figcaption><b>{n} Bug{"s" if n != 1 else ""}</b>'
                    f'{"<br>" + notes[n] if n in notes else ""}</figcaption></figure>' for n in range(6))

    maps = "".join(f'<figure class="cell"><img src="{uri(f"map/map_after_{level.lower()}.svg")}" alt="after {level}">'
                   f'<figcaption><b>after {level}</b></figcaption></figure>'
                   for level in ("Beginner", "Amateur", "Professional", "Legend"))

    swatches = "".join(f'<div class="sw"><span style="background:{c}"></span><b>{c}</b><i>{html.escape(n)}</i></div>'
                       for c, n in PALETTE)

    page = f'''<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Eden Characters</title>
<style>
  :root {{ --night: #14182b; --panel: #1b2038; --line: #2e3763; --gold: #c9a24b; --paper: #e8e2cf; --muted: #8a8fa8; }}
  * {{ box-sizing: border-box; }}
  body {{ margin: 0; padding: 32px 16px 48px; background: var(--night); color: var(--paper);
         font-family: "Segoe UI", system-ui, sans-serif; }}
  main {{ max-width: 1180px; margin: 0 auto; }}
  header {{ text-align: center; margin-bottom: 30px; }}
  .kicker {{ color: var(--muted); font-size: 13px; letter-spacing: 3px; text-transform: uppercase; }}
  h1 {{ margin: 6px 0 6px; color: var(--gold); font-size: 34px; letter-spacing: 1px; }}
  header p {{ margin: 0 auto; max-width: 700px; color: var(--muted); font-size: 15px; line-height: 1.5; }}
  h2 {{ color: var(--gold); font-size: 22px; margin: 40px 0 6px; padding-bottom: 8px; border-bottom: 1px solid var(--line); }}
  .lead {{ margin: 0 0 18px; color: var(--muted); font-size: 14px; }}
  .cards {{ display: grid; grid-template-columns: repeat(auto-fit, minmax(250px, 1fr)); gap: 18px; }}
  .card {{ background: var(--panel); border: 2px solid var(--line); border-radius: 16px; padding: 18px;
          display: flex; flex-direction: column; align-items: center; text-align: center; }}
  .card img {{ width: 100%; max-width: 230px; height: 260px; object-fit: contain; margin-bottom: 8px; }}
  .role {{ font-size: 12px; letter-spacing: 2px; text-transform: uppercase; color: var(--muted); }}
  .card h3 {{ margin: 4px 0 4px; color: var(--gold); font-size: 21px; }}
  .tag {{ font-size: 13px; color: #d1495b; margin-bottom: 8px; }}
  .card p {{ margin: 0 0 12px; font-size: 14px; line-height: 1.5; }}
  code {{ margin-top: auto; font-size: 12px; color: var(--muted); background: #14182b; padding: 3px 8px; border-radius: 6px; }}
  .lineup {{ display: flex; flex-wrap: wrap; justify-content: center; align-items: flex-end; gap: 22px;
            background: var(--panel); border: 2px solid var(--line); border-radius: 16px; padding: 24px 16px 16px; }}
  figure {{ margin: 0; display: flex; flex-direction: column; align-items: center; }}
  figure img {{ width: auto; max-width: 100%; }}
  figcaption {{ margin-top: 6px; font-size: 12px; color: var(--muted); text-align: center; line-height: 1.4; }}
  figcaption b {{ color: var(--gold); font-size: 13px; }}
  .cells {{ display: grid; grid-template-columns: repeat(auto-fit, minmax(140px, 1fr)); gap: 14px; }}
  .cell {{ background: var(--panel); border: 2px solid var(--line); border-radius: 12px; padding: 10px; }}
  .cell img {{ width: 100%; max-width: 160px; height: auto; }}
  .cell-main {{ display: grid; grid-template-columns: minmax(200px, 300px) 1fr; gap: 22px; align-items: center; margin-bottom: 18px; }}
  .cell-main img {{ width: 100%; height: auto; }}
  .cell-main p {{ margin: 0 0 10px; font-size: 14px; line-height: 1.55; }}
  .map-main {{ display: block; width: 100%; height: auto; border-radius: 14px; margin-bottom: 14px; }}
  .maps {{ display: grid; grid-template-columns: repeat(auto-fit, minmax(240px, 1fr)); gap: 14px; }}
  .maps .cell img {{ max-width: 100%; }}
  .scene {{ position: relative; width: 100%; aspect-ratio: 16 / 9; border: 2px solid var(--line); border-radius: 14px;
           overflow: hidden; margin-bottom: 14px; }}
  .scene img {{ position: absolute; }}
  .scene .bg {{ inset: 0; width: 100%; height: 100%; }}
  /* the cage over the gate: x 600 to 1320 and y 120 to 880 of the 1920 x 1080 background */
  .scene .gate {{ left: 31.25%; top: 11.111%; width: 37.5%; height: 70.37%; }}
  .rescue {{ display: grid; grid-template-columns: repeat(auto-fit, minmax(240px, 1fr)); gap: 14px; }}
  .rescue .cell img {{ max-width: 100%; height: 240px; object-fit: contain; }}
  .palette {{ display: flex; flex-wrap: wrap; gap: 12px; }}
  .sw {{ display: flex; align-items: center; gap: 8px; background: var(--panel); border: 1px solid var(--line);
        border-radius: 10px; padding: 8px 12px; font-size: 13px; }}
  .sw span {{ width: 26px; height: 26px; border-radius: 6px; border: 1px solid #ffffff33; }}
  .sw i {{ color: var(--muted); font-style: normal; }}
  footer {{ margin-top: 40px; text-align: center; color: var(--muted); font-size: 12px; }}
  @media (max-width: 640px) {{ .cell-main {{ grid-template-columns: 1fr; }} }}
</style>
</head>
<body>
<main>
  <header>
    <div class="kicker">DTI413 Innovation Project &middot; Kasem Bundit University</div>
    <h1>The Last Cipher of Eden: Characters</h1>
    <p>The chosen designs for the game: the characters, the cell, the map and the rescue. Every picture is a vector drawing (SVG) made for the project in the
       colours of the logo, so it stays sharp at any size and belongs to the team.</p>
  </header>

  <h2>The Characters</h2>
  <p class="lead">One hero, the girl he must save, the Bugs that fill her cell, and the Boss Bug of the final challenge.</p>
  <section class="cards">
{cards}
  </section>

  <h2>Line-up at Game Size</h2>
  <p class="lead">How big each one is next to the others: a Bug is knee-high, the Boss Bug towers over the hero.</p>
  <section class="lineup">{lineup}</section>

  <h2>The Cell</h2>
  <div class="cell-main">
    <img src="{uri("cell/cell_2.svg")}" alt="The cell with 2 Bugs">
    <div>
      <p><b style="color:#c9a24b">The Cipher Cage on the Firewall.</b> The Girl of Eden is held in a gold birdcage with a
         cipher-wheel lock, in front of a wall of glowing 0s and 1s.</p>
      <p>The cell replaces the plain dots that count the Bugs. Each wrong answer, or running out of time,
         sends one more Byte Spider onto the bars. Three correct answers in a row drive one away.
         When the fifth one arrives, the adventure is lost.</p>
      <p><code>Characters/cell/cell_0.svg</code> to <code>cell_5.svg</code></p>
    </div>
  </div>
  <section class="cells">{cells}</section>

  <h2>The Map</h2>
  <p class="lead"><b style="color:#c9a24b">The Treasure Map.</b> The reward after each level: old parchment with ink
     landmarks and a red route. Finished stops are ticked, the next one glows, and the Coder stands where you are.
     The Overlord waits in his dark tower at the end.</p>
  <img class="map-main" src="{uri("map/map_after_amateur.svg")}" alt="The map after the Amateur level">
  <section class="maps">{maps}</section>

  <h2>The Rescue</h2>
  <p class="lead"><b style="color:#c9a24b">The Firewall Dungeon.</b> After the final program, the Coder follows the map to
     her cell, deep in the Overlord's castle: heavy stone, hanging chains, two torches and his ones and zeros glowing on the
     walls. Her cage is drawn to fill the dungeon's gate exactly. He types the passcode, the door swings open, and they hug.</p>
  <div class="scene">
    <img class="bg" src="{uri("castle/castle_dungeon.svg")}" alt="The Firewall Dungeon">
    <img class="gate" src="{uri("cell/cell_gate.svg")}" alt="Her cage in the gate">
  </div>
  <section class="rescue">
    <figure class="cell"><img src="{uri("cell/cell_gate.svg")}" alt="The gate cage, locked">
      <figcaption><b>Locked</b><br>the sad girl behind the bars</figcaption></figure>
    <figure class="cell"><img src="{uri("cell/cell_gate_open.svg")}" alt="The gate cage, open">
      <figcaption><b>Open</b><br>the passcode is in; she is free</figcaption></figure>
    <figure class="cell"><img src="{uri("hug.svg")}" alt="The Coder and the Girl of Eden hugging">
      <figcaption><b>The hug</b><br>they laugh together under a red heart</figcaption></figure>
  </section>
  <p class="lead" style="margin-top:12px"><code>Characters/castle/castle_dungeon.svg</code>
     <code>Characters/cell/cell_gate.svg</code> <code>cell_gate_open.svg</code> <code>Characters/hug.svg</code></p>

  <h2>Colours</h2>
  <p class="lead">The palette shared by the logo, the screens and every character.</p>
  <section class="palette">{swatches}</section>

  <footer>The Last Cipher of Eden &middot; Characters chosen 17 November 2026 &middot; the rescue added 18 November 2026 &middot; all in the game</footer>
</main>
</body>
</html>
'''
    out = os.path.join(HERE, "Eden_Characters.html")
    open(out, "w", encoding="utf-8").write(page)
    print("written " + out + f" ({len(page) // 1024} KB)")


if __name__ == "__main__":
    main()
