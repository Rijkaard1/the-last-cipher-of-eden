# Design Presentation

The scripts that build the design presentation, `Design_Eden.pptx`, and its spoken script,
`Design_Eden_Script.docx` (both in the DTI413 Project folder).

`Design_Eden.pptx` has 6 slides with speaker notes: the title, the project in brief, the use case, sequence and
activity diagrams, and the summary. It has the game's own look: night-blue slides in a thin gold frame, the logo
in the top-left corner, gold Orbitron titles, Chakra Petch text and gold-edged panels. All content sits in the same
area (the `X0`, `XW`, `Y0`, `Y1` grid at the top of `build_design_eden.js`).

`Design_Eden_Script.docx` is the spoken script for four speakers (about 9 minutes):

| Speaker | Slides |
|---------|--------|
| Paing Htoo Kyaw | 1-2, the introduction |
| Kaung Htoo Tint | 3, the use case diagram |
| Htin Lin Aung | 4, the sequence diagram |
| Linn Thant | 5-6, the activity diagram and the summary |

| File | What it is |
|------|------------|
| `build_design_eden.js` | Draws every slide (text, panels, diagrams, speaker notes) |
| `build_design_eden_script.js` | Writes the spoken script |
| `img/` | Character, cell, map and logo pictures (PNG), and their sizes (`sizes.json`) |
| `rast.js` | Turns SVG drawings from `Characters` into the PNGs in `img/` |
| `apply_theme.js` | Writes the deck's colours and fonts into the PowerPoint theme |
| `embed_fonts.ps1` | Re-saves the deck in PowerPoint with the fonts embedded |
| `render.ps1` | Saves every slide as a PNG picture, to check how it looks |

## Rebuild the presentation and the script

Needs Node.js and PowerPoint. The first time, inside this folder:

```
npm install
```

Then:

```
node build_design_eden.js
powershell -ExecutionPolicy Bypass -File embed_fonts.ps1
node build_design_eden_script.js
```

The first command writes the deck (it replaces the current one, so changes made by hand in PowerPoint are lost).
The second embeds Orbitron and Chakra Petch, which are installed from `TheLastCipherOfEden/Assets/Fonts`, so the
deck looks the same on a computer without them. The third writes the script.

## Add a picture

```
node rast.js "../Characters" boy_happy.svg cell/cell_2.svg
```

Then add its size to `img/sizes.json` (width and height in pixels, as `rast.js` prints them).

## Look at the slides

```
powershell -ExecutionPolicy Bypass -File render.ps1 -Deck "..\Design_Eden.pptx" -OutDir "$PWD\render"
```
