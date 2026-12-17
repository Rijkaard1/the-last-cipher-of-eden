# Design Presentation

The script that builds `The_Last_Cipher_of_Eden_Design.pptx` (in the DTI413 Project folder):
the game and system design deck, 26 slides with speaker notes: intro, the four characters
(two per slide), game design, the screenshots grouped by stage (`TheLastCipherOfEden/Screenshots`), the look, sound
effects and music you can click to play (`TheLastCipherOfEden/Assets/Resources/Sounds`), system design and summary.

Design (redesigned 14 December 2026, same words and notes as before): white slides; every content slide has the
same header (a small section label, the title, a thin rule with a short gold accent) and footer; one card style
(white, thin grey border); navy only for the code, the screenshots and the title and closing panels; one font,
Calibri: titles 28 pt, card headings 18 pt, body 15-16 pt, captions and labels 11-13 pt. All content sits in the
same area (the `X0`, `XW`, `Y0`, `Y1` grid at the top of `build_deck.js`).

The deck and builder from before the redesign are kept in `backup/`.

`build_script_doc.js` makes `The_Last_Cipher_of_Eden_Presentation_Script.docx`, the 4-speaker spoken script.

## The short deck: Design_Eden.pptx

`build_design_eden.js` makes `Design_Eden.pptx`, a 6-slide version: the title, the project in brief, the use case,
sequence and activity diagrams, and the summary. It has the game's own look: night-blue slides in a thin gold
frame, the logo in the top-left corner, gold Orbitron titles, Chakra Petch text and gold-edged panels; the
diagrams are the same as in the long deck, recoloured for the dark background.
`build_design_eden_script.js` makes `Design_Eden_Script.docx`, its spoken script (about 9 minutes):

| Speaker | Slides |
|---------|--------|
| Paing Htoo Kyaw | 1-2 (introduction) and 6 (summary) |
| Kaung Htoo Tint | 3, the use case diagram |
| Htin Lin Aung | 4, the sequence diagram |
| Linn Thant | 5, the activity diagram |

```
node build_design_eden.js
powershell -ExecutionPolicy Bypass -File embed_fonts.ps1 ..\Design_Eden.pptx
node build_design_eden_script.js
```

The second command embeds Orbitron and Chakra Petch, so the deck looks the same on a computer without them.

| File | What it is |
|------|------------|
| `build_deck.js` | Draws every slide (text, cards, diagrams, speaker notes) |
| `img/` | Character, cell, map and logo pictures used on the slides (PNG), and their sizes (`sizes.json`) |
| `rast.js` | Turns SVG drawings from `Characters` into the PNGs in `img/` |
| `apply_theme.js` | Writes the deck's colours and fonts into the PowerPoint theme |
| `embed_fonts.ps1` | Re-saves the deck in PowerPoint with the fonts embedded |
| `render.ps1` | Saves every slide as a PNG picture, to check how it looks |

## Rebuild the deck

Needs Node.js and PowerPoint. The first time, inside this folder:

```
npm install
```

Then:

```
node build_deck.js
powershell -ExecutionPolicy Bypass -File embed_fonts.ps1
```

The first command writes the deck (it replaces the current one, so changes made by hand in
PowerPoint are lost). The second embeds Orbitron, Chakra Petch and JetBrains Mono, which are
installed from `TheLastCipherOfEden/Assets/Fonts`.

## Add a picture

```
node rast.js "../Characters" boy_happy.svg cell/cell_2.svg
```

Then add its size to `img/sizes.json` (width and height in pixels, as `rast.js` prints them).

## Look at the slides

```
powershell -ExecutionPolicy Bypass -File render.ps1 -Deck "..\The_Last_Cipher_of_Eden_Design.pptx" -OutDir "$PWD\render"
```
