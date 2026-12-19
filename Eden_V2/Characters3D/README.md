# Characters3D

Low-poly 3D options sheets for version 2 of The Last Cipher of Eden. Each sheet is one HTML file
(three.js and the fonts in `fonts/` are embedded) that opens by double-click, with figures you can turn.

## Build a sheet

```
npm install          (first time only)
node build_sheet.js keeper
node build_sheet.js nibble
node build_sheet.js mira
node build_sheet.js typo_moth
node build_sheet.js loop_worm
node build_sheet.js scroll_beetle
node build_sheet.js crown_wasp
node build_sheet.js leak_slug
node build_sheet.js zero_day_scorpion
node build_sheet.js rook
node build_sheet.js professor_syntax
node build_sheet.js glitch_beetle
node build_sheet.js popup_fly
node build_sheet.js coder
node build_sheet.js girl
node build_sheet.js byte_spider
node build_sheet.js overlord
```

The designs are in `src/<name>_designs.js` (shapes and palette helpers are in `src/lowpoly.js`).
The output is `<name>_options/<Name>_Options.html`.

## New character

1. Copy `src/nibble_designs.js` to `src/<name>_designs.js` and change `META` and the four builders.
2. Run `node build_sheet.js <name>`.
3. After the user chooses, set `chosen: <number>` in `META`, rebuild, and note the choice in `../V2_Track.md` (section 4).

Nothing here goes into the Unity game until the user says so. The tracker is `../V2_Track.md`.

## Chosen so far

| Character | Choice |
|-----------|--------|
| The Keeper of Eden | Design 1, The Gold-Robed Sage |
| Nibble | Design 1, The Lantern Bot |
| Mira the Merchant | Design 3, The Stall Keeper |
| Typo Moth (chapter 1 mini-boss) | Design 3, The Glitch Moth |
| Loop Worm (chapter 2 mini-boss) | Design 2, The Coil Serpent |
| Scroll Beetle (chapter 3 mini-boss) | Design 4, The Stack Beetle |
| Crown Wasp (chapter 4 mini-boss) | Design 4, The Knight Wasp |
| Leak Slug (chapter 5 mini-boss) | Design 4, The RAM Slug |
| Zero-Day Scorpion (chapter 6 mini-boss) | Design 4, The Countdown Scorpion |
| Rook (rival) | Design 3, The Hacker Rival |
| Professor Syntax | Design 4, The Wizard Teacher |
| Glitch Beetle (regular enemy) | Design 2, The Pixel Beetle |
| Pop-up Fly (regular enemy) | Design 3, The Bubble Fly |
| The Coder | Same design as the 2D Coder, in 3D (waiting for the user to confirm it matches) |
| The Girl of Eden | Same design as the 2D Girl, in 3D (waiting for the user to confirm it matches) |
| The Byte Spider | New design, design 2, The Web Weaver |
| The Overlord | New design, design 1, The Spider King |
| Story subtitles | Style A, cinematic bar |

## Portraits

Open a sheet with `#portrait` at the end of its address (for example `Keeper_Options.html#portrait`) to see only the chosen design,
front view and still. Headless Edge can save it as a picture: `msedge --headless=new --use-angle=swiftshader --enable-unsafe-swiftshader --window-size=640,760 --virtual-time-budget=5000 --screenshot=out.png <address>`.
The pictures in `../Design/Story_Art` were made this way.
