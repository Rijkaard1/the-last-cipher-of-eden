# Database

The database of version 2. The design is explained in `../Design/Eden_V2_Database_Design.pdf`.

| File | What it is |
|------|------------|
| `schema_postgres.sql` | The server database (PostgreSQL 15 or newer): 28 tables, 5 views, 6 functions, 2 triggers. No sign-up is needed: `player_keys` holds the hash of each computer's secret key, `players` the name and the friend code, and an optional username and password hash. Bangkok-time functions. Run it first |
| `seed_postgres.sql` | The fixed data: ranks, languages, regions, modes, topics, shop items, achievements. Run it second |
| `schema_sqlite.sql` | The small database inside the game (SQLite): profile with the player key, saves, runs not yet sent, statistics, the outbox |
| (the client's own file) | The database that the client library really uses is `Client/Eden.Client/Storage/ClientSchema.cs`. It follows `schema_sqlite.sql` with names instead of numbers for languages, ranks and costumes, a `run_log` and a `cache` table. `schema_sqlite.sql` stays as the first design |
| `002_server_support.sql` | Migration 002, found while designing the server: `schema_migrations`, fixed question sets for classes and Duels, a client id for purchases, `runs.claims` and `runs.flag`. Run it third |
| `003_content_support.sql` | Migration 003, made while building the question importer (server step S3): `programs.description` and an index for the content call. Run it fourth. (From 003 on, the server's migration runner records the script itself) |
| `004_social_support.sql` | Migration 004, made while building friends, Duels, classes and administration (server step S6): `duels.finished_at`, `reward_given`, `ghost_score` and `ghost_time_ms`, `questions.admin_off`, and five indexes. Run it fifth |
| `005_question_tags.sql` | Migration 005, made for the question plan (decision D3): `questions.tags`, a list of marks such as `close_choices` (the Typo Moth fight). Run it sixth |
| `006_scorpion_programs.sql` | Run after 005. The new `scorpion` kind requires a passcode like the finale. Code Fixer still requires a null passcode. |
| `queries.sql` | The 11 main queries of the server |
| `erd/` | The ERD: seven Mermaid files (`.mmd`) and their pictures (`.png`) |
| `render_erd.js` | Draws the ERD pictures: `node render_erd.js` (needs `Diagrams/node_modules` of version 1 and Microsoft Edge) |
| `test_schema.js`, `test_queries.js`, `test_migration_002.js`, `test_migration_003.js`, `test_migration_004.js`, `test_migration_005.js`, `test_migration_006.js`, `test_sqlite.py` | The tests: 72 + 14 + 11 + 5 + 13 + 7 + 5 + 14 checks |

## Run the tests

```
npm install
npm test
```

The PostgreSQL tests use PGlite, a PostgreSQL that runs inside Node.js, so no database has to be installed.
All 141 checks passed on 19 December 2026, including the upgrade from migration 005 to 006.

## Change the database

Do not edit a script that has already been used on a real server. Add a new numbered script (for example `002_...sql`) and keep `npm test` at zero failures.
