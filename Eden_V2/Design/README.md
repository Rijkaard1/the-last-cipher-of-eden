# Design

Design documents for version 2.

| File | What it is |
|------|------------|
| `Eden_V2_Story.pdf` | The story of version 2: world, characters, prologue, six chapters, finale, endings, modes, dialogue samples, scene list (27 pages, first draft) |
| `Eden_V2_Game_Design.pdf` | The Game Design Document: rules, progression and scoring, the 3D world, questions, generals, 9 modes, economy, online features, UI, audio, technical design, testing, plan, open decisions (22 pages, first draft) |
| `build_gdd_pdf.py` | Builds the design document PDF (same page style as the story PDF) |
| `Eden_V2_Database_Design.pdf` | The database design: principles, the two databases, 7 ERD pictures, every table, rules, indexes, queries, sync, security, tests (19 pages, first draft) |
| `build_db_pdf.py` | Builds the database design PDF. Draw the ERD pictures first: `node ../Database/render_erd.js` |
| `Eden_V2_Server_Design.pdf` | The server design: architecture, API rules, errors, the player key and the optional account, Bangkok time, the calls, how a run is checked (rules of rejection, scores, XP, coins), sync, boards, Daily, shop, friends, Duels, classes, administration, security, Render, code layout, tests, order of work, open decisions (34 pages, first draft) |
| `build_server_pdf.py` | Builds the server design PDF. The contract it explains is `../Server/openapi.yaml` |
| `build_story_pdf.py` | Builds the story PDF. Run `python build_story_pdf.py`. Needs Microsoft Edge and the Pillow package |
| `Story_Art/` | Pictures of the 13 chosen low-poly characters used in the PDF. Remade from the character sheets by opening a sheet with `#portrait` at the end of its address |
| `Eden_V2_Question_Plan.md` | The question plan: 250 questions for each language, topics, types and difficulty for each region, quality rules, how answers are checked, the three waves, decisions D1 to D6 (first draft; the numbers are in `../Content/plan/blueprint.json`) |

Still to come: 3D art direction, updated diagrams.
