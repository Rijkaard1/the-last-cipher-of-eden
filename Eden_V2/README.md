# Eden_V2

Everything for version 2 of The Last Cipher of Eden (3D, online, more modes) lives here.
Version 1 (the presented 2D game) stays in `../TheLastCipherOfEden`.

| Folder or file | What it holds |
|----------------|---------------|
| `V2_Track.md` | The tracker: decisions, phases with check boxes, characters, campaign, modes, rules, log |
| `Characters3D` | Low-poly 3D character options sheets and the script that builds them |
| `Design` | Design documents: game design, story, database design, server design, question plan (`Eden_V2_Question_Plan.md`); diagrams to come |
| `Game` | The 3D Unity project |
| `Server` | The online server (API), contract `openapi.yaml`, deployment notes |
| `Database` | Database scripts and the design of the tables |
| `Core` | The shared rules in plain C# (used by the game and the server) |
| `Client` | The online library of the game (player key, offline outbox, sync) |
| `Content` | The question bank (`questions/`), its plan (`plan/`), the checker (`tools/`), the writing tools (`authoring/`) and the check entries (`verify/`) |
| `HANDOFF.md` | **Read first:** the state of version 2, how to run everything, what is left |

Open a character sheet by double-clicking its HTML file, for example
`Characters3D/keeper_options/Keeper_Options.html`.
