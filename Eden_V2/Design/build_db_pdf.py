"""
Builds Eden_V2_Database_Design.pdf: the database design of version 2 of The Last Cipher of Eden.
Same page style as the story and the design document (HTML printed to PDF by Microsoft Edge).

Run from anywhere:
    python build_db_pdf.py
The pictures of the ERD are made first with:  node ../Database/render_erd.js
"""
import base64
import io
import os
import shutil
import subprocess
import tempfile

from PIL import Image

import build_story_pdf as st

HERE = st.HERE
DB = os.path.abspath(os.path.join(HERE, "..", "Database"))
PDF = os.path.join(HERE, "Eden_V2_Database_Design.pdf")
GAME = st.GAME
table = st.table
box = st.box


def erd(name, caption, width="170mm"):
    im = Image.open(os.path.join(DB, "erd", name + ".png")).convert("RGB")
    im.thumbnail((1700, 1700))
    buf = io.BytesIO()
    im.save(buf, "PNG", optimize=True)
    src = "data:image/png;base64," + base64.b64encode(buf.getvalue()).decode()
    # a tall picture must still fit a page
    ratio = im.size[1] / im.size[0]
    style = f"max-width:{width};max-height:150mm;" if ratio > 0.8 else f"width:{width};"
    return (f'<figure class="erd"><img src="{src}" style="{style}"><figcaption>{caption}</figcaption></figure>')


def code(text):
    return f"<pre>{st.esc(text.strip(chr(10)))}</pre>"


def body():
    s = []
    a = s.append
    a(f"""<section class="cover">
<img class="cover-logo" src="{st.uri_file(st.LOGO)}">
<h1 class="title">{GAME}</h1>
<p class="subtitle">Version 2: Database Design</p>
<p class="meta">First draft for review</p>
<p class="meta">DTI413 Innovation Project<br>Digital Technology Innovation, Faculty of Science and Technology<br>
Kasem Bundit University</p>
<p class="meta">Paing Htoo Kyaw, Kaung Htoo Tint, Htin Lin Aung, Linn Thant</p>
<p class="meta">18 December 2026</p>
</section>""")

    a("""<h2>Contents</h2>
<ol class="toc">
<li>Purpose and Principles</li>
<li>The Two Databases</li>
<li>The ERD (seven pictures)</li>
<li>The Tables, One by One</li>
<li>Fixed Data</li>
<li>Rules the Database Enforces</li>
<li>Indexes and Views</li>
<li>The Main Queries</li>
<li>Sync Between the Game and the Server</li>
<li>Security and Privacy</li>
<li>Migrations and Versions</li>
<li>Size</li>
<li>Testing</li>
<li>Open Decisions</li>
</ol>
<p class="note">This document goes with the real files in <i>Eden_V2/Database</i>: <i>schema_postgres.sql</i>, <i>seed_postgres.sql</i>,
<i>schema_sqlite.sql</i> and <i>queries.sql</i>. The SQL files are the truth; this document explains them. Both databases were
loaded and tested (section 13), so everything described here exists and works.</p>""")

    a(f"""<h2 class="first">1. Purpose and Principles</h2>
<p>Version 1 stored nothing except the sound choice. Version 2 stores player profiles (an account is optional), every run and every answer, saves,
purchases, achievements, leaderboards, daily challenges, duels and classes (see section 9 of the Game Design Document). The database
has three jobs: <b>remember</b> what players do, <b>show</b> it back (statistics, boards, the teacher's view), and <b>protect</b>
the game from wrong or false data.</p>
<h3>Principles</h3>
<ol>
<li><b>The database refuses bad data itself.</b> Rules are written as <i>CHECK</i>, <i>UNIQUE</i> and <i>FOREIGN KEY</i> constraints and a few triggers, not only in the server's code. A mistake in the server cannot put a negative number of coins or a seventh Bug into the tables.</li>
<li><b>The answer log is the truth.</b> Every run is stored with every answer. Scores, statistics and boards can always be recomputed and checked.</li>
<li><b>Offline first.</b> The game has its own small database and sends results later. A run has a uuid made by the game, so the server can receive it twice without counting it twice.</li>
<li><b>No account needed, little personal data.</b> A player does not have to sign up, and there is no e-mail. The game makes a secret key and the database stores only its hash, with a name for the boards. A player may add a username and a password later to recover the profile on another computer. Deleting the player deletes everything of the player.</li>
<li><b>Small tables for fixed things.</b> Ranks, languages, regions, modes, topics, items and achievements are rows, not text spread over the code, so a price or a time limit can be changed in one place.</li>
</ol>
<h3>The numbers</h3>
{table(["Item", "Count"],
       [["Tables (PostgreSQL)", "28: 8 for fixed data and 20 for the game"],
        ["Views", "5 (leaderboard, topic accuracy, class results, daily board, hard questions)"],
        ["Functions and triggers", "6 functions (3 of them give Bangkok dates, 2 are the checks of triggers) and 2 triggers"],
        ["Rules", "66 CHECK rules, 56 foreign keys and 13 UNIQUE rules (and a unique index on the username)"],
        ["Indexes", "53 (including those that the keys create)"],
        ["Tables in the game's own SQLite database", "11"],
        ["Time", "Every time is an exact moment (timestamptz). The days of the game are Bangkok days (UTC+7): three functions give today, the start of a day and the Monday of the week"]])}""")

    a(f"""<h2>2. The Two Databases</h2>
{table(["", "Server database", "Game database"],
       [["System", "PostgreSQL 15 or newer, on the cloud service", "SQLite, one file on the player's computer"],
        ["Script", "schema_postgres.sql, then seed_postgres.sql", "schema_sqlite.sql"],
        ["Who uses it", "Only the server (the game never connects to it directly)", "Only the game"],
        ["Holds", "Everything: all players, all runs, the question bank, boards, classes", "Only the player on this computer: profile, saves, runs not yet sent, statistics, settings"],
        ["Questions", "The question bank (the server checks answers against it)", "The question files are inside the game as JSON; they are not copied into SQLite"],
        ["Ids", "Small numbers for fixed data, uuid for what players make", "The same ids; uuids stored as text"]])}
<h3>2.1 The path of a result</h3>
<ol>
<li>The player finishes a run. The game writes the run and its answers to the SQLite database at once and adds a line to the <b>outbox</b>.</li>
<li>When the computer is online, the game sends the oldest outbox lines in order to the server (<i>POST /runs</i>).</li>
<li>The server writes the run, <b>recomputes the score from the answers</b> and marks it <i>verified</i>. Only then are the leaderboard, the topic statistics, the XP and the coins updated, all in one transaction.</li>
<li>The server answers with the checked values; the game replaces its local numbers and marks the run <i>verified</i> (or <i>rejected</i>, with a reason).</li>
</ol>
<p>If the connection breaks half-way, the game sends the same run again. Because the run has the same uuid, the server finds it and answers
with the earlier result.</p>""")

    a(f"""<h2>3. The ERD</h2>
<p>The tables are shown in seven small pictures that follow the parts of the game. A line shows that one row of a table belongs to rows
of another. PK is a primary key, FK a foreign key. The same table can appear in several pictures with only the columns that matter there.</p>
{erd("erd_1_players", "Picture 1: the player (identity and profile), its keys and teacher codes")}
{erd("erd_2_shop", "Picture 2: the shop: items, inventory and purchases")}
{erd("erd_3_progress", "Picture 3: story saves, achievements and counters")}
{erd("erd_4_content", "Picture 4: the content: languages, regions, topics, questions and programs")}
{erd("erd_5_runs", "Picture 5: runs, the answer log and the topic statistics")}
{erd("erd_6_boards_and_daily", "Picture 6: leaderboards and the Daily Challenge")}
{erd("erd_7_friends_duels_classes", "Picture 7: friends, Duels and classes")}""")

    a(f"""<h2>4. The Tables, One by One</h2>
<h3>4.1 Players (an account is optional)</h3>
{table(["Table", "What it holds", "Main rules"],
       [["players", "The player: identity (the name for the boards, the friend code, the role player, teacher or admin, the times of creation and last visit, the ban; and, only for a player who added an account, a private username and a password hash) and the game profile (level, XP, coins, rank, costume, Duel rating, daily streak)", "The name is 3 to 20 letters, digits or _ and is <b>not</b> unique; the friend code is 8 capital letters or digits and unique; username and password hash are both empty or both filled, and the username is unique whatever the case (Rook and rook are one name); only a hash, never the password; level 1 to 50; coins and XP never below 0; the costume must be a costume item (trigger)"],
        ["player_keys", "One row for each computer of a player: the SHA-256 hash of its secret key", "The hash is 64 hexadecimal characters and unique, so a key is never stored as it is; deleted with the player; the server keeps at most 5 for one player"],
        ["teacher_codes", "Codes that the course supervisors give to teachers", "A code has an end time; used_by and used_at are filled together"]])}
<p>Nobody has to open an account to play: a new computer makes a key and a player at once. The username and the password are added later, only by a player who wants to recover the profile on another computer. The first draft had a required <i>accounts</i> table and login tokens; on 18 December 2026 the project decided that an account is optional, and the tables were reshaped.</p>
<h3>4.2 Content</h3>
{table(["Table", "What it holds", "Main rules"],
       [["questions", "The question bank: language, region, topic, type, text, code, choices, right answer, hint, explanation", "Unique for a language and its source number; every question has an explanation; every type except order_lines has choices"],
        ["programs", "The final programs and the Code Fixer programs: lines, errors with fixes and clues, the passcode of a final program", "A final program has a passcode and a fixer program has none; the lines and errors are JSON arrays"],
        ["content_versions", "One number for each release of the question files", "Every question and program points to the version that added it"]])}
<h3>4.3 Runs</h3>
{table(["Table", "What it holds", "Main rules"],
       [["runs", "One row for a mode played: who, mode, language, region, band, seed, times, result, score, XP, coins, Bugs at the end, game version, whether the server verified it", "The id comes from the game; finish time not before the start; Bugs 0 to 5; a verified run has no reject reason"],
        ["run_answers", "The answer log: for each answer the question or program, what was chosen, right or wrong, time, hint, power-up, Bug added, points", "Key is the run and the number of the answer; exactly one of question and program is filled; deleted with the run"],
        ["topic_stats", "A summary for each player, language and topic: answers, right answers, total time", "Right answers never more than answers"]])}
<h3>4.4 Saves and shop</h3>
{table(["Table", "What it holds", "Main rules"],
       [["saves", "The cloud save of the Story: one for each player and language: last camp, Bugs, a JSON state", "Bugs 0 to 4 (a save is made at a camp)"],
        ["inventory", "How many of each power-up and costume the player owns", "Quantity not below 0"],
        ["purchases", "A record of every purchase with the price paid", "Kept for checking; deleted with the player"],
        ["items", "The shop: power-ups and costumes with prices", "An item for sale has a price, an item not for sale has none; only power-ups have a carry limit"]])}
<h3>4.5 Achievements</h3>
{table(["Table", "What it holds", "Main rules"],
       [["achievements", "The 30 achievements with group and coin reward", "Fixed data"],
        ["player_achievements", "Which achievement a player earned and when", "Once for each player and achievement"],
        ["player_counters", "Counters that achievements read (Bugs driven out, flies caught, coins spent)", "Name of lower-case letters; never below 0"]])}
<h3>4.6 Online play</h3>
{table(["Table", "What it holds", "Main rules"],
       [["leaderboard_best", "The best verified score of each player in one board (mode, language, band)", "One row for each player and board; the server only replaces it with a higher score"],
        ["daily_challenges", "The question set of one day and language: seed and 10 question ids", "One for each date and language; exactly 10 questions"],
        ["daily_results", "A player's result for a daily challenge", "One attempt for each player and challenge"],
        ["friend_links", "Friends: pending, accepted or blocked", "A player cannot be a friend of himself or herself"],
        ["duels", "A Duel: challenger, opponent (or a ghost of Rook), band, seed, status, the two runs, winner, rating change", "Opponent is not the challenger; a ghost Duel has no human opponent; rating change at most 24; the end time is after the start"],
        ["classes", "A class: teacher, code, language, region range, number of questions, deadline", "The teacher must be a player with the role teacher (trigger); code of 6 capital letters or digits; the first region is not after the last"],
        ["class_members", "Students of a class", "Once for each class and student"]])}
<h3>4.7 Fixed data</h3>
{table(["Table", "What it holds"],
       [["ranks", "The 8 ranks of the Story"],
        ["languages", "The 9 languages with their release wave (1 to 3) and a released flag"],
        ["regions", "The prologue, 6 regions and the finale: difficulty multiplier, time limit, hint rule, number of questions"],
        ["modes", "The 9 modes with their unlock rule, and whether they have a board or need a connection"],
        ["topics", "29 topics with the region where each is first taught (SQL has its own)"]])}""")

    a(f"""<h2>5. Fixed Data</h2>
<p>These rows are loaded by <i>seed_postgres.sql</i>. They come from the Game Design Document; to change a price, a time limit or a name, change the row,
not the code.</p>
{table(["Table", "Rows", "Content (short)"],
       [["ranks", "8", "Beginner, Apprentice, Amateur, Skilled, Professional, Expert, Master, Legend"],
        ["languages", "9", "Python, Java, C# (wave 1); JavaScript, TypeScript, PHP (wave 2); C++, Rust, SQL (wave 3)"],
        ["regions", "8", "0 Prologue, 1 Garden Gate, 2 River of Loops, 3 Library of Functions, 4 Tower of Objects, 5 Data Tunnels, 6 Bug Fortress, 7 Finale; with multipliers 1.0 to 2.0 and time limits 45, 40, 36, 32, 28, 25, 22 seconds"],
        ["modes", "9", "Story, Practice, Time Attack, Survival, Boss Rush, Code Fixer, Daily Challenge, Duel, Class Mode"],
        ["topics", "29", "Printing, variables, data types, arithmetic, conditions, loops, functions, strings, collections, classes, inheritance, encapsulation, sorting, searching, errors, data handling, debugging, security, advanced, 8 SQL topics, putting lines in order, fixing code"],
        ["items", "12", "Power-ups: 50/50 (30), Freeze (40), Shield (60), Extra Hint (25), Streak Saver (50), Cage Key (80). Costumes: Explorer (300), Hoodie Hacker (400), Knight (600), Wizard (600), Astronaut (800), Golden Cipher (not for sale)"],
        ["achievements", "30", "Story 9, skill 6, collection 4, modes 8, fun 3"],
        ["content_versions", "1", "Version 1: the 495 questions of version 1, sorted into regions"]])}""")

    a(f"""<h2>6. Rules the Database Enforces</h2>
<p>These are some of the 66 CHECK rules, 13 UNIQUE rules, 56 foreign keys and 2 triggers. Each one has a test that tries to break it
(section 13).</p>
{table(["Rule", "Protects against"],
       [["Name format; key hash of 64 hexadecimal characters and unique; friend code unique and in capital letters; username and password hash set together, username unique in any case", "Spaces and strange characters in names; a secret key stored as it is; two players with one friend code or one username; a username with no password"],
        ["Coins, XP and quantities not below 0; level 1 to 50", "A purchase that makes coins negative; a level outside the game"],
        ["Bugs at the end of a run 0 to 5; Bugs in a save 0 to 4", "An impossible cage"],
        ["A run ends after it starts", "A run with a negative duration"],
        ["The run id is the primary key", "Counting one run twice when the game sends it again"],
        ["An answer has a question or a program, not both and not none", "An answer that belongs to nothing"],
        ["An answer number is unique inside a run", "A repeated answer"],
        ["Right answers not more than answers in the statistics", "Wrong summaries"],
        ["A final program has a passcode; a fixer program has none", "A final program that prints nothing"],
        ["An item for sale has a price", "A free shop item by mistake"],
        ["The worn costume is a costume (trigger)", "Wearing a power-up"],
        ["A class belongs to a teacher (trigger); a class code of 6 capital letters or digits", "A student who creates a class; codes that are hard to type"],
        ["A friend link is not to oneself; a Duel is not against oneself; a ghost Duel has no human opponent", "Strange social data"],
        ["A daily challenge has exactly 10 questions; one for each date and language; one attempt for each player", "A different daily set for different players; repeated attempts"],
        ["Deleting a player deletes the runs, answers, saves, inventory, statistics, friends and board rows", "Data that stays after the player asked to delete it"]])}""")

    a(f"""<h2>7. Indexes and Views</h2>
<h3>7.1 Indexes (beyond those of the keys)</h3>
{table(["Index", "Used for"],
       [["player_keys: key hash (the primary key); players: friend code, unique; players: lower(username), unique", "Finding the player at every call; finding a friend by code; logging in, and checking that a username is free in any case"],
        ["questions: (language, region) for active questions", "Drawing the questions of a region"],
        ["questions: (language, topic) for active questions", "Drawing the questions of the weakest topic"],
        ["runs: (player, start time, newest first)", "The history page"],
        ["runs: (mode, language, band, score) for verified runs", "Boards of today and this week"],
        ["runs: class, for runs of a class", "The teacher's view"],
        ["runs: finish time, for verified runs", "Daily and weekly boards"],
        ["run_answers: question", "Finding the hardest questions"],
        ["leaderboard_best: (mode, language, band, score)", "The top 50 of a board"],
        ["purchases: (player, time)", "The player's purchases"],
        ["duels: (opponent) while sent", "A player's inbox of waiting challenges"]])}
<h3>7.2 Views</h3>
{table(["View", "What it shows"],
       [["v_leaderboard", "Mode, language, band, name, level, score and position, without banned players"],
        ["v_topic_accuracy", "Answers, right answers, accuracy percent and average seconds for each topic of a player"],
        ["v_class_results", "One line for each student of a class: runs, best score, answers, accuracy"],
        ["v_daily_board", "The board of one daily challenge with position, by score and then by time"],
        ["v_hard_questions", "Questions answered at least 20 times, with the percent answered correctly"]])}""")

    a(f"""<h2>8. The Main Queries</h2>
<p>The file <i>queries.sql</i> holds eleven queries of the server. Every one of them was run against sample data and its result
checked (section 13). The most important are shown here.</p>
<h3>8.1 Keeping only the best score of a player</h3>
{code('''
INSERT INTO leaderboard_best (mode_id, language_id, band, player_id, score, run_id, achieved_at)
SELECT mode_id, language_id, band, player_id, score, id, coalesce(finished_at, started_at)
FROM runs WHERE id = $1 AND verified
ON CONFLICT (mode_id, language_id, band, player_id) DO UPDATE
SET score = EXCLUDED.score, run_id = EXCLUDED.run_id, achieved_at = EXCLUDED.achieved_at
WHERE EXCLUDED.score > leaderboard_best.score;''')}
<h3>8.2 The weakest topic of a player</h3>
{code('''
SELECT topic, accuracy_percent FROM v_topic_accuracy
WHERE player_id = $1 AND language_id = $2 AND answered >= 10
ORDER BY accuracy_percent, answered DESC LIMIT 1;''')}
<h3>8.3 A purchase in one step</h3>
<p>The coins go down, the item goes into the inventory and the purchase is written down, all in one statement. If the player cannot pay,
nothing happens.</p>
{code('''
WITH paid AS (
    UPDATE players SET coins = coins - $3, updated_at = now()
    WHERE id = $1 AND coins >= $3 RETURNING id
), added AS (
    INSERT INTO inventory (player_id, item_id, quantity)
    SELECT id, $2, 1 FROM paid
    ON CONFLICT (player_id, item_id) DO UPDATE SET quantity = inventory.quantity + 1
    RETURNING player_id
)
INSERT INTO purchases (player_id, item_id, price_paid) SELECT player_id, $2, $3 FROM added;''')}
<h3>8.4 All eleven</h3>
{table(["Query", "Purpose"],
       [["Q1", "Add the answers of a run to the topic statistics"],
        ["Q2", "Keep the best score in a board"],
        ["Q3", "The top 50 of a board"],
        ["Q4", "The board of today or of this week (from 00:00 in Bangkok)"],
        ["Q5", "The board of a player's friends"],
        ["Q6", "The weakest topic"],
        ["Q7", "Draw 24 questions of a region, about a third from the weakest topics"],
        ["Q8", "The board of a Daily Challenge"],
        ["Q9", "What a teacher sees for a class"],
        ["Q10", "The questions a class missed most"],
        ["Q11", "A purchase"]])}""")

    a(f"""<h2>9. Sync Between the Game and the Server</h2>
<h3>9.1 The game's own database</h3>
{table(["Table", "Purpose"],
       [["meta", "Schema version, last sync time, content version"],
        ["local_profile", "One row: the player on this computer: the secret key, the name, the friend code, an optional username (never the password) and the level, XP and coins"],
        ["local_saves, local_inventory", "The story saves and the owned items"],
        ["local_runs, local_run_answers", "Runs and answers, with a sync state: pending, sent, verified or rejected"],
        ["local_topic_stats", "Statistics also offline"],
        ["local_achievements, local_counters", "Earned achievements and counters"],
        ["local_settings", "Volume, graphics, keys, text size"],
        ["outbox", "Everything that must still be sent, in order: runs, saves, purchases, achievements, counters, with the number of attempts and the last error"]])}
<h3>9.2 Rules of the sync</h3>
<ul>
<li><b>Order.</b> The outbox is sent in the order it was made.</li>
<li><b>Safe repeat.</b> A run has the same uuid every time; the server ignores a run it already has and returns the earlier result.</li>
<li><b>The server decides.</b> The score, XP and coins come back from the server and replace the local values. A run whose answers do not match the questions is <i>rejected</i> with a reason.</li>
<li><b>Saves.</b> The newer save (by time) wins; when the times are different on two computers, the player is asked.</li>
<li><b>Achievements and counters.</b> Merged: an achievement earned anywhere stays earned; a counter takes the higher value.</li>
<li><b>Content.</b> The game asks which question version is current; if the server has a newer one, new files are loaded at the next start.</li>
<li><b>First contact.</b> The game works from its first start, before the server has ever been reached. At the first contact it introduces itself with its key and name (a call the player does not see), then sends the runs it has stored. A player who adds an account later (Settings, <i>Protect my progress</i>) keeps everything; logging in on another computer adds that computer's key to the same profile.</li>
<li><b>Failing network.</b> After each failed try, the game waits longer (up to a few minutes). Nothing blocks the play.</li>
</ul>""")

    a(f"""<h2>10. Security and Privacy</h2>
{table(["Topic", "Design"],
       [["Keys and passwords", "Nobody has to sign up. The game makes a long random key for itself and sends it with every call; the database stores only its SHA-256 hash. A player who adds an account has a password, stored only as an Argon2id hash. A copy of the database cannot be used to play as somebody or to log in. Neither the key nor the password is ever written to a log."],
        ["Who touches the database", "Only the server. The game never gets a database address or a key."],
        ["The server's rights", "One database user for the server with the rights it needs; no administrator rights in daily use."],
        ["Personal data", "A name for the boards (chosen by the player), the hash of the key, a private username and a password hash (only if the player added an account) and the game data. No real name, e-mail, age or location. The game tells this on its first screen."],
        ["Deleting", "<i>Delete my data</i> deletes the player; everything of the player goes with it (tested). Duels remain without the deleted player's name."],
        ["Teachers", "A teacher sees only the names and results of students who joined with the class code."],
        ["Bad names and cheaters", "An administrator can ban a player; a banned player disappears from the boards (the views ignore them)."],
        ["Cheating", "A score counts only after the server recomputed it from the answer log (the <i>verified</i> flag)."],
        ["Backups", "A daily backup if the host offers it (to check); the question files and the SQL scripts are also in git, so the fixed data can always be rebuilt."],
        ["Injection", "Every query uses parameters ($1, $2), never text joined from the player's input."]])}""")

    a(f"""<h2>11. Migrations and Versions</h2>
<ul>
<li><b>Numbered scripts.</b> The files in this folder are the first version (001). A later change is a new numbered script (for example <i>002_add_friend_notes.sql</i>) and is never written back into an old one.</li>
<li><b>Order.</b> <i>schema_postgres.sql</i> then <i>seed_postgres.sql</i>; a table <i>schema_migrations</i> records which scripts were run (added in <i>002_server_support.sql</i>, made while designing the server).</li>
<li><b>The game's database</b> has its schema version in <i>meta</i>; at start the game upgrades its file step by step.</li>
<li><b>Content versions.</b> A new release of the questions is a new row in <i>content_versions</i>; new questions point to it, so the game can ask "what is new".</li>
<li><b>Tests.</b> Every script change must keep <i>npm test</i> (five test files) at zero failures.</li>
</ul>""")

    a(f"""<h2>12. Size</h2>
<p>An estimate for a class and a few friends of the team, and for a larger group. The largest table is <i>run_answers</i>.</p>
{table(["", "Small (500 players)", "Large (5,000 players)"],
       [["Runs for each player", "40", "40"],
        ["Answers for each run", "30", "30"],
        ["Runs", "20,000", "200,000"],
        ["Answers (run_answers)", "600,000", "6,000,000"],
        ["Space, with indexes (about 120 bytes for each answer)", "about 100 MB", "about 1 GB"],
        ["Other tables together", "under 20 MB", "under 200 MB"]])}
<p>The small estimate is far below the limit of most free plans, so the question of cost depends on the plan's rules on time, not on size. When the
table grows, old answer logs (over two years) can be moved to a yearly archive or the table can be split by month.</p>""")

    a(f"""<h2>13. Testing</h2>
<p>Both databases were really loaded and tested. PostgreSQL was tested with <b>PGlite</b>, a full PostgreSQL that runs inside Node.js, so the
tests need no installation on the computer. SQLite was tested with the SQLite of Python.</p>
{table(["Test file", "Checks", "What it does"],
       [["test_schema.js", "72", "Loads the schema and the fixed data, counts the fixed rows, adds sample players, runs, answers, boards, a class, a daily challenge, a friend and a Duel, checks the views and the three Bangkok functions, then tries 39 pieces of bad data (including the rules of keys, usernames and passwords) and checks that each is refused <i>by a database rule</i> (not by a typing mistake), and checks that deleting a player removes the player's data and keys and keeps other players'"],
        ["test_queries.js", "14", "Runs the main queries on sample data: statistics, best score, boards of all, today and friends, the border of the Bangkok day (a run at 23:59 and one at 00:01 in Bangkok), the weakest topic, drawing 24 different questions, the teacher's view, the hardest questions, and a purchase that works and one that is refused"],
        ["test_migration_002.js", "11", "Checks the changes of <i>002_server_support.sql</i> (see the Server Design): fixed question sets, purchase ids, claims and flags"],
        ["test_migration_003.js", "5", "Checks <i>003_content_support.sql</i>: the description of a final program and the index for the content call"],
        ["test_sqlite.py", "14", "Loads the game's database, saves a run and answers, and checks 11 pieces of bad data, that a new profile has no account, and the deleting of a run's answers"]])}
<p><b>All 116 checks pass.</b> Run them again with <i>npm test</i> in the Database folder (<i>npm install</i> first).</p>
<h3>What is not tested yet</h3>
<ul>
<li>The speed with millions of rows (to test when the server exists, with generated data).</li>
<li>A real PostgreSQL on the cloud service (the same scripts are expected to run; PGlite is PostgreSQL itself, but the service's version and settings must be checked once).</li>
<li>Many players writing at the same time.</li>
</ul>""")

    a(f"""<h2>14. Open Decisions</h2>
<ol>
<li><b>Hosting: decided, Render.</b> A free Render database expires 30 days after it is created (14 days of grace) and holds 1 GB; the database should move to a paid plan before real players and the demonstration, and until then the scripts in this folder can rebuild it at any time (keep a backup from <i>pg_dump</i> before every expiry). Render also offers backups on paid plans (to check when the plan is chosen).</li>
<li><b>Lost passwords: decided.</b> No e-mail means no automatic recovery: an administrator sets a temporary password after checking who the player is (Server Design, section 5.3). A player with no account who loses the save file cannot be helped.</li>
<li><b>Answer log life.</b> Keep for two years, then archive? The statistics are kept in <i>topic_stats</i> in any case.</li>
<li><b>Decided on 18 December 2026:</b> nobody has to open an account (an account is optional), and all days and times are Bangkok time. Both are in the scripts above.</li>
<li><b>A table for Rook's ghosts.</b> The design says the ghost answers with a fixed accuracy for each rating, so no table is needed. A table of recorded ghost runs would be possible later.</li>
<li><b>Friend requests.</b> The table has pending, accepted and blocked; the server needs the call to accept or refuse.</li>
<li><b>Question corrections.</b> If a question is found wrong after release, mark it <i>inactive</i> (the game and the boards keep working); do not delete it, because old answers point to it.</li>
</ol>""")

    return "\n".join(s)


def main():
    css = st.CSS.replace("LOGO", st.uri_file(st.LOGO)) + """
  h2 { page-break-before: auto; margin-top: 20pt; }
  h2.first { page-break-before: always; margin-top: 0; }
  pre { background: #14182b; color: #e8e2cf; font-family: Consolas, monospace; font-size: 8.2pt; padding: 6pt 9pt; border-radius: 5pt; white-space: pre-wrap; page-break-inside: avoid; }
  figure.erd { margin: 8pt 0; text-align: center; page-break-inside: avoid; }
  figure.erd img { display: block; margin: 0 auto; border: 1px solid #ddd6c2; border-radius: 4pt; }
  figure.erd figcaption { color: #2e3763; font-size: 9pt; margin-top: 3pt; }
"""
    page = ('<!doctype html><html lang="en"><head><meta charset="utf-8"><title>The Last Cipher of Eden - Version 2: Database Design</title>'
            f'<style>{css}</style></head><body><div class="bg"></div>{body()}</body></html>')
    edge = next((p for p in st.EDGE if os.path.exists(p)), None)
    if not edge:
        raise SystemExit("Microsoft Edge was not found.")
    work = tempfile.mkdtemp(prefix="eden_db_")
    try:
        page_path = os.path.join(work, "db.html")
        open(page_path, "w", encoding="utf-8").write(page)
        subprocess.run([edge, "--headless=new", "--disable-gpu", "--no-pdf-header-footer",
                        f"--user-data-dir={os.path.join(work, 'profile')}", f"--print-to-pdf={PDF}",
                        "file:///" + page_path.replace("\\", "/")], capture_output=True, timeout=240)
    finally:
        shutil.rmtree(work, ignore_errors=True)
    print(f"written {os.path.basename(PDF)} ({os.path.getsize(PDF) // 1024} KB)")


if __name__ == "__main__":
    main()
